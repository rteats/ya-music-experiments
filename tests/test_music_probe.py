from types import SimpleNamespace
import inspect
import os
import unittest
from unittest.mock import Mock, patch

from tools.music_probe import authenticate, check, permission_indicators, run


class FakeClient:
    def account_status(self):
        return SimpleNamespace(account=SimpleNamespace(service_available=True, login="private-login"),
                               plus=SimpleNamespace(has_plus=False))

    def users_playlists_list(self):
        return [SimpleNamespace(title="private-playlist")]

    def search(self, query, type_):
        return SimpleNamespace(tracks=SimpleNamespace(results=[1, 2]))

    def users_likes_tracks(self):
        return SimpleNamespace(tracks=[SimpleNamespace(track_id="private-id")])

    def tracks(self, track_ids):
        return [SimpleNamespace(available=True, available_full_without_permission=False,
                                available_for_premium_users=True, preview_duration_ms=30000)]

    def rotor_session_new(self, seeds, **kwargs):
        return SimpleNamespace(radio_session_id="secret-session", sequence=[SimpleNamespace(track=1), SimpleNamespace(track=2), SimpleNamespace(track=None)])


class MusicProbeTests(unittest.TestCase):
    def test_default_does_not_create_wave(self):
        results = run(FakeClient(), "sample")
        self.assertEqual([r["operation"] for r in results], ["account", "search", "favorites", "playlists"])
        self.assertEqual(results[1]["returned_tracks"], 2)

    def test_wave_report_has_no_session_id(self):
        result = run(FakeClient(), "sample", wave=True)[-1]
        self.assertTrue(result["session_created"])
        self.assertEqual(result["returned_items"], 3)
        self.assertEqual(result["returned_tracks"], 2)
        self.assertNotIn("secret-session", str(result))

    def test_error_message_is_not_logged(self):
        def fail():
            raise ValueError("private token")
        result = check("test", fail)
        self.assertEqual(result["status"], "error")
        self.assertEqual(result["error_type"], "ValueError")
        self.assertNotIn("private token", str(result))

    def test_empty_wave_is_not_success(self):
        client = FakeClient()
        client.rotor_session_new = lambda *a, **k: SimpleNamespace(
            radio_session_id=None, sequence=[])
        self.assertEqual(run(client, "sample", wave=True)[-1]["status"], "empty")

    def test_none_response_is_error(self):
        client = FakeClient()
        client.users_likes_tracks = lambda: None
        self.assertEqual(run(client, "sample")[2]["status"], "error")

    def test_device_auth_initializes_after_consent(self):
        class AuthClient:
            def __init__(self):
                self.authorized = False
                self.request = Mock()

            def device_auth(self, on_code, timeout):
                self.request.set_timeout.assert_called_once_with(30)
                on_code(SimpleNamespace(verification_url="https://example.invalid", user_code="temporary"))
                self.authorized = True

            def init(self):
                assert self.authorized
                return self

        phases = []
        with patch.dict(os.environ, {}, clear=True), patch("tools.music_probe.show_code"):
            self.assertTrue(authenticate(AuthClient, "device", phases.append).authorized)
        self.assertEqual(phases, ["prepare", "request_device_code",
                                  "await_confirmation", "account_init", "complete"])

    def test_account_and_playlist_report_redaction(self):
        results = run(FakeClient(), "sample")
        self.assertFalse(results[0]["has_plus"])
        self.assertTrue(results[0]["service_available"])
        self.assertEqual(results[-1]["returned_playlists"], 1)
        self.assertNotIn("private-login", str(results))
        self.assertNotIn("private-playlist", str(results))

    def test_permission_flags_are_tristate(self):
        tracks = [SimpleNamespace(available=True, available_full_without_permission=False,
                                  preview_duration_ms=30000),
                  SimpleNamespace(available=False, available_full_without_permission=True),
                  SimpleNamespace()]
        result = permission_indicators(tracks)
        self.assertEqual(result["available"], {"true": 1, "false": 1, "unknown": 1})
        self.assertEqual(result["available_full_without_permission"], {"true": 1, "false": 1, "unknown": 1})
        self.assertEqual(result["preview_duration_positive"], 1)
        self.assertEqual(result["preview_duration_unknown"], 2)

    def test_favorite_sample_no_id_leak(self):
        favorites = run(FakeClient(), "sample")[2]
        self.assertEqual(favorites["sample"]["requested_tracks"], 1)
        self.assertEqual(favorites["sample"]["permission_indicators"]["available_full_without_permission"]["false"], 1)
        self.assertNotIn("private-id", str(favorites))

    def test_dependency_contract(self):
        from yandex_music import Client
        inspect.signature(Client.account_status).bind(None)
        inspect.signature(Client.users_playlists_list).bind(None)
        inspect.signature(Client.search).bind(None, "test", type_="track")
        inspect.signature(Client.users_likes_tracks).bind(None)
        inspect.signature(Client.tracks).bind(None, ["test"])
        inspect.signature(Client.rotor_session_new).bind(
            None, ["user:onyourwave"], include_tracks_in_response=True)
        inspect.signature(Client.device_auth).bind(
            None, on_code=lambda code: None, timeout=300)


if __name__ == "__main__":
    unittest.main()

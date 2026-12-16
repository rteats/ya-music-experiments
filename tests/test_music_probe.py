from types import SimpleNamespace
import inspect
import os
import unittest
from unittest.mock import Mock, patch

from tools.music_probe import authenticate, check, run


class FakeClient:
    def search(self, query, type_):
        return SimpleNamespace(tracks=SimpleNamespace(results=[1, 2]))

    def users_likes_tracks(self):
        return SimpleNamespace(tracks=[1])

    def rotor_session_new(self, seeds, **kwargs):
        return SimpleNamespace(radio_session_id="secret-session", sequence=[1, 2, 3])


class MusicProbeTests(unittest.TestCase):
    def test_default_does_not_create_wave(self):
        results = run(FakeClient(), "sample")
        self.assertEqual([r["operation"] for r in results], ["search", "favorites"])
        self.assertEqual(results[0]["returned_tracks"], 2)

    def test_wave_report_has_no_session_id(self):
        result = run(FakeClient(), "sample", wave=True)[-1]
        self.assertTrue(result["session_created"])
        self.assertEqual(result["returned_items"], 3)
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
        self.assertEqual(run(client, "sample")[1]["status"], "error")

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

    def test_dependency_contract(self):
        from yandex_music import Client
        inspect.signature(Client.search).bind(None, "test", type_="track")
        inspect.signature(Client.users_likes_tracks).bind(None)
        inspect.signature(Client.rotor_session_new).bind(
            None, ["user:onyourwave"], include_tracks_in_response=True)
        inspect.signature(Client.device_auth).bind(
            None, on_code=lambda code: None, timeout=300)


if __name__ == "__main__":
    unittest.main()

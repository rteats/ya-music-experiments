from types import SimpleNamespace
import unittest

from tools.music_probe import check, run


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


if __name__ == "__main__":
    unittest.main()

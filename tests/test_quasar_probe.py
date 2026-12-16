import unittest
from tools.quasar_probe import describe, discover, valid_path


class QuasarProbeTests(unittest.TestCase):
    def test_extract_metadata_only(self):
        xml = """<!DOCTYPE node SYSTEM 'http://example.test/no-fetch'>
        <node><interface name="ru.yandex.Example"><method name="Play">
        <arg name="private" type="s" direction="in"/></method>
        <signal name="Paused"/><property name="State" type="s" access="read"/>
        <annotation name="test" value="never export me"/></interface>
        <node name="player"/><node name="12345"/></node>"""
        interfaces, children = describe(xml, "/")
        self.assertEqual(children, ["/player"])
        self.assertEqual(interfaces[0]["members"][0]["args"], [{"type":"s","direction":"in"}])
        self.assertNotIn("never export me", str(interfaces))
        self.assertNotIn("private", str(interfaces))

    def test_discovery_errors_and_children(self):
        def fake(path):
            if path == "/":
                return '<node><node name="player"/></node>'
            if path == "/player":
                return '<node/>'
            raise ValueError("private message")
        result = discover(fake)
        self.assertEqual([x["status"] for x in result["objects"] if x["path"] == "/player"], ["ok"])
        self.assertNotIn("private message", str(result))
        self.assertFalse(valid_path("/;bad"))
        self.assertFalse(valid_path("/123456"))


if __name__ == "__main__":
    unittest.main()

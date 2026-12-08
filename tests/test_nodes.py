import importlib.util
import pathlib
import sys
import types
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
pkg = types.ModuleType("beatapi_pkg")
pkg.__path__ = [str(ROOT)]
sys.modules["beatapi_pkg"] = pkg

spec_client = importlib.util.spec_from_file_location("beatapi_pkg.beatapi_client", ROOT / "beatapi_client.py")
mod_client = importlib.util.module_from_spec(spec_client)
sys.modules["beatapi_pkg.beatapi_client"] = mod_client
spec_client.loader.exec_module(mod_client)

spec_nodes = importlib.util.spec_from_file_location("beatapi_pkg.nodes", ROOT / "nodes.py")
mod_nodes = importlib.util.module_from_spec(spec_nodes)
sys.modules["beatapi_pkg.nodes"] = mod_nodes
spec_nodes.loader.exec_module(mod_nodes)


class TestNodes(unittest.TestCase):
    def test_node_registration(self):
        self.assertGreaterEqual(len(mod_nodes.NODE_CLASS_MAPPINGS), 1)
        for name, cls in mod_nodes.NODE_CLASS_MAPPINGS.items():
            inputs = cls.INPUT_TYPES()
            self.assertIn("required", inputs)
            self.assertIn("prompt", inputs["required"])
            self.assertIn(name, mod_nodes.NODE_DISPLAY_NAME_MAPPINGS)

    def test_extract_media_url(self):
        self.assertEqual(
            mod_client.extract_media_url({"id": "t1", "output": {"url": "https://cdn.beatapi.io/out.mp4"}}),
            "https://cdn.beatapi.io/out.mp4",
        )

    def test_workflows_reference_registered_nodes(self):
        import json

        wf_dir = ROOT / "workflows"
        files = sorted(wf_dir.glob("*.json"))
        self.assertGreaterEqual(len(files), 2)
        registered = set(mod_nodes.NODE_CLASS_MAPPINGS.keys())
        for wf_file in files:
            data = json.loads(wf_file.read_text(encoding="utf-8"))
            node_types = {n.get("type") for n in data.get("nodes", [])}
            self.assertTrue(
                node_types & registered,
                f"{wf_file.name} does not reference any registered node from {registered}",
            )


if __name__ == "__main__":
    unittest.main()

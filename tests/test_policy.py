from pathlib import Path
import sys
import tempfile
import time
import unittest
from unittest.mock import Mock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "plugins" / "capy"))
import server
from driver import LOCKED, RouteUnavailable, exact_model


class StrictModelTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        root = Path(temp.name)
        scope = patch.multiple(server, ROOT=root, STATE=root / "_bridge")
        scope.start()
        self.addCleanup(temp.cleanup)
        self.addCleanup(scope.stop)

    def test_exact_model_rejects_fallback_and_different_settings(self):
        expected = "DeepSeek V4.1 Flash 1214\nMax Ultrafast"
        self.assertTrue(exact_model(expected))
        self.assertFalse(exact_model(expected + "\n→ Particle-1"))
        self.assertFalse(exact_model("DeepSeek V4.1 Flash 1017\nMax Ultrafast"))
        self.assertFalse(exact_model("DeepSeek V4.1 Flash 1214\nHigh Fast"))

    def test_public_schema_has_no_model_billing_or_effort_override(self):
        schema = {tool["name"]: tool for tool in server.tool_schema()}
        self.assertEqual(set(schema["ask"]["inputSchema"]["properties"]), {"prompt", "timeout_seconds"})
        self.assertEqual(set(schema["start_task"]["inputSchema"]["properties"]), {"prompt", "timeout_seconds"})
        self.assertEqual(server.DEFAULTS, LOCKED)
        with self.assertRaises(TypeError):
            server.start_task("test", model="Particle-1")

    def test_region_denial_finishes_before_send(self):
        identifier = server.create_job("test", 120)
        browser = Mock()
        browser.read.return_value = {"busy": False}
        browser.submit.side_effect = RouteUnavailable("Free version unavailable", "FREE_REGION_UNAVAILABLE")
        browser.__enter__ = Mock(return_value=browser)
        browser.__exit__ = Mock(return_value=False)
        browser.recover_prepared.return_value = True
        with patch.object(server, "connect_app", return_value=browser):
            server.advance()
        job = server.public(server.read_job(identifier))
        self.assertEqual(job["state"], "failed")
        self.assertEqual(job["code"], "FREE_REGION_UNAVAILABLE")
        self.assertFalse(job["send_attempted"])
        self.assertFalse(job["submitted"])
        self.assertIsNone(job["answer"])
        self.assertFalse((Path(job["output_dir"]) / "answer.md").exists())

    def test_fallback_answer_is_never_returned(self):
        identifier = server.create_job("test", 120)
        server.record(identifier, state="running", submitted_at=time.time(), identity="/thread/jam_test")
        job = server.read_job(identifier)
        browser = Mock()
        browser.read.return_value = {"identity": job["identity"], "prompt": job["wire_prompt"],
                                     "answer": "alternate answer", "busy": False, "complete": True,
                                     "model_summary": "DeepSeek V4.1 Flash 1214\nMax Ultrafast\n→ Particle-1", "error": None}
        server.poll(browser, job)
        result = server.public(server.read_job(identifier))
        self.assertEqual(result["code"], "EFFECTIVE_MODEL_UNVERIFIED")
        self.assertIsNone(result["answer"])

    def test_independent_queued_requests_have_different_output_folders(self):
        one = server.create_job("same", 120)
        two = server.create_job("same", 120)
        self.assertNotEqual(one, two)
        self.assertNotEqual(server.read_job(one)["output_dir"], server.read_job(two)["output_dir"])


if __name__ == "__main__":
    unittest.main()

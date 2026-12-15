import importlib.util
from pathlib import Path
import unittest

spec = importlib.util.spec_from_file_location(
    "research_queue", Path(__file__).resolve().parents[1] / "scripts/research_queue.py"
)
queue = importlib.util.module_from_spec(spec)
spec.loader.exec_module(queue)


def task(key, deps=(), status="planned", evidence=None):
    return {"id": key, "requires": list(deps), "status": status, "evidence": evidence}


class ResearchQueueTests(unittest.TestCase):
    def test_dependency_readiness(self):
        self.assertEqual([t["id"] for t in queue.ready_tasks(
            [task("a"), task("b", ["a"])]
        )], ["a"])
        self.assertEqual([t["id"] for t in queue.ready_tasks(
            [task("a", status="verified", evidence="report"), task("b", ["a"])]
        )], ["b"])

    def test_invalid_graphs(self):
        for tasks in ([task("a", ["b"])], [task("a", ["a"])],
                      [task("a"), task("a")], [task("a", status="verified")],
                      [task("a"), task("b", ["a"], "verified", "report")]):
            with self.assertRaises(ValueError):
                queue.ready_tasks(tasks)

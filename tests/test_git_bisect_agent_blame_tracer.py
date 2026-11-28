import unittest
from git_bisect_agent_blame_tracer import AgentBlameTracer, CommitRecord, parse_commit_trailers


class TestGitBisectAgentBlameTracer(unittest.TestCase):
    def test_trailer_parsing_and_culprit_ranking(self):
        trailers = parse_commit_trailers("feat: patch\n\nAgent-Session-Id: ag-42\nModel-Id: model-x")
        self.assertEqual(trailers["Agent-Session-Id"], "ag-42")
        self.assertEqual(trailers["Model-Id"], "model-x")

        commits = [
            CommitRecord("111", "docs", ["README.md"], {"Model-Id": "m1"}),
            CommitRecord("222", "pkg", ["pkg/other.py"], {"Model-Id": "m2"}),
            CommitRecord("333", "core", ["pkg/core.py"], trailers),
        ]
        ranked = AgentBlameTracer.rank_culprits(commits, ["pkg/core.py"])
        self.assertEqual(ranked[0].sha, "333")
        self.assertEqual(ranked[0].model_id, "model-x")
        self.assertEqual(AgentBlameTracer.model_failure_attribution(ranked), {"model-x": 1})


if __name__ == "__main__":
    unittest.main()

"""CLI for Git Bisect Agent Blame Tracer."""
import argparse
import json
from .core import AgentBlameTracer, CommitRecord, parse_commit_trailers


def main():
    parser = argparse.ArgumentParser(description="Correlate agent commit trailers with test failures")
    parser.add_argument("--fail-file", default="src/auth.py")
    args = parser.parse_args()

    msg = "fix: update auth\n\nAgent-Session-Id: sess-9\nModel-Id: gemini-pro"
    c = CommitRecord("a1b2c3d", "fix: update auth", [args.fail_file], parse_commit_trailers(msg))
    ranked = AgentBlameTracer.rank_culprits([c], [args.fail_file])
    print(json.dumps([r.__dict__ for r in ranked], indent=2))


if __name__ == "__main__":
    main()

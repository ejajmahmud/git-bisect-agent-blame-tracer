"""Correlates git commit Agent-Session-Id trailers with test failures."""
from .core import AgentBlameTracer, CommitRecord, CulpritCandidate, parse_commit_trailers
__version__ = "0.1.0"

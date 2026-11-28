"""Parses Agent-Session-Id / Model-Id commit trailers and ranks culprit commits."""
import posixpath
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Optional


def parse_commit_trailers(commit_message: str) -> Dict[str, str]:
    trailers: Dict[str, str] = {}
    for line in reversed(commit_message.splitlines()):
        stripped = line.strip()
        if not stripped:
            if trailers:
                break
            continue
        if ":" in stripped:
            k, v = stripped.split(":", 1)
            if k.replace("-", "").isalnum():
                trailers[k.strip()] = v.strip()
    return trailers


@dataclass
class CommitRecord:
    sha: str
    subject: str
    touched_files: List[str]
    trailers: Dict[str, str] = field(default_factory=dict)


@dataclass
class CulpritCandidate:
    sha: str
    subject: str
    score: float
    matched_files: List[str]
    agent_session_id: Optional[str]
    model_id: Optional[str]


class AgentBlameTracer:
    """Ranks likely regression commits and attributes failures across agent models."""

    @staticmethod
    def _norm_rel(path: str) -> str:
        p = path.replace("\\", "/")
        while p.startswith("./"):
            p = p[2:]
        return p.lstrip("/")

    @classmethod
    def rank_culprits(cls, commits: List[CommitRecord], failing_files: List[str]) -> List[CulpritCandidate]:
        fail_norm = {cls._norm_rel(f) for f in failing_files}
        fail_dirs = {posixpath.dirname(f) for f in fail_norm if posixpath.dirname(f)}
        candidates: List[CulpritCandidate] = []

        total = max(1, len(commits))
        for idx, c in enumerate(commits):
            touched = [cls._norm_rel(f) for f in c.touched_files]
            exact_hits = [f for f in touched if f in fail_norm]
            dir_hits = [f for f in touched if f not in exact_hits and posixpath.dirname(f) in fail_dirs]
            recency_bonus = 0.1 * ((idx + 1) / total)
            score = len(exact_hits) * 2.0 + len(dir_hits) * 0.5 + (recency_bonus if (exact_hits or dir_hits) else 0.0)
            if score > 0:
                candidates.append(CulpritCandidate(
                    sha=c.sha,
                    subject=c.subject,
                    score=round(score, 3),
                    matched_files=exact_hits + dir_hits,
                    agent_session_id=c.trailers.get("Agent-Session-Id"),
                    model_id=c.trailers.get("Model-Id"),
                ))

        candidates.sort(key=lambda x: x.score, reverse=True)
        return candidates

    @staticmethod
    def model_failure_attribution(culprits: List[CulpritCandidate]) -> Dict[str, int]:
        counts: Counter = Counter()
        if culprits:
            top = culprits[0]
            counts[top.model_id or "human"] += 1
        return dict(counts)

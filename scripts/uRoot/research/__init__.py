"""uRoot Global Genealogy AI Research Engine (0.0.1).

Modules:
- constants / roles: 8 role specifications and shared vocabularies
- evidence: source independence and per-claim/relationship GPS ratings
- tasks / case / state: Research Case workspace, DAG, checkpoint & resume
- patch: Proposed Patch risk tiers, human approval, apply and revert
- redteam / orchestrator: independent refutation and bounded parallel DAG runner
- docintel / pdf_report: document tools, Chinese nine-layer model and PDF output
- heritage / evals: offline Family Heritage reports and 30+ Research Evals
"""
from .constants import RESEARCH_VERSION

__all__ = ["RESEARCH_VERSION"]

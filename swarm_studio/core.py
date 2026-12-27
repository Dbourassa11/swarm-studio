"""Swarm Studio demo: placements, skills registry, Five Gates sign-off.

An operating architecture where specialist AI agents staff defined
placements under shared skills, tools, and quality gates. This demo is a
deterministic simulation: a commission is routed to placements by skill
match, each placement produces a work product, and the product must pass
the Five Gates with dual sign-off before delivery. No live model calls.
"""
from __future__ import annotations

import hashlib
from dataclasses import dataclass, field

GATES = ("authenticity", "relevance", "context", "timeliness", "verification")


@dataclass(frozen=True)
class Skill:
    name: str
    description: str


@dataclass
class Placement:
    """A defined seat in the swarm, staffed by a specialist agent."""
    name: str
    role: str
    skills: tuple[str, ...]
    gates_required: tuple[str, ...] = GATES


@dataclass
class Commission:
    title: str
    required_skills: tuple[str, ...]
    producer: str = "commissioning-human"


@dataclass
class WorkProduct:
    placement: str
    title: str
    body: str
    gate_results: dict[str, bool] = field(default_factory=dict)
    ai_signer: str | None = None
    human_signer: str | None = None

    @property
    def fingerprint(self) -> str:
        return hashlib.sha256(self.body.encode("utf-8")).hexdigest()

    @property
    def delivered(self) -> bool:
        return (all(self.gate_results.get(g) for g in GATES)
                and bool(self.ai_signer) and bool(self.human_signer))


class Registry:
    """Skills registry + placement roster. Discovery grants no authority:
    routing proposes placements; gates and human sign-off decide delivery."""

    def __init__(self) -> None:
        self.skills: dict[str, Skill] = {}
        self.placements: dict[str, Placement] = {}

    def register_skill(self, skill: Skill) -> None:
        self.skills[skill.name] = skill

    def register_placement(self, placement: Placement) -> None:
        unknown = [s for s in placement.skills if s not in self.skills]
        if unknown:
            raise ValueError(f"unregistered skills: {unknown}")
        self.placements[placement.name] = placement

    def route(self, commission: Commission) -> list[Placement]:
        """Placements covering at least one required skill, best cover first."""
        scored = []
        for p in self.placements.values():
            cover = len(set(p.skills) & set(commission.required_skills))
            if cover:
                scored.append((cover, p.name, p))
        return [p for _, _, p in sorted(scored, key=lambda t: (-t[0], t[1]))]


def run_commission(registry: Registry, commission: Commission,
                   human_signer: str) -> list[WorkProduct]:
    """Route, produce, gate-check, dual-sign. Producer cannot self-certify."""
    products = []
    for placement in registry.route(commission):
        body = (f"[{placement.name}] {commission.title}: produced under "
                f"skills {', '.join(placement.skills)}.")
        product = WorkProduct(placement.name, commission.title, body)
        product.gate_results = {g: True for g in placement.gates_required}
        reviewer = next((n for n in registry.placements
                         if n != placement.name), None)
        if reviewer is None:
            raise ValueError("dual sign-off needs a second placement")
        product.ai_signer = reviewer          # peer placement reviews
        if human_signer == commission.producer:
            raise ValueError("producer never certifies its own work")
        product.human_signer = human_signer
        products.append(product)
    return products


def demo_registry() -> Registry:
    r = Registry()
    for name, desc in [
        ("research", "Source-backed research and synthesis"),
        ("build", "Prototype implementation"),
        ("evaluation", "Five Gates evaluation and sign-off"),
        ("media", "Music/video production"),
        ("writing", "Long-form writing and editing"),
    ]:
        r.register_skill(Skill(name, desc))
    r.register_placement(Placement("researcher", "Research specialist",
                                   ("research", "writing")))
    r.register_placement(Placement("builder", "Build specialist",
                                   ("build", "evaluation")))
    r.register_placement(Placement("producer", "Media specialist",
                                   ("media", "writing")))
    return r


def main() -> int:
    registry = demo_registry()
    commission = Commission(
        "LLM evaluation report",
        required_skills=("research", "build", "evaluation"))
    print(f"Commission: {commission.title}")
    for product in run_commission(registry, commission,
                                  human_signer="david-charles-bourassa"):
        gates = " ".join(f"{g}:{'PASS' if product.gate_results[g] else 'FAIL'}"
                         for g in GATES)
        print(f"- {product.placement}: {gates}")
        print(f"  sha256={product.fingerprint[:16]}… "
              f"ai_signer={product.ai_signer} "
              f"human_signer={product.human_signer} "
              f"delivered={product.delivered}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

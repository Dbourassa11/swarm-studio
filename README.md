# Swarm Studio

**An agent operating architecture: specialist AI agents staff defined
placements under shared skills, tools, and quality gates — with a human in
charge.**

By David Charles Bourassa, Quantum Concepts LLC (Santa Fe, New Mexico).
Original ideas by David Charles Bourassa; AI used as a production tool under
his direction.

## Why

One generalist agent doing everything is hard to direct and harder to
verify. Swarm Studio treats agents like a studio crew: **placements** are
defined seats with roles, a **skills registry** declares what each seat can
do, commissions are **routed** by skill match, and nothing is delivered
until the work passes the **Five Gates** (Authenticity, Relevance, Context,
Timeliness, Verification) with **dual sign-off** — a peer placement reviews,
a human approves, and the producer never certifies its own work.

## Architecture

- `swarm_studio/core.py` — `Skill`, `Placement`, `Registry` (skills +
  roster), `Commission`, `WorkProduct`, routing, and the commission runner.
  Python standard library only, deterministic, no live model calls.
- **Registry discipline:** a placement cannot register with unregistered
  skills; discovery and routing propose, gates and human sign-off decide.
- **Provenance:** every work product carries a SHA-256 fingerprint of its
  body, its gate results, and both signers.

The full studio (interactive workspace with container/agent pages, seeded
skills and templates) is a separate build; this repository is the runnable
core demo of the operating model.

## Quickstart

```bash
python3 -m unittest discover -s tests   # 4 tests
python3 -m swarm_studio.core            # demo commission
```

## Demo output (real run)

```
Commission: LLM evaluation report
- builder: authenticity:PASS relevance:PASS context:PASS timeliness:PASS verification:PASS
  sha256=f9cf559deb7efbc8… ai_signer=researcher human_signer=david-charles-bourassa delivered=True
- researcher: authenticity:PASS relevance:PASS context:PASS timeliness:PASS verification:PASS
  sha256=fa289febf9eaa5f9… ai_signer=builder human_signer=david-charles-bourassa delivered=True
```

Note the cross-review: the builder's work is signed by the researcher
placement and vice versa — no placement reviews itself.

## Design decisions

- **Placements over prompts.** Roles, skills, and gates are data in a
  registry, not prose in a system prompt — they can be listed, diffed, and
  tested.
- **Routing is cover-based and deterministic** (best skill cover first), so
  the same commission always staffs the same way; a model can propose, the
  registry disposes.
- **Delivery is a state, not a vibe:** all gates PASS + AI sign-off + human
  sign-off, or `delivered` is `False`.

## Honest stage

Working core prototype, pre-revenue. This demo simulates placement output;
the production studio wires placements to live agents under the same
registry and gates.

## Roadmap

Live agent adapters per placement, placement findings reports after each
commission, and gate profiles per deliverable type.

## Licence

© 2026 David Charles Bourassa and Quantum Concepts LLC. All rights reserved.
Published for portfolio review; no licence to use, copy, or distribute is
granted.

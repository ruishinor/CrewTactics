# Architecture and knowledge authority

The starter has no application architecture, language, framework, datastore, hosting provider or operational runtime. Select those after establishing the product's needs. Prefer the simplest design that satisfies actual constraints; reassess only when evidence or requirements change.

## Canonical knowledge

| Material | Role |
| --- | --- |
| Root instructions | Standing engineering and authorization boundaries. |
| Scope and accepted decisions | Intended behavior, constraints and trade-offs. |
| Checkpoint | Current continuation state; verify against live refs. |
| Code, contracts and tests | Implemented behavior and what checks exercise. |
| Deployment/provider observations | Actual released state, separate from repository state. |
| Research and lessons | Supporting material; not automatic policy or permission. |

Keep one authoritative copy of important contracts. For the project, describe components, boundaries, data flows, trust assumptions, persistence/recovery and actual deployment configuration only as relevant. Record consequential choices with the [decision template](../templates/decision.md). Do not create layers or services solely because this document exists.

## Governance design

Five ordinary task entry points and progressive context limit retrieval cost. Portable Markdown instructions are the default; scripts, orchestration, semantic search and graph memory are optional future choices. Native host support and actual agent effectiveness must be checked in use. No runtime infrastructure or independent review is implied by the template.

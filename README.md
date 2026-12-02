# Engineering template

A small, reusable starting point for human and AI-assisted software projects. It helps contributors recover context, avoid repeated mistakes, make justified changes and verify the result without imposing a technology stack.

## Start a project

1. On GitHub, create a **private** repository from this template (default branch only). Choose a meaningful project name and give only the required people and tools access.
2. Replace this README with the project's purpose and actual setup instructions. Update [scope](docs/scope.md), [architecture](docs/architecture.md) and [checkpoint](docs/checkpoint.md) before implementing a feature. Keep unknowns explicit; do not invent a stack or release.
3. Add only the code, test commands, dependency controls and CI the project needs. Configure applicable branch protections and required checks in GitHub; settings do not automatically follow the template.
4. Start work by reading [AGENTS.md](AGENTS.md). Choose a task from [the skill index](.agents/README.md). Use ordinary language; no slash commands or installation are required for manual retrieval.

## What is included

- Standing governance and a five-level context model.
- Five portable skills, with one focused playbook for recurring failures.
- Project scope, architecture, decisions, continuation state and lessons.
- A decision template and a GitHub pull request template.

No application code, runtime dependencies, build system, deployment integration, CI workflow, database, external model access or secret store is included. These must be selected for the actual project. There is no automatic deployment.

## Agent entry prompt

> Read the current AGENTS.md and docs/checkpoint.md in this repository. Reconcile live state, select relevant skills from .agents/README.md, and retrieve only what the task requires. Proceed within existing authorization, verify affected behavior, and record material results and remaining blockers.

Native skill discovery varies by host. Follow [the discovery guidance](.agents/README.md) on first use. A template is a snapshot; projects do not automatically receive future changes. Compare and adopt relevant updates intentionally rather than replacing project-specific instructions.

This is an internal-use starting point. No public distribution license is selected here; review licensing before sharing externally or importing third-party material.

# CLAUDE.md

This file provides guidance to Claude Code and other AI assistants working in this repository.

## Repository Status

This repository is newly initialized. The only file present is this `CLAUDE.md`. No source code, dependencies, or build configuration exists yet.

**Last reviewed:** 2026-03-31

---

## Getting Started

When this repository receives its first source code, update this file with:

1. **Project overview** — what the project does and why it exists
2. **Directory structure** — a map of key directories and their purpose
3. **Setup instructions** — how to install dependencies and configure the environment
4. **Development workflow** — how to run the project locally
5. **Testing** — how to run tests and what the test strategy is
6. **Build & deployment** — how to build and ship the project

---

## General AI Assistant Guidelines

### Working in this Repository

- Always read files before editing them.
- Prefer editing existing files over creating new ones.
- Do not add speculative abstractions, extra error handling, or features beyond what is explicitly requested.
- Do not add comments unless the logic is non-obvious.
- Do not introduce backwards-compatibility shims for removed code — delete unused code cleanly.

### Git Workflow

- **Active development branch:** `claude/add-claude-documentation-bVH5v` (current session)
- Always commit with clear, descriptive messages explaining *why* the change was made.
- Push with: `git push -u origin <branch-name>`
- Do **not** push to `main`/`master` without explicit user permission.
- Do **not** create pull requests unless the user explicitly asks.
- Branch names for Claude sessions follow the pattern: `claude/<task-slug>-<id>`

### Code Conventions

Conventions will be defined here once source code is added. Until then:

- Follow the style already present in any existing files.
- Use the language/framework's idiomatic patterns.
- Keep functions small and focused.
- Avoid deeply nested logic — prefer early returns.

### Security

- Never commit secrets, credentials, API keys, or `.env` files.
- Validate input at system boundaries (user input, external APIs) only — trust internal code.
- Avoid introducing OWASP Top 10 vulnerabilities (SQL injection, XSS, command injection, etc.).

### Testing

- Write tests for new behavior, not implementation details.
- Tests should be deterministic and not depend on network or time.
- Run the full test suite before considering a task complete.

---

## Updating This File

As the project evolves, keep this file current:

- After adding the first source files, document the directory structure.
- After establishing a tech stack, document setup and run commands.
- After defining code style rules or linting config, document conventions here.
- After adding CI/CD, document how pipelines work and what must pass before merging.
- Update the **Last reviewed** date whenever this file is meaningfully changed.

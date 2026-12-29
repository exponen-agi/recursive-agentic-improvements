# Showcase Agents & Tests

This directory contains static, verified reference implementations of minimal agents for each supported framework. All showcase tests follow the repository's [Test Constitution](../tests/TEST_CONSTITUTION.md) utilizing mocked execution layers for fast, deterministic execution.

Developers and collaborators can use these examples to:
1. Verify their environment setup before installing the skills.
2. Run as a test target for `/improve-agent` or `/extend-agent` to check how the recursive improvement loops function.
3. Understand the standard file structures, import paths, and syntax used by the latest versions of each framework.

---

## Supported Frameworks & Tested Versions

| Framework | Verified Version | Showcase Path | Run Command |
|---|---|---|---|
| **Agno** | [see pin](agno/pyproject.toml) | `tests/agno/` | `python -m tests.agno.agent_test` |
| **CrewAI** | [see pin](crewai/pyproject.toml) | `tests/crewai/` | `python -m tests.crewai.main` |
| **LangGraph** | [see pin](langgraph/pyproject.toml) | `tests/langgraph/` | `python -m tests.langgraph.run` |
| **Google ADK** | [see pin](google_adk/pyproject.toml) | `tests/google_adk/` | `python -m tests.google_adk.run` |

---

## Setup & Run Instructions

Each framework showcase is an **isolated** `uv` project: its own `pyproject.toml` and `uv.lock` live inside `tests/<framework>/`. This keeps each framework's dependency tree (and any version conflicts between them) fully separate. There is no root-level `pyproject.toml` — always `cd` into the framework's directory first, then run `uv sync` / `uv run pytest` from there. This is identical on macOS, Linux, and Windows; `uv` resolves the platform-specific virtual environment for you.

### Framework Showcase Command Summary

| Framework | Setup + Run Tests | Run Agent Command |
|---|---|---|
| **Agno** | `cd tests/agno && uv sync && uv run pytest` | `uv run python -m tests.agno.agent_test` |
| **CrewAI** | `cd tests/crewai && uv sync && uv run pytest` | `uv run python -m tests.crewai.main` |
| **LangGraph** | `cd tests/langgraph && uv sync && uv run pytest` | `uv run python -m tests.langgraph.run` |
| **Google ADK** | `cd tests/google_adk && uv sync && uv run pytest` | `uv run python -m tests.google_adk.run` |

> [!NOTE]
> Ensure you copy the environment template (`cp .env.example .env` on macOS/Linux, `Copy-Item .env.example .env` on Windows PowerShell) and populate the required API keys (e.g. `OPENAI_API_KEY`, `GOOGLE_API_KEY`) before running the agents. Tests themselves are fully mocked (see `TEST_CONSTITUTION.md`) and do not need real API keys.

---

### Direct Execution via `uv` (Recommended)

Run the following commands from the repository root — each block changes into the framework's own directory:

#### Agno Calculator Agent
```bash
cd tests/agno
uv sync                              # install this framework's own dependencies
uv run python -m tests.agno.agent_test   # run the agent
uv run pytest                        # run its unit tests
```

#### CrewAI Research & Writing Crew
```bash
cd tests/crewai
uv sync
uv run python -m tests.crewai.main
uv run pytest
```

#### LangGraph Multiplication Agent
```bash
cd tests/langgraph
uv sync
uv run python -m tests.langgraph.run
uv run pytest
```

#### Google ADK Weather Agent
```bash
cd tests/google_adk
uv sync
uv run python -m tests.google_adk.run
uv run pytest
```

---

### How the CrewAI test fakes the model

The CrewAI tests never call OpenAI. A small `FakeOpenAI` helper in `tests/crewai/test_crewai.py` replaces the **network call** (`httpx.Client.send`) and returns a real Chat Completions JSON reply. CrewAI and the OpenAI SDK run exactly as in production; only the network is fake.

```mermaid
flowchart LR
    A["crew.kickoff()"] --> B["CrewAI agent"]
    B --> C["OpenAI SDK<br/>(any internal method)"]
    C --> D["httpx.Client.send"]
    D -. "patched in tests" .-> E["FakeOpenAI<br/>returns JSON reply"]
    E --> C
```

Why at the network layer: CrewAI changes which OpenAI SDK method it calls (for example `create` vs `with_raw_response.create`). A mock on one SDK method then stops working, CrewAI retries the failing call forever, and the test hangs. The network layer stays the same, so this fake keeps working. If an agent asks for more replies than the test planned, `FakeOpenAI` fails at once with `unexpected extra LLM call` instead of hanging.

### Old imports check (`tests/test_doc_imports.py`)

Frameworks sometimes move or remove an import. For example, Agno 2.0 removed `agno.knowledge.pdf` and `agno.embedder`. A doc that still shows the old line gives every reader broken code.

This test reads every file in `docs/` and `.claude/commands/`. It fails if a file contains an import from its `REMOVED` list, and the error message names the import to use instead. When a framework moves an import, fix the docs and add the old line to `REMOVED`, so it cannot come back.

The same command works on macOS, Linux and Windows. Run it from the repository root:

```bash
uv run --no-project --with pytest pytest tests/test_doc_imports.py -v
```

---

### Continuous Integration

Every push and pull request runs all four showcases (non-`live` tests only) plus the installer's unit tests, across Ubuntu, macOS, and Windows, in [`.github/workflows/ci.yml`](../.github/workflows/ci.yml) — no repository secrets required, since the showcase tests use mocked model calls and the installer tests only touch temp directories. See the [Live Landing Page](https://exponen-agi.github.io/recursive-agentic-improvements/) or the diagram below for the pipeline shape:

```mermaid
flowchart LR
    subgraph Trigger
        A[push / pull_request]
    end
    subgraph "Matrix: ubuntu-latest, macos-latest, windows-latest"
        B1[tests/agno]
        B2[tests/crewai]
        B3[tests/langgraph]
        B4[tests/google_adk]
        B5[installer/]
    end
    A --> B1 & B2 & B3 & B4 & B5
    B1 --> C1["uv sync && uv run pytest -m 'not live'"]
    B2 --> C2["uv sync && uv run pytest -m 'not live'"]
    B3 --> C3["uv sync && uv run pytest -m 'not live'"]
    B4 --> C4["uv sync && uv run pytest -m 'not live'"]
    B5 --> C5["npm test"]
    C1 & C2 & C3 & C4 & C5 --> D{All green?}
    D -->|Yes| E[✅ CI passes]
    D -->|No| F[❌ Block merge]
```

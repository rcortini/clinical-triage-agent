# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

A Claude-powered agent that answers user questions about clinical trials by querying the public APIs of ClinicalTrials.gov and PubMed. The LLM translates user questions into API queries and iterates until it has gathered sufficient evidence to produce a grounded answer.

## Setup

```bash
pip install -e .
```

Requires `ANTHROPIC_API_KEY` in a `.env` file (loaded via `python-dotenv`).

## Running the Agent

The entry point is `src/agent.py:run_agent(question, max_steps=10)`. There is no CLI yet — invoke it from a Python script or REPL:

```python
from src.agent import run_agent
result = run_agent("What phase 3 trials are recruiting for dapagliflozin in CKD?")
```

## Architecture

### Agent loop (`src/agent.py`)

Implements a standard tool-use loop against the Anthropic Messages API:
1. Send user question + tool definitions to Claude
2. If `stop_reason == "end_turn"` without `finalize_answer` → return `status: incomplete`
3. Dispatch each tool call; collect results
4. Append assistant turn + tool results, repeat up to `max_steps`
5. `finalize_answer` tool call short-circuits the loop and returns the structured answer

### Tools (`src/tools.py`)

Three tools defined as Anthropic tool schemas:
- `search_clinicaltrials` — queries ClinicalTrials.gov; optional `phase` and `status` filters
- `search_pubmed` — queries PubMed; optional `max_results` (default 10, max 20)
- `finalize_answer` — structured output: `summary`, `trials[]`, `papers[]`, `confidence`, `caveats`

Only `finalize_answer` terminates the loop. The agent must call at least one search tool before calling `finalize_answer`.

### Stubs to implement (`src/apis.py`, `src/logging_utils.py`)

- `apis.py`: should expose `dispatch_tool(name, input) -> str` — routes tool names to the actual HTTP calls against ClinicalTrials.gov and PubMed REST APIs
- `logging_utils.py`: should expose `log_step(step, response)` — JSON logs of token usage and tool calls per step

Both are referenced in `agent.py` but currently empty.

## Evaluation

`eval/questions.json` contains test questions. No eval runner exists yet.

## Key Constraints

- The agent model is pinned to `claude-sonnet-4-5` in `agent.py`; update there when changing models.
- `finalize_answer` requires both `trials` and `papers` arrays, even if empty; always include both fields.
- Tool results must be strings (serialize dicts/lists before returning from `dispatch_tool`).

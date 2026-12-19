# slb: semantic layer vs. text-to-SQL experiment

Starter repository for the master thesis "Semantic Layers versus Text-to-SQL in
LLM-Based Self-Service Analytics". It compares four conditions on TPC-DS store sales:

| Condition | What the model gets | What the model returns |
| --- | --- | --- |
| A | table schema | SQL |
| B | table schema + semantic definitions as text | SQL |
| C | list of metrics and dimensions | JSON request, compiled to SQL by MetricFlow |
| D | C first, B as fallback | JSON request or SQL |

All conditions also receive the same value notes: the stored spelling of the text values (for example `GERMANY`, `TN`), so that models do not have to guess it.

Five planned models and one optional model, configured in `config/experiment.yaml`:

| Role | Models | Analysis |
| --- | --- | --- |
| primary | Claude Opus 5.5 (`opus`), GPT-6.2 Sol (`sol`), Qwen4-35B-A3B via OpenRouter (`qwen4`) | confirmatory tests |
| primary_small | Claude Haiku 5.5 (`haiku`), Gemma 4 12B local via Ollama (`gemma`) | confirmatory tests of H6a (accuracy) and H6b (silent errors), own families |
| secondary, optional | GPT-6.2 Astra (`astra`), one repetition, run only if the pilot leaves budget | exploratory |

Full instructions: see the setup guide delivered with this repository
(`Technical-Setup-Guide.md`). What each script does: `docs/SCRIPTS.md`. Hardware for the
local model: `docs/LOCAL_MODELS.md`. Context for AI agents: `AGENTS.md` (copy as `CLAUDE.md`
for Claude Code). Short version:

```bash
uv sync --locked                          # Python 3.13 + pinned packages into .venv
cp .env.example .env                       # fill in API keys
uv run python scripts/generate_data.py data/tpcds.duckdb --sf 1    # or make_test_data.py offline
cd dbt_project && uv run dbt build && uv run mf validate-configs && cd ..
uv run python scripts/make_perturbed.py data/tpcds.duckdb data/perturbed/tpcds.duckdb
uv run python scripts/profile_data.py data/tpcds.duckdb
uv run python scripts/sql.py "SELECT count(*) FROM store_sales"   # query both databases read-only
uv run python scripts/ui.py                # DuckDB UI in the browser, databases read-only
uv run python scripts/check_questions.py
uv run python -m harness.run_experiment --models mock,mock2,mock3   # smoke test, no cost
uv run python -m harness.evaluate
uv run python analysis/analyze.py
# real runs: --models primary / primary_small / all, or single aliases (gemma with --workers 1)
```

The environment is managed with [uv](https://docs.astral.sh/uv/): `pyproject.toml` lists the
packages with exact versions, `uv.lock` pins the full dependency tree, and `.python-version`
selects Python 3.13. Do not use `pip install` or a separate `venv`.

Layout:

```text
AGENTS.md                   project context for AI agents
pyproject.toml, uv.lock     packages and lock file (uv)
docs/                       script guide and local model requirements
config/experiment.yaml      models, repetitions, seed, paths (freeze before main runs)
questions/questions.csv     questions, gold SQL, reference semantic-layer request
prompts/condition_*.md      prompt templates (freeze before main runs)
dbt_project/                dbt models and the MetricFlow semantic layer
scripts/                    data generation, perturbation, profiling, question checks
harness/                    model calls, MetricFlow compilation, execution, evaluation
analysis/analyze.py         descriptive statistics and tests
results/                    raw runs (JSONL), evaluated runs (CSV), analysis output
```

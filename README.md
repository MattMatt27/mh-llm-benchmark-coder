# mh-llm-benchmark-coder

> **Status: archived research artifact.** This repository documents the AI-assisted
> extraction workflow preregistered for *Mental Health Benchmarks for Large Language
> Models: A Scoping Review* (OSF: [10.17605/OSF.IO/CZB7V](https://doi.org/10.17605/OSF.IO/CZB7V)).
> In our evaluation, model-generated codings were not sufficiently reliable to serve as
> final extraction decisions, and all final codings were produced by human reviewers
> (see the paper's Supplementary Section S6). It is shared for transparency and
> reproducibility, not as a validated extraction tool, and is not maintained.
>
> **Note on the data dictionary**: `references/data_dictionary.md` is the working version used
> by this harness, one iteration before the final locked extraction dictionary. The final
> dictionary — the version used for all human coding and reported results — is published in the
> paper's Supplementary Appendix (Section S4) and on the OSF project.

Model-agnostic harness for systematically coding academic papers using LLMs. Runs multiple providers across repeated passes with structured evidence extraction, intra-model reliability analysis, and blind human annotation codebook generation.

## Overview

This tool automates the systematic coding of academic papers against a user-defined data dictionary. Papers are coded cluster-by-cluster in a multi-turn conversation, producing structured JSON output with verbatim evidence quotes, coded values, confidence levels, and reasoning notes.

The harness is designed for scientific rigor:

- **Reproducibility** — Configurable temperature (default 0), exact model version pinning, full API transcript logging
- **No memory between papers** — Each paper is coded independently with no cross-paper context leakage
- **Multi-model comparison** — Run the same papers through different LLMs to assess cross-model reliability
- **Repeated passes** — Run N repeats per model to measure intra-model consistency
- **Human validation** — Generate blind annotation codebooks so human reviewers can independently code the same papers for inter-rater comparison

### Bring Your Own Data Dictionary

The coding schema is driven entirely by your data dictionary (`references/data_dictionary.md`) and the cluster/field definitions in `harness/prompts.py`. To adapt this harness for a different review:

1. Write your data dictionary defining fields, allowable values, and coding guidance
2. Update `CLUSTER_DEFINITIONS` in `harness/prompts.py` with your field names and clusters
3. Update `scripts/validate_coding.py` with your field types and cross-field consistency rules
4. Place your source PDFs in `papers/` and run

## Architecture

```
mh-llm-benchmark-coder/
├── config.yaml                 # Model definitions, paths, batch settings
├── requirements.txt            # Python dependencies
├── harness/                    # Core pipeline
│   ├── config.py               # Config loading (dataclass + YAML)
│   ├── providers/
│   │   ├── base.py             # Abstract provider interface
│   │   ├── anthropic_provider.py   # Anthropic (with prompt caching)
│   │   ├── openai_provider.py      # OpenAI
│   │   └── google_provider.py      # Google (with context caching)
│   ├── prompts.py              # System prompt, cluster prompts, JSON schemas
│   ├── verification.py         # Structured web verification protocols
│   ├── workflow.py             # Multi-turn coding orchestration
│   ├── transcript.py           # JSONL API call logging
│   ├── run.py                  # CLI: single paper x single model
│   └── batch.py                # CLI: all papers x all models x N repeats
├── scripts/                    # Analysis & utilities
│   ├── extract_paper.py        # PDF text extraction
│   ├── validate_coding.py      # Output validation
│   ├── format_output.py        # JSON formatting
│   ├── analyze_reliability.py  # Cross-repeat reliability + CSV export
│   └── generate_human_report.py    # Blind human annotation codebook
├── references/
│   └── data_dictionary.md      # Field definitions (not tracked in git)
├── papers/                     # Source PDFs (not tracked in git)
└── outputs/                    # Generated results (not tracked in git)
    └── {model}/{paper}/
        └── repeat_{N}/
            ├── coding.json     # Coded fields with evidence + metadata
            ├── transcript.jsonl    # Every API call logged
            └── metadata.json   # Model, timestamps, token usage
```

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file with your API keys:

```
ANTHROPIC_API_KEY=sk-ant-...
OPENAI_API_KEY=sk-proj-...
GOOGLE_API_KEY=AIza...
```

Place your data dictionary at `references/data_dictionary.md` and source PDFs in `papers/`.

## Usage

### Code a single paper

```bash
python -m harness.run papers/my_paper.pdf --model my-model-name
python -m harness.run papers/my_paper.pdf --model my-model-name --repeat 2
```

### Batch process all papers

```bash
python -m harness.batch
python -m harness.batch --models my-model-name --repeats 1
python -m harness.batch --papers my_paper.pdf --repeats 3
```

Batch mode skips papers where `coding.json` already exists for resumability.

### Analyze reliability across repeats

```bash
# Single paper
python scripts/analyze_reliability.py outputs/my-model-name/my_paper/

# All papers, all models — with CSV export
python scripts/analyze_reliability.py outputs/ --all
python scripts/analyze_reliability.py outputs/ --all --csv all_runs.csv
```

Produces:
- Console report with per-cluster agreement rates and disagreement details
- `reliability.json` — machine-readable reliability metrics
- `runs.csv` — one row per run with all field values and confidence levels

### Generate blind human annotation codebook

```bash
python scripts/generate_human_report.py outputs/my-model-name/my_paper/
python scripts/generate_human_report.py outputs/my-model-name/my_paper/ -o codebook.md
```

Generates a markdown codebook where:
- Each field shows its name and allowable values, but **no model-coded answers**
- Evidence quotes are aggregated across all repeats and ranked by frequency (`[3/3]` = extracted in all 3 passes)
- Human reviewers fill in their own codes independently for inter-rater comparison

## Configuration

`config.yaml` defines models, paths, and batch settings:

```yaml
models:
  - name: "your-model-name"       # Used for output folder names
    provider: "anthropic"          # "anthropic" or "google"
    model_id: "claude-sonnet-4-5-20250929"  # Exact API model ID
    temperature: 0                 # 0 for reproducibility, adjust as needed
    max_tokens: 4096

  - name: "another-model"
    provider: "google"
    model_id: "gemini-2.5-pro"
    temperature: 0
    max_tokens: 4096

paths:
  papers_dir: "./papers"
  data_dictionary: "./references/data_dictionary.md"
  outputs_dir: "./outputs"

batch:
  repeats: 3                       # Number of independent passes per model per paper

web_verification:
  enabled: false                   # Optional structured web checks
```

All parameters — including `temperature`, `max_tokens`, and `repeats` — are configurable per model or globally. API keys are resolved in order: explicit `api_key` in config > `api_key_env` environment variable name > SDK default (`ANTHROPIC_API_KEY` / `GOOGLE_API_KEY`).

## How It Works

Each paper goes through a 6-phase pipeline:

1. **Extract** — PDF text extraction via pdfplumber/pypdf with quality assessment
2. **Load** — Data dictionary + paper text assembled into cacheable system prompt sections
3. **Verify** (optional) — Structured web checks for peer review status, repository availability, and affiliation categorization
4. **Code** — Sequential API turns, one per cluster, with JSON schema enforcement. Evidence is returned as arrays of verbatim quotes from the paper.
5. **Validate** — Automated checks for completeness, value validity, and cross-field consistency. One fix attempt if errors are found.
6. **Format** — Final `coding.json`, `transcript.jsonl`, and `metadata.json` written to output directory

Both providers use caching (Anthropic prompt caching / Google context caching) to avoid re-sending the full paper + dictionary on every turn, reducing cost by ~90% on cached content.

## Output Format

Each coded field in `coding.json` contains:

```json
{
  "field_name": {
    "value": "yes",
    "evidence": [
      "Direct quote from the paper supporting this coding",
      "Another supporting quote"
    ],
    "confidence": "high",
    "notes": "Reasoning explaining the coding decision"
  }
}
```

- **evidence** — Array of verbatim quotes from the paper (not paraphrased)
- **notes** — Model's reasoning, caveats, and cross-references
- **confidence** — `high` (explicitly stated), `medium` (clearly inferable), `low` (requires interpretation)

## Cost Estimates

Approximate costs per paper using Anthropic with prompt caching (costs vary by paper length and model):

| Component | Example | Notes |
|---|---|---|
| Input (non-cached) | ~60K tokens | Cluster prompts, conversation turns |
| Output | ~11K tokens | Coded fields with evidence + notes |
| Cached reads | ~250K tokens | System prompt reused across turns (~90% discount) |
| Cache write | ~28K tokens | One-time system prompt cache creation |
| **Total per paper** | **~$0.50** | Varies by paper length and model pricing |

Actual costs depend on your model choice, paper length, and number of clusters. Prompt caching significantly reduces costs for multi-turn conversations.

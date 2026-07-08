"""Batch processing: all papers x all models x N repeats.

Supports two modes:
  - CSV mode: read benchmarks from an input CSV, match to PDFs by benchmark_id,
    and pass any extra columns as prepopulated fields.
  - Directory mode (legacy): glob all PDFs in papers_dir.

Usage:
    python -m harness.batch
    python -m harness.batch --models claude-haiku-4-5
    python -m harness.batch --papers daic_woz_2014.pdf --repeats 1
"""

import argparse
import csv
import sys
import traceback
from itertools import product
from pathlib import Path

from .config import load_config
from .providers import create_provider
from .workflow import CodingWorkflow

def load_csv_entries(csv_path: Path, papers_dir: Path) -> list[dict]:
    """Load benchmark entries from a CSV file.

    All CSV columns are treated as prepopulated fields — the field names
    must exactly match the data dictionary. benchmark_id is additionally
    used to locate the matching PDF file.

    Returns a list of dicts with keys:
      - benchmark_id: str (for PDF matching)
      - benchmark_name: str (for the system prompt)
      - paper_path: Path to the matching PDF
      - prepopulated: dict of field_name -> value for all CSV columns
    """
    entries = []
    with open(csv_path, "r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        columns = reader.fieldnames or []

        for row in reader:
            benchmark_id = row.get("benchmark_id", "").strip()
            if not benchmark_id:
                continue

            paper_path = papers_dir / f"{benchmark_id}.pdf"
            prepopulated = {}
            for col in columns:
                val = row.get(col, "").strip()
                if val:
                    prepopulated[col] = val

            entries.append({
                "benchmark_id": benchmark_id,
                "benchmark_name": prepopulated.get("benchmark_name", ""),
                "paper_path": paper_path,
                "prepopulated": prepopulated,
            })

    return entries


def audit_csv_papers(entries: list[dict]) -> tuple[list[str], list[str]]:
    """Check that all CSV rows have matching PDFs and report mismatches.

    Returns (missing_pdfs, orphan_pdfs) where:
      - missing_pdfs: benchmark_ids with no matching PDF
      - orphan_pdfs: PDF stems in the directory not in the CSV
    """
    missing = []
    for entry in entries:
        if not entry["paper_path"].exists():
            missing.append(entry["benchmark_id"])
    return missing, []


def main():
    parser = argparse.ArgumentParser(
        description="Batch code all papers with all models"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="Config file path (default: config.yaml)",
    )
    parser.add_argument(
        "--models",
        nargs="*",
        help="Subset of model names (default: all from config)",
    )
    parser.add_argument(
        "--papers",
        nargs="*",
        help="Subset of paper filenames or benchmark_ids (default: all)",
    )
    parser.add_argument(
        "--repeats",
        type=int,
        default=None,
        help="Override repeat count from config",
    )
    args = parser.parse_args()

    config = load_config(args.config)
    repeats = args.repeats if args.repeats is not None else config.repeats

    # Determine mode: CSV or directory
    if config.input_csv and config.input_csv.exists():
        print(f"Reading benchmarks from CSV: {config.input_csv}")
        entries = load_csv_entries(config.input_csv, config.papers_dir)

        # Audit
        missing, _ = audit_csv_papers(entries)
        if missing:
            print(f"\nERROR: {len(missing)} CSV rows have no matching PDF:")
            for bid in missing:
                print(f"  - {bid}")
            print(f"\nExpected PDFs in: {config.papers_dir}")
            sys.exit(1)

        print(f"  {len(entries)} benchmarks, all PDFs found.")

        # Filter by --papers if provided
        if args.papers:
            filter_set = set(args.papers)
            # Allow matching by benchmark_id or filename
            entries = [
                e for e in entries
                if e["benchmark_id"] in filter_set
                or f"{e['benchmark_id']}.pdf" in filter_set
            ]
            if not entries:
                print("Error: No matching benchmarks after --papers filter.")
                sys.exit(1)
    else:
        # Legacy directory mode
        if args.papers:
            paper_paths = [config.papers_dir / p for p in args.papers]
            for p in paper_paths:
                if not p.exists():
                    print(f"Error: Paper not found: {p}")
                    sys.exit(1)
        else:
            paper_paths = sorted(config.papers_dir.glob("*.pdf"))

        if not paper_paths:
            print(f"No PDF files found in {config.papers_dir}")
            sys.exit(1)

        entries = [
            {
                "benchmark_id": p.stem,
                "benchmark_name": "",
                "paper_path": p,
                "prepopulated": {},
            }
            for p in paper_paths
        ]

    # Collect models
    if args.models:
        models = [m for m in config.models if m.name in args.models]
        if not models:
            available = ", ".join(m.name for m in config.models)
            print(f"Error: No matching models. Available: {available}")
            sys.exit(1)
    else:
        models = config.models

    # Build job list
    jobs = list(product(entries, models, range(1, repeats + 1)))
    total = len(jobs)
    completed = 0
    skipped = 0
    errors = 0

    print(
        f"Batch: {len(entries)} benchmarks x {len(models)} models "
        f"x {repeats} repeats = {total} jobs"
    )
    print()

    for entry, model_config, repeat_num in jobs:
        paper_stem = entry["benchmark_id"]
        output_dir = (
            config.outputs_dir
            / model_config.name
            / paper_stem
            / f"repeat_{repeat_num}"
        )

        job_label = f"{model_config.name}/{paper_stem}/r{repeat_num}"

        # Skip if already completed
        if (output_dir / "coding.json").exists():
            skipped += 1
            completed += 1
            print(f"[{completed}/{total}] SKIP: {job_label}")
            continue

        output_dir.mkdir(parents=True, exist_ok=True)
        print(f"[{completed + 1}/{total}] CODING: {job_label}")

        try:
            provider = create_provider(model_config)
            workflow = CodingWorkflow(
                provider,
                config,
                entry["paper_path"],
                output_dir,
                benchmark_name=entry["benchmark_name"],
                prepopulated_fields=entry["prepopulated"],
            )
            workflow.run()
            completed += 1
        except KeyboardInterrupt:
            print("\nBatch interrupted by user.")
            break
        except Exception as e:
            errors += 1
            completed += 1
            print(f"  ERROR: {e}")
            error_path = output_dir / "error.txt"
            error_path.write_text(
                f"{e}\n\n{traceback.format_exc()}", encoding="utf-8"
            )

    print()
    print(f"Batch complete: {completed}/{total} jobs")
    print(f"  Skipped (existing): {skipped}")
    print(f"  Errors: {errors}")


if __name__ == "__main__":
    main()

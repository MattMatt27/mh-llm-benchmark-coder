"""Batch processing: all papers x all models x N repeats.

Usage:
    python -m harness.batch
    python -m harness.batch --models claude-sonnet
    python -m harness.batch --papers 2009.03300v3.pdf --repeats 1
"""

import argparse
import sys
import traceback
from itertools import product
from pathlib import Path

from .config import load_config
from .providers import create_provider
from .workflow import CodingWorkflow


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
        help="Subset of paper filenames (default: all PDFs in papers_dir)",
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

    # Collect papers
    if args.papers:
        papers = [config.papers_dir / p for p in args.papers]
        for p in papers:
            if not p.exists():
                print(f"Error: Paper not found: {p}")
                sys.exit(1)
    else:
        papers = sorted(config.papers_dir.glob("*.pdf"))

    if not papers:
        print(f"No PDF files found in {config.papers_dir}")
        sys.exit(1)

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
    jobs = list(product(papers, models, range(1, repeats + 1)))
    total = len(jobs)
    completed = 0
    skipped = 0
    errors = 0

    print(f"Batch: {len(papers)} papers x {len(models)} models x {repeats} repeats = {total} jobs")
    print()

    for paper_path, model_config, repeat_num in jobs:
        paper_stem = paper_path.stem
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
                provider, config, paper_path, output_dir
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

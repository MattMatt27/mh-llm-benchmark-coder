"""Run a single paper coding: one paper x one model.

Usage:
    python -m harness.run papers/508_Paper2.pdf --model claude-sonnet
    python -m harness.run papers/508_Paper2.pdf --model claude-sonnet --repeat 2
"""

import argparse
import sys
from pathlib import Path

from .config import load_config
from .providers import create_provider
from .workflow import CodingWorkflow


def main():
    parser = argparse.ArgumentParser(
        description="Code a single paper with a single model"
    )
    parser.add_argument("paper", type=str, help="Path to PDF paper")
    parser.add_argument(
        "--model", type=str, required=True, help="Model name from config"
    )
    parser.add_argument(
        "--config",
        type=str,
        default="config.yaml",
        help="Config file path (default: config.yaml)",
    )
    parser.add_argument(
        "--output-dir",
        type=str,
        default=None,
        help="Output directory override",
    )
    parser.add_argument(
        "--repeat",
        type=int,
        default=1,
        help="Repeat number for batch tracking (default: 1)",
    )
    args = parser.parse_args()

    config = load_config(args.config)

    # Find model config
    model_config = None
    for m in config.models:
        if m.name == args.model:
            model_config = m
            break
    if model_config is None:
        available = ", ".join(m.name for m in config.models)
        print(f"Error: Model '{args.model}' not found in config.")
        print(f"Available models: {available}")
        sys.exit(1)

    paper_path = Path(args.paper)
    if not paper_path.exists():
        print(f"Error: Paper not found: {paper_path}")
        sys.exit(1)

    paper_stem = paper_path.stem

    if args.output_dir:
        output_dir = Path(args.output_dir)
    else:
        output_dir = (
            config.outputs_dir
            / model_config.name
            / paper_stem
            / f"repeat_{args.repeat}"
        )

    output_dir.mkdir(parents=True, exist_ok=True)

    print(f"Coding: {paper_path.name}")
    print(f"Model: {model_config.name} ({model_config.model_id})")
    print(f"Output: {output_dir}")
    print()

    provider = create_provider(model_config)
    workflow = CodingWorkflow(provider, config, paper_path, output_dir)
    result = workflow.run()

    completeness = result.get("summary", {}).get("completeness_pct", 0)
    print(f"\nCoding complete: {completeness}% fields coded")
    print(f"Output: {output_dir / 'coding.json'}")


if __name__ == "__main__":
    main()

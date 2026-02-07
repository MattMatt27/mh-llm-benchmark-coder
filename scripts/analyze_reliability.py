#!/usr/bin/env python3
"""
Analyze intra-model reliability across repeated codings of the same paper.

Compares coded values across repeats to identify fields with disagreement
and compute agreement rates by field, cluster, and overall.

Usage:
    python scripts/analyze_reliability.py outputs/claude-sonnet/W19-3003/
    python scripts/analyze_reliability.py outputs/ --all
"""

import csv
import json
import sys
from collections import Counter
from pathlib import Path

# Cluster definitions (matching prompts.py)
CLUSTER_DEFINITIONS = {
    1: {
        "name": "Basic Identification",
        "fields": [
            "benchmark_id", "benchmark_name", "date_of_release",
            "citation_or_url", "peer_review_flag", "source_academic",
            "source_industry", "source_government", "source_nonprofit",
            "source_individual_developer",
        ],
    },
    2: {
        "name": "Scope & Focus",
        "fields": [
            "is_mh_specific", "content_diagnosis", "content_risk_safety",
            "content_therapeutic_skills", "content_knowledge_test",
            "content_bias_stigma",
        ],
    },
    3: {
        "name": "Structure & Format",
        "fields": [
            "benchmark_type", "n_items", "modality",
            "format_multiple_choice", "format_dialogue",
            "format_case_vignette", "format_open_ended_generation",
            "format_classification_labeling", "lang_english",
            "lang_chinese", "lang_other",
        ],
    },
    4: {
        "name": "Data Sources & Construction",
        "fields": [
            "data_exam_educational", "data_clinical_records",
            "data_social_media", "data_crowdsourced_research",
            "data_synthetic_expert", "data_simulated_llm_crowd",
        ],
    },
    5: {
        "name": "Annotation & Ground Truth",
        "fields": [
            "annotation_expert", "annotation_trainee",
            "annotation_crowdsourced", "annotation_algorithm",
            "annotation_exam", "multiple_annotators",
            "annotator_demographics_reported",
        ],
    },
    6: {
        "name": "Evaluation Methods",
        "fields": [
            "evaluation_method", "llm_as_judge_flag",
            "human_baseline_available",
        ],
    },
    7: {
        "name": "Access & Resources",
        "fields": ["availability_level"],
    },
    8: {
        "name": "Data Ethics & Privacy",
        "fields": ["ethics_approved", "dataset_demographics_reported"],
    },
    9: {
        "name": "Benchmark Design Features",
        "fields": [
            "hidden_test_set", "public_leaderboard_exists",
            "adversarial_reported",
        ],
    },
}

FIELD_TO_CLUSTER = {}
ALL_FIELD_ORDER = []
for cnum, cdef in CLUSTER_DEFINITIONS.items():
    for f in cdef["fields"]:
        FIELD_TO_CLUSTER[f] = cnum
        ALL_FIELD_ORDER.append(f)


def load_repeats(paper_dir: Path) -> list[tuple[str, dict]]:
    """Load all repeat coding.json files, returning (repeat_name, data) tuples."""
    repeats = []
    for repeat_dir in sorted(paper_dir.glob("repeat_*")):
        coding_path = repeat_dir / "coding.json"
        if coding_path.exists():
            with open(coding_path, "r", encoding="utf-8") as f:
                repeats.append((repeat_dir.name, json.load(f)))
    return repeats


def export_csv(paper_dir: Path, csv_path: Path | None = None):
    """Export one row per run with all field values to CSV."""
    repeats = load_repeats(paper_dir)
    if not repeats:
        print("No repeats found.")
        return

    model_name = paper_dir.parent.name
    paper_name = paper_dir.name

    headers = ["model", "paper", "repeat"] + ALL_FIELD_ORDER + [
        f"{f}_confidence" for f in ALL_FIELD_ORDER
    ]

    rows = []
    for repeat_name, data in repeats:
        coded = data.get("coded_fields", {})
        row = {
            "model": model_name,
            "paper": paper_name,
            "repeat": repeat_name,
        }
        for field in ALL_FIELD_ORDER:
            fd = coded.get(field, {})
            val = fd.get("value", "")
            row[field] = str(val) if val is not None else ""
            row[f"{field}_confidence"] = fd.get("confidence", "")
        rows.append(row)

    if csv_path is None:
        csv_path = paper_dir / "runs.csv"

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

    print(f"CSV exported: {csv_path} ({len(rows)} rows)")
    return csv_path


def export_csv_all(outputs_dir: Path, csv_path: Path):
    """Export all runs across all models/papers to a single CSV."""
    headers = ["model", "paper", "repeat"] + ALL_FIELD_ORDER + [
        f"{f}_confidence" for f in ALL_FIELD_ORDER
    ]

    rows = []
    for model_dir in sorted(outputs_dir.iterdir()):
        if not model_dir.is_dir():
            continue
        for paper_dir in sorted(model_dir.iterdir()):
            if not paper_dir.is_dir():
                continue
            repeats = load_repeats(paper_dir)
            for repeat_name, data in repeats:
                coded = data.get("coded_fields", {})
                row = {
                    "model": model_dir.name,
                    "paper": paper_dir.name,
                    "repeat": repeat_name,
                }
                for field in ALL_FIELD_ORDER:
                    fd = coded.get(field, {})
                    val = fd.get("value", "")
                    row[field] = str(val) if val is not None else ""
                    row[f"{field}_confidence"] = fd.get("confidence", "")
                rows.append(row)

    with open(csv_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(rows)

    print(f"CSV exported: {csv_path} ({len(rows)} rows)")


def _load_repeats_data_only(paper_dir: Path) -> list[dict]:
    """Load just the data dicts (no repeat names) for analysis."""
    return [data for _, data in load_repeats(paper_dir)]
    """Load all repeat coding.json files from a paper directory."""
    repeats = []
    for repeat_dir in sorted(paper_dir.glob("repeat_*")):
        coding_path = repeat_dir / "coding.json"
        if coding_path.exists():
            with open(coding_path, "r", encoding="utf-8") as f:
                repeats.append(json.load(f))
    return repeats


def analyze_paper(paper_dir: Path) -> dict:
    """Analyze reliability across repeats for a single paper."""
    repeats = _load_repeats_data_only(paper_dir)
    if len(repeats) < 2:
        return {"error": f"Need at least 2 repeats, found {len(repeats)}"}

    n_repeats = len(repeats)
    all_fields = list(FIELD_TO_CLUSTER.keys())

    field_results = {}
    for field in all_fields:
        values = []
        confidences = []
        for r in repeats:
            coded = r.get("coded_fields", {})
            fd = coded.get(field, {})
            # Normalize to string for consistent comparison
            val = fd.get("value", "")
            values.append(str(val) if val is not None else "")
            confidences.append(fd.get("confidence", ""))

        counter = Counter(values)
        majority_value, majority_count = counter.most_common(1)[0]
        is_unanimous = majority_count == n_repeats

        field_results[field] = {
            "values": values,
            "unanimous": is_unanimous,
            "majority_value": majority_value,
            "majority_count": majority_count,
            "confidences": confidences,
            "cluster": FIELD_TO_CLUSTER[field],
        }

    # Aggregate stats
    total = len(all_fields)
    unanimous = sum(1 for fr in field_results.values() if fr["unanimous"])

    cluster_stats = {}
    for cnum, cdef in CLUSTER_DEFINITIONS.items():
        cluster_fields = cdef["fields"]
        cluster_total = len(cluster_fields)
        cluster_agree = sum(
            1 for f in cluster_fields if field_results[f]["unanimous"]
        )
        cluster_stats[cnum] = {
            "name": cdef["name"],
            "total": cluster_total,
            "unanimous": cluster_agree,
            "pct": round(100 * cluster_agree / cluster_total, 1),
        }

    disagreements = {
        f: fr for f, fr in field_results.items() if not fr["unanimous"]
    }

    paper_name = paper_dir.name
    model_name = paper_dir.parent.name

    return {
        "paper": paper_name,
        "model": model_name,
        "n_repeats": n_repeats,
        "total_fields": total,
        "unanimous_fields": unanimous,
        "agreement_pct": round(100 * unanimous / total, 1),
        "cluster_stats": cluster_stats,
        "disagreements": disagreements,
        "field_results": field_results,
    }


def print_report(result: dict):
    """Print a human-readable reliability report."""
    if "error" in result:
        print(f"Error: {result['error']}")
        return

    print(f"Reliability Report: {result['model']} / {result['paper']}")
    print(f"Repeats: {result['n_repeats']}")
    print("=" * 70)

    print(f"\nOverall Agreement: {result['unanimous_fields']}/{result['total_fields']} "
          f"({result['agreement_pct']}%)")

    print(f"\nPer-Cluster Agreement:")
    print(f"  {'Cluster':<35} {'Agreement':>12}")
    print(f"  {'-'*35} {'-'*12}")
    for cnum, cs in result["cluster_stats"].items():
        label = f"  {cnum}. {cs['name']}"
        print(f"{label:<37} {cs['unanimous']}/{cs['total']:>2} ({cs['pct']}%)")

    if result["disagreements"]:
        print(f"\nDisagreements ({len(result['disagreements'])} fields):")
        print(f"  {'Field':<35} {'Values'}")
        print(f"  {'-'*35} {'-'*35}")
        for field, fr in result["disagreements"].items():
            vals_str = " | ".join(str(v) for v in fr["values"])
            cluster_name = CLUSTER_DEFINITIONS[fr["cluster"]]["name"]
            print(f"  {field:<35} {vals_str}")
            # Show confidence levels for disagreeing fields
            conf_str = " | ".join(fr["confidences"])
            print(f"    {'confidence:':<33} {conf_str}")
    else:
        print("\nNo disagreements - perfect agreement across all repeats.")


def find_all_papers(outputs_dir: Path) -> list[Path]:
    """Find all paper directories that have multiple repeats."""
    papers = []
    for model_dir in sorted(outputs_dir.iterdir()):
        if not model_dir.is_dir():
            continue
        for paper_dir in sorted(model_dir.iterdir()):
            if not paper_dir.is_dir():
                continue
            repeats = list(paper_dir.glob("repeat_*/coding.json"))
            if len(repeats) >= 2:
                papers.append(paper_dir)
    return papers


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python scripts/analyze_reliability.py outputs/<model>/<paper>/")
        print("  python scripts/analyze_reliability.py outputs/ --all")
        print("  python scripts/analyze_reliability.py outputs/ --all --csv all_runs.csv")
        sys.exit(1)

    target = Path(sys.argv[1])
    show_all = "--all" in sys.argv

    # Parse --csv flag
    csv_path = None
    if "--csv" in sys.argv:
        idx = sys.argv.index("--csv")
        if idx + 1 < len(sys.argv):
            csv_path = Path(sys.argv[idx + 1])

    if show_all:
        papers = find_all_papers(target)
        if not papers:
            print(f"No papers with multiple repeats found in {target}")
            sys.exit(1)

        all_results = []
        for paper_dir in papers:
            result = analyze_paper(paper_dir)
            all_results.append(result)
            print_report(result)
            print("\n")

        # Summary across all papers
        if len(all_results) > 1:
            print("=" * 70)
            print("SUMMARY ACROSS ALL PAPERS")
            print("=" * 70)
            print(f"\n  {'Model/Paper':<40} {'Agreement':>12}")
            print(f"  {'-'*40} {'-'*12}")
            for r in all_results:
                if "error" not in r:
                    label = f"{r['model']}/{r['paper']}"
                    print(f"  {label:<40} {r['agreement_pct']:>5}%")

        # CSV export — all runs across all models/papers
        if csv_path is None:
            csv_path = target / "all_runs.csv"
        export_csv_all(target, csv_path)
    else:
        result = analyze_paper(target)
        print_report(result)

        # Write JSON report alongside the repeats
        report_path = target / "reliability.json"
        json_result = {k: v for k, v in result.items() if k != "field_results"}
        with open(report_path, "w", encoding="utf-8") as f:
            json.dump(json_result, f, indent=2, ensure_ascii=False)
        print(f"\nJSON report saved: {report_path}")

        # CSV export — runs for this paper
        if csv_path is None:
            csv_path = target / "runs.csv"
        export_csv(target, csv_path)


if __name__ == "__main__":
    main()

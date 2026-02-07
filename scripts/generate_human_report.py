#!/usr/bin/env python3
"""
Generate a blind human annotation codebook from coding repeats.

Presents extracted evidence quotes for each field WITHOUT model-coded values,
so human reviewers can independently tag each field. Quotes that appear across
multiple runs are ranked higher (more salient). Results can then be compared
to model tagging for inter-rater reliability.

Usage:
    python scripts/generate_human_report.py outputs/claude-sonnet/W19-3003/
    python scripts/generate_human_report.py outputs/claude-sonnet/W19-3003/ -o report.md
"""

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

# Allowable values per field type, for reviewer reference
BINARY_FIELDS = {
    "peer_review_flag", "source_academic", "source_industry",
    "source_government", "source_nonprofit", "source_individual_developer",
    "is_mh_specific", "content_diagnosis", "content_risk_safety",
    "content_therapeutic_skills", "content_knowledge_test",
    "content_bias_stigma", "format_multiple_choice", "format_dialogue",
    "format_case_vignette", "format_open_ended_generation",
    "format_classification_labeling", "lang_english", "lang_chinese",
    "lang_other", "data_exam_educational", "data_clinical_records",
    "data_social_media", "data_crowdsourced_research",
    "data_synthetic_expert", "data_simulated_llm_crowd",
    "annotation_expert", "annotation_trainee", "annotation_crowdsourced",
    "annotation_algorithm", "annotation_exam", "multiple_annotators",
    "annotator_demographics_reported", "llm_as_judge_flag",
    "human_baseline_available", "ethics_approved",
    "dataset_demographics_reported", "hidden_test_set",
    "public_leaderboard_exists", "adversarial_reported",
}

CATEGORICAL_FIELDS = {
    "benchmark_type": ["test", "dataset"],
    "modality": ["text", "audio", "video", "multimodal"],
    "evaluation_method": ["automatic", "rated_output"],
    "availability_level": ["fully_open", "documented_restricted", "report_only"],
}

STRING_FIELDS = {"benchmark_id", "benchmark_name", "citation_or_url"}
DATE_FIELDS = {"date_of_release"}
INTEGER_FIELDS = {"n_items"}


def get_allowed_values(field: str) -> str:
    """Return a human-readable description of allowed values for a field."""
    if field in BINARY_FIELDS:
        return "yes / no"
    if field in CATEGORICAL_FIELDS:
        return " / ".join(CATEGORICAL_FIELDS[field])
    if field in STRING_FIELDS:
        return "free text"
    if field in DATE_FIELDS:
        return "YYYY-MM-DD"
    if field in INTEGER_FIELDS:
        return "integer"
    return "free text"


def load_repeats(paper_dir: Path) -> list[dict]:
    """Load all repeat coding.json files from a paper directory."""
    repeats = []
    for repeat_dir in sorted(paper_dir.glob("repeat_*")):
        coding_path = repeat_dir / "coding.json"
        if coding_path.exists():
            with open(coding_path, "r", encoding="utf-8") as f:
                repeats.append(json.load(f))
    return repeats


def normalize_quote(q: str) -> str:
    """Normalize a quote for deduplication (collapse whitespace, strip)."""
    return " ".join(q.split()).strip()


def collect_ranked_quotes(repeats: list[dict], field: str) -> list[tuple[str, int]]:
    """Collect quotes for a field, ranked by how many runs they appeared in.

    Returns list of (quote, count) sorted by count descending, then by
    first appearance order.
    """
    # Count how many runs each normalized quote appears in
    quote_run_count: dict[str, int] = {}  # normalized -> count of runs
    quote_original: dict[str, str] = {}   # normalized -> longest original
    quote_first_seen: dict[str, int] = {} # normalized -> first run index

    for run_idx, r in enumerate(repeats):
        coded = r.get("coded_fields", {})
        fd = coded.get(field, {})
        evidence = fd.get("evidence", [])
        if isinstance(evidence, str):
            evidence = [evidence] if evidence.strip() else []

        # Track which normalized quotes we've seen in THIS run
        seen_this_run = set()
        for q in evidence:
            norm = normalize_quote(q)
            if not norm:
                continue
            if norm not in seen_this_run:
                seen_this_run.add(norm)
                quote_run_count[norm] = quote_run_count.get(norm, 0) + 1
            # Keep the longest original version
            if norm not in quote_original or len(q) > len(quote_original[norm]):
                quote_original[norm] = q
            if norm not in quote_first_seen:
                quote_first_seen[norm] = run_idx

    # Remove quotes that are substrings of longer quotes
    norms = list(quote_run_count.keys())
    to_remove = set()
    for i, ni in enumerate(norms):
        for j, nj in enumerate(norms):
            if i != j and ni in nj and ni not in to_remove:
                # ni is a substring of nj — merge count to the longer one
                # and remove the shorter
                to_remove.add(ni)
                # Boost the longer quote's count if the short quote appeared
                # in runs the long one didn't (conservative: just keep max)
                quote_run_count[nj] = max(
                    quote_run_count[nj], quote_run_count[ni]
                )

    # Build result sorted by: count desc, then first-seen order
    results = []
    for norm in norms:
        if norm in to_remove:
            continue
        results.append((
            quote_original[norm],
            quote_run_count[norm],
            quote_first_seen[norm],
        ))

    results.sort(key=lambda x: (-x[1], x[2]))
    return [(q, count) for q, count, _ in results]


def generate_report(paper_dir: Path) -> str:
    """Generate blind annotation codebook for human reviewers."""
    repeats = load_repeats(paper_dir)
    if not repeats:
        return "Error: No repeat data found."

    n_repeats = len(repeats)
    paper_file = repeats[0].get("paper_file", paper_dir.name)

    lines = []
    lines.append("# Human Annotation Codebook")
    lines.append("")
    lines.append(f"**Paper:** {paper_file}")
    lines.append(f"**Extracted quotes aggregated from:** {n_repeats} independent passes")
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## Instructions")
    lines.append("")
    lines.append(
        "For each field below, you are given the field name, its allowable "
        "values, and relevant quotes extracted from the paper. Using these "
        "quotes and your reading of the original paper:"
    )
    lines.append("")
    lines.append("1. **Verify each quote** against the paper to confirm it appears verbatim")
    lines.append("2. **Code each field** by writing your value in the 'Your code' line")
    lines.append("3. **Add any notes** explaining your reasoning, especially for ambiguous fields")
    lines.append("")
    lines.append(
        "Quotes are sorted by salience (quotes identified in multiple "
        "extraction passes appear first). The number in brackets indicates "
        "how many passes extracted that quote."
    )
    lines.append("")
    lines.append("---")
    lines.append("")

    for cnum, cdef in CLUSTER_DEFINITIONS.items():
        lines.append(f"## Cluster {cnum}: {cdef['name']}")
        lines.append("")

        for field in cdef["fields"]:
            allowed = get_allowed_values(field)
            lines.append(f"### `{field}`")
            lines.append("")
            lines.append(f"**Allowed values:** {allowed}")
            lines.append("")

            # Ranked quotes
            ranked = collect_ranked_quotes(repeats, field)
            if ranked:
                lines.append("**Extracted quotes:**")
                lines.append("")
                for quote, count in ranked:
                    if count > 1:
                        lines.append(f"> [{count}/{n_repeats}] {quote}")
                    else:
                        lines.append(f"> {quote}")
                    lines.append("")
            else:
                lines.append("*No relevant quotes were extracted for this field.*")
                lines.append("")

            lines.append(f"**Your code:** _______________")
            lines.append("")
            lines.append(f"**Notes:**")
            lines.append("")
            lines.append("")
            lines.append("---")
            lines.append("")

    # Summary
    all_fields = [f for cdef in CLUSTER_DEFINITIONS.values() for f in cdef["fields"]]
    lines.append("## Reviewer Information")
    lines.append("")
    lines.append(f"- **Total fields to code:** {len(all_fields)}")
    lines.append(f"- **Reviewer name:** _______________")
    lines.append(f"- **Date completed:** _______________")
    lines.append("")

    return "\n".join(lines)


def main():
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python scripts/generate_human_report.py outputs/<model>/<paper>/")
        print("  python scripts/generate_human_report.py outputs/<model>/<paper>/ -o report.md")
        sys.exit(1)

    paper_dir = Path(sys.argv[1])

    output_path = None
    if "-o" in sys.argv:
        idx = sys.argv.index("-o")
        if idx + 1 < len(sys.argv):
            output_path = sys.argv[idx + 1]

    if not paper_dir.is_dir():
        print(f"Error: Not a directory: {paper_dir}")
        sys.exit(1)

    report = generate_report(paper_dir)

    if output_path:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        with open(output_path, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Report written: {output_path}")
    else:
        default_path = paper_dir / "human_codebook.md"
        with open(default_path, "w", encoding="utf-8") as f:
            f.write(report)
        print(f"Report written: {default_path}")


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
Format a benchmark coding as structured JSON output and optionally append
to a CSV tracking file for batch processing.

Usage:
    python format_output.py <coding_json> <output_path>
    python format_output.py coding.json outputs/benchmark_001.json
    python format_output.py coding.json outputs/benchmark_001.json --csv outputs/all_codings.csv
"""

import json
import csv
import sys
import os
from datetime import datetime, timezone

# Field order for CSV output (matches data dictionary cluster order)
FIELD_ORDER = [
    # Cluster 1: Basic Identification
    "benchmark_id",
    "benchmark_name",
    "date_of_release",
    "citation_or_url",
    "peer_review_flag",
    "source_academic",
    "source_industry",
    "source_government",
    "source_nonprofit",
    "source_individual_developer",
    # Cluster 2: Scope & Focus
    "is_mh_specific",
    "content_diagnosis",
    "content_risk_safety",
    "content_therapeutic_skills",
    "content_knowledge_test",
    "content_bias_stigma",
    # Cluster 3: Structure & Format
    "benchmark_type",
    "n_items",
    "modality",
    "format_multiple_choice",
    "format_dialogue",
    "format_case_vignette",
    "format_open_ended_generation",
    "format_classification_labeling",
    "lang_english",
    "lang_chinese",
    "lang_other",
    # Cluster 4: Data Sources
    "data_exam_educational",
    "data_clinical_records",
    "data_social_media",
    "data_crowdsourced_research",
    "data_synthetic_expert",
    "data_simulated_llm_crowd",
    # Cluster 5: Annotation & Ground Truth
    "annotation_expert",
    "annotation_trainee",
    "annotation_crowdsourced",
    "annotation_algorithm",
    "annotation_exam",
    "multiple_annotators",
    "annotator_demographics_reported",
    # Cluster 6: Evaluation Methods
    "evaluation_method",
    "llm_as_judge_flag",
    "human_baseline_available",
    # Cluster 7: Access & Resources
    "availability_level",
    # Cluster 8: Data Ethics
    "ethics_approved",
    "dataset_demographics_reported",
    # Cluster 9: Design Features
    "hidden_test_set",
    "public_leaderboard_exists",
    "adversarial_reported",
]


def format_json_output(coding):
    """Ensure consistent JSON structure and add metadata."""
    output = {
        "benchmark_id": "",
        "benchmark_name": "",
        "coding_timestamp": datetime.now(timezone.utc).isoformat(),
        "coded_fields": {},
        "external_sources_consulted": coding.get("external_sources_consulted", []),
        "coding_notes": coding.get("coding_notes", ""),
    }

    coded = coding.get("coded_fields", {})

    # Extract benchmark_id and benchmark_name from coded fields for top level
    if "benchmark_id" in coded:
        output["benchmark_id"] = coded["benchmark_id"].get("value", "")
    if "benchmark_name" in coded:
        output["benchmark_name"] = coded["benchmark_name"].get("value", "")

    # Ensure all fields are present in consistent order
    for field in FIELD_ORDER:
        if field in coded:
            evidence = coded[field].get("evidence", [])
            if isinstance(evidence, str):
                evidence = [evidence] if evidence.strip() else []
            output["coded_fields"][field] = {
                "value": coded[field].get("value", ""),
                "evidence": evidence,
                "confidence": coded[field].get("confidence", ""),
                "notes": coded[field].get("notes", ""),
            }
        else:
            output["coded_fields"][field] = {
                "value": "",
                "evidence": [],
                "confidence": "",
                "notes": "MISSING - not coded",
            }

    # Summary statistics
    total = len(FIELD_ORDER)
    coded_count = sum(
        1 for f in FIELD_ORDER
        if output["coded_fields"][f]["value"] not in ("", None)
    )
    high_conf = sum(
        1 for f in FIELD_ORDER
        if output["coded_fields"][f]["confidence"] == "high"
    )
    med_conf = sum(
        1 for f in FIELD_ORDER
        if output["coded_fields"][f]["confidence"] == "medium"
    )
    low_conf = sum(
        1 for f in FIELD_ORDER
        if output["coded_fields"][f]["confidence"] == "low"
    )

    output["summary"] = {
        "total_fields": total,
        "fields_coded": coded_count,
        "confidence_high": high_conf,
        "confidence_medium": med_conf,
        "confidence_low": low_conf,
        "completeness_pct": round(100 * coded_count / total, 1),
    }

    return output


def append_to_csv(coding_output, csv_path):
    """Append a coding to a CSV file for batch tracking."""
    file_exists = os.path.exists(csv_path)

    # Build CSV headers: field values, then confidence columns
    value_headers = FIELD_ORDER
    confidence_headers = [f"{f}_confidence" for f in FIELD_ORDER]
    meta_headers = ["coding_timestamp", "completeness_pct"]
    all_headers = meta_headers + value_headers + confidence_headers

    coded = coding_output.get("coded_fields", {})
    row = {
        "coding_timestamp": coding_output.get("coding_timestamp", ""),
        "completeness_pct": coding_output.get("summary", {}).get("completeness_pct", ""),
    }

    for field in FIELD_ORDER:
        row[field] = coded.get(field, {}).get("value", "")
        row[f"{field}_confidence"] = coded.get(field, {}).get("confidence", "")

    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=all_headers)
        if not file_exists:
            writer.writeheader()
        writer.writerow(row)


def main():
    if len(sys.argv) < 3:
        print("Usage: python format_output.py <coding_json> <output_path> [--csv <csv_path>]")
        sys.exit(1)

    input_path = sys.argv[1]
    output_path = sys.argv[2]

    csv_path = None
    if "--csv" in sys.argv:
        csv_idx = sys.argv.index("--csv")
        if csv_idx + 1 < len(sys.argv):
            csv_path = sys.argv[csv_idx + 1]

    if not os.path.exists(input_path):
        print(f"Error: File not found: {input_path}")
        sys.exit(1)

    with open(input_path, "r", encoding="utf-8") as f:
        coding = json.load(f)

    # Format output
    output = format_json_output(coding)

    # Write JSON
    os.makedirs(os.path.dirname(output_path) or ".", exist_ok=True)
    with open(output_path, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2, ensure_ascii=False)

    print(f"Output written: {output_path}")
    print(f"Completeness: {output['summary']['completeness_pct']}%")
    print(
        f"Confidence: {output['summary']['confidence_high']} high, "
        f"{output['summary']['confidence_medium']} medium, "
        f"{output['summary']['confidence_low']} low"
    )

    # Append to CSV if requested
    if csv_path:
        append_to_csv(output, csv_path)
        print(f"Appended to CSV: {csv_path}")


if __name__ == "__main__":
    main()

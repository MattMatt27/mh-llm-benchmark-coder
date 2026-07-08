#!/usr/bin/env python3
"""
Validate a completed benchmark coding for completeness and consistency.

Checks that all fields are present, values are within allowable ranges,
and cross-field logical constraints are satisfied.

Usage:
    python validate_coding.py <coding_json>
    python validate_coding.py my_coding.json
"""

import json
import sys
import os

# --- Field Definitions ---

BINARY_FIELDS = [
    "peer_review_flag",
    "source_academic",
    "source_industry",
    "source_government",
    "source_nonprofit",
    "source_individual_developer",
    "is_mh_specific",
    "content_diagnosis",
    "content_risk_safety",
    "content_therapeutic_skills",
    "content_knowledge_test",
    "content_bias_stigma",
    "format_multiple_choice",
    "format_dialogue",
    "format_case_vignette",
    "format_open_ended_generation",
    "format_classification_labeling",
    "is_test",
    "is_dataset",
    "lang_english",
    "lang_mandarin",
    "lang_other",
    "data_exam_educational",
    "data_clinical_records",
    "data_clinical_interviews",
    "data_social_media",
    "data_crowdsourced_research",
    "data_synthetic_expert",
    "data_simulated_llm_crowd",
    "annotation_expert",
    "annotation_trainee",
    "annotation_crowdsourced",
    "annotation_algorithm",
    "annotation_exam",
    "multiple_annotators",
    "annotator_demographics_reported",
    "llm_as_judge_flag",
    "human_baseline_available",
    "ethics_approved",
    "dataset_demographics_reported",
    "hidden_test_set",
    "public_leaderboard_exists",
    "adversarial_reported",
]

CATEGORICAL_FIELDS = {
    "challenges_inclusion": ["meets_criteria", "challenges_criteria"],
    "modality": ["text", "audio", "video", "multimodal"],
    "evaluation_method": ["automatic", "rated_output"],
    "availability_level": ["fully_open", "documented_restricted", "report_only"],
}

STRING_FIELDS = [
    "benchmark_id",
    "benchmark_name",
    "citation_or_url",
]

DATE_FIELDS = [
    "date_of_release",
]

INTEGER_FIELDS = [
    "n_items",
]

ALL_FIELDS = (
    STRING_FIELDS
    + DATE_FIELDS
    + BINARY_FIELDS
    + list(CATEGORICAL_FIELDS.keys())
    + INTEGER_FIELDS
)

VALID_CONFIDENCE = ["high", "medium", "low"]


def validate_coding(coding):
    """Validate a single benchmark coding. Returns list of issues."""
    issues = []
    warnings = []

    # --- Completeness checks ---
    coded = coding.get("coded_fields", {})
    for field in ALL_FIELDS:
        if field not in coded:
            issues.append(f"MISSING: Field '{field}' is not present in coding")
        elif coded[field].get("value") is None or coded[field].get("value") == "":
            issues.append(f"BLANK: Field '{field}' has no value")

    # --- Value validity checks ---
    for field in BINARY_FIELDS:
        if field in coded:
            val = coded[field].get("value", "")
            if val not in ("yes", "no"):
                issues.append(
                    f"INVALID: Binary field '{field}' has value '{val}' "
                    f"(must be 'yes' or 'no')"
                )

    for field, allowed in CATEGORICAL_FIELDS.items():
        if field in coded:
            val = coded[field].get("value", "")
            if val not in allowed:
                issues.append(
                    f"INVALID: Categorical field '{field}' has value '{val}' "
                    f"(must be one of: {', '.join(allowed)})"
                )

    for field in INTEGER_FIELDS:
        if field in coded:
            val = coded[field].get("value", "")
            if val != "" and val is not None:
                try:
                    int(val)
                except (ValueError, TypeError):
                    issues.append(
                        f"INVALID: Integer field '{field}' has non-integer value '{val}'"
                    )

    # --- Confidence level checks ---
    for field, data in coded.items():
        conf = data.get("confidence", "")
        if conf and conf not in VALID_CONFIDENCE:
            warnings.append(
                f"CONFIDENCE: Field '{field}' has confidence '{conf}' "
                f"(expected: high, medium, or low)"
            )

    # --- Evidence checks ---
    for field, data in coded.items():
        if field in BINARY_FIELDS or field in CATEGORICAL_FIELDS:
            evidence = data.get("evidence", [])
            if isinstance(evidence, list):
                has_evidence = len(evidence) > 0 and any(
                    e.strip() for e in evidence if isinstance(e, str)
                )
            else:
                has_evidence = bool(evidence and str(evidence).strip())
            if not has_evidence:
                warnings.append(f"NO EVIDENCE: Field '{field}' has no supporting evidence recorded")

    # --- Cross-field consistency checks ---

    # If llm_as_judge_flag is yes, evaluation_method should typically be rated_output
    if (
        coded.get("llm_as_judge_flag", {}).get("value") == "yes"
        and coded.get("evaluation_method", {}).get("value") == "automatic"
    ):
        warnings.append(
            "CONSISTENCY: llm_as_judge_flag is 'yes' but evaluation_method is "
            "'automatic'. LLM-as-judge typically implies rated_output. "
            "Verify this is intentional."
        )

    # At least one source field should be yes
    source_fields = [
        "source_academic", "source_industry", "source_government",
        "source_nonprofit", "source_individual_developer"
    ]
    source_values = [coded.get(f, {}).get("value") for f in source_fields]
    if all(v == "no" for v in source_values if v is not None):
        warnings.append(
            "CONSISTENCY: All source fields are 'no'. At least one source "
            "type should typically be identified."
        )

    # At least one format field should be yes
    format_fields = [
        "format_multiple_choice", "format_dialogue", "format_case_vignette",
        "format_open_ended_generation", "format_classification_labeling"
    ]
    format_values = [coded.get(f, {}).get("value") for f in format_fields]
    if all(v == "no" for v in format_values if v is not None):
        warnings.append(
            "CONSISTENCY: All format fields are 'no'. At least one format "
            "type should typically be identified."
        )

    # At least one data provenance field should be yes
    data_fields = [
        "data_exam_educational", "data_clinical_records", "data_social_media",
        "data_crowdsourced_research", "data_synthetic_expert", "data_simulated_llm_crowd"
    ]
    data_values = [coded.get(f, {}).get("value") for f in data_fields]
    if all(v == "no" for v in data_values if v is not None):
        warnings.append(
            "CONSISTENCY: All data provenance fields are 'no'. At least one "
            "data source should typically be identified."
        )

    # At least one annotation field should be yes
    annot_fields = [
        "annotation_expert", "annotation_trainee", "annotation_crowdsourced",
        "annotation_algorithm", "annotation_exam"
    ]
    annot_values = [coded.get(f, {}).get("value") for f in annot_fields]
    if all(v == "no" for v in annot_values if v is not None):
        warnings.append(
            "CONSISTENCY: All annotation fields are 'no'. At least one "
            "annotation source should typically be identified."
        )

    # If multiple_annotators is yes, at least one human annotation field should be yes
    if coded.get("multiple_annotators", {}).get("value") == "yes":
        human_annot = [
            coded.get(f, {}).get("value")
            for f in ["annotation_expert", "annotation_trainee", "annotation_crowdsourced"]
        ]
        if all(v == "no" for v in human_annot if v is not None):
            warnings.append(
                "CONSISTENCY: multiple_annotators is 'yes' but no human annotation "
                "fields (expert, trainee, crowdsourced) are 'yes'. Multiple annotators "
                "implies human involvement."
            )

    # lang_english should almost always be yes given inclusion criteria
    if coded.get("lang_english", {}).get("value") == "no":
        warnings.append(
            "CONSISTENCY: lang_english is 'no'. Given inclusion criteria, virtually "
            "all benchmarks should be available in English. Verify this is correct."
        )

    return issues, warnings


def main():
    if len(sys.argv) != 2:
        print("Usage: python validate_coding.py <coding_json>")
        sys.exit(1)

    json_path = sys.argv[1]
    if not os.path.exists(json_path):
        print(f"Error: File not found: {json_path}")
        sys.exit(1)

    with open(json_path, "r", encoding="utf-8") as f:
        coding = json.load(f)

    benchmark_id = coding.get("benchmark_id", coding.get("coded_fields", {}).get("benchmark_id", {}).get("value", "unknown"))
    print(f"Validating coding for: {benchmark_id}")
    print("=" * 60)

    issues, warnings = validate_coding(coding)

    if issues:
        print(f"\n❌ ERRORS ({len(issues)}):")
        for issue in issues:
            print(f"  • {issue}")
    else:
        print("\n✅ No errors found.")

    if warnings:
        print(f"\n⚠️  WARNINGS ({len(warnings)}):")
        for warning in warnings:
            print(f"  • {warning}")
    else:
        print("\n✅ No warnings.")

    # Summary
    coded = coding.get("coded_fields", {})
    total_fields = len(ALL_FIELDS)
    coded_fields = sum(1 for f in ALL_FIELDS if f in coded and coded[f].get("value"))
    low_conf = sum(
        1 for f, d in coded.items()
        if d.get("confidence") == "low"
    )

    print(f"\n--- Summary ---")
    print(f"Fields coded: {coded_fields}/{total_fields}")
    print(f"Low confidence: {low_conf}")
    print(f"Errors: {len(issues)}")
    print(f"Warnings: {len(warnings)}")

    if issues:
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()

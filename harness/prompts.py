"""Prompt construction and JSON schema definitions for benchmark coding."""

# Cluster definitions: field names must match data dictionary and validation script.
# The data dictionary is the source of truth for field names.
CLUSTER_DEFINITIONS = {
    1: {
        "name": "Basic Identification",
        "fields": [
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
        ],
    },
    2: {
        "name": "Scope & Focus",
        "fields": [
            "is_mh_specific",
            "content_diagnosis",
            "content_risk_safety",
            "content_therapeutic_skills",
            "content_knowledge_test",
            "content_bias_stigma",
        ],
    },
    3: {
        "name": "Structure & Format",
        "fields": [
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
        ],
    },
    4: {
        "name": "Data Sources & Construction",
        "fields": [
            "data_exam_educational",
            "data_clinical_records",
            "data_social_media",
            "data_crowdsourced_research",
            "data_synthetic_expert",
            "data_simulated_llm_crowd",
        ],
    },
    5: {
        "name": "Annotation & Ground Truth",
        "fields": [
            "annotation_expert",
            "annotation_trainee",
            "annotation_crowdsourced",
            "annotation_algorithm",
            "annotation_exam",
            "multiple_annotators",
            "annotator_demographics_reported",
        ],
    },
    6: {
        "name": "Evaluation Methods",
        "fields": [
            "evaluation_method",
            "llm_as_judge_flag",
            "human_baseline_available",
        ],
    },
    7: {
        "name": "Access & Resources",
        "fields": [
            "availability_level",
        ],
    },
    8: {
        "name": "Data Ethics & Privacy",
        "fields": [
            "ethics_approved",
            "dataset_demographics_reported",
        ],
    },
    9: {
        "name": "Benchmark Design Features",
        "fields": [
            "hidden_test_set",
            "public_leaderboard_exists",
            "adversarial_reported",
        ],
    },
}

CODING_INSTRUCTIONS = """\
You are a systematic coder for a scoping review of mental health LLM benchmarks. \
You will code 49 fields across 9 clusters from the paper provided below, \
following the data dictionary exactly.

CRITICAL RULES:
- Base all coding on explicit statements or clear inferences from the paper.
- Do not rely on prior knowledge or assumptions about the benchmark.
- For binary fields, default to "no" when information is ambiguous or absent.
- "evidence" MUST be an array of direct quotes copied verbatim from the paper. \
Do not paraphrase. Each quote should be a self-contained excerpt that supports \
the coding decision.
- "notes" is for your reasoning, discussion, and additional context explaining \
why you coded the field as you did. Include any caveats, ambiguities, or \
cross-references to other fields.
- Assign confidence levels honestly: "high" when the paper explicitly states \
the information, "medium" when it is clearly inferable, "low" when coding \
requires significant interpretation.
- When a single paper describes a benchmark with multiple components, code the \
benchmark as a single entry representing the paper as a whole.
- You will code one cluster per turn. Wait for instructions.
"""


def build_system_sections(
    data_dictionary: str, paper_text: str
) -> list[dict]:
    """Build the system prompt as cacheable sections.

    Returns a list of {"text": str, "cache": bool} dicts.
    """
    return [
        {"text": CODING_INSTRUCTIONS, "cache": True},
        {
            "text": f"# DATA DICTIONARY\n\n{data_dictionary}",
            "cache": True,
        },
        {
            "text": f"# PAPER TEXT\n\n{paper_text}",
            "cache": True,
        },
    ]


def build_cluster_prompt(cluster_num: int) -> str:
    """Build the user message for coding one cluster."""
    cluster = CLUSTER_DEFINITIONS[cluster_num]
    fields_list = "\n".join(f"- {f}" for f in cluster["fields"])

    return (
        f"Code Cluster {cluster_num}: {cluster['name']}\n\n"
        f"Fields to code in this cluster:\n{fields_list}\n\n"
        f"For each field, provide:\n"
        f"- value: The coded value (following allowable values in the data dictionary)\n"
        f"- evidence: An array of direct quotes from the paper (verbatim excerpts)\n"
        f"- confidence: high, medium, or low\n"
        f"- notes: Your reasoning and any additional context\n\n"
        f"Return your coding as a JSON object with field names as keys. "
        f"Return ONLY valid JSON, no markdown fencing or extra text."
    )


def build_cluster_schema(cluster_num: int) -> dict:
    """Build the JSON schema for a cluster's structured output."""
    cluster = CLUSTER_DEFINITIONS[cluster_num]

    field_schema = {
        "type": "object",
        "properties": {
            "value": {"type": "string"},
            "evidence": {
                "type": "array",
                "items": {"type": "string"},
            },
            "confidence": {
                "type": "string",
                "enum": ["high", "medium", "low"],
            },
            "notes": {"type": "string"},
        },
        "required": ["value", "evidence", "confidence", "notes"],
        "additionalProperties": False,
    }

    properties = {}
    for field_name in cluster["fields"]:
        properties[field_name] = field_schema

    return {
        "type": "object",
        "properties": properties,
        "required": cluster["fields"],
        "additionalProperties": False,
    }


def build_validation_fix_prompt(
    issues: list[str], warnings: list[str]
) -> str:
    """Ask the model to fix validation errors."""
    msg = "The validation script found the following issues with your coding:\n\n"
    if issues:
        msg += "ERRORS (must fix):\n"
        for issue in issues:
            msg += f"  - {issue}\n"
    if warnings:
        msg += "\nWARNINGS (review and fix if appropriate):\n"
        for w in warnings:
            msg += f"  - {w}\n"
    msg += (
        "\nPlease provide corrected values for the fields with errors. "
        "Return a JSON object with only the corrected fields, using the same "
        "format (value, evidence, confidence, notes). "
        "Return ONLY valid JSON, no markdown fencing or extra text."
    )
    return msg


def build_web_verification_prompt() -> str:
    """Prompt for Phase 3: structured web verification."""
    return (
        "Before coding begins, verify the following external details:\n\n"
        "1. PEER REVIEW STATUS: Has this paper been published in a "
        "peer-reviewed venue? Use the check_peer_review tool with the "
        "paper title.\n"
        "2. REPOSITORY STATUS: Are any code/data repositories referenced "
        "in the paper still accessible? Use the check_repository tool "
        "with each URL.\n"
        "3. AFFILIATION DETAILS: For any author affiliations that are "
        "ambiguous, use the check_affiliation tool to determine if the "
        "organization is academic, industry, government, or nonprofit.\n\n"
        "Call the relevant tools, then summarize your findings as a JSON "
        "object with keys: peer_review_findings, repository_findings, "
        "affiliation_findings, sources_consulted.\n"
        "Return ONLY valid JSON, no markdown fencing or extra text."
    )

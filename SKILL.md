---
name: benchmark-coder
description: "Systematic coding of mental health LLM benchmarks for a scoping review. Use this skill whenever asked to code, rate, extract data from, or evaluate a benchmark paper or dataset for the mental health LLM benchmarks scoping review. Triggers include: coding a benchmark, extracting fields from a paper, rating a paper against the data dictionary, processing a batch of benchmark papers, validating existing codings, or any reference to the mental health benchmarks scoping review data dictionary. Also use when asked to compare codings across runs or assess coding confidence."
---

# Mental Health Benchmark Coder

## Overview

Systematically extract structured data from benchmark publications for a scoping review of mental health LLM benchmarks. The skill codes 49 fields across 9 clusters using a standardized data dictionary.

## Workflow

Follow these phases in order for each benchmark paper.

### Phase 1: Paper Ingestion

1. If the paper is a PDF, extract text using the extraction script:
   ```bash
   python scripts/extract_paper.py <input_pdf> <output_txt>
   ```
2. Read the extracted text fully before beginning any coding
3. If the paper references external resources (code repositories, dataset pages, publication venues), note these for verification in Phase 3

### Phase 2: Load Data Dictionary

Read the full data dictionary before coding any fields:
- [📋 Data Dictionary](./references/data_dictionary.md) — Complete field definitions, allowable values, and coding guidance for all 49 fields

### Phase 3: Verification of External Details

Before coding begins, verify factual details that benefit from external investigation:
- Check whether a preprint was subsequently published in a peer-reviewed venue
- Consult any referenced code repository for availability, licensing, or release date information
- Review any referenced dataset hosting page for details not fully described in the paper

Use web search and web fetch as needed. Record what was verified and what sources were consulted.

### Phase 4: Systematic Coding

Code each field one cluster at a time. For each field:

1. Re-read the specific field definition from the data dictionary
2. Search the paper text for relevant evidence
3. Determine the coding based on explicit statements or clear inferences from the paper
4. Record the evidence (quote or paraphrase from the paper supporting the decision)
5. Assign a confidence level (high, medium, low) based on how clearly the paper supports the coding
6. If confidence is low, note what information is missing or ambiguous

**Coding order** — work through clusters sequentially:
- Cluster 1: Basic Identification (benchmark_id through source fields)
- Cluster 2: Scope & Focus (is_mh_specific through content fields)
- Cluster 3: Structure & Format (benchmark_type through language fields)
- Cluster 4: Data Sources (data provenance fields)
- Cluster 5: Annotation & Ground Truth (annotation fields through annotator_demographics_reported)
- Cluster 6: Evaluation Methods (evaluation_method through human_baseline_available)
- Cluster 7: Access & Resources (availability_level)
- Cluster 8: Data Ethics (ethics_approved, dataset_demographics_reported)
- Cluster 9: Design Features (hidden_test_set through adversarial_reported)

### Phase 5: Validation

After coding all fields, run the validation script:
```bash
python scripts/validate_coding.py <coding_json>
```

This checks:
- All 49 fields have values (no blanks)
- Binary fields contain only "yes" or "no"
- Categorical fields contain only allowable values
- Cross-field consistency (e.g., llm_as_judge_flag and evaluation_method alignment)

Review any flagged inconsistencies and resolve them.

### Phase 6: Output

Generate the final output as structured JSON using the output script:
```bash
python scripts/format_output.py <coding_json> <output_path>
```

The output includes:
- All 49 coded fields with values
- Evidence citations for each field
- Confidence levels for each field
- Notes on any ambiguities or uncertainties
- List of external sources consulted during verification

## Output Format

Each coded benchmark produces a JSON object:

```json
{
  "benchmark_id": "string",
  "benchmark_name": "string",
  "coded_fields": {
    "field_name": {
      "value": "coded_value",
      "evidence": "supporting text from paper",
      "confidence": "high|medium|low",
      "notes": "optional clarification"
    }
  },
  "external_sources_consulted": ["list of URLs checked"],
  "coding_timestamp": "ISO datetime"
}
```

## Key Principles

- **Code from the paper**: Base decisions on explicit statements or clear inferences from the provided materials. Do not pre-fill answers based on prior knowledge of the benchmark.
- **Verify externally when useful**: Actively check peer review status, repository details, and dataset pages when doing so improves accuracy.
- **Default conservatively**: For binary fields, when evidence is ambiguous or absent, default to "no."
- **Record evidence**: Every coding decision should be traceable to specific content in the paper or a verified external source.
- **Flag uncertainty**: Use confidence levels honestly. Low-confidence codings are valuable data for targeted human review.

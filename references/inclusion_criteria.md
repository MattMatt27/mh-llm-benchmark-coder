# Inclusion and Exclusion Criteria

## Overview of Screening Stages

This review employed a two-stage screening process:

- **Title/abstract screening**: broad inclusion criteria to capture all potentially relevant benchmarks
- **Full-text screening**: detailed assessment in two phases:
  - Phase 1: scope refinements ensuring relevance to text-based LLM evaluation in mental health
  - Phase 2: adjacent benchmark domain refinement to acknowledge incomplete coverage of well-catalogued domains

## Stage 1: Title/Abstract Screening

### Definition of a Benchmark

A benchmark is a standardized dataset or evaluation instrument with a defined set of items and a scoring method, designed to measure AI model performance. A benchmark paper introduces or describes the benchmark itself. Papers that merely use an existing benchmark to test a model are not benchmark papers — those are evaluation studies.

### Inclusion Criteria

A paper was included if it met all three of the following:

1. **Introduces evaluation data.** Introduces, describes, or substantially extends a dataset or test designed to evaluate AI/LLM performance. This includes new datasets with annotations or labels, shared task corpora with defined evaluation protocols, test sets or question banks with ground truth, and substantial expansions or augmentations of existing datasets.
2. **Substantive mental health content.** The benchmark must contain an identifiable subset of items related to mental health. It does not need to be exclusively about mental health — a general health benchmark with a meaningful mental health dimension qualifies. Mental health must be a primary focus, not incidental.
3. **Defined set of scorable items.** There is a defined set of items that a model can be scored on. This includes questions, cases, texts, prompts, dialogues, or labeled examples. The items may be scored using standard metrics (accuracy, F1, AUC), human expert ratings, comparison against gold-standard clinical instruments, or shared task evaluation protocols.

This included:

- Traditional AI benchmarks (e.g., MCQ tests, single and multi-turn scored conversations)
- NLP datasets from mental health sources (e.g., depression detection, crisis detection)
- Shared task datasets (e.g., CLPsych, eRisk)
- Model comparison papers that release reusable evaluation data
- Substantial modifications of existing benchmarks (e.g., translation, adversarial extensions)

### Exclusion Criteria

A paper was excluded if any of the following applied:

- **Evaluation study only**: Uses an existing benchmark to evaluate a model without introducing new evaluation data.
- **Framework/methodology only**: Proposes evaluation principles or criteria without providing actual test items or data.
- **Clinical tool for humans**: Designed for clinician or patient use, not AI evaluation.
- **Incidental mental health content**: Mental health is one label among many in a general dataset with no dedicated mental health evaluation component.
- **System/model paper only**: Describes a chatbot, therapy tool, or model without introducing a reusable evaluation instrument.
- **Survey/review**: Describes existing benchmarks but does not introduce a new one.

## Stage 2: Full-Text Screening

### Phase 1: Scope Refinements for Text-Based LLM Evaluation

Papers meeting any of the following conditions were excluded:

- **NLP or ML tasks without substantive mental health content.** Studies focused on general NLP or machine learning tasks such as sentiment analysis or emotion recognition were excluded unless they demonstrated an explicit and substantial connection to mental health. Inclusion required that mental health was not merely implied or indirectly inferred (e.g., general positive/negative sentiment), but explicitly defined using clinically meaningful categories or constructs (e.g., depression severity, suicidality, diagnostic features). Additionally, the dataset must have been designed for or demonstrably applicable to the evaluation of language models.
- **Benchmarks containing only multimodal and no text data.** Benchmarks relying exclusively on non-textual modalities (e.g., audio, video, image, fMRI) and tasks such as speech or facial expression recognition were excluded. Multimodal datasets were only retained if text constituted a substantial portion of the dataset and the benchmark enabled the evaluation of language models on textual data.
- **Sensor-based or physiological data benchmarks.** Datasets centered on wearable sensors, neurophysiological signals, or other biometric measurements (e.g., fMRI, EEG) were excluded, as these fall outside the scope of text-based LLM evaluation.
- **Training-only datasets without evaluative utility.** Papers describing datasets intended solely for model training were excluded if they did not provide a defined evaluation protocol, test split, or scoring mechanism. To qualify, datasets needed to function as a reusable evaluation resource.
- **Book chapters.** Book chapters were excluded, as they do not typically present standalone benchmark datasets or standardized evaluation protocols.
- **Not repeatable.** Benchmarks were excluded if no mechanism for data access was described (e.g., no repository, no contact information, no data use agreement process). Restricted-access datasets with a documented access pathway were retained.

### Phase 2: Adjacent Benchmark Domain Refinement

Three categories of benchmarks met our inclusion criteria but share a common property: each has been the subject of dedicated prior reviews, and our search strategy was not optimized to comprehensively capture all benchmarks within these categories. We include benchmarks from these categories that were identified through our primary searches and citation chaining, fully extract them using the same schema, and discuss them in dedicated subsections — but we do not claim comprehensive coverage.

**Category A: Social Media Text Classification Datasets.** The landscape of annotated social media datasets for mental health detection is extensive, with dozens to hundreds of individual datasets comprehensively catalogued in prior reviews. Social media classification datasets identified through our searches were included and fully extracted but are discussed in a dedicated subsection.

**Category B: General Medical Benchmarks.** Numerous general medical benchmarks contain identifiable psychiatry or mental health subsections. Our inclusion criteria retained general medical benchmarks that contained either more than 20% mental health content or a discrete mental health subset that could be analyzed separately. These were coded with is\_mh\_specific = no.

**Category C: General Safety Benchmarks.** AI safety benchmarks that include discrete mental health safety categories (e.g., self-harm, suicide, eating disorders) were retained where mental health harm categories were discretely tagged and could be filtered and analyzed independently. These were coded with is\_mh\_specific = no.

## Additional Eligibility Requirements

### Grey Literature

Grey literature benchmarks must have an associated published paper or preprint providing sufficient methodological documentation for data extraction. Datasets available only as a repository with no accompanying paper were excluded.

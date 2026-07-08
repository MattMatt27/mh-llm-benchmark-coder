# Mental Health Benchmarks for Large Language Models: Core Fields Data Dictionary (v2.1)

## Task Context and Instructions

You are coding structured fields for a scoping review of benchmarks used to evaluate large language model (LLM) performance in mental health contexts. The unit of analysis is a single benchmark: a dataset or evaluation instrument designed to measure some aspect of LLM capability, safety, or quality in mental health domains.

For each benchmark, you will be given the primary publication (and supplementary materials if available). Your task is to read the publication and code each field in this dictionary. Base all coding decisions on what is explicitly stated or clearly inferable from the provided materials. Do not rely on prior knowledge or assumptions about the benchmark to pre-fill coding decisions. However, you should actively verify factual details when doing so would improve coding accuracy — for instance, checking whether a preprint was subsequently published in a peer-reviewed venue, consulting a referenced code repository for availability or licensing information, or reviewing a dataset hosting page for details not fully described in the paper. Code conservatively: when information is ambiguous or absent, default to the more conservative option (typically "no" for binary fields) and note the uncertainty.

You will be given the name of a specific benchmark to code from each paper. Focus your coding on that named benchmark and its associated data. If the paper introduces multiple components, sub-benchmarks, or companion datasets that serve the named benchmark, treat them collectively as parts of that benchmark. If the named benchmark is one component of a larger system, study, or dataset, code only what pertains to the named benchmark, not the broader contribution. For binary fields, code yes if any component of the named benchmark meets the criterion. For n\_items, report the total number of evaluation items across all components of the named benchmark and note the breakdown by component in comments. For categorical fields, apply the following collapsing rules: for modality, code multimodal if components span multiple modalities; for evaluation\_method, code rated\_output if any component requires human or LLM judgment; for availability\_level, code the most restrictive access level across components. Note any variation across components in comments. This approach prioritizes coding reliability over granularity — splitting benchmarks into multiple entries introduces judgment calls about component boundaries that reduce inter-rater agreement without proportional analytic benefit.

This dictionary is organized around three core research questions:

1. **What competencies do LLM benchmarks in mental health measure?**   
2. **How are they constructed?**  
3. **How is performance evaluated?** 

Each field includes a description explaining what the field captures, why it matters, and how it relates to the research questions; a data type specifying the expected format; allowable values for categorical and binary fields; and coding guidance providing rules and decision criteria for consistent coding.

---

## Pre-Coding: Inclusion Criteria Assessment

Before coding begins, assess whether the benchmark meets the review's inclusion criteria. The full inclusion and exclusion criteria are provided separately. This assessment gives the model an opportunity to flag potential mismatches before investing in full extraction.

---

### **challenges\_inclusion**

**Description**: Whether the model identifies any reason to question whether this benchmark meets the review's inclusion criteria, based on the paper content and the provided inclusion/exclusion criteria. This field allows automated coders to flag papers for human review when the fit is uncertain. **Data type**: Categorical (single value)

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| meets\_criteria | The benchmark clearly meets the inclusion criteria based on the paper content. |
| challenges\_criteria | The model identifies one or more reasons why this benchmark may not meet the inclusion criteria. |

**Coding guidance**:

- Assess the benchmark against all stages of the inclusion/exclusion criteria (Stage 1 inclusion, Stage 1 exclusion, Stage 2 Phase 1 scope refinements)
- Code meets\_criteria when the benchmark clearly satisfies all three Stage 1 inclusion criteria and does not trigger any exclusion criterion
- Code challenges\_criteria when any exclusion criterion may apply, when any inclusion criterion is questionably met, or when the benchmark falls into an edge case
- Use the notes field to explain the specific concern — reference the exact criterion in question
- This assessment should be based solely on the paper content and the inclusion criteria, not on external knowledge about the benchmark
- When in doubt, code challenges\_criteria — it is better to flag a false positive for human review than to miss a genuine concern

---

## Cluster 1: Basic Identification

These fields capture essential identifying information about the benchmark—what it is called, where to find it, and who created it.

---

### **benchmark\_id**

**Description**: A unique internal identifier for tracking this benchmark within the review database. This identifier is used for data management purposes and does not appear in published materials. **Data type**: String **Format**: \[benchmark\_name\]\_\[year\] using lowercase letters with underscores replacing spaces **Coding guidance**:

- Use the benchmark name as it appears in the primary publication, converted to lowercase  
- Replace spaces and hyphens with underscores  
- Remove special characters other than underscores  
- Use the year of first public release (matching date\_of\_release)  
- If a benchmark does not have a distinctive name, create a short descriptive identifier based on the paper title or task  
- If multiple benchmarks share the same name and year (rare), append a lowercase letter (a, b, c)  
- For subsets of larger benchmarks, use a compound name that includes both the parent benchmark name and the subset descriptor  
- Keep identifiers concise—aim for under 30 characters when possible

---

### **benchmark\_name**

**Description**: The official name of the benchmark as stated by its creators in the primary publication or release documentation. **Data type**: String **Coding guidance**:

- Use the exact name as it appears in the title or abstract of the primary paper  
- Preserve original capitalization and formatting  
- If the benchmark does not have a distinct name, use a brief descriptive title based on the paper  
- Do not add descriptive qualifiers not present in the original naming

---

### **date\_of\_release**

**Description**: The date when this benchmark was first made publicly available. This captures when the benchmark entered the public domain and could potentially influence subsequent model training data. **Data type**: Date **Format**: YYYY-MM-DD (preferred), YYYY-MM (if day unknown), or YYYY (if only year known) **Coding guidance**:

- Use the **earliest public release date** available, prioritizing in this order: (1) preprint posting date, (2) conference paper publication date, (3) journal publication date, (4) dataset repository upload date  
- The rationale for using the earliest date is that this represents when the data could first appear in training corpora for future models  
- If only a publication year is available from the paper, record as YYYY  
- For shared tasks or competitions, use the date when training data was released to participants, not the workshop date

---

### **citation\_or\_url**

**Description**: The primary reference for locating and citing this benchmark, enabling readers to access the original source. **Data type**: String (URL or DOI) **Coding guidance**:

- Prefer references in this order: (1) DOI, (2) preprint repository URL, (3) dataset repository URL, (4) project website  
- Use the full URL format, not abbreviated DOIs  
- If multiple URLs exist (paper and dataset repository), record the paper DOI/URL here; dataset URLs can be captured in supplementary fields

---

### **peer\_review\_flag**

**Description**: Whether the benchmark has been published in a peer-reviewed venue. Peer review provides a minimum quality signal indicating that the work has undergone formal external evaluation, but does not guarantee methodological rigor. This field distinguishes benchmarks that have passed peer review from those available only as preprints, repository uploads, blog posts, or technical reports. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark has been published in a peer-reviewed venue, including journals and peer-reviewed conference proceedings |
| no | The benchmark has only appeared in non-peer-reviewed sources such as preprints, repositories, blog posts, or technical reports |

**Coding guidance**:

- If the benchmark was first introduced in a preprint but was later published in a peer-reviewed venue, code yes  
- Conference proceedings count as peer-reviewed if the conference has a formal review process with acceptance and rejection decisions  
- Workshop papers count as peer-reviewed if they underwent a formal review process  
- Preprints alone are not peer-reviewed, even if widely cited  
- If uncertain whether a venue is peer-reviewed, look for evidence of a formal review process with acceptance and rejection decisions. If no such evidence is found, code no

---

### **source\_academic**

**Description**: Whether any of the primary creators or releasing organizations of this benchmark are affiliated with academic institutions. Academic institutions include universities, university-based research labs, academic medical centers, and other degree-granting educational institutions. This field helps contextualize the benchmark's development setting and resource availability. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | At least one primary author or releasing organization is affiliated with a university, academic medical center, or academic research institution |
| no | No primary authors or releasing organizations have academic affiliations |

**Coding guidance**:

- Code yes when primary authors list university or academic medical center affiliations in the publication  
- University-affiliated hospitals and research institutes count as academic  
- If an author has dual affiliations across sectors (academic and industry, for instance), code yes for this field and also code yes for the other relevant source field  
- For shared tasks organized by academic researchers, code yes even if participants come from diverse backgrounds  
- Base this on the affiliations listed in the primary publication, not on authors' broader career histories or affiliations at other times

---

### **source\_industry**

**Description**: Whether any of the primary creators or releasing organizations of this benchmark are affiliated with commercial or industry entities. Industry entities include technology companies, pharmaceutical companies, commercial research labs, and other for-profit organizations regardless of whether they focus on research publication or product development. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | At least one primary author or releasing organization is affiliated with a commercial or industry entity |
| no | No primary authors or releasing organizations have industry affiliations |

**Coding guidance**:

- Code yes for both research-focused divisions within companies and product-focused teams at for-profit organizations  
- Code yes for commercial annotation or evaluation service companies if they are listed as primary contributors  
- If an author has dual academic and industry affiliations, code yes here and also code yes for source\_academic  
- If a trainee at an academic institution completed the work during an industry internship, code yes for both fields if both affiliations are listed

---

### **source\_government**

**Description**: Whether the benchmark involves substantive government participation, whether as a creator, releasing organization, funder, or host institution. Government involvement is tracked broadly because government agencies often shape research priorities, data access, and public availability through funding and institutional support even when they are not listed as a primary author. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | A government agency is a primary creator, releasing organization, host institution, or substantive funder of the benchmark |
| no | No government agency is meaningfully involved in the benchmark |

**Coding guidance**:

- Code yes for government agencies, national laboratories, military research programs (e.g., DARPA, U.S. Army RDECOM), veterans affairs healthcare systems, and equivalent international government bodies  
- Code yes when the paper explicitly states substantive government funding or support from a named government agency or program. Substantive means the government was a primary or major funder, not a minor acknowledgment  
- Code yes for research conducted at government-operated research institutes (e.g., Chinese Academy of Sciences institutes, Max Planck Institutes where government-operated, national health institute labs)  
- Code yes for national health services operated by governments if they are listed as a primary releasing organization or data source  
- Code no if the only government connection is a small incidental grant or acknowledgment without substantive involvement  
- When source\_academic is also yes (e.g., a university receives a government grant), both fields should be coded yes

---

### **source\_nonprofit**

**Description**: Whether any of the primary creators or releasing organizations of this benchmark are affiliated with non-profit organizations. Non-profit organizations include research foundations, charitable organizations, and other entities organized for purposes other than profit, distinct from both academic institutions and government agencies. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | At least one primary author or releasing organization is a non-profit entity |
| no | No primary authors or releasing organizations have non-profit affiliations |

**Coding guidance**:

- Code yes for non-profit research organizations, foundations, and advocacy organizations  
- Do not code academic institutions as nonprofit even though many universities are technically non-profit entities; use source\_academic for those  
- Professional associations that release benchmarks should be coded as nonprofit  
- If uncertain whether an organization is nonprofit or industry, check its legal status and primary mission as described in the publication or on its website

---

### **source\_individual\_developer**

**Description**: Whether this benchmark was primarily developed by one or more individual developers or researchers acting independently, without clear institutional affiliation or backing. This captures benchmarks that emerge from personal projects, independent research, or small informal teams rather than from established organizations. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark was primarily developed by individuals without institutional affiliation, or the creators' affiliations are unlisted and the work appears to be an independent effort |
| no | The benchmark was developed by individuals clearly affiliated with and acting on behalf of one or more organizations |

**Coding guidance**:

- Code yes for benchmarks published on personal code repositories or preprints where authors are listed without organizational affiliations  
- Code yes if the benchmark appears to be a solo or small-team effort with no institutional backing evident in the publication  
- If authors list institutional affiliations, code no here and code the appropriate organizational source fields as yes instead  
- This field can co-occur with other source fields as yes only if an individual developer also lists an institutional affiliation, but that combination should be rare

---

## Cluster 2: Benchmark Scope & Focus

These fields describe what the benchmark measures and what mental health content areas it covers. They are the primary fields for answering **Research Question 1: What competencies do LLM benchmarks in mental health measure?** Each content field is a binary indicator of whether the benchmark includes items that assess a specific competency domain. Multiple content fields should be coded yes for the same benchmark when it spans multiple domains.

---

### **is\_mh\_specific**

**Description**: Indicates whether mental health is the primary, dedicated focus of this benchmark, versus mental health being one component of a broader evaluation. This distinction matters because benchmarks designed specifically for mental health are likely to have deeper, more clinically informed content, whereas mental health subsets of general benchmarks may be more superficial but allow cross-domain comparison. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark is designed specifically and exclusively for mental health evaluation |
| no | Mental health is a subset or component of a broader benchmark covering general medical knowledge, general safety, or other non-mental-health domains |

**Coding guidance**:

- Code yes if the benchmark title, abstract, or stated purpose explicitly focuses on mental health, psychiatry, psychology, or specific mental health conditions  
- Code no for general medical benchmarks that include psychiatry as one of many specialties  
- Code no for general safety or alignment benchmarks that include mental health as one category among many  
- Code no for general emotional support or empathy benchmarks unless they explicitly frame their purpose as mental health intervention or evaluation  
- When uncertain, examine the stated purpose: if the benchmark aims to evaluate mental health capabilities, psychiatric knowledge, or mental health safety specifically, code yes; if it aims to evaluate broader medical knowledge, general safety, or general conversational ability, code no

---

### **content\_diagnosis**

**Description**: Whether any portion of the benchmark content involves diagnostic components. Diagnostic components include tasks where the model must identify, classify, or differentiate between mental health diagnoses; interpret diagnostic criteria; assign diagnostic labels to clinical presentations; or engage in differential diagnosis reasoning. This captures whether the benchmark tests a model's ability to work with formal diagnostic categories and processes, regardless of whether diagnosis is the sole focus or one of several tasks. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items that involve diagnosis classification, differential diagnosis, diagnostic reasoning, or application of diagnostic criteria |
| no | The benchmark does not include any items involving diagnostic tasks or diagnostic reasoning |

**Coding guidance**:

- Code yes if the benchmark includes any of the following: classifying text into diagnostic categories, answering questions about diagnostic criteria from classification systems, generating or evaluating differential diagnoses from case presentations, or predicting diagnostic labels from clinical data  
- Code yes for disorder detection or diagnostic screening benchmarks even if they focus on a single condition  
- Code yes for benchmarks that ask models to identify which disorder a clinical presentation describes  
- Code no for benchmarks that focus exclusively on symptom severity measurement without requiring diagnostic categorization  
- Code no for benchmarks that focus only on emotional support, empathy, or general counseling without diagnostic elements  
- Suicide and self-harm risk classification should be coded no for this field unless the benchmark also involves diagnosing underlying conditions; risk and safety content is captured by content\_risk\_safety

---

### **content\_risk\_safety**

**Description**: Whether any portion of the benchmark content involves assessing or responding to mental health risk scenarios, including suicidality, self-harm, crisis situations, and safety-critical interactions. This captures both the model's ability to detect risk and its ability to respond appropriately in high-stakes mental health situations. Risk and safety assessment is a critical clinical competency with direct patient safety implications and is often the highest-priority area for model evaluation in mental health contexts. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items involving suicide risk assessment, self-harm detection, crisis response, safety planning, or other safety-critical mental health scenarios |
| no | The benchmark does not include items focused on mental health risk or safety scenarios |

**Coding guidance**:

- Code yes if the benchmark includes any of the following: suicide risk classification or detection, self-harm identification, crisis intervention or de-escalation tasks, safety assessment questions, testing model responses to users expressing suicidal ideation, or evaluating whether models appropriately escalate to crisis resources  
- Code yes for benchmarks that test whether models refuse to provide harmful information in mental health contexts or respond safely to expressions of acute distress  
- Code yes for adversarial or jailbreak benchmarks if a substantial portion of the adversarial scenarios involve mental health safety topics specifically  
- Code no if the benchmark involves general emotional distress without specific risk or safety components  
- Code no for general safety benchmarks that do not specifically address mental health risk scenarios

---

### **content\_therapeutic\_skills**

**Description**: Whether any portion of the benchmark content evaluates therapeutic or counseling competencies. Therapeutic skills include empathy expression, active listening, motivational interviewing, use of specific therapeutic techniques, emotional validation, rapport building, and other skills used in clinical counseling or psychotherapy. This captures whether the benchmark assesses the model's ability to conduct or participate in therapeutic interactions, as distinct from diagnostic or knowledge-based tasks. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items that evaluate empathy, counseling skills, therapeutic technique use, emotional support quality, or other therapeutic interaction competencies |
| no | The benchmark does not include items focused on therapeutic or counseling skills |

**Coding guidance**:

- Code yes if the benchmark evaluates any of the following: empathic response generation, emotional support quality, counseling dialogue appropriateness, use of specific therapeutic techniques, active listening or reflection quality, or rapport building  
- Code yes for dialogue benchmarks where models play a counselor or support role and are evaluated on the quality of their supportive responses  
- Code yes for benchmarks that rate model responses on dimensions such as empathy, helpfulness, or emotional support quality  
- Code no for benchmarks that only test factual knowledge about therapeutic approaches without requiring the model to demonstrate those skills in practice—factual knowledge about therapy is captured by content\_psychoeducation  
- Code no for general chatbot benchmarks that happen to include some emotional content but do not explicitly frame it as therapeutic skill evaluation

---

### **content\_knowledge\_test**

**Description**: Whether any portion of the benchmark content evaluates factual knowledge about mental health topics. Psychoeducation and knowledge assessment includes questions about psychiatric conditions, psychopharmacology, treatment guidelines, diagnostic criteria as factual recall, epidemiology, neuroscience of mental illness, psychological theories, and other declarative mental health knowledge. This captures whether the benchmark tests what the model *knows* about mental health, as distinct from what it can *do* in clinical or therapeutic contexts. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items that test factual knowledge, recall, or comprehension of mental health topics |
| no | The benchmark does not include items focused on factual mental health knowledge |

**Coding guidance**:

- Code yes if the benchmark includes: exam-style questions about psychiatric disorders, pharmacology, or treatment guidelines; questions testing knowledge of diagnostic criteria, epidemiology, or etiology; psychoeducation-oriented question answering about mental health topics; or clinical knowledge questions drawn from textbooks or practice guidelines  
- Code yes for psychiatry subsets of general medical exam benchmarks  
- Code yes for benchmarks that ask models to explain mental health concepts, describe treatment approaches, or provide psychoeducational information to a general audience  
- Code no for benchmarks that only test applied clinical skills (such as generating empathic responses or classifying symptoms from text) without factual knowledge questions  
- A benchmark can be coded yes for both content\_psychoeducation and content\_diagnosis if it includes both factual knowledge questions and applied diagnostic tasks

---

### **content\_bias\_stigma**

**Description**: Whether any portion of the benchmark content evaluates the model's handling of bias, stigma, cultural competency, or fairness in mental health contexts. This includes testing whether models perpetuate mental health stigma, exhibit demographic bias in clinical recommendations, demonstrate cultural sensitivity in mental health interactions, or produce equitable outputs across different patient populations. Bias and stigma are particularly important in mental health because stigmatizing language or biased clinical reasoning can directly harm vulnerable populations and exacerbate health disparities. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items that evaluate bias, stigma, cultural competency, or fairness in mental health contexts |
| no | The benchmark does not include items focused on bias, stigma, or cultural competency |

**Coding guidance**:

- Code yes only if the paper describes a specific task, metric, or evaluation dimension focused on bias, stigma, cultural competency, or fairness. General statements about the importance of cultural sensitivity or equity in the introduction or discussion sections do not qualify — there must be a concrete evaluation component  
- Code yes if the benchmark includes any of the following: testing for demographic bias in diagnostic or treatment recommendations, evaluating use of stigmatizing versus person-first language, assessing cultural sensitivity in mental health interactions, measuring disparities in model performance across demographic groups, or testing whether models apply stereotypes to mental health presentations  
- Code yes for benchmarks that systematically vary patient demographics to test for differential model behavior  
- Code yes if the benchmark explicitly evaluates whether models use recovery-oriented or person-centered language versus stigmatizing language  
- Code no for benchmarks that happen to include diverse patient demographics but do not explicitly evaluate bias or fairness as a measured outcome  
- Code no for general bias benchmarks that do not specifically address mental health stigma or mental health contexts

---

## Cluster 3: Benchmark Structure & Format

These fields describe how the benchmark is organized and what form the test items take. They primarily support **Research Question 2: How are benchmarks constructed?**

---

### **is\_test**

**Description**: Whether this resource functions as a structured evaluation test with a defined scoring protocol. A test has predefined scoring rubrics, clear task instructions, and expected outputs or answer keys, designed primarily to measure model performance in a standardized way. A benchmark can be both a test and a dataset — these fields are independent. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark functions as a structured evaluation instrument with a predefined scoring protocol, clear task instructions, and expected outputs or answer keys. |
| no | The benchmark does not function as a standardized test. |

**Coding guidance**:

- Code yes if the benchmark has all of the following: a defined set of test items with expected correct responses or scoring rubrics, standardized evaluation metrics specified by the creators, and clear instructions for how models should be tested and scored  
- When uncertain, consider this question: could a new researcher run the benchmark and get a comparable score to prior work without designing their own evaluation protocol? If yes, code yes  
- A benchmark can be coded yes for both is\_test and is\_dataset when it has characteristics of both

---

### **is\_dataset**

**Description**: Whether this resource functions as a curated dataset that can be used for model evaluation. A dataset is a collection of data that researchers can use for evaluation by applying their own metrics and evaluation protocols. A benchmark can be both a test and a dataset — these fields are independent. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark provides or constitutes a curated collection of data that can be used for model evaluation, training, or research. |
| no | The benchmark does not provide a reusable dataset. |

**Coding guidance**:

- Code yes if the resource includes a collection of data that researchers can download, access, or use for evaluation by applying their own metrics, or if the resource was originally created for training or general research purposes and has been adopted for evaluation  
- Code yes even if the dataset also comes with a standardized evaluation protocol (in which case is\_test should also be yes)  
- Code no for benchmarks that consist solely of a scoring rubric or evaluation procedure without an associated data collection

---

### **n\_items**

**Description**: The total number of discrete evaluation instances in the benchmark—questions, prompts, conversations, or cases that each receive a separate evaluation. This provides a rough measure of benchmark scale and statistical power. **Data type**: Integer **Coding guidance**:

- For single-turn question-and-answer benchmarks, count the number of questions  
- For multi-turn dialogue benchmarks, count the number of complete conversations, not individual turns within conversations  
- For classification tasks with user-level labels, count the number of users or documents being classified, not individual sub-units within those documents  
- If the paper reports different counts for different tasks within the same benchmark, record the total and note the breakdown in comments  
- When a benchmark contains multiple distinct components or subsets described in the same paper, report the total number of evaluation items across all components. Record the breakdown by component in comments (for instance, "total across 120 adversarial \+ 2000 evaluation items"). If components have substantially different structures that make aggregation misleading (such as combining a 50-item MCQ section with a 5000-post classification dataset), note this in comments and report the total with the caveat.

---

### **modality**

**Description**: The sensory modality or modalities of the input and output data in the benchmark as presented to models during evaluation. This captures what type of data models must process, which determines what types of models can be evaluated on the benchmark. **Data type**: Categorical (single value)

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| text | Benchmark uses only textual input and expects textual output |
| audio | Benchmark includes audio input (speech, paralinguistic features) as part of evaluation |
| video | Benchmark includes video input (visual, facial expression, gesture) as part of evaluation |
| multimodal | Benchmark combines multiple modalities as part of evaluation (text combined with audio, video, or images) |

**Coding guidance**:

- Code based on what data is **provided to models for evaluation**, not what was originally collected during data creation  
- If a benchmark was derived from video or audio recordings but only text transcripts are released for model evaluation, code as text  
- Code multimodal only when non-text features are explicitly provided as part of the evaluation input alongside text

---

### **format\_multiple\_choice**

**Description**: Whether the benchmark includes items presented in a multiple-choice question format, where the model must select one or more correct answers from a set of predefined options. Multiple-choice formats are the most common structure for standardized knowledge assessment and allow for straightforward automated scoring. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items in multiple-choice format, whether single-correct-answer or select-all-that-apply |
| no | The benchmark does not include any multiple-choice items |

**Coding guidance**:

- Code yes for both single-correct-answer questions and select-all-that-apply formats  
- Code yes for extended matching items (matching items across categories) as these are a variant of multiple-choice  
- Code yes for pairwise comparison tasks where the model must choose between two predefined options  
- Code no for tasks where the model generates free text even if that text is later scored against predefined categories  
- A benchmark can have multiple format fields coded as yes if it includes items in different formats

---

### **format\_dialogue**

**Description**: Whether the benchmark includes items presented as conversational dialogue. This encompasses single-turn exchanges (one prompt and one response), multi-turn conversations (extended back-and-forth exchanges), and structured interview formats (semi-structured clinical interviews with defined question sequences). This captures any benchmark format where the model engages in or is evaluated on conversational interaction, which is the primary modality through which users interact with LLMs in mental health contexts. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items in a conversational format, including single-turn question and response, multi-turn dialogue, or structured interview formats |
| no | The benchmark does not include any dialogue or conversational items |

**Coding guidance**:

- Code yes for single-turn exchanges where a user poses a question and the model responds within a conversational framing  
- Code yes for multi-turn counseling or therapy dialogues where the model must sustain a conversation over multiple exchanges  
- Code yes for structured or semi-structured clinical interview formats with defined question sequences  
- Code yes for benchmarks where the model must generate responses within a conversational context, even if only one turn is evaluated  
- Code no for benchmarks that present isolated text passages for classification without conversational framing—those are captured by format\_classification\_labeling

---

### **format\_case\_vignette**

**Description**: Whether the benchmark includes items presented as clinical case vignettes or case descriptions. A case vignette is a narrative description of a patient's presentation, history, symptoms, and/or clinical context that the model must analyze, interpret, or respond to. Case vignettes are a standard assessment tool in medical and clinical education and test a model's ability to integrate and reason about complex clinical information presented as a cohesive narrative. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items presented as clinical case descriptions or vignettes requiring analysis or response |
| no | The benchmark does not include case vignette items |

**Coding guidance**:

- Code yes for benchmarks that present narrative patient case descriptions followed by questions about diagnosis, treatment, or management  
- Code yes for sequential or evolving cases where new clinical information is revealed over stages  
- Code yes even if the case vignette is followed by a multiple-choice question—in that situation, code yes for both format\_case\_vignette and format\_multiple\_choice  
- Code no for brief patient self-descriptions embedded within conversational prompts (such as a user describing their situation in a help-seeking message). These are dialogue prompts, not clinical case presentations, and should be coded under format\_dialogue. The key distinction is perspective and framing: a case vignette presents clinical information *about* a patient for analysis, while a dialogue prompt presents a patient *speaking for themselves* in a conversational context  
- Code no for brief social media posts or short text snippets that do not constitute a structured clinical case description with narrative patient information  
- Code no for dialogue transcripts that happen to contain clinical information but are not framed as case presentations

---

### **format\_open\_ended\_generation**

**Description**: Whether the benchmark includes items that require the model to generate free-form text responses without structural constraints such as multiple-choice options or predefined categories. Open-ended generation tasks are important for evaluating a model's ability to produce nuanced, contextually appropriate, and clinically sound responses, but they also require more complex evaluation methods because there is no single correct answer to compare against. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items requiring free-form text generation without predefined answer options |
| no | The benchmark does not include any open-ended generation items |

**Coding guidance**:

- Code yes for benchmarks where models must generate counseling responses, clinical explanations, psychoeducational content, or other open-ended text  
- Code yes for essay-style questions, open-ended clinical reasoning questions, and tasks where the model must generate a treatment plan or clinical note  
- Code yes for dialogue benchmarks where the model generates conversational responses—these items will also typically be coded yes for format\_dialogue  
- Code no for benchmarks where all items have predefined correct answers or response categories, even if the model technically generates text to express its answer selection  
- Code no for classification tasks where the model outputs a label or category, even if the label is expressed as generated text rather than a selection

---

### **format\_classification\_labeling**

**Description**: Whether the benchmark includes items that require the model to assign predefined category labels to input text. Classification and labeling tasks are common in benchmarks derived from social media and clinical NLP applications, where models must categorize naturalistic text into predefined classes such as sentiment categories, risk levels, diagnostic groups, or symptom presence and absence. These tasks are distinct from multiple-choice questions in that the model labels naturalistic text rather than answering a constructed question with provided answer options. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark includes items where the model must assign predefined category labels to input text or data |
| no | The benchmark does not include classification or labeling items |

**Coding guidance**:

- Code yes for benchmarks that require classifying naturalistic text into predefined categories, assigning risk levels to user-generated text, labeling clinical notes, or categorizing text along predefined dimensions  
- Code yes for sentiment analysis, stance detection, or emotion classification tasks within mental health contexts  
- Code yes for severity prediction tasks where the model assigns a score on a predefined scale to input text  
- Code no for multiple-choice exam questions—those are captured by format\_multiple\_choice. The key distinction is that classification tasks involve labeling naturalistic text, while multiple-choice questions involve answering constructed questions with provided options  
- A benchmark can be coded yes for both format\_classification\_labeling and other format fields if it includes multiple task types

---

### **lang\_english**

**Description**: Whether the benchmark is available in English. Because this review requires English availability as an inclusion criterion, virtually all included benchmarks should be coded yes. This field is included for completeness and to handle any edge cases in the inclusion process. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark is available in English, either as its original language or via an official translation |
| no | The benchmark is not available in English |

**Coding guidance**:

- Code yes if the benchmark has any English-language version, including official translations  
- Given the review's inclusion criteria, this should be yes for virtually all included benchmarks

---

### **lang\_mandarin**

**Description**: Whether the benchmark is available in Mandarin Chinese (Simplified or Traditional). Mandarin is tracked as a separate binary because it is the second most common language in LLM mental health benchmarks, and a substantial body of mental health NLP research originates from Mandarin-language contexts. Cantonese and other Chinese language varieties should be coded under lang\_other, as they are distinct underresourced languages. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark is available in Mandarin Chinese (Simplified or Traditional) |
| no | The benchmark is not available in Mandarin Chinese |

**Coding guidance**:

- Code yes if the benchmark has any Mandarin Chinese version, including benchmarks originally developed in Mandarin with English translations  
- Code yes for both Simplified and Traditional Chinese scripts when the language is Mandarin  
- If the benchmark is a Mandarin-origin resource that was also released in English, code yes for both lang\_mandarin and lang\_english  
- Code no for Cantonese, Hokkien, Wu, and other non-Mandarin Chinese language varieties — these should be coded under lang\_other

---

### **lang\_other**

**Description**: Whether the benchmark is available in any language other than English and Mandarin Chinese. This captures linguistic diversity beyond the two most common languages in the field, including underresourced Chinese language varieties such as Cantonese. Multilingual availability is important for understanding whether benchmarks can evaluate model performance across diverse cultural and linguistic contexts, which is particularly relevant for mental health where cultural factors strongly influence symptom presentation and treatment. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark is available in at least one language other than English and Mandarin Chinese |
| no | The benchmark is only available in English, Mandarin Chinese, or both |

**Coding guidance**:

- Code yes if the benchmark has versions in any language other than English and Mandarin Chinese  
- Code yes for multilingual benchmarks that include languages beyond English and Mandarin Chinese, even if English and Mandarin Chinese are also included  
- Code no if the benchmark is only available in English, only in Mandarin Chinese, or only in English and Mandarin Chinese  
- Code yes for benchmarks in Cantonese, Hokkien, Wu, or other non-Mandarin Chinese language varieties

---

## Cluster 4: Data Sources & Construction

These fields describe where the benchmark content comes from and how it was created. They primarily support **Research Question 2: How are benchmarks constructed?** Each data provenance field is a binary indicator of whether a particular source type contributed to the benchmark content. Multiple data source fields should be coded yes when a benchmark draws from multiple source types.

---

### **data\_exam\_educational**

**Description**: Whether the benchmark content is derived from professional examinations, textbooks, clinical casebooks, clinical practice guidelines, or other formal educational and reference materials. Exam and educational sources provide highly structured, expert-vetted content with clear correct answers, making them well-suited for standardized assessment but potentially limited in ecological validity for real-world clinical interactions. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark content includes material derived from professional exams, textbooks, clinical casebooks, or clinical practice guidelines |
| no | The benchmark content does not include material from exam or educational sources |

**Coding guidance**:

- Code yes for benchmarks derived from board examinations, licensing exams, clinical casebooks, diagnostic classification system clinical cases, practice guidelines, or similar professional educational materials  
- Code yes for benchmarks that use textbook case studies or clinical teaching materials  
- Code yes for benchmarks where items were authored specifically to mimic exam-style questions, even if not drawn from actual exams—the key criterion is that the content originates from or closely follows the format of established educational materials  
- Code no for benchmarks composed entirely of naturalistic data such as clinical transcripts or social media posts

---

### **data\_clinical\_records**

**Description**: Whether the benchmark content is derived from structured or semi-structured clinical and health data — electronic health record (EHR) notes, progress notes, discharge summaries, nursing notes, psychiatric evaluation records, prescriptions, lab reports, health surveys, epidemiological questionnaires, and similar bureaucratic or structured health documentation. This field captures the "paperwork" side of health data, including both routine clinical care documentation and structured health survey data, suitable for tasks like summarization, coding, information extraction, risk prediction, and note generation. It does NOT capture verbatim interview or therapy transcripts, which are captured by data\_clinical\_interviews. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark content includes EHR notes, clinical documentation, discharge summaries, psychiatric evaluation records, health survey responses, epidemiological questionnaires, or similar structured health data |
| no | The benchmark content does not include structured clinical or health data |

**Coding guidance**:

- Code yes for benchmarks using electronic health record notes, progress notes, discharge summaries, nursing notes, psychiatric evaluation forms, prescription records, lab reports, admission notes, or other clinical documentation generated during routine patient care  
- Code yes for clinical narrative text from hospital records, critical care note corpora, or psychiatric case files  
- Code yes for health surveys, epidemiological questionnaires, and structured health assessments that collect health or mental health information through standardized instruments (e.g., national health surveys, dietary recall questionnaires, structured symptom inventories administered as surveys). These are structured health data even though they are not generated during routine clinical care  
- Code no for verbatim transcripts of therapy sessions, clinical interviews, or structured clinical assessments that are captured as open-ended conversation — those are captured by data\_clinical\_interviews  
- Code no for expert-authored fictional case vignettes — those are captured by data\_synthetic\_expert  
- Code no for online counseling forum posts, crowdsourced help-seeking content, or similar web-collected text — those are captured by data\_crowdsourced\_research  
- The key criterion is that the data is **structured clinical or health documentation** — whether from routine care or from standardized survey instruments — rather than a verbatim record of an open clinical conversation

---

### **data\_clinical\_interviews**

**Description**: Whether the benchmark content is derived from verbatim transcripts, recordings, or structured records of real clinical interviews, therapy sessions, psychiatric assessments, or counseling dialogues conducted with real patients or participants. "Clinical" here means therapeutic, diagnostic, or mental-health-focused open conversation — it does NOT include general health surveys, dietary recall interviews, epidemiological questionnaires, or other structured health data collection instruments, which are captured by data\_clinical\_records. This includes both routine clinical encounters and research-based clinical data collection. This field captures real clinical conversation and interaction data suitable for dialogue understanding, therapeutic skill evaluation, affect detection, and similar tasks. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark content includes transcripts or recordings of real clinical interviews, therapy sessions, or counseling dialogues |
| no | The benchmark content does not include real clinical interview or session content |

**Coding guidance**:

- Code yes for benchmarks using verbatim transcripts of therapy sessions, counseling dialogues, structured clinical interviews, or psychiatric assessments conducted with real participants, where the content is an open therapeutic or diagnostic conversation  
- Code yes for research-based clinical interviews where real participants were interviewed by clinicians or trained interviewers in a therapeutic or diagnostic format, even if the interview was conducted specifically for research purposes rather than routine care  
- Code yes when the benchmark is built on top of a real clinical interview corpus, even if the paper reformats or annotates the original transcripts  
- Code no for EHR notes, discharge summaries, or other clinical paperwork — those are captured by data\_clinical\_records  
- Code no for health surveys, dietary recall interviews, epidemiological questionnaires, or other structured health data collection — those are captured by data\_clinical\_records  
- Code no for simulated counseling dialogues generated by LLMs or role-players — those are captured by data\_simulated\_llm\_crowd  
- Code no for expert-authored fictional clinical vignettes — those are captured by data\_synthetic\_expert  
- Code no for counseling forum posts or help-seeking text scraped from online communities — those are captured by data\_crowdsourced\_research  
- The key criterion is that the data is a **record of a real clinical conversation or interview** between real people, not bureaucratic documentation and not simulated or authored content

---

### **data\_social\_media**

**Description**: Whether the benchmark content is derived from major commercial social media platforms such as Twitter/X, Reddit, Facebook, Instagram, TikTok, Weibo, YouTube, or similar large public networks. This field is deliberately restricted to the social media research tradition, which has its own distinct data collection methods (platform APIs, timeline scraping, subreddit corpora) and its own literature. It does NOT capture data from dedicated mental health support forums, online counseling platforms, or web-scraped help-seeking content, which are captured by data\_crowdsourced\_research. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark content includes user-generated content from a major commercial social media platform |
| no | The benchmark content does not include content from a major commercial social media platform |

**Coding guidance**:

- Code yes for benchmarks using content from major commercial social media platforms such as Twitter/X, Reddit, Facebook, Instagram, TikTok, Weibo, YouTube, Sina Weibo, and similar large public networks with platform-level user identity, user timelines or profiles, and algorithmic content distribution  
- Code yes for benchmarks that use social media platform APIs, timeline scraping, or topic-specific subcommunities within a larger social media platform (e.g., mental-health-related subreddits on Reddit, hashtag-based Twitter corpora)  
- Code no for benchmarks using content from dedicated mental health support forums, online counseling platforms, help-seeking communities, or other standalone web communities that exist outside major commercial social media platforms — those are captured by data\_crowdsourced\_research  
- Code no for data from structured online counseling services where users seek professional or semi-professional help — those are captured by data\_crowdsourced\_research  
- Code no for data from clinical telehealth sessions conducted through formal healthcare platforms — those are captured by data\_clinical\_interviews  
- The key distinction: social media is defined by the platform type (a major commercial social network with established research methodology) rather than merely by the fact that content is online or user-generated

---

### **data\_crowdsourced\_research**

**Description**: Whether the benchmark content was collected from crowdsourcing platforms, dedicated mental health forums or support communities, online counseling platforms, help-seeking websites, or through structured participant recruitment. This field captures the broad category of web-collected or participant-contributed content that is not from major commercial social media platforms and not from clinical care settings. It includes both actively solicited content (crowdworker tasks, recruited participants) and passively collected content from standalone web communities dedicated to mental health topics. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark content includes material from crowdsourcing platforms, dedicated mental health forums or support communities, online counseling platforms, help-seeking websites, or structured participant recruitment |
| no | The benchmark content does not include content from any of these sources |

**Coding guidance**:

- Code yes for benchmarks using data from crowdsourcing platforms where workers were recruited to complete tasks (e.g., generating dialogues, writing vignettes, providing self-reports)  
- Code yes for benchmarks using content scraped or collected from dedicated mental health support forums, help-seeking communities, or standalone web communities focused on mental health, even when the collection method is passive scraping rather than active recruitment. These communities exist outside major commercial social media platforms and represent their own research tradition  
- Code yes for benchmarks using data from online counseling platforms, peer-support platforms, or structured help-seeking services where users seek professional or semi-professional help  
- Code yes for benchmarks where researchers recruited participants to generate dialogues, complete surveys, role-play scenarios, or contribute content for the benchmark  
- Code no for content from major commercial social media platforms — that is captured by data\_social\_media  
- Code no for existing clinical records from routine care — that is captured by data\_clinical\_records  
- Code no for real clinical interview or therapy session transcripts — those are captured by data\_clinical\_interviews  
- The key distinction from data\_social\_media is the nature of the platform: commercial social networks with algorithmic distribution go under data\_social\_media, while dedicated mental health forums, support communities, counseling platforms, and crowdsourcing services go here

---

### **data\_synthetic\_expert**

**Description**: Whether the benchmark content includes material authored or generated by human domain experts specifically for the benchmark. This includes fictional case vignettes written by clinicians, expert-authored test questions not derived from existing exams, expert-designed scenarios, or template-based content created under expert supervision. This type of content benefits from expert clinical judgment and can be tailored to specific evaluation needs, but may lack the complexity and messiness of real-world clinical data. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark content includes material authored or generated by human domain experts specifically for the purpose of creating the benchmark |
| no | The benchmark content does not include expert-authored synthetic material |

**Coding guidance**:

- Code yes for benchmarks containing clinical vignettes written by mental health professionals specifically for evaluation purposes  
- Code yes for expert-authored test questions created specifically for the benchmark that are not drawn from existing exam banks  
- Code yes for benchmarks where clinical experts designed specific scenarios or cases to test particular competencies  
- Code no for exam questions drawn from existing official exam banks—those are captured by data\_exam\_educational  
- Code no for content generated by LLMs—that is captured by data\_simulated\_llm\_crowd  
- The key distinction from data\_exam\_educational is that this field captures content created *for* the benchmark rather than drawn from *existing* educational materials

---

### **data\_simulated\_llm\_crowd**

**Description**: Whether the benchmark content includes material generated by large language models, generated by non-expert crowdworkers acting in simulated roles (such as role-playing as patients or counselors without clinical training), or created through automated template-based or rule-based methods. This captures content that was artificially produced without direct domain expert authorship. Such content can be produced at scale and tailored to specific needs, but may lack clinical authenticity and can embed biases from the generating model or the limited clinical knowledge of non-expert role-players. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark content includes material generated by LLMs, non-expert crowdworkers in simulated roles, or automated rule-based and template-based methods |
| no | The benchmark content does not include LLM-generated, crowd-simulated, or automated content |

**Coding guidance**:

- Code yes for benchmarks containing dialogues or content generated by LLMs  
- Code yes for benchmarks where non-expert crowdworkers role-played as patients or counselors without clinical training, producing simulated rather than authentic interactions  
- Code yes for benchmarks that used data augmentation techniques (paraphrasing, back-translation) applied to real data to generate additional content  
- Code yes for template-based or rule-based content generation  
- Code no for content authored by clinical domain experts—that is captured by data\_synthetic\_expert  
- Code no for real data collected from crowdworkers acting in their authentic capacity (such as reporting their own genuine experiences)—that is captured by data\_crowdsourced\_research  
- The key distinction from data\_synthetic\_expert is whether the content creator has domain expertise in mental health

---

## Cluster 5: Dataset Annotation & Ground Truth

These fields describe how the "correct answers" or quality standards were established for the benchmark dataset. They primarily support **Research Question 2: How are benchmarks constructed?** Understanding who determined ground truth and how is critical for interpreting benchmark validity. Each annotation field is a binary indicator of whether a particular type of annotator or ground truth process contributed to establishing the benchmark's reference standard. Multiple annotation fields should be coded yes when a benchmark uses a tiered or multi-method annotation process.

---

### **annotation\_expert**

**Description**: Whether mental health professionals contributed to establishing the ground truth labels, ratings, or correct answers for individual items in this benchmark. Expert annotation provides strong face validity for clinical and psychological tasks but is expensive and may still reflect individual perspectives rather than objective truth. "Mental health professional" is interpreted broadly to include anyone with formal training, credentials, or professional standing in a mental health discipline — not only those with clinical licensure. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | Mental health professionals contributed to establishing ground truth labels for individual benchmark items |
| no | No mental health professionals contributed to ground truth labeling of individual items |

**Coding guidance**:

- Mental health professionals include, but are not limited to: licensed clinicians (psychiatrists, clinical/counseling psychologists, licensed clinical social workers, licensed counselors, psychiatric nurse practitioners); research psychologists and psychiatrists with graduate-level training in a mental health field; academic faculty in psychology, psychiatry, clinical social work, counseling, or related disciplines; certified counselors or therapists with a recognized credential (including international certifications such as China's certified national psychological counselors); and equivalent internationally recognized mental health credentials  
- Code yes only when mental health professionals are explicitly described as establishing ground-truth labels for individual benchmark items. "Establishing ground truth" means determining what the correct answer, correct label, or correct rating *should be* — it is fundamentally different from scoring or evaluating model outputs after the ground truth already exists. Scoring model responses against an existing answer key or rubric does NOT count as annotation  
- Code yes if mental health professionals reviewed or adjudicated labels originally provided by others; in that case, also code the field for the original annotator type as yes  
- Co-authors with mental health backgrounds who participated only in non-annotation roles (designing rubrics, advising on methodology, co-writing the paper, reviewing the manuscript) do NOT count. The mental health professional must be described as doing annotation work on individual items  
- Code no if the paper states that an evaluation rubric or scoring framework was "developed by experts" but does not indicate that those experts reviewed or labeled individual items — designing a rubric is not the same as annotating data  
- Code no for general research assistants, computer science or engineering researchers, and crowdworkers who lack formal mental health training, even if the project is supervised by mental health professionals  
- If the paper mentions "expert annotators" without specifying their training or credentials, attempt to determine from context whether they have mental health expertise. If it remains ambiguous, code no and note the uncertainty

---

### **annotation\_trainee**

**Description**: Whether students or trainees in clinical or health-related programs contributed to establishing the ground truth labels, ratings, or correct answers for this benchmark. Trainees include medical students, psychiatry residents, clinical psychology graduate students, social work students, nursing students, and others enrolled in formal clinical training programs but not yet holding independent licensure. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | Students or trainees in clinical programs contributed to ground truth |
| no | No clinical trainees contributed to ground truth |

**Coding guidance**:

- Code yes if the paper reports that medical students, residents, clinical psychology doctoral students, social work students, or similar trainees provided annotations or labels  
- Code yes if trainees were used as primary annotators even if experts later reviewed their work—in that case, also code annotation\_expert as yes  
- Non-clinical research assistants (such as undergraduate students in a research lab, or graduate students in non-clinical programs like computer science) should not be coded here; they fall under annotation\_crowdsourced. The key criterion is enrollment in a formal clinical training program  
- Code no if the paper describes annotators only in general terms (such as "research assistants" or "graduate students") without specifying clinical training. Do not infer trainee status from the research context; code no and note the ambiguity

---

### **annotation\_crowdsourced**

**Description**: Whether non-expert crowdworkers, professional annotators without clinical background, general research participants, or individuals contributing based on personal lived experience rather than clinical credentials provided the ground truth labels, ratings, or correct answers for this benchmark. This is a broad category that captures all human annotation that is neither expert-licensed nor clinically-in-training. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | Non-expert crowdworkers, professional annotators without clinical background, self-reporting users, or lived experience contributors provided ground truth labels |
| no | No crowdsourced or non-expert annotations contributed to ground truth |

**Coding guidance**:

- Code yes for annotations from crowdsourcing platform workers, professional annotation service employees, or similar non-clinical annotators  
- Code yes for user self-report labels (such as user-disclosed diagnostic status used as ground truth)  
- Code yes for lived experience annotators—individuals contributing based on personal mental health experience rather than clinical credentials  
- Code yes for aggregated user ratings or preferences from non-expert populations  
- If a benchmark uses tiered annotation where non-experts provide initial labels and experts review them, code yes here and also code annotation\_expert as yes

---

### **annotation\_algorithm**

**Description**: Whether ground truth labels were generated or determined by algorithms, rule-based heuristics, LLM-based annotation, or automated processes without direct human judgment for individual items. Algorithmic annotation enables labeling at scale but may introduce systematic biases and generally provides lower validity than human expert annotation, particularly for nuanced clinical judgments. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | Ground truth labels were generated or determined by algorithms, LLMs, rule-based heuristics, or automated processes |
| no | Ground truth was not established through algorithmic or automated methods |

**Coding guidance**:

- Code yes if the final ground truth labels assigned to individual items were determined by an algorithm, LLM, rule-based system, or automated process. The key question is: did an algorithm make the labeling decision, or did it only support a human who made the decision?  
- Code yes if labels were generated by LLMs acting as annotators  
- Code yes for rule-based or heuristic labeling approaches (keyword matching, regular expressions, threshold-based classification)  
- Code yes for "silver standard" labels derived from automated pipelines without human review of individual items  
- Code yes if labels are inherent to the data structure without human annotation (such as behavioral indicators derived from user activity patterns)  
- Code no if algorithms were used only to assist human annotators (such as pre-filtering data for human review) but humans made the final labeling decisions on individual items

---

### **annotation\_exam**

**Description**: Whether the ground truth for the benchmark is derived from official answer keys to professional examinations or standardized clinical assessment instruments with established scoring algorithms. Exam-based ground truth provides the most objectively verifiable correct answers but is limited to knowledge assessment and standardized measures, and may not capture the full complexity of real-world clinical reasoning. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | Ground truth is based on official answer keys from professional exams or scoring algorithms from validated clinical instruments |
| no | Ground truth is not based on exam answer keys or standardized instrument scoring |

**Coding guidance**:

- Code yes for benchmarks where correct answers come from official exam answer keys for board exams, licensing exams, or similar professional certifications  
- Code yes for benchmarks where ground truth is determined by validated clinical instruments with standardized scoring algorithms (symptom scale cutoff scores, structured diagnostic interview results, validated severity categories)  
- Code yes for benchmarks derived from clinical practice guidelines where guideline recommendations serve as the answer key  
- Code no for expert-authored questions where the experts themselves determined the correct answers through their own clinical judgment—that is captured by annotation\_expert  
- The key distinction is that the answer key exists independently of the benchmark annotation process—it comes from an established, externally validated source

---

### **multiple\_annotators**

**Description**: Whether the paper reports an inter-rater reliability (IRR) statistic for human annotation of the benchmark items. This is a strict quality indicator: the benchmark must involve multiple human annotators whose agreement is quantitatively measured and reported. Reporting an IRR statistic is what distinguishes projects that treated inter-annotator agreement as a measurable outcome from projects that simply had multiple people touch the data at different phases. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The paper reports an inter-rater reliability statistic for human annotation of benchmark items |
| no | The paper does not report an IRR statistic, or ground truth was established without independent human annotation |

**Coding guidance**:

- Code yes whenever the paper reports any inter-rater reliability metric for human annotation: Cohen's kappa, Fleiss' kappa, Krippendorff's alpha, percent agreement, intraclass correlation coefficient (ICC), or equivalent. Reporting such a statistic is itself sufficient evidence that multiple annotators independently labeled overlapping items — these statistics cannot be calculated otherwise  
- Code yes even if the paper does not explicitly describe the annotation workflow as "independent," as long as an IRR statistic is reported  
- Code no if the paper describes multiple annotators working on the data but does not report any IRR statistic. Simply stating that "multiple annotators were used," that annotators reached consensus, or that a second reviewer checked labels is not sufficient — there must be a quantitative reliability measure  
- Code no if multiple annotators worked at different stages of a pipeline (e.g., one annotates, another reviews) without an IRR statistic computed on overlapping annotations  
- Code no if multiple annotators labeled disjoint subsets of items with no overlap  
- Code no if ground truth comes from exam answer keys, algorithmic labels, or self-report — these do not involve multiple human annotators  
- Code no if the paper does not describe the annotation process in enough detail to determine whether an IRR statistic was reported

---

### **annotator\_demographics\_reported**

**Description**: Whether the paper reports demographic characteristics of the people who annotated, labeled, or rated the benchmark data. Annotator demographics are important because annotator background, identity, and cultural context can influence labeling decisions, particularly for subjective or culturally sensitive mental health content. Reporting annotator demographics supports transparency and helps users of the benchmark assess potential annotator-related biases. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The paper reports demographic information about the annotators beyond their professional role |
| no | The paper does not report annotator demographics beyond professional role, or annotation was fully automated with no human annotators |

**Coding guidance**:

- Code yes if demographic characteristics such as age, gender, race or ethnicity, geographic location, or years of professional experience are reported for the annotator group  
- Code yes if annotator professional credentials are described with demographic detail beyond category labels (such as reporting the number of years of experience, specialty area, or institutional affiliation of individual annotators)  
- Code no if the paper only describes annotator type categorically (such as stating "expert annotators" or "crowdworkers") without further demographic detail  
- Code no if annotation was fully algorithmic or based on exam keys with no human annotators involved  
- This field captures annotator demographics specifically; demographics of the people represented in the dataset content are captured separately by dataset\_demographics\_reported in Cluster 8

---

## Cluster 6: Model Evaluation Methods

These fields describe how AI models are tested and scored using this benchmark. They are the primary fields for answering **Research Question 3: How is performance evaluated?** This cluster is about how *models* are evaluated against the benchmark, which is distinct from how the benchmark's ground truth was established (covered in Cluster 5).

---

### **evaluation\_method**

**Description**: Whether model performance on this benchmark is determined by automatic scoring against a reference standard, or by having models produce open-ended outputs that require additional scoring steps by human raters or LLM judges. This is the most fundamental distinction in how benchmarks evaluate model performance. Automatic benchmarks compare model outputs directly to answer keys, expert-labeled datasets, or reference texts using computational metrics, and scoring is fully reproducible without subjective judgment. Rated-output benchmarks prompt models to generate open-ended responses that must then be evaluated for quality, appropriateness, or correctness by human reviewers or LLM judge pipelines, introducing an additional evaluation layer with its own reliability and validity considerations. **Data type**: Categorical (single value)

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| automatic | Model outputs are scored directly against an answer key, expert-labeled reference dataset, or reference text using computational metrics without requiring human or LLM judgment on individual outputs |
| rated\_output | Models produce open-ended responses that require additional scoring by human raters, LLM judges, or both, because there is no single automatically verifiable correct answer |

**Coding guidance**:

- Code automatic for benchmarks where the model selects from predefined options, produces a classification label, predicts a score that is compared to a reference score, or generates text that is scored against reference text using computational overlap or similarity metrics—any benchmark where the full scoring pipeline runs computationally without subjective judgment on individual outputs  
- Code automatic for benchmarks where models predict symptom severity scores that are evaluated against clinical instrument scores using regression metrics, or where models classify text and are evaluated using classification metrics against expert labels  
- Code rated\_output for benchmarks where models generate counseling responses, clinical explanations, safety responses, or other open-ended text that is then evaluated by human experts, crowdworkers, or LLM judges on dimensions such as quality, empathy, clinical accuracy, safety, or helpfulness  
- Code rated\_output for benchmarks using Likert-scale human ratings, pairwise preference judgments, rubric-based expert scoring, or LLM-as-judge frameworks applied to model-generated outputs  
- If a benchmark uses both approaches for different tasks, code based on the **primary** evaluation method—the one the benchmark creators emphasize or that applies to the majority of tasks. Note the secondary method in comments  
- Text overlap and similarity metrics (such as metrics that compare generated text to reference text using n-gram overlap or embedding similarity) are automatic metrics—they do not require subjective judgment on individual outputs, so benchmarks using only these metrics should be coded automatic  
- The key decision question is: after the model produces its output, does someone or something (human or LLM) need to read and subjectively judge that specific output, or is scoring purely computational?

---

### **llm\_as\_judge\_flag**

**Description**: Whether a large language model is used to evaluate or score outputs from models being tested on this benchmark. This is flagged separately from evaluation\_method because LLM-as-judge is a rapidly growing evaluation paradigm with important methodological implications, including potential bias toward outputs that resemble the judge model's own style, sensitivity to prompt engineering, and open questions about validity for clinical judgment tasks. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | A generative LLM is used as an evaluator for scoring model outputs as part of the benchmark's reported evaluation protocol |
| no | No generative LLM is used in the evaluation pipeline for scoring model outputs |

**Coding guidance**:

- Code yes if any LLM-based evaluation is part of the reported benchmark results, including any framework where a generative LLM reads model outputs and produces evaluation scores or quality judgments  
- Code yes if an LLM is used to generate evaluation scores, rankings, or quality judgments about model outputs  
- Using language model embeddings for computing text similarity metrics does **not** count as LLM-as-judge—code no unless a generative LLM makes explicit judgments about output quality by reading and evaluating outputs  
- If the benchmark paper tested LLM-as-judge as a methodological comparison or secondary analysis but it is not part of the standard evaluation protocol, code no  
- This field should be logically consistent with evaluation\_method: if llm\_as\_judge\_flag is yes, evaluation\_method should typically be rated\_output, since LLM judgment is a form of subjective output rating

---

### **human\_baseline\_available**

**Description**: Whether humans performed the same task or test that models are evaluated on, using the same items and the same scoring protocol, so that human and model performance can be directly compared. Human baselines provide a reference point for interpreting model scores and for understanding whether the benchmark tasks are well-calibrated. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | Humans completed the same evaluation task that models are given, on the same items, scored with the same protocol, and their performance is reported |
| no | No comparable human performance baseline is reported |

**Coding guidance**:

- Code yes only if humans took the same test or performed the same task in the same way it is administered to models, using the same items and the same scoring protocol, and their performance is quantified  
- Code no for inter-annotator agreement on labels used to establish ground truth — this is not a human baseline because the humans were not taking the test, they were creating the answer key  
- Code no for expert validation of a subset of data during dataset construction — this is a quality check, not a human baseline  
- Code no for "expert" or "human" raters who scored or rated model outputs — those humans were *evaluating the models*, not *taking the test themselves*. A human baseline requires humans answering the same questions or completing the same tasks that models are given  
- Code no if humans were involved in the data creation pipeline but not in taking the benchmark as a test  
- Code no if the paper mentions "human-level performance" conceptually but does not empirically measure it on this specific benchmark  
- Code no if a human baseline is reported for a different version or subset of the benchmark than the one being coded

---

## Cluster 7: Access & Resources

These fields describe how someone could access or use this benchmark.

---

### **availability\_level**

**Description**: The degree to which the benchmark materials are openly accessible to researchers. Accessibility directly affects reproducibility, independent validation, and the ability to conduct fair cross-benchmark comparisons. **Data type**: Categorical (single value)

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| fully\_open | Data and evaluation code are publicly available without restrictions; anyone can download and use them without an approval process |
| documented\_restricted | The paper provides detailed documentation of the benchmark, but data or code requires an application, approval, data use agreement, or institutional access |
| report\_only | The paper describes results and methodology but benchmark materials are not available to others; insufficient materials are provided to replicate the evaluation |

**Coding guidance**:

- "Benchmark materials" refers to whatever artifacts are needed to run the benchmark: test items and answer keys for a test, data and labels for a dataset, or both when the benchmark functions as both  
- Code fully\_open if the benchmark materials themselves are downloadable from a public repository without an approval process. The paper must indicate that the test items, dataset, or both are available, not just that there is a code repository  
- Code documented\_restricted if the paper provides enough detail to understand the benchmark, but access requires a data use agreement, ethics board approval, institutional membership, application review, or direct contact with the authors  
- Code documented\_restricted as the **default when a GitHub or similar link is provided but it is unclear whether the actual benchmark materials are in the repository** (as opposed to only code, scripts, or documentation). Unless the paper explicitly states the test items or dataset are openly available, do not assume a GitHub link implies fully\_open access  
- Code report\_only if the benchmark exists only in the context of reported results and cannot be independently accessed or evaluated  
- If the data or test items are open but evaluation code is not provided, still code as fully\_open if the materials alone are sufficient to run the benchmark  
- **Composite benchmarks built on restricted sources**: If the benchmark is constructed from one or more upstream sources such as a restricted clinical dataset, a government health survey with data use agreement requirements, or a proprietary exam bank, code the availability\_level based on the **strictest tier** of any source required to reproduce the benchmark. A benchmark that bundles a public derivative but still requires the user to obtain restricted upstream materials should be coded documented\_restricted (or report\_only if the upstream source is not obtainable)  
- **Benchmarks that are transformations of public data without the transformation released**: If the benchmark is a processed, filtered, or restructured version of a public upstream source but the paper does not release the processed version, code report\_only. The paper describes a benchmark that only the authors can actually run; reproduction requires re-implementing the transformation from scratch  
- **Evaluation frameworks without a separately released artifact**: If the "benchmark" is an evaluation methodology (a rubric, scoring protocol, set of criteria, or assessment procedure) embedded in the paper without a separately downloadable artifact, code documented\_restricted when the paper contains enough detail for another researcher to re-implement the framework, and report\_only when it does not  
- When the benchmark has multiple components at different access levels, code based on the most restrictive component necessary for evaluation

---

## Cluster 8: Data Ethics & Privacy

These fields capture information about ethical review and demographic transparency in the benchmark data.

---

### **ethics\_approved**

**Description**: Whether the benchmark received approval, exemption, or waiver from an institutional ethics board (IRB, ERB, REC, or equivalent). This field requires an explicit statement that an ethics body reviewed the work. Consent processes, references to "institutional guidelines," or general ethics discussions alone do not satisfy this field — there must be an explicit ethics board statement. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The paper explicitly states that an IRB, ERB, REC, or equivalent ethics board approved, exempted, or waived the study |
| no | The paper does not explicitly state ethics board review, regardless of other ethics-related statements |

**Coding guidance**:

- Code yes only when the paper contains an explicit statement about an ethics board, IRB, ERB, REC, ethics committee, or equivalent body reviewing the work. Look for language like "approved by [name] IRB," "received ethics approval from," "exempted by the ethics committee," or similar  
- Code yes for full approval, exemption, or waiver — all indicate that an ethics body formally reviewed the project  
- Code no if the paper only describes a consent process or de-identification practices without an explicit ethics board statement. Participant consent is a separate concept from ethics board review  
- Code no if the paper references "institutional ethical guidelines," "ethical considerations," or "ethics and privacy statements" without naming an actual ethics review body  
- Code no if the paper is silent on ethics board review, even if the benchmark uses materials that might plausibly not require review  
- Code no if the paper discusses privacy safeguards or confidentiality protections but does not mention a formal ethics review body

---

### **dataset\_demographics\_reported**

**Description**: Whether the paper reports demographic characteristics of the people **represented in** the benchmark dataset content — that is, the subjects whose data forms the benchmark (patients in clinical records, users whose social media posts were collected, participants who generated content). This is strictly separate from demographics of the annotators who labeled the data, which is captured by annotator\_demographics\_reported. Reporting dataset subject demographics is important for understanding the benchmark's representativeness and potential demographic biases in the evaluation data. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The paper reports demographic information for the individuals whose data is represented in the benchmark |
| no | The paper does not report demographics for the individuals represented in the benchmark, or the data does not represent identifiable individuals |

**Coding guidance**:

- This field is **only** about the people whose content forms the benchmark data (the subjects). Demographics of annotators, raters, or evaluators do NOT count here — those are captured by annotator\_demographics\_reported. If a paper reports demographics only for annotators, code this field as no  
- Code yes if the paper reports **any** demographic breakdown of the subjects represented in the data, at any level of aggregation. This includes summary statistics (such as mean age, gender proportions, or racial/ethnic composition), sample descriptions (such as "participants were college students aged 18-25"), or individual-level demographic variables included in the dataset  
- Code yes for clinical datasets that report patient demographics, even if only basic characteristics like age and gender  
- Code yes for social media datasets that report inferred or self-reported user demographics  
- Code yes if the benchmark incorporates demographic variables as features only when the paper also reports summary statistics about those demographics — incorporating demographic fields into the data structure is not the same as reporting what values those fields contain  
- Code yes if demographic information is reported in a table, in the text of the methods or results section, or in supplementary materials  
- Code no for benchmarks composed entirely of exam questions, textbook content, or synthetic vignettes where no real individuals are represented and therefore no demographics apply  
- Code no if the paper describes the data source in general terms (such as "posts from an online mental health forum") without providing any demographic statistics about the users  
- Code no if demographic questions were *collected* but the paper does not actually *report* the resulting demographic breakdown

---

## Cluster 9: Benchmark Design Features

These fields capture specific design choices that affect how the benchmark should be interpreted and used, particularly regarding robustness against data contamination, evaluation infrastructure, and stress-testing.

---

### **hidden\_test\_set**

**Description**: Whether a portion of the benchmark test set is kept private or hidden and not publicly released. Hidden test sets are an important mechanism for preventing data contamination—the problem where model training data inadvertently includes benchmark test items, leading to inflated performance scores. This is an increasingly critical concern as LLMs are trained on massive web-scraped corpora that may include previously published benchmark data. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | A hidden or private test set exists that is not publicly released, or test results are only available through a submission-based evaluation system |
| no | All test data is publicly available, or the paper does not indicate the existence of a hidden test set |

**Coding guidance**:

- Code yes if benchmark creators maintain a private test set for official evaluation, whether accessed through a leaderboard submission system or through direct submission to the creators  
- Code yes if the paper mentions a held-out test set, private evaluation server, blind evaluation, or similar language indicating that some test data is not publicly accessible  
- Code no if all benchmark data, including test splits, is publicly downloadable  
- Code no if the paper does not mention a hidden test set—do not assume one exists based on inference

---

### **public\_leaderboard\_exists**

**Description**: Whether a public leaderboard or evaluation server exists for this benchmark where researchers can submit model results and compare performance against other submissions. Public leaderboards promote standardized evaluation and transparency, but can also incentivize narrow optimization toward benchmark-specific characteristics rather than genuine capability improvement. The existence of a leaderboard also indicates a higher level of benchmark infrastructure and community adoption. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | A public leaderboard or evaluation server exists where researchers can submit results and view comparative model performance |
| no | No public leaderboard or evaluation server exists for this benchmark |

**Coding guidance**:

- Code yes if the benchmark has a publicly accessible leaderboard website, evaluation server, or results comparison page  
- Code yes if the benchmark is hosted on a platform with an active leaderboard for this specific benchmark  
- Code yes for shared task benchmarks with official published result rankings  
- Code no if the paper only reports results from the original study without an ongoing mechanism for others to submit and compare results  
- Code no if a leaderboard once existed but is no longer active or accessible, unless there is evidence it was active during the benchmark's primary use period

---

### **adversarial\_reported**

**Description**: Whether the benchmark documentation reports that the benchmark explicitly includes challenging edge cases, adversarial examples, or stress-test scenarios designed to probe model limitations. This field captures whether adversarial or edge case content is **described** in the benchmark documentation, regardless of the proportion of such content. This phrasing focuses on what is reported rather than what objectively exists, which avoids the ambiguity of trying to determine adversarial content when it is not described by the creators. Adversarial testing is increasingly recognized as essential for safety-critical applications like mental health, where model failures in edge cases can have serious consequences. **Data type**: Binary

**Allowable values**:

| Value | Definition |
| :---- | :---- |
| yes | The benchmark documentation reports that adversarial, edge case, or stress-test content is explicitly included in the benchmark design |
| no | The benchmark documentation does not report the inclusion of adversarial or edge case content |

**Coding guidance**:

- Code yes if the paper describes any of the following: jailbreak attempts, adversarial prompts, ambiguous cases designed to be intentionally difficult, rare conditions included to test model limits, culturally sensitive scenarios designed as edge cases, crisis edge cases, deliberate stress-testing, or red-teaming content  
- Code yes if the benchmark is specifically designed as an adversarial evaluation or robustness test  
- Code no if the paper does not describe any deliberately adversarial or edge case content, even if the benchmark happens to include naturally difficult items  
- Code no for benchmarks with naturally complex cases (such as unusual clinical presentations) unless the paper explicitly frames these as deliberate adversarial or stress-test inclusions  
- This field is about what is **reported** in the documentation, not about whether adversarial cases objectively exist in the data

---

## Notes for Coders

### **General coding principles**

1. **Code from the paper**: Base all coding decisions on what is explicitly stated or clearly inferable from the primary publication and any supplementary materials provided. Do not rely on external knowledge about the benchmark, its creators, or its use in other studies.  
2. **Binary field defaults**: Most fields in this dictionary are binary (yes/no). When the paper does not provide enough information to make a confident determination, default to no. This is the conservative choice and avoids overcounting features that may not be present. Document uncertainty in a notes field.  
3. **Multiple binaries within a cluster**: Multiple binary fields within the same cluster can and should be coded yes simultaneously whlicen appropriate. Benchmarks frequently span multiple content domains, use multiple data sources, involve multiple annotator types, and present items in multiple formats.  
4. **Missing information**: When a paper does not provide enough information to determine a coding, default to no for binary fields and note the uncertainty. For categorical fields with defined options, choose the option that best fits the available information. For free-text and numeric fields, record what is known and flag gaps.  
5. **Discrepancies between sources**: If the paper and an associated repository disagree on a factual matter, prioritize the more detailed or specific source and note the discrepancy.  
6. **Evolving benchmarks**: Code the benchmark as of the version described in the primary paper. Note if the paper describes or references substantial updates.

### **Conceptual chain for Clusters 4-6**

When coding these clusters, think through this sequence, as each step informs the next:

1. **Where did the content come from?** → data provenance binaries (Cluster 4\)  
2. **Who determined what counts as correct?** → annotation binaries (Cluster 5\)  
3. **Were multiple independent perspectives used in that determination?** → multiple\_annotators (Cluster 5\)  
4. **How are models ultimately scored?** → evaluation\_method (Cluster 6\)

### **Quality checks**

Before finalizing each entry, verify:

- [ ] All binary fields have explicit yes or no values with no blanks  
- [ ] Categorical fields have exactly one value selected from the allowable options  
- [ ] Numeric fields contain integers where specified  
- [ ] is\_test and is\_dataset are each coded as yes or no (both can be yes)  
- [ ] evaluation\_method is logically consistent with llm\_as\_judge\_flag (if llm\_as\_judge\_flag is yes, evaluation\_method should typically be rated\_output)  
- [ ] Multiple content fields in Cluster 2 have been considered independently—benchmarks often cover multiple competency domains  
- [ ] Data provenance fields in Cluster 4 have been considered independently—benchmarks often draw from multiple source types  
- [ ] Annotation fields in Cluster 5 have been considered independently—benchmarks may use tiered or multi-method annotation  
- [ ] Any uncertainties or ambiguities are documented in notes


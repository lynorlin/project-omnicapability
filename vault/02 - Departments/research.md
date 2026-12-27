---
department_id: research
title: "Research and Education"
target_tools: 2500
registered_tools: 55
verified_tools: 55
tags: [department, research]
---

# Research and Education (`research`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,500
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/research`

## Taxonomy Subcategories & Families

### Citations, Bibliography & Claim Verification (`citations_literature` — Target: 1,000)
Families: `bibtex_parser`, `citation_formatter`, `doi_validator`, `claim_evidence_link`, `contradiction_scan`

### Study Guides, Flashcards & Curricula (`learning_pedagogy` — Target: 1,000)
Families: `flashcard_sm2`, `quiz_generator`, `concept_dependency_map`, `curriculum_sequencer`

### Knowledge Graphs & Summarization (`knowledge_synthesis` — Target: 500)
Families: `entity_cooccurrence`, `extractive_summary`, `glossary_builder`

## Implemented Capabilities

- **`research.citation.apa_reference_format`** (VERIFIED, `local_free`) — APA 7th Edition Bibliographic Citation Formatter: Format structured paper metadata (authors, year, title, venue, doi) into canonical APA 7th citation strings.
- **`research.citation.bibtex_dedup_merge`** (VERIFIED, `local_free`) — BibTeX Citation Record Deduplicator & Merger: Deduplicate multiple BibTeX entries sharing identical normalized titles or DOIs cleanly.
- **`research.citation.id_extract`** (VERIFIED, `local_free`) — DOI, arXiv & PMID Identifier Extractor: Extract and normalize canonical DOIs, arXiv IDs, and PubMed IDs from academic text.
- **`research.citation.journal_volume_page_parse`** (VERIFIED, `local_free`) — Academic Journal Volume, Issue & Page-Range Extractor: Parse structured volume, issue, start page, end page, and page extent from citation strings like '14(2): 105-128'.
- **`research.citation.ris_export_format`** (VERIFIED, `local_free`) — RIS Reference Manager Record Serializer: Format paper metadata dictionaries into standard tagged RIS (.ris) bibliographic import records.
- **`research.citations.apa_mla_format`** (VERIFIED, `local_free`) — APA 7th / MLA 9th Academic Citation Formatter: Format structured bibliographic metadata (authors, year, title, venue, doi) into APA 7th or MLA 9th citations.
- **`research.citations.bibtex_parse`** (VERIFIED, `local_free`) — BibTeX Entry Parser: Parse BibTeX bibliography entries into structured metadata records (type, key, author, title, year).
- **`research.citations.claim_verify_map`** (VERIFIED, `local_free`) — Claim-to-Evidence Provenance Matcher: Score candidate evidence passages against a factual claim using token overlap and identify top supporting citations.
- **`research.citations.doi_validate`** (VERIFIED, `local_free`) — DOI Syntax Validator & Parser: Validate Digital Object Identifier (DOI) syntax and extract registrant prefix and suffix.
- **`research.citations.ris_to_bibtex_convert`** (VERIFIED, `local_free`) — RIS Reference File to BibTeX Entry Transcoder: Parse RIS bibliography text (TY/TI/AU/PY/DO tags) cleanly into standard BibTeX @article entries.
- **`research.citations_literature.apa_in_text_cite_format`** (VERIFIED, `local_free`) — APA 7th Edition Author-Year In-Text Citation Formatter: Format 1, 2, or 3+ authors into compliant APA 7th parenthetical and narrative citations.
- **`research.citations_literature.arxiv_id_parse_normalize`** (VERIFIED, `local_free`) — arXiv Identifier Validator, Date Decoder & Canonical Abs URL: Validate modern (YYMM.NNNNN[vN]) and legacy (archive/YYMMNNN) arXiv IDs and return canonical HTTPS URL.
- **`research.citations_literature.bibtex_author_initials_norm`** (VERIFIED, `local_free`) — BibTeX Multi-Author String to 'Surname, Initials.' Normalizer: Split BibTeX 'and'-delimited author strings handling both 'First Last' and 'Last, First' formats into canonical initials.
- **`research.citations_literature.bibtex_required_fields_lint`** (VERIFIED, `local_free`) — BibTeX @article/@inproceedings/@book Required-Field Auditor: Audit parsed BibTeX entry metadata verifying standard required fields (title/author/year + journal|booktitle|publisher).
- **`research.citations_literature.doi_prefix_url_normalize`** (VERIFIED, `local_free`) — DOI URI Prefix Normalizer & Registrant Syntax Verifier: Validate DOI handle prefixes (10.<registrant>/suffix) and canonicalize bare/dx.doi.org URLs to https://doi.org/.
- **`research.citations_literature.isbn_ten_thirteen_validate`** (VERIFIED, `local_free`) — ISBN-10 & ISBN-13 Checksum Validator & Converter: Validate ISBN-10 (mod 11) and ISBN-13 (mod 10) bibliographic identifiers and convert valid ISBN-10 to ISBN-13.
- **`research.citations_literature.orcid_checksum_validate`** (VERIFIED, `local_free`) — ORCID ISO 7064 Mod 11-2 Researcher Identifier Validator: Validate 16-character ORCID academic author IDs using the official ISO/IEC 7064 Mod 11-2 checksum digit algorithm.
- **`research.citations_literature.preprint_version_timeline`** (VERIFIED, `local_free`) — Preprint-to-Peer-Reviewed Version Provenance Timeline Sorter: Order paper version snapshots chronologically and flag whether peer-reviewed journal publication succeeded preprint.
- **`research.education.bloom_classify`** (VERIFIED, `local_free`) — Bloom's Taxonomy Learning Objective Classifier: Classify educational prompts or rubric objectives across the 6 cognitive levels of Bloom's Taxonomy.
- **`research.education.rubric_weighted_score`** (VERIFIED, `local_free`) — Academic Grading Rubric Weighted Percentage Calculator: Compute normalized weighted percentage grade and letter tier across multi-criterion assessment rubrics.
- **`research.evidence.claim_overlap`** (VERIFIED, `local_free`) — Cross-Source Claim Polarity & Contradiction Scorer: Measure lexical concept overlap vs negation polarity divergence between two research claim statements.
- **`research.evidence.sample_attrition_rate`** (VERIFIED, `local_free`) — Longitudinal Study Attrition & Differential Dropout Auditor: Measure overall and per-arm longitudinal dropout rates and flag differential attrition bias (>10pp gap).
- **`research.knowledge.concept_cooccurrence_graph`** (VERIFIED, `local_free`) — Abstract Sentence Concept Co-Occurrence Graph Builder: Construct weighted concept co-occurrence edges across sentences from academic abstracts.
- **`research.knowledge.entity_cooccurrence`** (VERIFIED, `local_free`) — Sentence-Level Concept Co-occurrence Graph: Build an undirected weighted co-occurrence graph across sentences for a target list of concepts.
- **`research.knowledge.glossary_extract`** (VERIFIED, `local_free`) — Acronym & Definition Glossary Extractor: Extract parenthetical acronyms 'Full Phrase (ACR)' from technical documents into a sorted glossary.
- **`research.knowledge.tf_idf_cosine_pairs`** (VERIFIED, `local_free`) — Pairwise Abstract TF-IDF Document Similarity Matrix: Vectorize research abstracts with smooth IDF weights and return pairwise cosine similarity matrix & top matching pair.
- **`research.knowledge_synthesis.bm25_passage_rank`** (VERIFIED, `local_free`) — Okapi BM25 Local Corpus Passage Relevance Ranker: Score and rank research passages against query keywords using exact Okapi BM25 (k1=1.5, b=0.75).
- **`research.knowledge_synthesis.fixed_effect_meta_analysis`** (VERIFIED, `local_free`) — Inverse-Variance Fixed-Effect Meta-Analysis & I^2 Heterogeneity: Compute inverse-variance pooled effect size, 95% CI, Cochran's Q, and I-squared heterogeneity percentage.
- **`research.knowledge_synthesis.fleiss_kappa_multirater`** (VERIFIED, `local_free`) — Multi-Rater Fleiss' Kappa Nominal Inter-Annotator Agreement: Compute Fleiss' Kappa agreement coefficient across N subjects rated independently by K raters into C categories.
- **`research.knowledge_synthesis.jaccard_keyword_cluster`** (VERIFIED, `local_free`) — Single-Linkage Jaccard Keyword Topic Paper Clusterer: Group research records into connected topic clusters whenever keyword Jaccard similarity >= min_similarity.
- **`research.knowledge_synthesis.publication_bias_egger_slope`** (VERIFIED, `local_free`) — Meta-Analysis Egger Funnel-Plot Asymmetry Regression Intercept: Fit Egger weighted linear regression of standardized effect (y/SE) against precision (1/SE) testing small-study bias.
- **`research.learning.curriculum_topo_order`** (VERIFIED, `local_free`) — Curriculum Prerequisite Topological Sequencer: Sequence learning modules into valid study levels respecting prerequisite dependencies and flagging cycles.
- **`research.learning.distractor_discrimination`** (VERIFIED, `local_free`) — Assessment Question Item Difficulty & Distractor Auditor: Compute psychometric p-value difficulty index and flag non-functioning zero-selection quiz distractors.
- **`research.learning.f1_rubric_precision_recall`** (VERIFIED, `local_free`) — Exact Label-Set Micro/Macro Precision, Recall & F1 Grader: Compute exact set-based micro Precision, Recall, F1, and Jaccard overlap between predicted tags and gold answers.
- **`research.learning.leitner_box_advance`** (VERIFIED, `local_free`) — Leitner Spaced-Repetition Box Promotion Simulator: Compute updated Leitner card box level (1-5) and day interval from a recall outcome sequence.
- **`research.learning.quiz_from_facts`** (VERIFIED, `local_free`) — Deterministic Concept Flashcard & Quiz Builder: Generate multiple-choice review questions with plausible distractors from concept-definition pairs.
- **`research.learning.sm2_schedule`** (VERIFIED, `local_free`) — SuperMemo SM-2 Spaced Repetition Scheduler: Compute next review interval, repetition count, and updated easiness factor using the SM-2 algorithm.
- **`research.learning_pedagogy.bloom_verb_taxonomy_tag`** (VERIFIED, `local_free`) — Bloom's Revised Cognitive Taxonomy Objective Classifier: Classify learning objective statements across Bloom's six cognitive tiers (Remember -> Create) via action-verb matching.
- **`research.learning_pedagogy.cloze_flashcard_blank_gen`** (VERIFIED, `local_free`) — Highlighted ==Answer== Markdown Cloze Flashcard Generator: Convert study notes containing ==term== highlights into active-recall cloze prompt/answer flashcard pairs.
- **`research.learning_pedagogy.concept_prereq_readiness`** (VERIFIED, `local_free`) — Curriculum Concept Prerequisite Graph & Readiness Selector: Identify next learnable concepts whose prerequisites are all mastered from a prerequisite map.
- **`research.learning_pedagogy.cronbach_alpha_reliability`** (VERIFIED, `local_free`) — Psychometric Survey Cronbach's Alpha Internal Consistency: Compute Cronbach's alpha reliability across respondents x assessment items matrix cleanly via NumPy.
- **`research.learning_pedagogy.flesch_grade_vocabulary_gap`** (VERIFIED, `local_free`) — Academic Passage Long-Word Glossary Candidate Extractor: Identify technical/polysyllabic terms >= 9 chars outside common stopwords needing learner glossary definitions.
- **`research.learning_pedagogy.sm2_interval_step_batch`** (VERIFIED, `local_free`) — SuperMemo SM-2 Batch Spaced-Repetition Scheduler: Compute next review intervals (days) and updated ease factors across multiple flashcard quality scores (0-5).
- **`research.literature.contradiction_numeric`** (VERIFIED, `local_free`) — Numeric Fact Contradiction Detector: Detect conflicting numeric claims for the same subject/metric across sourced findings beyond a relative tolerance.
- **`research.review.prisma_count`** (VERIFIED, `local_free`) — PRISMA Systematic Review Flow Counter: Compute PRISMA screening attrition percentages from database identification through final synthesis inclusion.
- **`research.review.synthesis_matrix`** (VERIFIED, `local_free`) — Literature Comparison Matrix Builder: Pivot structured paper summaries across study attributes and compute method prevalence statistics.
- **`research.stats.bonferroni_adjust`** (VERIFIED, `local_free`) — Bonferroni & Holm Multiple-Testing P-Value Adjuster: Control family-wise error rate across multiple hypothesis tests using Bonferroni and Holm-Bonferroni corrections.
- **`research.stats.chi2_contingency_table`** (VERIFIED, `local_free`) — Pearson Chi-Square Contingency & Cramer's V Effect Size: Compute Chi-Square independence statistic, p-value, degrees of freedom, and Cramer's V via SciPy.
- **`research.stats.cohens_d_effect`** (VERIFIED, `local_free`) — Cohen's d Effect Size Calculator: Compute Cohen's d standardized mean difference, pooled standard deviation, and magnitude tier for two experimental groups.
- **`research.stats.cohens_kappa`** (VERIFIED, `local_free`) — Cohen's Kappa Inter-Rater Agreement Calculator: Compute observed agreement and Cohen's kappa statistic between two independent annotators.
- **`research.stats.effect_size_hedges_g`** (VERIFIED, `local_free`) — Cohen's d & Small-Sample Hedges' g Effect Size Calculator: Compute pooled standard deviation, Cohen's d, and bias-corrected Hedges' g effect sizes between control and treatment groups.
- **`research.stats.odds_ratio_2x2_ci`** (VERIFIED, `local_free`) — 2x2 Epidemiological Odds Ratio, Relative Risk & Woolf 95% CI: Compute exact 2x2 table Odds Ratio, Relative Risk, and Woolf log-scale 95% confidence interval cleanly.
- **`research.stats.power_sample_size`** (VERIFIED, `local_free`) — Statistical Power Two-Sample Sample Size Estimator: Estimate required participants per arm for balanced two-group study given effect size d, alpha, and target power.
- **`research.stats.rank_biserial_u_effect`** (VERIFIED, `local_free`) — Mann-Whitney Rank-Biserial Effect Size Estimator: Compute exact Mann-Whitney U statistic, p-value, and non-parametric rank-biserial correlation effect size r.
- **`research.summary.extractive_tfidf`** (VERIFIED, `local_free`) — Extractive TF-IDF Text Summarizer: Select the top-K most informative sentences from a document using TF-IDF sentence scoring.

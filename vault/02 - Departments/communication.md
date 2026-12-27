---
department_id: communication
title: "Communication and Accessibility"
target_tools: 1000
registered_tools: 55
verified_tools: 55
tags: [department, communication]
---

# Communication and Accessibility (`communication`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 1,000
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/communication`

## Taxonomy Subcategories & Families

### Readability, Simplification & Language Stats (`readability_clarity` — Target: 500)
Families: `flesch_kincaid`, `language_script_detect`, `jargon_audit`, `plain_language_score`

### Accessible Markup, Captions & Alt Checks (`accessibility_structure` — Target: 500)
Families: `html_a11y_landmarks`, `caption_readability`, `keyboard_tabindex_audit`, `heading_hierarchy`

## Implemented Capabilities

- **`communication.a11y.alt_text_lint`** (VERIFIED, `local_free`) — Image Alt-Text Quality Auditor: Audit image alt texts for redundant 'image of'/'picture of' prefixes, raw filenames, and excessive length (>125 chars).
- **`communication.a11y.apca_contrast`** (VERIFIED, `local_free`) — APCA (WCAG 3 Draft) Perceptual Contrast Scorer: Compute polarity-aware APCA lightness contrast (Lc) between foreground text and background HEX colors.
- **`communication.a11y.aria_role_validate`** (VERIFIED, `local_free`) — WAI-ARIA Role & Required Attribute Validator: Validate HTML element ARIA role names and required attributes (e.g. checkbox->aria-checked, slider->aria-valuenow).
- **`communication.a11y.focus_order_lint`** (VERIFIED, `local_free`) — HTML Interactive Control & Focus Order Auditor: Audit HTML buttons, links, and form inputs for missing accessible text/labels and positive tabindex traps.
- **`communication.a11y.form_label_association`** (VERIFIED, `local_free`) — HTML Form Control Accessible Label (WCAG 1.3.1 / 3.3.2) Auditor: Check HTML <input>, <select>, and <textarea> controls for explicit <label for=id> bindings or aria-label.
- **`communication.a11y.heading_outline_check`** (VERIFIED, `local_free`) — Document Heading Outline Hierarchy Validator: Verify that a document's heading levels (1..6) start at H1, avoid multiple H1s, and never skip levels.
- **`communication.a11y.keyboard_tabindex_audit`** (VERIFIED, `local_free`) — Keyboard Focus & Tabindex Accessibility Auditor: Detect positive tabindex (>0) anti-patterns and clickable non-semantic div/span elements in HTML.
- **`communication.a11y.landmark_unique_labels`** (VERIFIED, `local_free`) — HTML Duplicate Landmark Aria-Label Distinguisher Audit: Verify HTML <nav> or <aside> landmarks occurring more than once carry unique aria-label attributes per WCAG 1.3.1.
- **`communication.a11y.link_purpose_audit`** (VERIFIED, `local_free`) — HTML Descriptive Link Text (WCAG 2.4.4) Auditor: Audit HTML <a> anchor links for ambiguous generic text ('click here', 'read more', 'here') lacking aria-label.
- **`communication.a11y.skip_link_verify`** (VERIFIED, `local_free`) — HTML Keyboard Skip-to-Main-Content Link Verifier: Verify HTML contains an early skip navigation link targeting an existing landmark element ID.
- **`communication.a11y.table_headers_audit`** (VERIFIED, `local_free`) — Accessible HTML Data Table Structure Auditor: Verify HTML data tables include <thead>, header <th> cells, scope attributes, and descriptive <caption>.
- **`communication.accessibility.link_new_tab_rel_audit`** (VERIFIED, `local_free`) — HTML target=_blank Tabnabbing & Screen-Reader Warning Auditor: Inspect <a target='_blank'> links for security rel='noopener' AND accessible new-window cue per WCAG G201.
- **`communication.accessibility_structure.aria_hidden_focus_check`** (VERIFIED, `local_free`) — HTML aria-hidden='true' Focusable Child Violation Auditor: Detect WCAG 4.1.2 violations where aria-hidden='true' hides elements containing focusable links, buttons, or inputs.
- **`communication.accessibility_structure.bcp47_lang_tag_normalize`** (VERIFIED, `local_free`) — RFC 5646 BCP-47 Language & Region Tag Validator/Normalizer: Validate and normalize BCP-47 language subtag casing ('en-us' -> 'en-US', 'zh-hans-cn' -> 'zh-Hans-CN').
- **`communication.accessibility_structure.color_only_meaning_lint`** (VERIFIED, `local_free`) — WCAG 1.4.1 Color-Only UI Instruction Phrase Auditor: Flag UI microcopy instructing users purely by color ('click the green button', 'fields in red') per WCAG 1.4.1.
- **`communication.accessibility_structure.contrast_focus_outline_css_lint`** (VERIFIED, `local_free`) — CSS Accessible Keyboard Focus-Ring Suppression Auditor: Detect CSS rules suppressing browser outlines ('outline: none' / 'outline: 0') without explicit :focus-visible styling.
- **`communication.accessibility_structure.html_lang_dir_validate`** (VERIFIED, `local_free`) — HTML Root lang BCP-47 & RTL dir Consistency Auditor: Verify HTML root <html> declares valid BCP-47 lang code and matching dir='rtl' for RTL locales (ar/he/fa/ur).
- **`communication.accessibility_structure.img_decorative_alt_audit`** (VERIFIED, `local_free`) — HTML <img> Missing-Alt vs Explicit Decorative Alt='' Classifier: Classify all HTML <img> tags into informative_ok, decorative_ok (alt=''), or missing_alt_violation per WCAG 1.1.1.
- **`communication.accessibility_structure.table_caption_scope_check`** (VERIFIED, `local_free`) — HTML Accessible Data Table <caption> & Scope Auditor: Inspect HTML data <table> tags verifying non-empty <caption> elements and explicit <th scope> attributes.
- **`communication.accessibility_structure.video_caption_track_check`** (VERIFIED, `local_free`) — HTML5 <video> Captions Track Accessibility Auditor: Verify HTML5 <video> elements include child <track kind='captions'> tracks per WCAG 1.2.2.
- **`communication.captions.vtt_timing_lint`** (VERIFIED, `local_free`) — WebVTT Caption Cue Overlap & Order Validator: Validate WebVTT cues for monotonic ordering, positive cue durations, and zero overlapping ranges.
- **`communication.clarity.jargon_passive_audit`** (VERIFIED, `local_free`) — Plain-Language Jargon & Sentence-Length Auditor: Flag overly long sentences (>28 words) and corporate/AI cliché phrases to improve clarity.
- **`communication.i18n.bidi_isolation_check`** (VERIFIED, `local_free`) — Unicode Bidirectional (BiDi) Override Safety Checker: Detect balanced vs unclosed Unicode BiDi isolates/overrides (Trojan Source style control chars).
- **`communication.i18n.plural_rule_select`** (VERIFIED, `local_free`) — CLDR Cardinal Plural Form Classifier: Select the Unicode CLDR cardinal plural category ('zero','one','two','few','many','other') for English, French, Russian, Japanese, or Arabic.
- **`communication.language.script_detect`** (VERIFIED, `local_free`) — Unicode Writing Script & Character Detector: Classify text character distributions across Unicode scripts (Latin, Cyrillic, Arabic, Devanagari, CJK, Hangul).
- **`communication.localization.icu_placeholder_check`** (VERIFIED, `local_free`) — i18n Translation Placeholder Parity Checker: Verify that translated UI/localization strings preserve the exact set of {variable} placeholders from the source string.
- **`communication.readability.dale_chall_easy_ratio`** (VERIFIED, `local_free`) — Familiar-Word Coverage & Unfamiliar Token Ratio Scorer: Compute share of prose words present in a caller-supplied familiar basic word list vs unfamiliar jargon/rare terms.
- **`communication.readability.flesch_kincaid`** (VERIFIED, `local_free`) — Flesch-Kincaid Readability Analyzer: Compute Flesch Reading Ease, Flesch-Kincaid Grade Level, average sentence length, and syllable density.
- **`communication.readability.gunning_fog_index`** (VERIFIED, `local_free`) — Gunning Fog Readability Grade Level Estimator: Compute Gunning Fog Index (0.4 * (ASL + PHW)) estimating years of formal education required to read prose.
- **`communication.readability.passive_ratio_score`** (VERIFIED, `local_free`) — English Passive-Voice Sentence Ratio Analyzer: Estimate percentage of sentences containing auxiliary-be + past-participle passive constructions.
- **`communication.readability.sentence_length_variance`** (VERIFIED, `local_free`) — Prose Sentence-Length Rhythm & Pacing Variance Analyzer: Compute mean, std-dev, min, and max words-per-sentence to evaluate syntactic rhythm variation cleanly.
- **`communication.readability.smog_coleman_liau`** (VERIFIED, `local_free`) — SMOG & Coleman-Liau Readability Grade Calculator: Compute Coleman-Liau Index and SMOG readability grade levels from character, word, and sentence counts.
- **`communication.readability.type_token_lexical_richness`** (VERIFIED, `local_free`) — Text Type-Token Ratio (TTR) & Root TTR Lexical Diversity: Compute unique vocabulary count, raw Type-Token Ratio, and Guiraud's Root TTR length-invariant richness.
- **`communication.readability_clarity.cliche_buzzword_detector`** (VERIFIED, `local_free`) — Corporate Buzzword & Hollow Marketing Cliche Scanner: Scan prose for overused empty buzzwords ('synergy', 'paradigm', 'disrupt', 'revolutionary', 'best-in-class', 'leverage').
- **`communication.readability_clarity.duplicate_adjacent_word_scan`** (VERIFIED, `local_free`) — Copy-Edit Consecutive Duplicate Word Detector ('the the'): Scan prose or Markdown for accidental immediately repeated adjacent alphabetic words.
- **`communication.readability_clarity.flesch_reading_ease_grade`** (VERIFIED, `local_free`) — Flesch Reading Ease Score & Comprehension Band Classifier: Calculate Flesch Reading Ease (0-100 scale) and plain-language audience readability band for English prose.
- **`communication.readability_clarity.hedging_weasel_word_audit`** (VERIFIED, `local_free`) — Vague Hedging & Weasel Qualifier Term Detector: Flag ambiguous qualifier phrases ('very', 'maybe', 'perhaps', 'kind of', 'pretty much', 'simply') in specifications.
- **`communication.readability_clarity.jargon_acronym_first_use`** (VERIFIED, `local_free`) — Undefined Technical Acronym First-Use Style Auditor: Scan documents for uppercase acronyms (e.g. RBAC, MTTR) appearing without a parenthetical '(ACR)' definition.
- **`communication.readability_clarity.list_parallel_verb_audit`** (VERIFIED, `local_free`) — Markdown Action List Parallel Gerund/Imperative Verb Auditor: Check whether Markdown bullet list leading verbs mix '-ing' gerunds with bare imperatives consistently.
- **`communication.readability_clarity.long_sentence_split_flag`** (VERIFIED, `local_free`) — Long Run-On Sentence (>Max Words) Editorial Locator: Identify sentences exceeding max_words threshold reporting exact word counts for concise rewriting.
- **`communication.readability_clarity.nom_verb_nominalization_audit`** (VERIFIED, `local_free`) — Bureaucratic Zombie-Noun Nominalization Detector (-tion/-ment): Flag heavy nominalizations ('implementation', 'utilization', 'facilitation', 'achievement') that weaken action prose.
- **`communication.readability_clarity.paragraph_sentence_density_audit`** (VERIFIED, `local_free`) — Wall-of-Text Paragraph Word & Sentence Density Auditor: Measure per-paragraph word counts across multi-paragraph prose and flag walls of text exceeding max_words.
- **`communication.readability_clarity.passive_voice_clause_scan`** (VERIFIED, `local_free`) — English Passive Voice Auxiliary+Participle Clause Locator: Scan prose lines for common passive voice constructs (is/was/were/been/are + past participle) returning matches.
- **`communication.readability_clarity.word_syllable_breakdown`** (VERIFIED, `local_free`) — English Prose Polysyllable Density & Word Syllable Profiler: Count heuristic syllables per word and share of complex >=3 syllable vocabulary cleanly.
- **`communication.summary.meeting_action_extract`** (VERIFIED, `local_free`) — Meeting Notes Action-Item Extractor: Extract explicit action items, owners (@mentions), and checklists from raw meeting notes.
- **`communication.text.acronym_expand_check`** (VERIFIED, `local_free`) — Undefined Acronym Reader-Friendliness Checker: Detect uppercase acronyms used in documentation that lack an inline '(ACRONYM)' expansion.
- **`communication.text.key_takeaway_rank`** (VERIFIED, `local_free`) — Extractive Key-Sentence Summarizer (TF Scoring): Score and extract the top K most representative sentences from multi-sentence prose using content-word frequencies.
- **`communication.text.markdown_outline_tree`** (VERIFIED, `local_free`) — Markdown Document Heading Depth & Skip Linter: Extract H1-H6 headings from Markdown and flag skipped hierarchy levels (e.g. H1 -> H3).
- **`communication.text.plain_language_metrics`** (VERIFIED, `local_free`) — Lexical Diversity & Reading-Time Estimator: Compute word count, unique words, type-token ratio, and estimated silent reading / speaking durations.
- **`communication.text.release_brief_format`** (VERIFIED, `local_free`) — Structured Changelog Bullet Announcement Composer: Format typed release highlights (version, added, fixed, breaking) into clear user-facing Markdown announcement prose.
- **`communication.text.sentence_split_stats`** (VERIFIED, `local_free`) — Abbreviation-Aware Sentence Segmenter: Segment prose into sentences while respecting common abbreviations (Dr., Mr., e.g., i.e.) and compute length stats.
- **`communication.translation.date_locale_format`** (VERIFIED, `local_free`) — Multi-Locale ISO Date Localization Formatter: Format a calendar ISO date (YYYY-MM-DD) into ISO-8601, US (MM/DD/YYYY), EU (DD.MM.YYYY), and JP display strings.
- **`communication.translation.glossary_enforce`** (VERIFIED, `local_free`) — Translation Glossary & Numeric Literal Preservation Audit: Verify translated strings preserve required untranslatable brand tokens and numeric literals from the source.
- **`communication.writing.inclusive_terms_lint`** (VERIFIED, `local_free`) — Inclusive Documentation Language Linter: Detect legacy non-inclusive engineering terms and propose neutral clear-language replacements.
- **`communication.writing.tone_politeness_score`** (VERIFIED, `local_free`) — Message Tone & Friction Signal Analyzer: Measure all-caps shouting words, exclamation density, hedging markers, and politeness cues in draft text.

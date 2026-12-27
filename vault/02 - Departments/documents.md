---
department_id: documents
title: "Documents and Files"
target_tools: 1500
registered_tools: 55
verified_tools: 55
tags: [department, documents]
---

# Documents and Files (`documents`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 1,500
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/documents`

## Taxonomy Subcategories & Families

### Markdown, HTML & Structured Text (`markdown_html_text` — Target: 600)
Families: `markdown_toc`, `markdown_to_html`, `frontmatter_extract`, `redaction_mask`

### Archives, Hashing, Diff & Batch Rename (`archives_hashing` — Target: 900)
Families: `zip_inspect_pack`, `file_multi_hash`, `duplicate_file_hash`, `batch_rename_plan`, `line_diff_patch`

## Implemented Capabilities

- **`documents.archives.zip_slip_safety_audit`** (VERIFIED, `local_free`) — ZIP Archive Path-Traversal (Zip Slip) Inspector: Inspect a base64/raw-bytes ZIP archive directory listing without extraction to flag '..' or rooted Zip-Slip paths.
- **`documents.archives_hashing.crc32_adler32_file_hash`** (VERIFIED, `local_free`) — Dual IEEE CRC32 & RFC 1950 Adler32 Payload Checksum Utility: Compute unsigned 32-bit hex CRC32 (ISO 3309) and Adler32 checksums cleanly for UTF-8 strings.
- **`documents.archives_hashing.csv_duplicate_row_prune`** (VERIFIED, `local_free`) — RFC-4180 CSV Exact Duplicate Row Detector & Deduplicator: Detect exact repeated data rows in CSV text while preserving header and first-seen order cleanly.
- **`documents.archives_hashing.csv_header_bom_whitespace_lint`** (VERIFIED, `local_free`) — CSV Header Row UTF-8 BOM, Duplicate & Whitespace Linter: Audit CSV first header row for leading UTF-8 BOM, padded column names, blank columns, and duplicate headers.
- **`documents.archives_hashing.file_line_ending_normalize_preview`** (VERIFIED, `local_free`) — Text Line Ending Inspector & CRLF/LF Normalization Preview: Count CRLF/LF/CR occurrences in text, flag mixed line endings, and normalize deterministically.
- **`documents.archives_hashing.ini_config_parse_audit`** (VERIFIED, `local_free`) — INI Configuration Section Parser & Duplicate Key Auditor: Parse INI config text into section mappings while detecting duplicate keys and orphan top-level settings.
- **`documents.archives_hashing.jsonl_line_schema_filter`** (VERIFIED, `local_free`) — NDJSON / JSONL Streaming Line Validator & Clean Row Filter: Validate every non-empty line in JSON Lines text reporting malformed line numbers and clean parsed dict records.
- **`documents.archives_hashing.sha256_tree_manifest_build`** (VERIFIED, `local_free`) — Sorted Relative-Path SHA-256 Tree Release Manifest Builder: Hash all regular files under root_path read-only into a reproducible sorted SHA256SUMS manifest dictionary.
- **`documents.archives_hashing.toml_dotted_key_syntax_lint`** (VERIFIED, `local_free`) — Python Stdlib tomllib TOML Validator & Top-Level Section Inspector: Parse TOML manifests (pyproject.toml, Cargo.toml) using stdlib tomllib and summarize top-level keys.
- **`documents.data.csv_column_reorder`** (VERIFIED, `local_free`) — CSV Column Projection & Rename Transformer: Project, reorder, or rename columns in an RFC 4180 CSV document cleanly via stdlib csv.
- **`documents.data.csv_to_markdown_table`** (VERIFIED, `local_free`) — CSV to GitHub-Flavored Markdown Table: Convert CSV rows into a clean, pipe-escaped GitHub-Flavored Markdown table.
- **`documents.data.jsonl_to_csv_convert`** (VERIFIED, `local_free`) — JSONL Records to Strict RFC-4180 CSV Converter: Convert newline-delimited JSON objects into deterministic column-ordered RFC 4180 CSV text.
- **`documents.data.tsv_to_csv_convert`** (VERIFIED, `local_free`) — TSV Tab-Delimited to RFC-4180 CSV Converter: Parse tab-delimited TSV text cleanly and serialize into properly quoted RFC 4180 comma-separated CSV.
- **`documents.data.yaml_json_convert`** (VERIFIED, `local_free`) — Lossless YAML <-> Formatted JSON Configuration Converter: Parse YAML and emit canonical formatted JSON, or parse JSON and emit clean YAML cleanly.
- **`documents.files.batch_rename_plan`** (VERIFIED, `local_free`) — Collision-Safe Batch File Rename Planner: Compute a deterministic regex-based batch rename plan for filenames and check for target collisions before touching disk.
- **`documents.files.batch_slug_rename_preview`** (VERIFIED, `local_free`) — Safe URL/Filesystem Slug Rename & Collision Previewer: Compute normalized lowercase hyphenated filenames preserving extensions and flag duplicate target collisions.
- **`documents.files.checksum_manifest_verify`** (VERIFIED, `local_free`) — Directory SHA-256 Checksum Manifest Verifier: Verify expected relative-path SHA-256 digests against actual files inside a directory.
- **`documents.files.find_duplicates`** (VERIFIED, `local_free`) — Exact Content Duplicate File Finder: Scan a directory and group byte-identical duplicate files using file-size pre-bucketing and SHA-256 verification.
- **`documents.files.ignore_pattern_filter`** (VERIFIED, `local_free`) — Gitignore-Style Path Filter & Partitioner: Partition candidate file paths into kept vs ignored sets given .gitignore-style exclusion patterns.
- **`documents.files.multi_hash`** (VERIFIED, `local_free`) — Cryptographic Multi-Hash Calculator: Compute SHA-256, SHA-512, and BLAKE2b cryptographic digests for a UTF-8 string or local file.
- **`documents.files.tree_snapshot`** (VERIFIED, `local_free`) — Directory Tree Snapshot Generator: Render an ASCII directory tree up to max_depth while skipping .git and __pycache__ folders.
- **`documents.files.zip_pack_inspect`** (VERIFIED, `local_free`) — ZIP Archive Creator & Inspector: Create a ZIP archive from local source files or inspect the entry manifest and compression ratio of an existing ZIP.
- **`documents.markdown.cross_ref_validate`** (VERIFIED, `local_free`) — Markdown Heading Anchor Cross-Reference Auditor: Extract Markdown headings as GitHub-style #slug anchors and validate internal (#anchor) links.
- **`documents.markdown.extract_toc`** (VERIFIED, `local_free`) — Markdown Table of Contents Extractor: Extract headings (H1-H6) outside fenced code blocks and generate GitHub-style anchor slugs.
- **`documents.markdown.footnote_verify`** (VERIFIED, `local_free`) — Markdown [^footnote] Reference & Definition Auditor: Verify inline Markdown footnote citations [^id] match defined [^id]: blocks cleanly.
- **`documents.markdown.frontmatter_inject`** (VERIFIED, `local_free`) — Markdown YAML Frontmatter Property Merger: Merge or prepend canonical YAML frontmatter properties onto a Markdown note cleanly.
- **`documents.markdown.frontmatter_parse`** (VERIFIED, `local_free`) — Markdown YAML Frontmatter Parser: Parse YAML frontmatter metadata, extract body text, and compute word count and reading time.
- **`documents.markdown.frontmatter_tag_normalize`** (VERIFIED, `local_free`) — Markdown Frontmatter Tag Slugger & Deduplicator: Normalize mixed-case or space-separated frontmatter document tags into unique sorted lowercase kebab slugs.
- **`documents.markdown.link_audit`** (VERIFIED, `local_free`) — Markdown & Obsidian Wikilink Extractor: Extract standard Markdown links [text](url) and Obsidian [[wikilinks]] from Markdown content.
- **`documents.markdown.table_column_align_check`** (VERIFIED, `local_free`) — Markdown Pipe Table Column Count Consistency Auditor: Audit GFM Markdown pipe tables to ensure header, delimiter, and every data row have equal column counts.
- **`documents.markdown.to_clean_html`** (VERIFIED, `local_free`) — Markdown to Semantic HTML Converter: Convert Markdown headings, paragraphs, unordered lists, and inline code into escaped semantic HTML.
- **`documents.markdown_html_text.blockquote_callout_extract`** (VERIFIED, `local_free`) — Obsidian / GFM Admonition Callout Block Extractor: Extract > [!NOTE] / [!WARNING] / [!TIP] / [!IMPORTANT] admonition callout blocks into typed records.
- **`documents.markdown_html_text.codeblock_language_audit`** (VERIFIED, `local_free`) — Markdown Fenced Code Block Syntax-Tag Auditor: Verify opening fenced code blocks (```) in Markdown declare an explicit syntax highlighting language tag.
- **`documents.markdown_html_text.glossary_term_bold_lint`** (VERIFIED, `local_free`) — Technical Document Terminology Spelling & Casing Consistency Check: Verify canonical technical product/term spellings appear with consistent case across Markdown prose.
- **`documents.markdown_html_text.heading_hierarchy_skip_lint`** (VERIFIED, `local_free`) — Markdown Heading Level Hierarchy Skip Auditor: Scan Markdown ATX headers (#..######) ensuring levels never skip upward (e.g. H1 -> H3) cleanly.
- **`documents.markdown_html_text.html_entity_unescape_ratio`** (VERIFIED, `local_free`) — HTML Text Node Bare Ampersand & Named Entity Auditor: Scan stripped HTML text content for raw unescaped ampersands '&' not forming valid HTML character entities.
- **`documents.markdown_html_text.markdown_footnote_orphan_audit`** (VERIFIED, `local_free`) — GFM Markdown Footnote [^id] Reference vs Definition Parity: Audit [^id] inline footnote citations against [^id]: footnote definitions for missing or unreferenced entries.
- **`documents.markdown_html_text.markdown_frontmatter_extract`** (VERIFIED, `local_free`) — Markdown YAML-Like Frontmatter Parser & Body Splitter: Extract --- fenced frontmatter key/value metadata and remaining document body cleanly.
- **`documents.markdown_html_text.markdown_link_reference_audit`** (VERIFIED, `local_free`) — Markdown Reference-Style Link [label][ref] Definition Auditor: Audit CommonMark reference links [label][ref] against [ref]: url definitions for missing or unused refs.
- **`documents.markdown_html_text.relative_link_target_lint`** (VERIFIED, `local_free`) — Read-Only Workspace Relative Markdown Link Existence Checker: Extract local relative Markdown links [text](rel/path) and verify target existence under base_dir read-only.
- **`documents.markdown_html_text.table_of_contents_generate`** (VERIFIED, `local_free`) — Markdown ATX Heading Extractor & Anchor TOC Builder: Scan Markdown ATX headings outside fenced code blocks and generate an indented GitHub-slug TOC.
- **`documents.markdown_html_text.wiki_to_md_link_convert`** (VERIFIED, `local_free`) — Obsidian [[WikiLink]] to Standard Markdown Link Converter: Rewrite [[Page|Alias]] and [[Page#Heading]] wikilinks into standard relative .md Markdown links.
- **`documents.pdf.print_html_build`** (VERIFIED, `local_free`) — Print-Ready @page CSS HTML Document Generator: Render structured sections into print-ready semantic HTML with A4/Letter @page margins and clean typography.
- **`documents.presentations.pptx_build`** (VERIFIED, `local_free`) — PowerPoint (.pptx) Presentation Builder: Generate a real .pptx PowerPoint presentation file from structured slide titles and bullet points via python-pptx.
- **`documents.presentations.pptx_inspect`** (VERIFIED, `local_free`) — PowerPoint (.pptx) Slide Text Extractor: Extract slide titles, text paragraphs, and slide count from a local .pptx presentation via python-pptx.
- **`documents.spreadsheets.xlsx_build`** (VERIFIED, `local_free`) — Excel (.xlsx) Workbook Builder: Create a real multi-row .xlsx spreadsheet with headers, tabular values, and optional Excel formulas via XlsxWriter.
- **`documents.spreadsheets.xlsx_inspect`** (VERIFIED, `local_free`) — OOXML Excel (.xlsx) Reader & Sheet Profiler: Inspect real .xlsx workbook sheet names, shared strings, row counts, and first-sheet cell preview via OOXML XML parsing.
- **`documents.text.diff_patch_stats`** (VERIFIED, `local_free`) — Unified Diff Patch Insertion/Deletion Counter: Parse unified diff patch text to report touched file paths, added lines, deleted lines, and hunk counts.
- **`documents.text.line_patch_apply`** (VERIFIED, `local_free`) — Exact Multi-Hunk Text Patcher: Apply exact target->replacement text hunks deterministically, aborting atomically if any target is missing.
- **`documents.text.reading_level_word_stats`** (VERIFIED, `local_free`) — Markdown Structural Element Density Counter: Count headings, fenced code blocks, inline links, and non-empty paragraphs cleanly inside a Markdown document.
- **`documents.text.redact_terms`** (VERIFIED, `local_free`) — Deterministic Term & Pattern Document Redactor: Mask specified sensitive terms in text with a replacement placeholder and report replacement counts.
- **`documents.text.word_wrap_columns`** (VERIFIED, `local_free`) — Paragraph Column Word-Wrapper: Hard-wrap prose paragraphs cleanly to a target column width while preserving blank-line paragraph breaks.
- **`documents.xml.html_extract_tables`** (VERIFIED, `local_free`) — HTML Table Structured Extractor: Parse HTML <table> elements cleanly into JSON row matrices via lxml.html.
- **`documents.xml.rss_feed_parse`** (VERIFIED, `local_free`) — RSS 2.0 / Atom XML Feed Item Extractor: Parse RSS <item> or Atom <entry> titles, links, and dates safely from feed XML via lxml.
- **`documents.xml.xpath_query`** (VERIFIED, `local_free`) — Safe lxml XPath XML Query Engine: Evaluate XPath 1.0 expressions over XML documents with entity resolution disabled (XXE-safe) via lxml.

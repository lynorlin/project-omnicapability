---
department_id: software
title: "Software Development"
target_tools: 5000
registered_tools: 56
verified_tools: 56
tags: [department, software]
---

# Software Development (`software`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 5,000
- **Currently Registered:** 56
- **Verified Countable:** 56
- **Module Directory:** `capabilities/software`

## Taxonomy Subcategories & Families

### Code Intelligence & Static Analysis (`code_intelligence` — Target: 1,400)
Families: `ast_parsing`, `semantic_search`, `symbol_discovery`, `dependency_graph`, `call_graph`, `complexity_metrics`, `dead_code`, `duplicate_code`, `code_smells`, `type_inference`, `refactoring`, `formatting`

### Development & Code Generation (`development_generation` — Target: 1,300)
Families: `scaffolding`, `api_generation`, `sdk_generation`, `schema_generation`, `cli_generation`, `migration_generation`, `build_configuration`

### Testing, Profiling & Debugging (`testing_debugging` — Target: 1,200)
Families: `unit_test_gen`, `property_testing`, `mutation_testing`, `fuzz_testing`, `stack_trace_analysis`, `profiling`, `regression_detection`, `dependency_resolution`

### Repository & Release Management (`repository_management` — Target: 1,100)
Families: `git_operations`, `commit_analysis`, `diff_analysis`, `pr_review`, `changelog_gen`, `semver`, `license_audit`, `repo_health`

## Implemented Capabilities

- **`software.cli.help_flag_extract`** (VERIFIED, `local_free`) — CLI Help Flag & Option Parser: Parse standard CLI --help output text to extract short/long flags and descriptions into structured metadata.
- **`software.code.ast_symbols`** (VERIFIED, `local_free`) — Python AST Symbol Extractor: Parse Python source code into an AST and extract classes, functions, methods, arguments, decorators, and line ranges.
- **`software.code.brace_balance_check`** (VERIFIED, `local_free`) — String-Aware Delimiter Balance Checker: Verify balanced (), [], and {} delimiters across C-family, Rust, Go, JS, TS, and Luau code ignoring string literals.
- **`software.code.cyclomatic_complexity`** (VERIFIED, `local_free`) — Cyclomatic Complexity Analyzer: Calculate McCabe cyclomatic complexity per Python function using AST control-flow branch traversal.
- **`software.code.dependency_graph`** (VERIFIED, `local_free`) — Module Dependency & Cycle Analyzer: Construct an internal import dependency graph across named Python files and detect circular dependency cycles.
- **`software.code.docstring_coverage`** (VERIFIED, `local_free`) — Python Docstring Coverage Analyzer: Compute docstring coverage across modules, classes, and functions in Python source code via AST.
- **`software.code.duplicate_blocks`** (VERIFIED, `local_free`) — Duplicate Code Block Detector: Detect repeated normalized line blocks across source files using sliding-window SHA-256 hashing.
- **`software.code.env_contract_diff`** (VERIFIED, `local_free`) — Source Env-Var Usage vs .env.example Contract Auditor: Scan Python/JS source code for os.environ/process.env lookups and compare against documented .env.example keys.
- **`software.code.halstead_metrics`** (VERIFIED, `local_free`) — Halstead Software Complexity Calculator: Calculate Halstead vocabulary, length, volume, difficulty, and effort from Python AST operators and operands.
- **`software.code.python_call_graph`** (VERIFIED, `local_free`) — Python Intra-Module AST Call Graph Builder: Construct a deterministic intra-module caller->callee call graph over Python functions via AST.
- **`software.code.python_magic_number_scan`** (VERIFIED, `local_free`) — Python AST Hard-Coded Magic Number Constant Scanner: Scan Python function bodies via AST for unnamed numeric constants outside trivial {-1, 0, 1, 2} values.
- **`software.code.python_mutable_default_lint`** (VERIFIED, `local_free`) — Python Mutable Default Argument AST Linter: Scan Python function signatures via AST for unsafe mutable defaults (list, dict, set literals).
- **`software.code.python_nesting_depth_audit`** (VERIFIED, `local_free`) — Python AST Control-Flow Max Nesting Depth Auditor: Compute maximum control-flow nesting depth (if/for/while/try/with) per Python function via AST.
- **`software.code.python_recursion_detect`** (VERIFIED, `local_free`) — Python Direct & Mutual Recursion AST Detector: Detect direct self-recursive functions and mutually recursive cycles across a Python module via AST.
- **`software.code.python_security_sinks`** (VERIFIED, `local_free`) — Python AST Unsafe Execution & Deserialization Scanner: Inspect Python AST calls for dangerous sinks (eval, exec, pickle.loads, unsafe yaml.load, shell=True).
- **`software.code.python_type_coverage`** (VERIFIED, `local_free`) — Python Static Type-Annotation Coverage Auditor: Compute function parameter & return annotation coverage percentages across Python source via AST.
- **`software.code.python_unused_args`** (VERIFIED, `local_free`) — Python AST Unused Function Parameter Detector: Detect declared parameters in Python functions that are never referenced in the function body cleanly via AST.
- **`software.code.unused_imports`** (VERIFIED, `local_free`) — Unused Import Detector: Analyze Python AST import bindings against referenced identifiers to detect unused imports.
- **`software.code_intelligence.python_broad_raise_lint`** (VERIFIED, `local_free`) — Python AST Broad Exception Raise Linter: Detect Python 'raise Exception(...)' or 'raise BaseException(...)' statements that obscure failure semantics.
- **`software.code_intelligence.python_circular_import_lint`** (VERIFIED, `local_free`) — Intra-Package Python AST Circular Import Cycle Detector: Parse Python module sources keyed by dotted name via AST and detect circular import cycles.
- **`software.code_intelligence.python_dataclass_frozen_audit`** (VERIFIED, `local_free`) — Python AST Dataclass Immutability (frozen=True) Auditor: Scan Python classes decorated with @dataclass inspecting whether frozen=True immutability is enabled.
- **`software.code_intelligence.python_empty_except_scan`** (VERIFIED, `local_free`) — Python AST Bare Except & Swallowed Exception Scanner: Detect bare except: clauses and silent 'except Exception: pass' handlers in Python source via AST.
- **`software.code_intelligence.python_global_mutation_scan`** (VERIFIED, `local_free`) — Python AST Function-Level Global Mutation Scanner: Detect Python functions declaring module-level `global` state mutations via AST traversal.
- **`software.code_intelligence.python_shadow_builtin_scan`** (VERIFIED, `local_free`) — Python AST Shadowed Builtin Identifier Scanner: Scan Python parameters and local assignments via AST for names shadowing built-in functions/types (list, id, dict, sum).
- **`software.deps.license_allowlist_gate`** (VERIFIED, `local_free`) — SPDX Dependency License Policy Allow/Deny Gate: Audit package-to-SPDX license inventories against an explicit organizational allowlist and flag unknown or denied licenses.
- **`software.deps.semver_conflict_check`** (VERIFIED, `local_free`) — Multi-Service SemVer Dependency Constraint Resolver: Compare package min/max major.minor.patch requirements across services to find conflicting unsatisfiable pins.
- **`software.development_generation.dataclass_to_sql_ddl`** (VERIFIED, `local_free`) — Typed Entity Field Map to SQLite/Postgres CREATE TABLE DDL: Compile structured table name + column type specs into clean SQL CREATE TABLE IF NOT EXISTS DDL statements.
- **`software.development_generation.env_var_schema_ts_gen`** (VERIFIED, `local_free`) — Typed Env Contract to TypeScript Zod Validation Schema Generator: Compile typed environment variable specs into a deterministic TypeScript Zod runtime validation schema.
- **`software.development_generation.openapi_stub_router_gen`** (VERIFIED, `local_free`) — AST-Validated FastAPI APIRouter Stub Code Generator: Generate clean syntactically AST-verified FastAPI APIRouter endpoint stubs from route specs.
- **`software.development_generation.pydantic_model_from_sample`** (VERIFIED, `local_free`) — AST-Validated Pydantic v2 Model Source Generator: Generate an AST-verified Pydantic v2 BaseModel Python class from a sample JSON object dictionary.
- **`software.git.commit_conventional_lint`** (VERIFIED, `local_free`) — Conventional Commits 1.0 Subject Line Linter: Validate Git commit header subjects against Conventional Commits 1.0 types and 72-char length guideline.
- **`software.multilang.bash_ps_lint`** (VERIFIED, `local_free`) — Bash & PowerShell Safety Linter: Audit Bash or PowerShell scripts for dangerous patterns (rm -rf /, Invoke-Expression, missing strict mode, curl|sh).
- **`software.multilang.go_symbols`** (VERIFIED, `local_free`) — Go Source Symbol Extractor: Extract package name, imports, structs, interfaces, and functions/methods from Go (.go) source code.
- **`software.multilang.js_ts_symbols`** (VERIFIED, `local_free`) — JavaScript / TypeScript Symbol Extractor: Extract imports, classes, interfaces, types, and exported/named functions from JavaScript and TypeScript source code.
- **`software.multilang.rust_symbols`** (VERIFIED, `local_free`) — Rust Source Symbol Extractor: Extract use crates, structs, enums, traits, and functions from Rust (.rs) source files.
- **`software.multilang.sql_ddl_inspect`** (VERIFIED, `local_free`) — SQL CREATE TABLE DDL Schema Inspector: Parse SQL CREATE TABLE statements into structured table names, columns, data types, and constraints.
- **`software.repo.changelog_generate`** (VERIFIED, `local_free`) — Structured Changelog Generator: Group commit messages by Conventional Commit category into a release Markdown changelog.
- **`software.repo.codeowners_route_match`** (VERIFIED, `local_free`) — GitHub CODEOWNERS Last-Match Ownership Resolver: Resolve responsible @owner teams for modified repository file paths using CODEOWNERS last-matching-pattern semantics.
- **`software.repo.conventional_changelog_group`** (VERIFIED, `local_free`) — Conventional Commit Categorizer & Release Notes Formatter: Group commit subjects by Conventional Commit prefixes (feat, fix, perf, docs, refactor) into Markdown release notes.
- **`software.repo.gitignore_coverage_audit`** (VERIFIED, `local_free`) — Repository .gitignore Hygiene & Secret Exclusion Auditor: Verify .gitignore content covers essential build, database, cache, and credential patterns cleanly.
- **`software.repo.license_spdx_identify`** (VERIFIED, `local_free`) — SPDX License Text Identifier: Identify common open-source licenses (Apache-2.0, MIT, BSD-3-Clause, GPL-3.0, ISC) from LICENSE file text.
- **`software.repo.semver_bump`** (VERIFIED, `local_free`) — Conventional Commit SemVer Calculator: Determine the next Semantic Version bump (major, minor, patch) from Conventional Commit messages.
- **`software.repo.semver_sort_tags`** (VERIFIED, `local_free`) — SemVer 2.0 Release Tag Sorter & Latest Stable Finder: Parse SemVer release tags (with optional 'v' prefix and prerelease labels) and sort in ascending precedence order.
- **`software.repository_management.branch_stale_age_audit`** (VERIFIED, `local_free`) — Git Repository Stale & Merged Branch Cleanup Auditor: Audit repository branches by last commit epoch and merge state to surface safe prune or stale-warning candidates.
- **`software.repository_management.conventional_scope_stats`** (VERIFIED, `local_free`) — Conventional Commit Scope & Prefix Distribution Profiler: Summarize Git commit header subjects by commit type and optional scope counts cleanly.
- **`software.repository_management.git_diff_stat_totals`** (VERIFIED, `local_free`) — Git Unified Diff Per-File Insertion & Deletion Churn Analyzer: Parse unified git diff text to tally additions, deletions, net line delta, and churn hotspots per file.
- **`software.repository_management.release_tag_gap_audit`** (VERIFIED, `local_free`) — SemVer Release Bump vs Conventional Commit Parity Auditor: Verify proposed SemVer bump (major/minor/patch) satisfies Conventional Commits requirements in included commit headers.
- **`software.test.coverage_xml_threshold`** (VERIFIED, `local_free`) — Cobertura XML Line & Branch Coverage Gatekeeper: Parse Cobertura coverage XML root line-rate & branch-rate attributes and verify minimum threshold compliance.
- **`software.test.json_schema_infer`** (VERIFIED, `local_free`) — JSON Schema Sample Inference: Infer a JSON Schema object with property types and required fields from a list of sample JSON objects.
- **`software.test.junit_xml_parse`** (VERIFIED, `local_free`) — JUnit XML CI Test Report Summarizer: Parse standard JUnit XML suite results into pass/fail/error/skip counts, total time, and failing testcase IDs.
- **`software.test.pytest_junit_flaky_rate`** (VERIFIED, `local_free`) — Multi-Run CI Test Flakiness & Reliability Scorer: Aggregate historical pass/fail test outcome runs to flag flaky tests (both pass and fail seen) and compute pass rate.
- **`software.test.unified_diff`** (VERIFIED, `local_free`) — Unified Diff & Churn Analyzer: Compute unified diff patch and exact line addition/deletion churn metrics between two text versions.
- **`software.testing_debugging.flaky_retry_budget_sim`** (VERIFIED, `local_free`) — CI Suite Pass Probability Under Per-Test Flake & Retry Caps: Compute green-build suite probability given per-test reliability p, suite test count, and max retries cleanly.
- **`software.testing_debugging.mutation_operator_preview`** (VERIFIED, `local_free`) — Python AST Boundary Mutation-Testing Mutant Previewer: Enumerate AST comparison/boolean operator mutants (Eq->NotEq, Lt->LtE, And->Or) in Python code for test suite strength prep.
- **`software.testing_debugging.property_shrink_interval_steps`** (VERIFIED, `local_free`) — Property-Based Test Counterexample Binary Shrink Trace Planner: Compute binary-search shrink probe sequence converging from a failing positive integer toward minimal boundary.
- **`software.testing_debugging.stacktrace_frame_extract`** (VERIFIED, `local_free`) — Python Traceback Stack Frame & Culprit Extractor: Parse Python stack trace strings into ordered (file, line, function) frames and root exception type/message.

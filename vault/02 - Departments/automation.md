---
department_id: automation
title: "Automation and Workflows"
target_tools: 3000
registered_tools: 55
verified_tools: 55
tags: [department, automation]
---

# Automation and Workflows (`automation`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 3,000
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/automation`

## Taxonomy Subcategories & Families

### Cron, File & Event Triggers (`triggers_schedules` — Target: 900)
Families: `cron_parser`, `cron_next_runs`, `file_watch_rules`, `webhook_signature`, `event_routing`

### DAG Workflows, Branching & Retries (`workflow_orchestration` — Target: 1,200)
Families: `dag_validation`, `topological_sort`, `retry_backoff`, `idempotency_key`, `queue_prioritization`

### Batch Processing & Reporting (`reporting_notifications` — Target: 900)
Families: `batch_chunker`, `state_checkpoint`, `webhook_payload_validate`, `notification_template`

## Implemented Capabilities

- **`automation.batch.chunk_partition`** (VERIFIED, `local_free`) — Balanced Batch Chunker: Split a list of items into balanced batches of at most chunk_size elements.
- **`automation.batch.chunk_split`** (VERIFIED, `local_free`) — Workload Batch Partition & ETA Planner: Split a list of items into fixed-size batches respecting concurrency and estimate wave completion count.
- **`automation.data.json_path_extract`** (VERIFIED, `local_free`) — Safe Dotted Path JSON Field Extractor: Extract values from nested JSON objects/arrays using safe dot + index expressions like 'user.roles.0.name'.
- **`automation.data.json_transform_map`** (VERIFIED, `local_free`) — Declarative Batch Record Mapper: Transform a list of JSON records using declarative output->input field mappings with fallback defaults.
- **`automation.data.record_equijoin`** (VERIFIED, `local_free`) — In-Memory Inner/Left Equijoin Record Merger: Perform hash-indexed inner or left equijoin across two structured record lists on a common key cleanly.
- **`automation.data.record_key_dedup`** (VERIFIED, `local_free`) — Composite-Key Structured Record Stream Deduplicator: Deduplicate a list of dictionary records by compound primary keys preserving first-seen order cleanly.
- **`automation.notifications.template_render`** (VERIFIED, `local_free`) — Strict Escaped Notification Template Renderer: Render {{variable}} placeholders in a notification template with strict missing-key checking and optional HTML escaping.
- **`automation.queue.dlq_triage`** (VERIFIED, `local_free`) — Dead-Letter Queue Failure Classifier: Categorize failed queue messages into transient_retryable, auth_expired, schema_poison, or unknown.
- **`automation.queue.priority_aging_score`** (VERIFIED, `local_free`) — Starvation-Free Job Queue Priority Aging Scheduler: Rank pending queue jobs by base priority plus wait-duration aging weight so low-priority tasks never starve.
- **`automation.queue.priority_order`** (VERIFIED, `local_free`) — Age-Fair Priority Job Scheduler: Order queued automation jobs using priority plus age-based starvation prevention.
- **`automation.reliability.idempotency_check`** (VERIFIED, `local_free`) — Idempotency Deduplication Key Evaluators: Classify incoming event keys against a seen ledger to identify first-seen vs duplicate-replay dispatches.
- **`automation.reporting.sla_breach_digest`** (VERIFIED, `local_free`) — Workflow Job Execution SLA Breach & P95 Digest: Summarize observed workflow run durations against an SLA target seconds ceiling with breach IDs and P95 latency.
- **`automation.reporting_notifications.alert_dedup_suppress`** (VERIFIED, `local_free`) — Notification Storm Fingerprint Cooldown Suppressor: Deduplicate sorted alert events sharing identical (service, rule) fingerprints within cooldown_seconds.
- **`automation.reporting_notifications.digest_rollup_window`** (VERIFIED, `local_free`) — Fixed-Width Time-Window Automation Event Digest Builder: Aggregate event epoch records into fixed-width time buckets returning event counts per window index.
- **`automation.reporting_notifications.pager_escalation_schedule`** (VERIFIED, `local_free`) — On-Call Round-Robin Shift Rotation & Escalation Resolver: Determine active primary and secondary on-call responders for an arbitrary day index in a shift roster.
- **`automation.reporting_notifications.webhook_delivery_slo_rate`** (VERIFIED, `local_free`) — Outbound Webhook Delivery Success Rate & P95 Latency Scorer: Compute 2xx delivery success rate and P95 response latency across outbound webhook delivery telemetry records.
- **`automation.retry.backoff_plan`** (VERIFIED, `local_free`) — Deterministic Exponential Backoff Schedule Builder: Compute capped exponential backoff delays with deterministic decorrelated jitter offsets per attempt.
- **`automation.retry.circuit_breaker_state`** (VERIFIED, `local_free`) — Service Circuit Breaker State Transition Evaluator: Evaluate recent request outcomes against failure-rate threshold to transition circuit breaker CLOSED/OPEN/HALF_OPEN.
- **`automation.retry.jitter_window_sample`** (VERIFIED, `local_free`) — Bounded Deterministic Decorrelated Retry Delay Generator: Compute deterministic hash-jittered retry sleep windows bounded within [min_ms, cap_ms] per task key & attempt.
- **`automation.routing.event_filter`** (VERIFIED, `local_free`) — Rule-Based Event Payload Router: Route structured event payloads to matching workflow targets using exact field and threshold predicates.
- **`automation.routing.schema_version_route`** (VERIFIED, `local_free`) — Event Envelope Major-Version Compatibility Router: Route event payloads to handler endpoints matching their schema SemVer major version cleanly.
- **`automation.schedule.maintenance_window_allow`** (VERIFIED, `local_free`) — UTC Recurring Maintenance Window Schedule Gate: Evaluate whether a target UTC ISO timestamp falls inside an allowed weekday and hour-of-day maintenance window.
- **`automation.schedule.sla_window_check`** (VERIFIED, `local_free`) — Batch Job Completion SLA Deadline Auditor: Verify ISO completion timestamps against scheduled start + max_delay_minutes SLA thresholds.
- **`automation.schedule.window_blackout_filter`** (VERIFIED, `local_free`) — ISO Scheduled Timestamp Maintenance Blackout Filter: Filter ISO-8601 candidate execution timestamps excluding UTC hours falling inside recurring maintenance blackout intervals.
- **`automation.state.diff_checkpoints`** (VERIFIED, `local_free`) — Workflow Checkpoint Delta Analyzer: Compare two workflow step-status checkpoint maps to identify newly completed, failed, or pending steps.
- **`automation.throttle.token_bucket`** (VERIFIED, `local_free`) — Token-Bucket API Rate-Limiter Simulator: Simulate token-bucket admission control over timestamped request arrivals to predict throttling.
- **`automation.trigger.event_schema_required_check`** (VERIFIED, `local_free`) — Inbound Automation Event Required Dot-Path Field Validator: Validate nested trigger event dictionaries against required dot-separated field paths before workflow dispatch.
- **`automation.triggers.cron_next_runs`** (VERIFIED, `local_free`) — 5-Field Cron Expression Next-Run Calculator: Parse a standard 5-field cron expression and compute the next N scheduled ISO timestamps from a start time.
- **`automation.triggers.file_glob_match`** (VERIFIED, `local_free`) — File-Watcher Include/Exclude Glob Filter: Filter relative file paths using include and exclude fnmatch glob patterns for event-driven automation.
- **`automation.triggers.webhook_hmac_verify`** (VERIFIED, `local_free`) — Webhook HMAC-SHA256 Signer & Verifier: Compute or constant-time verify an HMAC-SHA256 webhook signature over a raw payload.
- **`automation.triggers_schedules.backoff_jitter_cap_series`** (VERIFIED, `local_free`) — Capped Equal-Jitter Exponential Retry Delay Schedule Builder: Compute deterministic equal-jitter exponential retry delays across attempts 0..N-1 cleanly.
- **`automation.triggers_schedules.circuit_halfopen_probe_eval`** (VERIFIED, `local_free`) — Half-Open Circuit Breaker Recovery Probe State Transition Evaluator: Determine next circuit breaker state ('closed' vs 'open' vs 'half_open') from probe results and quorum.
- **`automation.triggers_schedules.cron_dow_dom_conflict_audit`** (VERIFIED, `local_free`) — 5-Field Vixie Cron DOM-vs-DOW Boolean OR Semantics Auditor: Detect classic 5-field cron pitfall where specifying both day-of-month and day-of-week creates an unintended union.
- **`automation.triggers_schedules.cron_expression_field_parse`** (VERIFIED, `local_free`) — 5-Field Vixie Cron Expression Field Range Expander: Parse standard 5-field cron schedules ('*/15 9-17 * * 1-5') into sorted expanded integer value lists.
- **`automation.triggers_schedules.debounce_burst_coalesce`** (VERIFIED, `local_free`) — File/Webhook Event Burst Trailing Debounce Coalescer: Coalesce noisy event bursts separated by <= debounce_seconds into single trailing dispatch timestamps.
- **`automation.triggers_schedules.quiet_hours_defer_calc`** (VERIFIED, `local_free`) — Notification Quiet-Hours Deferral Delay Calculator: Compute deferral hours (0 if active, else wait hours until wake_hour) under wrapping quiet windows (e.g. 22:00..07:00).
- **`automation.triggers_schedules.rate_quota_sliding_window`** (VERIFIED, `local_free`) — Sliding-Window Webhook / Trigger Rate Quota Evaluator: Count events inside [now_epoch - window_seconds, now_epoch] and enforce max_events quota returning allow/deny.
- **`automation.webhook.dead_letter_replay_batch`** (VERIFIED, `local_free`) — Webhook Dead-Letter Queue HTTP Status Replay Classifier: Partition dead-lettered webhook delivery records into retryable transient vs terminal failure queues ordered by age.
- **`automation.workflow.compensating_rollback_order`** (VERIFIED, `local_free`) — Saga Pattern Reverse-Dependency Compensating Plan Generator: Given completed forward workflow steps and optional rollback handlers, emit reverse compensating execution order.
- **`automation.workflow.cron_overlap_detect`** (VERIFIED, `local_free`) — Multi-Cron 24h Schedule Collision Detector: Compare job (hour, minute) trigger times over a 24h day to find simultaneous cron stampedes.
- **`automation.workflow.dag_toposort`** (VERIFIED, `local_free`) — Workflow DAG Topological Wave Planner: Validate workflow task dependencies for cycles and group tasks into parallel execution waves.
- **`automation.workflow.fanout_merge_reduce`** (VERIFIED, `local_free`) — Parallel Fan-Out Record Group-By Sum & Count Reducer: Reduce flattened parallel branch result dictionaries grouped by a key field summing a numeric value field.
- **`automation.workflow.fsm_validate`** (VERIFIED, `local_free`) — Finite State Machine Transition Auditor: Verify workflow finite state machine reachability, terminal states, and trace transitions.
- **`automation.workflow.idempotency_digest`** (VERIFIED, `local_free`) — Canonical Idempotency Key Generator: Generate a deterministic SHA-256 idempotency key from an action name and canonicalized JSON payload.
- **`automation.workflow.retry_schedule`** (VERIFIED, `local_free`) — Exponential Backoff Retry Schedule Calculator: Compute bounded exponential backoff retry delays in seconds with optional deterministic jitter.
- **`automation.workflow.sla_deadline_check`** (VERIFIED, `local_free`) — Workflow Step SLA & Breach Analyzer: Compare observed step latencies against SLA thresholds and flag breached steps and remaining margin.
- **`automation.workflow.topo_wave_duration`** (VERIFIED, `local_free`) — Parallel Workflow DAG Wave Wall-Clock Estimator: Compute concurrency-bounded wave completion time given parallel DAG task waves and worker pool size.
- **`automation.workflow_orchestration.batch_partition_binpack`** (VERIFIED, `local_free`) — First-Fit Decreasing Job Payload Bin-Packer: Pack variably weighted batch items into worker/API payload batches bounded by max_weight via First-Fit Decreasing.
- **`automation.workflow_orchestration.checkpoint_resume_slice`** (VERIFIED, `local_free`) — Durable Workflow Crash-Recovery Remaining-Steps Slicer: Compute exact remaining uncompleted step IDs to resume after a durable checkpointed execution.
- **`automation.workflow_orchestration.dag_critical_bottleneck_slack`** (VERIFIED, `local_free`) — PERT/CPM DAG Node Total Float Slack & Critical Task Finder: Compute earliest/latest finish and schedule slack per DAG step identifying critical zero-slack bottlenecks.
- **`automation.workflow_orchestration.deadlock_wait_for_cycle`** (VERIFIED, `local_free`) — Worker Wait-For Lock Dependency Deadlock Cycle Detector: Analyze workflow job lock wait-for edges (job -> blocking_job) to detect circular deadlocks.
- **`automation.workflow_orchestration.fanin_all_settled_summary`** (VERIFIED, `local_free`) — Parallel Fan-In Task Settlement Aggregator: Summarize parallel branch statuses (completed/failed/timeout) computing settlement success % and blocker IDs.
- **`automation.workflow_orchestration.idempotent_batch_chunk_keys`** (VERIFIED, `local_free`) — Resumable Batch Job Deterministic Chunk Idempotency Keygen: Partition batch items into size-K slices and attach collision-free SHA-256 idempotency keys per slice.
- **`automation.workflow_orchestration.webhook_event_route_match`** (VERIFIED, `local_free`) — Wildcard Event Topic Subscription Router: Match an event topic string (e.g. 'billing.invoice.paid') against globbed subscriber topic rules.
- **`automation.workflow_orchestration.webhook_payload_hmac_sign`** (VERIFIED, `local_free`) — Stripe-Style Timestamped HMAC-SHA256 Webhook Signature Builder: Compute deterministic HMAC-SHA256 signature header over '{timestamp}.{payload}' preventing replay tampering.

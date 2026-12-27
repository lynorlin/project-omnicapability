---
department_id: devops
title: "Cloud and DevOps"
target_tools: 2000
registered_tools: 36
verified_tools: 36
tags: [department, devops]
---

# Cloud and DevOps (`devops`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,000
- **Currently Registered:** 36
- **Verified Countable:** 36
- **Module Directory:** `capabilities/devops`

## Taxonomy Subcategories & Families

### Containers, Compose & Kubernetes Lint (`containers_iac` — Target: 800)
Families: `dockerfile_lint`, `compose_validate`, `k8s_manifest_audit`, `env_template_check`

### CI/CD, Health Checks & Monitoring (`cicd_observability` — Target: 700)
Families: `github_actions_lint`, `slo_error_budget`, `log_parser`, `healthcheck_probe`

### Capacity Planning & Self-Hosted Ops (`capacity_cost` — Target: 500)
Families: `resource_sizing`, `port_conflict_check`, `backup_retention_plan`

## Implemented Capabilities

- **`devops.backup.rpo_rto_verify`** (VERIFIED, `local_free`) — Disaster Recovery RPO & RTO SLA Compliance Checker: Verify backup frequency and archive restore time (size / throughput + startup) satisfy declared RPO/RTO SLAs.
- **`devops.ci.matrix_job_count`** (VERIFIED, `local_free`) — CI Build Matrix Expansion & Runner Wave Estimator: Expand axis combinations across OS/language/arch CI matrices minus exclusions and estimate total runner minutes.
- **`devops.cicd.artifact_retention_bytes_est`** (VERIFIED, `local_free`) — CI/CD Build Artifact Retention Storage Footprint Estimator: Compute steady-state CI artifact storage consumption in GiB from daily run rate, payload MB, and retention days.
- **`devops.cicd.gha_workflow_audit`** (VERIFIED, `local_free`) — GitHub Actions Workflow Security Linter: Audit GitHub Actions YAML for unpinned third-party actions, missing top-level permissions, and pull_request_target risk.
- **`devops.cicd.stage_critical_duration`** (VERIFIED, `local_free`) — CI/CD Stage Graph Duration & Bottleneck Calculator: Compute total CI pipeline wall-clock duration and critical stage sequence across parallel stage dependencies.
- **`devops.cicd.yaml_policy_check`** (VERIFIED, `local_free`) — Declarative YAML Prohibited-Key Policy Checker: Recursively scan any YAML configuration document against a list of forbidden keys (e.g. hostPID, privileged).
- **`devops.containers.compose_audit`** (VERIFIED, `local_free`) — Docker Compose Configuration Auditor: Parse docker-compose YAML and flag privileged services, host networking, and missing restart policies.
- **`devops.containers.dockerfile_lint`** (VERIFIED, `local_free`) — Dockerfile Best-Practice & Security Linter: Lint a Dockerfile for unpinned :latest tags, root execution, ADD misuse, and missing HEALTHCHECK.
- **`devops.containers.helm_values_required_lint`** (VERIFIED, `local_free`) — Helm values.yaml Default Placeholder & Missing-Key Auditor: Parse Helm values.yaml text, check required dotted key paths, and flag unsafe default credentials ('changeme'/'password').
- **`devops.containers.k8s_pdb_availability_check`** (VERIFIED, `local_free`) — Kubernetes PodDisruptionBudget vs Deployment Replicas Auditor: Verify Kubernetes PodDisruptionBudget allows voluntary node drains without blocking (e.g. minAvailable < replicas).
- **`devops.containers.registry_tag_parse`** (VERIFIED, `local_free`) — OCI Container Image Reference & Digest Pin Auditor: Parse OCI image references (registry/repo:tag@sha256:...) and verify immutable digest pinning.
- **`devops.deploy.canary_rollout_steps`** (VERIFIED, `local_free`) — Progressive Canary Deployment Schedule Builder: Generate deterministic canary traffic weights (e.g. 5%, 25%, 50%, 100%) and cumulative soak minutes.
- **`devops.docker.image_layer_audit`** (VERIFIED, `local_free`) — Dockerfile Multi-Stage & Layer Cache Auditor: Analyze Dockerfile instructions for multi-stage AS builds, non-root USER declaration, and copy-order hygiene.
- **`devops.iac.env_secret_separation`** (VERIFIED, `local_free`) — Deployment Manifest Plaintext Secret-Ref Auditor: Inspect container env dictionary entries to flag plaintext credential values that lack secretKeyRef or ${VAR} references.
- **`devops.iac.terraform_backend_lint`** (VERIFIED, `local_free`) — Terraform State Backend Encryption & Locking Linter: Audit Terraform HCL backend configuration text for remote encryption flag and state locking mechanism.
- **`devops.iac.terraform_vars_audit`** (VERIFIED, `local_free`) — Terraform Variable & Secret Hygiene Auditor: Scan Terraform HCL variable blocks for missing descriptions, unflagged sensitive secrets, and hardcoded defaults.
- **`devops.k8s.hpa_autoscale_sim`** (VERIFIED, `local_free`) — Kubernetes HPA Desired Replicas Autoscale Calculator: Simulate Kubernetes HorizontalPodAutoscaler target replica scaling with 10% deadband tolerance.
- **`devops.k8s.probe_timing_budget`** (VERIFIED, `local_free`) — Kubernetes Liveness/Startup Probe Timing Auditor: Verify Kubernetes probe failure tolerances exceed worst-case application boot time without premature restarts.
- **`devops.k8s.resource_quota_fit`** (VERIFIED, `local_free`) — Kubernetes Pod CPU/Memory Request & Overcommit Calculator: Sum Kubernetes Pod container requests/limits and verify node CPU millicores & memory MiB fit cleanly.
- **`devops.kubernetes.manifest_audit`** (VERIFIED, `local_free`) — Kubernetes Workload Hardening Auditor: Audit Kubernetes Deployment/Pod YAML for missing CPU/memory limits, latest image tags, and runAsNonRoot.
- **`devops.linux.systemd_unit_audit`** (VERIFIED, `local_free`) — Systemd Service Unit Hardening Auditor: Audit a systemd .service unit file for missing Restart policy, root execution, and sandboxing directives.
- **`devops.logs.latency_p50_p95_p99`** (VERIFIED, `local_free`) — Service Request Tail-Latency & SLA Percentile Aggregator: Compute P50, P95, P99 latencies and SLA breach percentage over raw HTTP/RPC duration samples in milliseconds.
- **`devops.logs.structured_json_aggregate`** (VERIFIED, `local_free`) — JSONL Service Log Level & Error Aggregator: Parse JSON-lines application logs, aggregate counts by log level and service, and compute error rate percentage.
- **`devops.networking.nginx_audit`** (VERIFIED, `local_free`) — Nginx TLS & Security Header Auditor: Audit nginx.conf text for deprecated TLSv1/TLSv1.1 protocols, exposed server_tokens, and missing security headers.
- **`devops.observability.log_rate_burst_detect`** (VERIFIED, `local_free`) — Incident Log Timestamp Error-Rate Spike Detector: Bucket sorted epoch-second error event timestamps into minute windows and detect peak spike factor vs median baseline.
- **`devops.observability.prometheus_metric_lint`** (VERIFIED, `local_free`) — Prometheus Metric Name & Exposition Linter: Validate Prometheus metric names against naming conventions (snake_case, _total on counters, base units).
- **`devops.ops.backup_retention_gfs`** (VERIFIED, `local_free`) — GFS Backup Retention & Storage Planner: Compute retained snapshot counts and estimated backup storage under Grandfather-Father-Son retention rules.
- **`devops.ops.capacity_pod_sizing`** (VERIFIED, `local_free`) — Kubernetes Replica & Node Bin-Packing Calculator: Compute required pod replicas for target RPS and minimum cluster nodes given per-node CPU/memory budgets.
- **`devops.ops.env_diff_template`** (VERIFIED, `local_free`) — Environment Template Key Parity Checker: Compare key names between .env.example and active .env text without returning or logging any secret values.
- **`devops.ops.port_conflict_matrix`** (VERIFIED, `local_free`) — Service Port Allocation Conflict Detector: Detect duplicate host port bindings across a list of service definitions.
- **`devops.release.changelog_semver_check`** (VERIFIED, `local_free`) — Conventional Commits Release Bump Calculator: Inspect commit titles against Conventional Commits 1.0 to determine major/minor/patch SemVer bump.
- **`devops.release.semver_range_check`** (VERIFIED, `local_free`) — SemVer Version Range Satisfiability Checker: Evaluate whether a semantic version X.Y.Z satisfies ^, ~, >=, <=, >, <, or exact range constraints.
- **`devops.slo.burn_rate_alert`** (VERIFIED, `local_free`) — SRE Multi-Window SLO Error Budget Burn-Rate Evaluator: Compute current error budget burn rate relative to 30-day SLO target and classify page/ticket severity.
- **`devops.sre.error_budget_freeze_gate`** (VERIFIED, `local_free`) — SRE Error-Budget Remaining Deployment Freeze Gate: Compare bad request count against monthly error budget allowance to decide release freeze vs allow.
- **`devops.sre.mttr_mtbf_calc`** (VERIFIED, `local_free`) — SRE Incident MTTR, MTBF & Availability Calculator: Compute Mean Time To Recovery (MTTR), Mean Time Between Failures (MTBF), and uptime percentage.
- **`devops.sre.slo_error_budget`** (VERIFIED, `local_free`) — SRE SLO Error Budget Calculator: Compute allowable downtime seconds/minutes and error budget over a rolling window from an availability SLO percentage.

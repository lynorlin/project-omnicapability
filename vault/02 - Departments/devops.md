---
department_id: devops
title: "Cloud and DevOps"
target_tools: 2000
registered_tools: 55
verified_tools: 55
tags: [department, devops]
---

# Cloud and DevOps (`devops`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,000
- **Currently Registered:** 55
- **Verified Countable:** 55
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
- **`devops.capacity_cost.autoscaler_step_oscillation`** (VERIFIED, `local_free`) — HPA Replica Scaling Thrash & Direction-Flip Detector: Count consecutive up/down scaling direction reversals in autoscaler replica history to diagnose cooldown thrashing.
- **`devops.capacity_cost.cloud_rightsizing_cpu_mem`** (VERIFIED, `local_free`) — Workload P95 CPU & Memory Right-Sizing Slack Calculator: Compare requested CPU cores & GiB RAM against P95 observed consumption plus 25% headroom recommending right-sized requests.
- **`devops.capacity_cost.nat_gateway_egress_cost_calc`** (VERIFIED, `local_free`) — Cloud NAT Gateway Fixed-Hourly + Per-GB Transfer Cost Estimator: Calculate monthly NAT Gateway expenditure combining multi-AZ hourly fees and per-GB data processing transfer.
- **`devops.capacity_cost.spot_vs_ondemand_savings`** (VERIFIED, `local_free`) — Compute Spot vs On-Demand Fleet Cost & Interruption Risk Model: Compute monthly fleet expenditure and expected checkpoint overhead comparing spot vs on-demand mixes.
- **`devops.capacity_cost.storage_iops_throughput_cap`** (VERIFIED, `local_free`) — Cloud Block Volume IOPS * BlockSize Bandwidth Calculator: Calculate actual effective MB/s throughput bottlenecked by volume IOPS ceiling vs provisioned MiB/s limit.
- **`devops.ci.matrix_job_count`** (VERIFIED, `local_free`) — CI Build Matrix Expansion & Runner Wave Estimator: Expand axis combinations across OS/language/arch CI matrices minus exclusions and estimate total runner minutes.
- **`devops.cicd.artifact_retention_bytes_est`** (VERIFIED, `local_free`) — CI/CD Build Artifact Retention Storage Footprint Estimator: Compute steady-state CI artifact storage consumption in GiB from daily run rate, payload MB, and retention days.
- **`devops.cicd.gha_workflow_audit`** (VERIFIED, `local_free`) — GitHub Actions Workflow Security Linter: Audit GitHub Actions YAML for unpinned third-party actions, missing top-level permissions, and pull_request_target risk.
- **`devops.cicd.stage_critical_duration`** (VERIFIED, `local_free`) — CI/CD Stage Graph Duration & Bottleneck Calculator: Compute total CI pipeline wall-clock duration and critical stage sequence across parallel stage dependencies.
- **`devops.cicd.yaml_policy_check`** (VERIFIED, `local_free`) — Declarative YAML Prohibited-Key Policy Checker: Recursively scan any YAML configuration document against a list of forbidden keys (e.g. hostPID, privileged).
- **`devops.cicd_observability.canary_metric_regression_gate`** (VERIFIED, `local_free`) — Canary Deployment Baseline vs Candidate Error/Latency Gate: Evaluate canary deployment promotion vs rollback against error-rate delta and latency ratio budgets.
- **`devops.cicd_observability.ci_cache_hit_time_savings`** (VERIFIED, `local_free`) — CI Build Pipeline Cache Hit Rate & Runner Minute ROI Calculator: Compare expected CI wall-clock duration and monthly runner-minute savings across cache hit fractions.
- **`devops.cicd_observability.dora_metrics_tier_classify`** (VERIFIED, `local_free`) — DORA Four-Key Engineering Delivery Performance Classifier: Classify deployment frequency/day, lead time hours, change-failure-rate %, and MTTR hours into DORA maturity tiers.
- **`devops.cicd_observability.otel_span_duration_summary`** (VERIFIED, `local_free`) — OpenTelemetry Trace Span Duration & Critical-Span Breakdown: Aggregate distributed trace span timings to find slowest spans, error rate, and p95 latency.
- **`devops.cicd_observability.prometheus_alert_expr_lint`** (VERIFIED, `local_free`) — Prometheus Alerting Rule Runbook & Severity Contract Linter: Audit Prometheus alert rule definitions for expr presence, non-zero 'for' soak duration, severity label, and summary annotation.
- **`devops.cicd_observability.prometheus_histogram_bucket_sanity`** (VERIFIED, `local_free`) — Prometheus Histogram le Boundary Strict-Order & Tail Sanity: Audit Prometheus histogram buckets for strict monotonicity, finite bounds, and high-latency tail coverage.
- **`devops.cicd_observability.sla_uptime_downtime_budget`** (VERIFIED, `local_free`) — SLA Nines Percentage to Monthly/Annual Downtime Allowance: Convert availability SLA % (e.g. 99.95%) cleanly into exact allowed downtime minutes per month and per year.
- **`devops.containers.compose_audit`** (VERIFIED, `local_free`) — Docker Compose Configuration Auditor: Parse docker-compose YAML and flag privileged services, host networking, and missing restart policies.
- **`devops.containers.dockerfile_lint`** (VERIFIED, `local_free`) — Dockerfile Best-Practice & Security Linter: Lint a Dockerfile for unpinned :latest tags, root execution, ADD misuse, and missing HEALTHCHECK.
- **`devops.containers.helm_values_required_lint`** (VERIFIED, `local_free`) — Helm values.yaml Default Placeholder & Missing-Key Auditor: Parse Helm values.yaml text, check required dotted key paths, and flag unsafe default credentials ('changeme'/'password').
- **`devops.containers.k8s_pdb_availability_check`** (VERIFIED, `local_free`) — Kubernetes PodDisruptionBudget vs Deployment Replicas Auditor: Verify Kubernetes PodDisruptionBudget allows voluntary node drains without blocking (e.g. minAvailable < replicas).
- **`devops.containers.registry_tag_parse`** (VERIFIED, `local_free`) — OCI Container Image Reference & Digest Pin Auditor: Parse OCI image references (registry/repo:tag@sha256:...) and verify immutable digest pinning.
- **`devops.containers_iac.compose_service_depends_dag`** (VERIFIED, `local_free`) — Docker Compose Service Startup Order Topological Resolver: Compute deterministic service startup waves from Docker Compose depends_on adjacency maps and detect cycles.
- **`devops.containers_iac.dockerfile_nonroot_user_check`** (VERIFIED, `local_free`) — Dockerfile Non-Root Runtime USER Instruction Auditor: Audit Dockerfile text ensuring an unprivileged non-root USER is configured cleanly before CMD/ENTRYPOINT.
- **`devops.containers_iac.helm_chart_semver_bump_validate`** (VERIFIED, `local_free`) — Helm Chart.yaml Metadata & SemVer2 Compliance Validator: Validate Helm Chart.yaml fields (apiVersion, name, version, appVersion) and SemVer2 chart version syntax.
- **`devops.containers_iac.k8s_hpa_scale_stabilization_check`** (VERIFIED, `local_free`) — Kubernetes HPA v2 Scale-Down Stabilization & Thrash Linter: Audit Kubernetes HPA v2 minReplicas/maxReplicas spread and scaleDown stabilizationWindowSeconds against flapping.
- **`devops.containers_iac.k8s_liveness_readiness_diff`** (VERIFIED, `local_free`) — Kubernetes Pod Liveness vs Readiness Probe Separation Audit: Inspect container probe specs ensuring both readinessProbe and livenessProbe are defined cleanly.
- **`devops.containers_iac.k8s_network_policy_egress_lint`** (VERIFIED, `local_free`) — Kubernetes NetworkPolicy Ingress/Egress CIDR Policy Linter: Audit Kubernetes NetworkPolicy YAML manifests for policyTypes completeness and unrestricted 0.0.0.0/0 egress rules.
- **`devops.containers_iac.k8s_resource_limits_ratio`** (VERIFIED, `local_free`) — Kubernetes Requests vs Limits Burstable Ratio & QoS Auditor: Compute Kubernetes CPU/memory limit-to-request ratios and classify QoS class (Guaranteed/Burstable/BestEffort).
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

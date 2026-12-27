---
department_id: data_science
title: "Data Science and Analytics"
target_tools: 2500
registered_tools: 55
verified_tools: 55
tags: [department, data_science]
---

# Data Science and Analytics (`data_science`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,500
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/data_science`

## Taxonomy Subcategories & Families

### CSV, JSON, XML & Tabular Processing (`tabular_formats` — Target: 800)
Families: `csv_profiler`, `json_flatten`, `xml_to_json`, `schema_inference`, `missing_value_impute`

### Descriptive Statistics, Outliers & Testing (`statistics_outliers` — Target: 900)
Families: `summary_stats`, `outlier_iqr_zscore`, `correlation_matrix`, `ab_test_significance`, `normalization`

### Time-Series, Regression & Clustering (`forecasting_ml` — Target: 800)
Families: `moving_average_forecast`, `linear_regression`, `kmeans_cluster`, `sql_query_lint`

## Implemented Capabilities

- **`data_science.eval.confusion_matrix_stats`** (VERIFIED, `local_free`) — Multi-Class Confusion Matrix & Macro-F1 Evaluator: Compute exact per-label counts, accuracy, per-class precision/recall, and unweighted macro-F1.
- **`data_science.forecasting.mape_smape_wmape`** (VERIFIED, `local_free`) — Time-Series Forecast Error Suite (MAE, RMSE, sMAPE, WMAPE): Compute MAE, RMSE, Symmetric MAPE (%), and Weighted MAPE (%) comparing forecast values against actuals.
- **`data_science.forecasting_ml.exponential_decay_weights`** (VERIFIED, `local_free`) — Sum-to-One Exponential Time-Recency Sample Weight Generator: Generate normalized chronological recency weights w_t proportional to exp(-lambda * age) for weighted regression.
- **`data_science.forecasting_ml.holt_double_exp_smooth`** (VERIFIED, `local_free`) — Holt Linear-Trend Double Exponential Smoothing Forecaster: Fit additive Holt linear trend filter (level + slope) over time series y and project h future steps.
- **`data_science.forecasting_ml.precision_recall_threshold_sweep`** (VERIFIED, `local_free`) — Binary Classifier Decision Threshold Optimal-F1 Sweep: Sweep decision thresholds [0.1..0.9] over predicted probabilities vs true binary labels returning optimal F1 cutoff.
- **`data_science.forecasting_ml.seasonal_naive_lag_eval`** (VERIFIED, `local_free`) — Seasonal Naive Baseline & Mean Absolute Scaled Error (MASE): Evaluate forecast accuracy relative to in-sample naive seasonal lag-m step error using Hyndman MASE.
- **`data_science.ml.kmeans_cluster`** (VERIFIED, `local_free`) — NumPy K-Means Clustering: Partition multi-dimensional numeric points into K clusters using Lloyd's K-Means algorithm.
- **`data_science.ml.linear_regression_fit`** (VERIFIED, `local_free`) — Ordinary Least Squares Linear Regression: Fit exact 1D OLS linear regression y = slope * x + intercept and return R-squared and RMSE.
- **`data_science.ml.pca_variance_ratio`** (VERIFIED, `local_free`) — Standardized NumPy SVD Principal Component Analyzer: Standardize an N x D feature matrix and compute exact SVD explained variance ratios per principal component.
- **`data_science.ml.roc_auc_score`** (VERIFIED, `local_free`) — Trapezoidal ROC-AUC & Youden J Cutoff Calculator: Compute ROC-AUC via trapezoidal integration across sorted probability scores plus optimal Youden J threshold.
- **`data_science.ml.silhouette_cluster_score`** (VERIFIED, `local_free`) — Euclidean Cluster Silhouette Separation Scorer: Compute exact mean Silhouette Coefficient [-1, +1] measuring cluster cohesion vs nearest-cluster separation via NumPy.
- **`data_science.quality.schema_drift_detect`** (VERIFIED, `local_free`) — Tabular Dataset Schema & Null-Rate Drift Auditor: Compare two record batches to flag added/missing columns, type changes, and elevated null rates.
- **`data_science.sql.query_safety_lint`** (VERIFIED, `local_free`) — SQL Query Safety & Quality Linter: Audit SQL statements for DELETE/UPDATE missing WHERE clauses, SELECT *, and unparameterized interpolation.
- **`data_science.sql.sqlite_memory_query`** (VERIFIED, `local_free`) — In-Memory SQLite Analytical Query Runner: Load JSON records into an ephemeral SQLite table 'records' and execute a validated read-only SELECT SQL query.
- **`data_science.statistics.iqr_fence_outlier_filter`** (VERIFIED, `local_free`) — Tukey 1.5x IQR Fence Outlier Bound & Index Filter: Calculate Q1, Q3, IQR, lower/upper Tukey fences, and outlier index list via NumPy quantiles.
- **`data_science.statistics.pearson_spearman_compare`** (VERIFIED, `local_free`) — Pearson Linear vs Spearman Rank Non-Linearity Comparator: Compute Pearson r and Spearman rho side by side via SciPy to detect non-linear monotonic distortion.
- **`data_science.statistics_outliers.cosine_distance_matrix`** (VERIFIED, `local_free`) — NumPy Pairwise Vector Cosine Distance & Nearest-Neighbor Matrix: Compute exact pairwise cosine distance (1 - cos) matrix across embedding or numeric rows via NumPy.
- **`data_science.statistics_outliers.fisher_exact_two_by_two`** (VERIFIED, `local_free`) — Exact 2x2 Hypergeometric Fisher's Exact Two-Sided P-Value: Compute exact odds ratio and hypergeometric two-sided Fisher exact p-value for small-sample 2x2 contingency tables.
- **`data_science.statistics_outliers.gini_lorenz_inequality`** (VERIFIED, `local_free`) — Distribution Concentration Gini Coefficient Calculator: Compute exact sample Gini inequality coefficient [0, 1] over non-negative numeric values via NumPy.
- **`data_science.statistics_outliers.huber_location_estimator`** (VERIFIED, `local_free`) — Iteratively Reweighted Huber M-Estimator Robust Location: Compute robust Huber M-estimator center using IRLS downweighting extreme outliers relative to MAD scale.
- **`data_science.statistics_outliers.mahalanobis_1d_robust_mad`** (VERIFIED, `local_free`) — Median & MAD Robust Modified Z-Score Outlier Detector: Compute Iglewicz & Hoaglin Median Absolute Deviation modified Z-scores cleanly via NumPy flagging |M_i| > 3.5.
- **`data_science.statistics_outliers.wasserstein_1d_distance`** (VERIFIED, `local_free`) — 1D Wasserstein Earth Mover's Distribution Shift Distance: Compute exact first Wasserstein (Earth Mover's) distance between two empirical feature arrays cleanly via SciPy.
- **`data_science.statistics_outliers.weighted_quantile_calc`** (VERIFIED, `local_free`) — Exact Sample-Weighted Quantile & Median Estimator: Compute linear-interpolated weighted quantiles (e.g. 0.25, 0.5, 0.75) from paired observation values and positive weights.
- **`data_science.statistics_outliers.zscore_winsorize_clip`** (VERIFIED, `local_free`) — Percentile Tail Winsorization & Clamping Preprocessor: Winsorize extreme sample tails to [p_low, p_high] empirical percentiles via NumPy without dropping rows.
- **`data_science.stats.ab_test_ztest`** (VERIFIED, `local_free`) — A/B Test Two-Proportion Z-Test: Compute conversion rates, relative lift, pooled Z-statistic, and two-tailed p-value for A/B experiments.
- **`data_science.stats.anova_oneway_f`** (VERIFIED, `local_free`) — One-Way ANOVA F-Test Across Multiple Experiment Arms: Compute SciPy one-way ANOVA F-statistic and p-value across 3 or more experimental groups.
- **`data_science.stats.bootstrap_mean_ci`** (VERIFIED, `local_free`) — Non-Parametric Percentile Bootstrap 95% Mean CI: Run seeded NumPy bootstrap resampling over an empirical sample to compute percentile 95% confidence bounds.
- **`data_science.stats.chi_square_gof`** (VERIFIED, `local_free`) — Chi-Square Goodness-of-Fit Calculator: Compute Pearson's Chi-Square statistic and degrees of freedom comparing observed vs expected counts.
- **`data_science.stats.correlation_matrix`** (VERIFIED, `local_free`) — Pearson Correlation Matrix Calculator: Compute pairwise Pearson correlation coefficients across equal-length numeric series.
- **`data_science.stats.kendall_tau_rank`** (VERIFIED, `local_free`) — Kendall's Tau-b Non-Parametric Rank Correlation: Compute Kendall's tau-b ordinal association coefficient and two-sided p-value via SciPy.
- **`data_science.stats.ks_two_sample`** (VERIFIED, `local_free`) — Kolmogorov-Smirnov Two-Sample Distribution Drift Test: Compare baseline vs current numeric samples via SciPy ks_2samp to detect distribution drift.
- **`data_science.stats.outlier_detect`** (VERIFIED, `local_free`) — IQR & Z-Score Outlier Detector: Identify statistical outliers in a numeric list using Tukey IQR fences and Z-score threshold.
- **`data_science.stats.psi_population_stability`** (VERIFIED, `local_free`) — Population Stability Index (PSI) Feature Drift Calculator: Compute Population Stability Index (PSI) across aligned baseline vs current bin counts to classify drift severity.
- **`data_science.stats.scipy_mann_whitney`** (VERIFIED, `local_free`) — SciPy Mann-Whitney U Non-Parametric Test: Compare two independent non-normal samples using the Mann-Whitney U rank test via SciPy.
- **`data_science.stats.shapiro_normality`** (VERIFIED, `local_free`) — Shapiro-Wilk Sample Gaussian Normality Test: Run SciPy Shapiro-Wilk normality hypothesis test returning W-statistic, p-value, and normality check.
- **`data_science.stats.summary_stats`** (VERIFIED, `local_free`) — Descriptive Statistics & Quartile Analyzer: Calculate count, mean, median, sample stdev, min, max, Q1, Q3, and IQR for a numeric series.
- **`data_science.tabular.cardinality_key_uniqueness`** (VERIFIED, `local_free`) — Tabular Column Cardinality & Candidate Primary-Key Profiler: Compute distinct value counts, uniqueness ratios, constant columns, and unique candidate primary keys across rows.
- **`data_science.tabular.csv_profile`** (VERIFIED, `local_free`) — CSV Dataset Profiler: Parse CSV content and compute row count, column types, null counts, unique counts, and numeric ranges.
- **`data_science.tabular.json_flatten`** (VERIFIED, `local_free`) — Nested JSON Flattener: Flatten nested dictionaries and lists into a single-level dot-separated key-value dictionary.
- **`data_science.tabular.missingness_matrix_audit`** (VERIFIED, `local_free`) — Tabular Dataset Null & Empty-String Missingness Profiler: Measure per-column missing count and completeness % across JSON record arrays cleanly.
- **`data_science.tabular.pivot_aggregate`** (VERIFIED, `local_free`) — Tabular Group-By Aggregator: Group JSON records by a categorical key and compute sum, mean, min, max, and count on a numeric field.
- **`data_science.tabular.xml_to_json`** (VERIFIED, `local_free`) — XML to Structured JSON Converter: Parse XML string into nested JSON-compatible dictionaries preserving attributes and text nodes.
- **`data_science.tabular_formats.csv_column_type_coerce_audit`** (VERIFIED, `local_free`) — CSV Column Strict Type Validation & Malformed Row Auditor: Validate CSV data columns against declared int/float/bool type expectations flagging failing row numbers.
- **`data_science.tabular_formats.csv_delimiter_dialect_sniffer`** (VERIFIED, `local_free`) — Delimited Text (CSV/TSV/Semicolon/Pipe) Dialect Sniffer: Infer likely field separator character (comma, tab, semicolon, pipe) and parsed column count cleanly.
- **`data_science.tabular_formats.date_column_iso_normalize`** (VERIFIED, `local_free`) — Mixed Format Date Array to ISO-8601 Normalizer: Parse heterogeneous date strings (YYYY-MM-DD, MM/DD/YYYY, YYYY/MM/DD) cleanly into canonical YYYY-MM-DD.
- **`data_science.tabular_formats.json_unflatten_dotpath`** (VERIFIED, `local_free`) — Flat Dotted-Key Dictionary to Nested JSON Structure Inverter: Reconstruct nested hierarchical JSON dictionaries cleanly from flat dot-separated key-value dictionaries.
- **`data_science.tabular_formats.jsonl_schema_field_coverage`** (VERIFIED, `local_free`) — NDJSON / JSONL Record Key Presence & Type Coverage Profiler: Parse JSONL lines and compute per-key non-null coverage percentages and observed data types.
- **`data_science.tabular_formats.pivot_crosstab_counts`** (VERIFIED, `local_free`) — Categorical Row-by-Column Contingency Crosstab & Marginals: Build a 2D frequency table from parallel row/col category lists with total marginal counts.
- **`data_science.tabular_formats.schema_type_infer_rows`** (VERIFIED, `local_free`) — Tabular Row Array Column Type & Nullable Profiler: Infer strict primitive types (integer/number/boolean/string) and nullability flags for every column across JSON rows.
- **`data_science.timeseries.autocorrelation`** (VERIFIED, `local_free`) — Time-Series Lag Autocorrelation (ACF): Compute sample autocorrelation coefficients for lags 1..max_lag on a numeric series.
- **`data_science.timeseries.exponential_smoothing`** (VERIFIED, `local_free`) — Single Exponential Smoothing Time-Series Forecaster: Fit Simple Exponential Smoothing over a scalar time series and report in-sample RMSE plus next-step forecast.
- **`data_science.timeseries.moving_average`** (VERIFIED, `local_free`) — Time-Series SMA & EMA Smoother: Compute Simple Moving Average (SMA) and Exponential Moving Average (EMA) over a numeric time series.
- **`data_science.transforms.minmax_zscore_scale`** (VERIFIED, `local_free`) — Numeric Feature Scaler (Min-Max / Z-Score): Scale numeric feature arrays using Min-Max [0, 1] normalization or Z-score standardization with fitted parameters.
- **`data_science.transforms.one_hot_encode`** (VERIFIED, `local_free`) — Deterministic Categorical Vocabulary One-Hot Encoder: Fit a sorted unique category vocabulary and transform input labels into sparse binary one-hot feature vectors.
- **`data_science.transforms.quantile_bin_discretize`** (VERIFIED, `local_free`) — Quantile Binning Continuous Feature Discretizer: Partition continuous observations into K quantile buckets using NumPy percentile edges.

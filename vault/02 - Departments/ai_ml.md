---
department_id: ai_ml
title: "AI and Machine Learning Development"
target_tools: 4500
registered_tools: 56
verified_tools: 56
tags: [department, ai_ml]
---

# AI and Machine Learning Development (`ai_ml`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 4,500
- **Currently Registered:** 56
- **Verified Countable:** 56
- **Module Directory:** `capabilities/ai_ml`

## Taxonomy Subcategories & Families

### ML Data Engineering (`data_engineering` — Target: 1,100)
Families: `dataset_validation`, `cleaning`, `deduplication`, `augmentation`, `balancing`, `anonymization`, `splitting`, `contamination_check`, `tokenization`

### Model Architecture & Training (`model_development` — Target: 1,200)
Families: `architecture_spec`, `param_estimation`, `hyperparameter_opt`, `lora_config`, `quantization`, `pruning`, `distillation`, `embeddings`

### Model Evaluation & Benchmarking (`evaluation` — Target: 900)
Families: `classification_metrics`, `retrieval_metrics`, `calibration`, `hallucination_checks`, `bias_audit`, `latency_benchmark`, `throughput_benchmark`

### Local Inference & Model Serving (`inference_deployment` — Target: 750)
Families: `hardware_fit`, `gguf_inspection`, `context_budgeting`, `batch_scheduling`, `kv_cache_sizing`

### AI Experimentation & Research (`ai_research` — Target: 550)
Families: `experiment_tracking`, `ablation_design`, `learning_curve_analysis`, `significance_testing`

## Implemented Capabilities

- **`ai_ml.ai_research.ablation_delta_matrix`** (VERIFIED, `local_free`) — Controlled Ablation Study Marginal Impact & Bottleneck Ranker: Measure per-component ablation metric drop relative to full baseline score and rank most impactful modules.
- **`ai_ml.ai_research.early_stopping_patience_eval`** (VERIFIED, `local_free`) — Validation Loss Trajectory Early-Stopping & Best Checkpoint Finder: Simulate early stopping over validation loss checkpoints with min_delta and patience criteria.
- **`ai_ml.ai_research.hyperparam_grid_cartesian`** (VERIFIED, `local_free`) — Bounded Reproducible Hyperparameter Sweep Grid Expander: Generate indexed Cartesian product experiment configurations from parameter sweep lists safely bounded at max_trials.
- **`ai_ml.ai_research.scaling_law_chinchilla_tokens`** (VERIFIED, `local_free`) — Chinchilla Compute-Optimal Token & Training FLOPs Calculator: Compute Chinchilla compute-optimal pretraining token count (20x params) and 6ND training FLOPs for model scale.
- **`ai_ml.data.bpe_vocab_estimate`** (VERIFIED, `local_free`) — Byte-Pair Encoding (BPE) Merge Trainer: Learn Byte-Pair Encoding subword merge rules on a sample text corpus and measure token compression ratio.
- **`ai_ml.data.char_vocab_entropy`** (VERIFIED, `local_free`) — Corpus Character Shannon Entropy & ASCII Ratio Profiler: Measure Shannon bits-per-character entropy, alphabet vocabulary size, and non-ASCII density of text corpora.
- **`ai_ml.data.class_balance_audit`** (VERIFIED, `local_free`) — Dataset Class Balance & Weight Calculator: Compute class counts, imbalance ratio, normalized Shannon entropy, and inverse-frequency class weights.
- **`ai_ml.data.contamination_check`** (VERIFIED, `local_free`) — Train-Eval Benchmark Contamination Detector: Detect n-gram overlap contamination between training examples and held-out evaluation prompts.
- **`ai_ml.data.dataset_split`** (VERIFIED, `local_free`) — Stratified Dataset Splitter: Split labeled or unlabeled records deterministically into train, validation, and test partitions with optional stratification.
- **`ai_ml.data.dedup_records`** (VERIFIED, `local_free`) — Near-Duplicate Corpus Deduplicator: Deduplicate text records using normalized token-shingle Jaccard similarity above a configurable threshold.
- **`ai_ml.data.jsonl_chat_validate`** (VERIFIED, `local_free`) — JSONL Conversational Fine-Tuning Dataset Validator: Validate JSONL chat fine-tuning records for valid JSON, message list schema, valid roles, and non-empty turns.
- **`ai_ml.data.minhash_jaccard_shingles`** (VERIFIED, `local_free`) — Character k-Shingle Jaccard Corpus Near-Duplicate Scorer: Compute exact character k-shingle Jaccard similarity between two training text documents for contamination/dedup thresholds.
- **`ai_ml.data.pii_anonymize`** (VERIFIED, `local_free`) — Corpus PII Redactor: Detect and mask emails, phone numbers, SSNs, and IPv4 addresses in text before training or logging.
- **`ai_ml.data.stratified_kfold_indices`** (VERIFIED, `local_free`) — Stratified K-Fold Cross-Validation Splitter: Assign class-balanced fold IDs (0..k-1) across sample labels for leakage-free cross-validation.
- **`ai_ml.data.token_length_percentiles`** (VERIFIED, `local_free`) — Prompt/Sequence Length Quantiles & Truncation Auditor: Measure P50, P90, P99 estimated token counts and truncation percentage against a target max_seq_len.
- **`ai_ml.data_engineering.alpaca_instruct_schema_lint`** (VERIFIED, `local_free`) — Instruction-Tuning Alpaca Record Quality & Empty Field Linter: Audit instruction-tuning JSON records for missing/blank instruction/output keys and instruction-output echo leaks.
- **`ai_ml.data_engineering.chat_turn_alternation_lint`** (VERIFIED, `local_free`) — SFT Multi-Turn User/Assistant Role Alternation Auditor: Verify conversational training turns strictly alternate user/assistant after optional system turn and end cleanly on assistant.
- **`ai_ml.data_engineering.prompt_template_var_extract`** (VERIFIED, `local_free`) — Prompt Template {Variable} Schema Extractor & Binding Verifier: Extract brace placeholders cleanly from prompt templates and verify caller-provided binding dictionaries.
- **`ai_ml.data_engineering.synthetic_minority_oversample`** (VERIFIED, `local_free`) — Bounded SMOTE-Style Minority Class Vector Oversampler: Upsample underrepresented classes up to majority class size via deterministic seeded linear convex interpolation.
- **`ai_ml.eval.bleu_ngram_score`** (VERIFIED, `local_free`) — Smoothed BLEU-4 Text Generation Metric: Compute brevity-penalized, add-one smoothed BLEU-4 precision score between reference and hypothesis strings.
- **`ai_ml.eval.calibration_ece`** (VERIFIED, `local_free`) — Confidence Calibration & ECE Calculator: Compute Expected Calibration Error (ECE) and Brier Score for probabilistic binary predictions.
- **`ai_ml.eval.classification_metrics`** (VERIFIED, `local_free`) — Multi-Class Classification Metrics: Compute accuracy, macro precision, macro recall, macro F1, and per-class support from ground-truth and predicted labels.
- **`ai_ml.eval.cosine_similarity_matrix`** (VERIFIED, `local_free`) — Pairwise Embedding Cosine Similarity Matrix: Compute the NxN pairwise cosine similarity matrix for a batch of embedding vectors using NumPy.
- **`ai_ml.eval.f1_pr_auc_curve`** (VERIFIED, `local_free`) — Binary Classifier PR-AUC & Optimal F1 Threshold Finder: Sweep decision thresholds over predicted probabilities and ground-truth binary labels to compute PR-AUC and best F1.
- **`ai_ml.eval.ndcg_ranking_score`** (VERIFIED, `local_free`) — Normalized Discounted Cumulative Gain (NDCG@K) Evaluator: Compute DCG@K, IDCG@K, and NDCG@K over a ranked list of graded relevance labels.
- **`ai_ml.eval.retrieval_metrics`** (VERIFIED, `local_free`) — IR & RAG Retrieval Metrics (MRR, Recall@K, NDCG@K): Evaluate ranked retrieval results against relevant item sets using MRR, Recall@K, and NDCG@K.
- **`ai_ml.eval.rouge_l_score`** (VERIFIED, `local_free`) — ROUGE-L Longest Common Subsequence Evaluator: Compute token-level ROUGE-L precision, recall, and F1 score via dynamic-programming LCS.
- **`ai_ml.eval.top_k_accuracy_score`** (VERIFIED, `local_free`) — Multi-Class Top-1 & Top-K Accuracy Evaluator: Compute exact Top-1 and Top-K classification accuracy across score vectors and integer target class indices.
- **`ai_ml.evaluation.bootstrap_model_winrate`** (VERIFIED, `local_free`) — Paired Bootstrap A/B Model Significance & Win-Rate Evaluator: Compare two models' paired per-item scores via seeded bootstrap resampling returning win fraction and p-value.
- **`ai_ml.evaluation.brier_score_calibration`** (VERIFIED, `local_free`) — Binary Probability Brier Score & Skill Improvement Scorer: Compute proper scoring rule Brier score and Brier Skill Score relative to climatological base-rate forecasting.
- **`ai_ml.evaluation.cohen_kappa_rater_agree`** (VERIFIED, `local_free`) — Inter-Annotator Nominal Cohen's Kappa Agreement Scorer: Compute observed accuracy, expected chance agreement, and Cohen's Kappa across two rater annotation sequences.
- **`ai_ml.evaluation.precision_at_k_recall_at_k`** (VERIFIED, `local_free`) — Batch Retrieval Precision@K, Recall@K & Hit@K Scorer: Compute mean Precision@K, Recall@K, and Hit@K across ranked document predictions vs ground-truth sets.
- **`ai_ml.evaluation.reciprocal_rank_mrr`** (VERIFIED, `local_free`) — Mean Reciprocal Rank (MRR@K) Retrieval Scorer: Compute exact Mean Reciprocal Rank (MRR@K) across ranked retrieval prediction lists and gold relevant IDs.
- **`ai_ml.inference.continuous_batch_vram_slots`** (VERIFIED, `local_free`) — Paged KV-Cache Concurrent Batch Capacity Calculator: Compute maximum concurrent serving sequences fitting in GPU VRAM after subtracting static model weights and runtime overhead.
- **`ai_ml.inference.kv_cache_memory`** (VERIFIED, `local_free`) — Transformer KV-Cache VRAM Calculator: Compute exact Transformer KV-cache memory footprint in GB from layer count, KV heads, head dimension, context length, batch size, and dtype bytes.
- **`ai_ml.inference.kv_vram_concurrency`** (VERIFIED, `local_free`) — GPU Serving Max Concurrent Batch & KV-Cache Sizer: Compute maximum concurrent LLM serving requests fitting inside GPU VRAM after model weights reservation.
- **`ai_ml.inference.speculative_speedup`** (VERIFIED, `local_free`) — Speculative Decoding Throughput Speedup Estimator: Model expected speedup factor of draft+verifier speculative decoding given draft cost ratio gamma and acceptance alpha.
- **`ai_ml.inference.tokens_per_sec_roofline`** (VERIFIED, `local_free`) — Memory-Bandwidth Decode Tokens/Sec Roofline Estimator: Estimate theoretical batch-1 autoregressive decode tokens/sec upper bound from GPU memory bandwidth and active model size GB.
- **`ai_ml.inference_deployment.prefix_cache_hit_savings`** (VERIFIED, `local_free`) — KV Prompt Prefix-Cache Token Hit & Latency Reduction Model: Compute uncached vs prefix-cached prefill token fraction across requests sharing a common system/tool prompt prefix.
- **`ai_ml.inference_deployment.speculative_tree_verify_flops`** (VERIFIED, `local_free`) — Speculative Decoding Target Verification Overhead Analyzer: Compare target-model tokens generated vs target forward calls for speculative chunk size gamma and average accepted.
- **`ai_ml.inference_deployment.tensor_parallel_allreduce_comm`** (VERIFIED, `local_free`) — Distributed Tensor-Parallel AllReduce Activation Link Bandwidth Model: Estimate per-token multi-GPU ring AllReduce byte traffic and link time across tensor-parallel transformer layers.
- **`ai_ml.model.cosine_embedding_knn`** (VERIFIED, `local_free`) — NumPy Cosine Nearest-Neighbor Vector Search: Find top-K nearest embedding vectors to a query vector using exact NumPy L2-normalized cosine similarity.
- **`ai_ml.model.gradient_accum_batch`** (VERIFIED, `local_free`) — Distributed Gradient Accumulation & Step Schedule Planner: Compute gradient accumulation steps, total optimizer steps per epoch, and warmup steps from dataset size and target global batch.
- **`ai_ml.model.lora_vram_estimate`** (VERIFIED, `local_free`) — LLM & LoRA/QLoRA VRAM Estimator: Estimate total GPU VRAM needed for inference or LoRA/QLoRA fine-tuning based on parameters, precision, context length, and batch size.
- **`ai_ml.model.pytorch_conv2d_out_shape`** (VERIFIED, `local_free`) — CNN 2D Convolution Output Shape & MACs Calculator: Compute exact output spatial dimensions (H_out, W_out) and multiply-accumulate operations (MACs) for stacked Conv2d specs.
- **`ai_ml.model.pytorch_param_counter`** (VERIFIED, `local_free`) — PyTorch MLP Layer Parameter & Memory Footprint Estimator: Construct a real PyTorch Linear+LayerNorm stack from layer widths and count exact parameters and FP16/FP32 MB.
- **`ai_ml.model.quantization_error_sim`** (VERIFIED, `local_free`) — Uniform Symmetric Quantization SQNR Simulator: Simulate symmetric integer quantization (4-bit or 8-bit) on a float weight vector and measure MSE and SQNR (dB).
- **`ai_ml.model.transformer_attention_flops`** (VERIFIED, `local_free`) — Decoder Transformer Per-Token Attention & MLP FLOPs Estimator: Calculate standard Chinchilla/PaLM decoder forward FLOPs per token including context-dependent attention QK^T cost.
- **`ai_ml.model_development.adamw_weight_decay_groups`** (VERIFIED, `local_free`) — AdamW Weight-Decay Parameter Exclusion Group Partitioner: Partition model parameter names into decayed weights vs no_decay groups (biases, LayerNorm, RMSNorm).
- **`ai_ml.model_development.cosine_lr_warmup_schedule`** (VERIFIED, `local_free`) — Linear Warmup + Cosine Annealing Learning-Rate Scheduler: Compute exact learning rate trajectory across training steps with linear warmup and cosine decay to min_lr.
- **`ai_ml.model_development.flash_attention_memory_savings`** (VERIFIED, `local_free`) — Standard O(N^2) vs FlashAttention O(N) Activation Memory Model: Compare quadratic N x N attention matrix VRAM against linear FlashAttention activation footprint.
- **`ai_ml.model_development.lora_trainable_param_ratio`** (VERIFIED, `local_free`) — LoRA Adapter Parameter Count & Base-Model Footprint Calculator: Compute exact trainable LoRA rank-r matrices across layers and target projections returning % of base params.
- **`ai_ml.research.seed_variance_summary`** (VERIFIED, `local_free`) — Multi-Seed Experiment Mean & 95% Confidence Interval: Compute mean, sample standard deviation, and Student-t 95% confidence interval across independent random seeds.
- **`ai_ml.stats.scipy_rank_correlation`** (VERIFIED, `local_free`) — Spearman & Kendall Rank Correlation: Compute Spearman rho and Kendall tau rank correlations between predicted rankings and human reference scores.
- **`ai_ml.stats.scipy_ttest_ind`** (VERIFIED, `local_free`) — SciPy Welch Two-Sample t-Test: Test statistical significance between two model evaluation score samples using Welch's unequal-variance t-test.
- **`ai_ml.tensors.torch_matmul_bench`** (VERIFIED, `local_free`) — PyTorch Matrix Multiply Compute Benchmark: Run a deterministic PyTorch NxN float32 matrix multiplication micro-benchmark on CPU or CUDA and report GFLOPS.

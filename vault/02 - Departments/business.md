---
department_id: business
title: "Business and Finance"
target_tools: 2000
registered_tools: 55
verified_tools: 55
tags: [department, business]
---

# Business and Finance (`business`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,000
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/business`

## Taxonomy Subcategories & Families

### NPV, IRR, Amortization & Cash Flow (`financial_modeling` — Target: 800)
Families: `npv_irr`, `loan_amortization`, `break_even`, `runway_burn`, `compound_interest`

### Invoicing, Pricing & Inventory (`invoicing_ops` — Target: 700)
Families: `invoice_calculator`, `eoq_inventory`, `saas_unit_economics`, `margin_markup`

### Market, OKRs & Cohort Analytics (`planning_analytics` — Target: 500)
Families: `cohort_retention`, `rfm_segmentation`, `okr_progress`

## Implemented Capabilities

- **`business.analytics.churn_hazard_curve`** (VERIFIED, `local_free`) — Monthly Cohort Survival Curve & Half-Life Modeler: Project geometric retention survival fractions across N months and compute cohort half-life.
- **`business.analytics.cohort_retention`** (VERIFIED, `local_free`) — Cohort Retention Percentage Matrix: Compute normalized percentage retention curves and period averages across user cohorts.
- **`business.analytics.ltv_cac_payback`** (VERIFIED, `local_free`) — SaaS Customer LTV, LTV:CAC & CAC Payback Calculator: Calculate customer lifetime value, LTV:CAC multiple, and gross-margin-adjusted CAC payback months cleanly.
- **`business.analytics.nrr_net_retention`** (VERIFIED, `local_free`) — SaaS Net & Gross Revenue Retention (NRR / GRR) Analyzer: Compute Net Revenue Retention (NRR%) and Gross Revenue Retention (GRR%) from cohort ARR movements.
- **`business.analytics.rfm_segment`** (VERIFIED, `local_free`) — Customer RFM Segmentation Scorer: Score customers by Recency (lower days = better), Frequency, and Monetary spend into actionable segments.
- **`business.analytics.saas_unit_economics`** (VERIFIED, `local_free`) — SaaS Unit Economics (LTV, CAC, Payback) Calculator: Compute customer Lifetime Value (LTV), LTV:CAC ratio, and CAC payback months from ARPU, gross margin, and churn.
- **`business.finance.black_scholes_option`** (VERIFIED, `local_free`) — Black-Scholes European Option Pricer & Delta: Compute exact Black-Scholes European Call and Put option prices and Delta Greeks using SciPy normal CDF.
- **`business.finance.bond_price_duration`** (VERIFIED, `local_free`) — Fixed-Income Bond Fair Price & Macaulay Duration: Calculate present value price, Macaulay duration, and Modified duration for an annual coupon bond.
- **`business.finance.break_even`** (VERIFIED, `local_free`) — Break-Even Volume & Margin Calculator: Calculate break-even units, break-even revenue, and unit contribution margin.
- **`business.finance.cagr_calculate`** (VERIFIED, `local_free`) — Compound Annual Growth Rate (CAGR) Calculator: Calculate Compound Annual Growth Rate (CAGR) percentage between starting and ending values over N years.
- **`business.finance.dcf_enterprise_value`** (VERIFIED, `local_free`) — Discounted Cash Flow (DCF) Terminal Valuation Model: Compute PV of explicit free cash flows plus Gordon Growth terminal value discounted at WACC.
- **`business.finance.dupont_roe_decompose`** (VERIFIED, `local_free`) — 3-Step DuPont Return-on-Equity (ROE) Decomposer: Decompose Return on Equity into Net Profit Margin, Total Asset Turnover, and Financial Leverage multiplier.
- **`business.finance.gross_margin_cohort_ltv`** (VERIFIED, `local_free`) — WACC-Discounted Cohort Customer Lifetime Value (LTV): Compute discounted present-value LTV factoring gross margin %, monthly churn %, and annual cost of capital.
- **`business.finance.loan_amortization`** (VERIFIED, `local_free`) — Fixed-Rate Loan Amortization Schedule: Compute monthly payment, total interest, and principal/interest amortization schedule for a fixed-rate loan.
- **`business.finance.margin_markup_convert`** (VERIFIED, `local_free`) — Gross Margin <-> Markup Pricing Calculator: Compute selling price, profit, and markup percentage from unit cost and target gross margin percentage.
- **`business.finance.npv_irr`** (VERIFIED, `local_free`) — NPV & Internal Rate of Return (IRR) Calculator: Compute Net Present Value at a discount rate and solve Internal Rate of Return (IRR) via bisection over cash flows.
- **`business.finance.payback_period`** (VERIFIED, `local_free`) — Investment Payback Period Calculator: Compute exact fractional payback period in periods from an initial outlay and periodic cash inflows.
- **`business.finance.runway_burn`** (VERIFIED, `local_free`) — Cash Runway & Net Burn Modeler: Simulate monthly cash balance and runway duration given starting cash, operating burn, revenue, and monthly revenue growth.
- **`business.finance.saas_quick_ratio`** (VERIFIED, `local_free`) — SaaS Revenue Quick Ratio & Growth Efficiency Scorer: Compute SaaS Quick Ratio = (New MRR + Expansion MRR) / (Churned MRR + Contraction MRR) and net MRR delta.
- **`business.finance.wacc_cost_capital`** (VERIFIED, `local_free`) — Corporate WACC & Tax-Shield Cost of Capital Calculator: Compute market-weighted WACC from equity value, debt value, cost of equity, pre-tax cost of debt, and tax rate.
- **`business.finance.working_capital_ccc`** (VERIFIED, `local_free`) — Working Capital Cash Conversion Cycle (DIO/DSO/DPO) Analyzer: Compute DIO, DSO, DPO, and net Cash Conversion Cycle (CCC = DIO + DSO - DPO) in days cleanly.
- **`business.financial_modeling.break_even_multiproduct_mix`** (VERIFIED, `local_free`) — Multi-SKU Sales-Mix Weighted Break-Even Revenue Solver: Compute portfolio weighted contribution margin ratio and aggregate dollar break-even point across fixed costs and SKUs.
- **`business.financial_modeling.cap_table_dilution_round`** (VERIFIED, `local_free`) — Equity Financing Round Post-Money & Shareholder Dilution Calculator: Compute post-money valuation, new investor ownership %, and post-round diluted equity percentages for founders.
- **`business.financial_modeling.contribution_margin_sensitivity`** (VERIFIED, `local_free`) — Unit Contribution Margin & Price/Cost Elasticity Solver: Compute baseline unit contribution margin %, plus profit sensitivity to +10% price lift or -10% unit cost cut.
- **`business.financial_modeling.inventory_turnover_dio`** (VERIFIED, `local_free`) — COGS Inventory Turnover & Days Inventory Outstanding Analyzer: Calculate annual inventory turnover ratio and Days Sales in Inventory (365 / turnover) from COGS and begin/end inventory.
- **`business.financial_modeling.irr_newton_bisection_solve`** (VERIFIED, `local_free`) — Safeguarded Bisection Internal Rate of Return (IRR) Solver: Compute exact annual Internal Rate of Return percentage over periodic cashflows using bracketed bisection.
- **`business.financial_modeling.npv_profile_discount_curve`** (VERIFIED, `local_free`) — Cashflow Net Present Value (NPV) Discount Rate Sensitivity Curve: Evaluate NPV across candidate discount rates detecting sign-flip break-even cost-of-capital interval cleanly.
- **`business.financial_modeling.operating_leverage_dol`** (VERIFIED, `local_free`) — Degree of Operating Leverage (DOL) Profit Elasticity Analyzer: Compute Degree of Operating Leverage = contribution_margin / operating_income and projected profit % change for revenue growth.
- **`business.financial_modeling.rule_of_72_compound_double`** (VERIFIED, `local_free`) — Exact vs Rule-of-72 Compounding Doubling-Time Calculator: Compare Rule-of-72 heuristic against exact ln(2)/ln(1+r) doubling periods for annual return rate r%.
- **`business.financial_modeling.working_capital_runway_delta`** (VERIFIED, `local_free`) — Receivables DSO & Payables DPO Working-Capital Cash Unlock Model: Quantify one-time cash unlocked by shortening Accounts Receivable collection days and optimizing AP timing.
- **`business.invoicing.early_payment_apr_equivalent`** (VERIFIED, `local_free`) — B2B Trade Credit Early-Payment Discount APR Analyzer: Calculate effective annualized APR of foregoing trade credit early-payment terms (e.g. 2/10 net 30).
- **`business.invoicing_ops.aging_receivables_buckets`** (VERIFIED, `local_free`) — Accounts Receivable (AR) Days-Past-Due Aging Scheduler: Bucket open customer invoices into current, 1-30, 31-60, 61-90, and 90+ days overdue exposure totals.
- **`business.invoicing_ops.late_fee_interest_calc`** (VERIFIED, `local_free`) — Overdue Invoice Daily Pro-Rata Interest & Late Fee Calculator: Compute exact simple daily interest on overdue B2B invoices subject to grace days and fee caps.
- **`business.invoicing_ops.prorated_subscription_delta`** (VERIFIED, `local_free`) — Mid-Cycle SaaS Plan Upgrade/Downgrade Daily Proration Engine: Compute exact unused credit from current plan and prorated charge for new plan over remaining days in billing cycle.
- **`business.invoicing_ops.sales_tax_jurisdiction_split`** (VERIFIED, `local_free`) — Multi-Rate Line-Item Invoice Tax & Cent-Exact Split: Compute taxable vs exempt invoice line subtotals, jurisdiction tax totals, and cent-rounded grand totals.
- **`business.metrics.rule_of_40_score`** (VERIFIED, `local_free`) — SaaS Rule of 40 Growth + Profitability Evaluator: Compute combined YoY revenue growth percentage plus operating margin percentage against the 40% SaaS benchmark.
- **`business.ops.eoq_inventory`** (VERIFIED, `local_free`) — Economic Order Quantity (EOQ) Optimizer: Compute optimal Economic Order Quantity (EOQ), annual order count, and total inventory holding+ordering cost.
- **`business.ops.invoice_calculate`** (VERIFIED, `local_free`) — Invoice Line-Item & Tax Calculator: Compute line-item totals, discount amount, sales tax/VAT, and invoice total from structured items.
- **`business.ops.monte_carlo_runway`** (VERIFIED, `local_free`) — Monte Carlo Cash Runway & Survival Quantile Simulator: Simulate stochastic monthly cashflow trajectories over N trials to report P10, P50, P90 ending cash and survival rate.
- **`business.ops.pareto_abc_classify`** (VERIFIED, `local_free`) — Inventory / Revenue ABC Pareto SKU Classifier: Sort SKU items by annual value and label Class A (<=80% cumulative), B (80-95%), or C (tail 5%).
- **`business.ops.safety_stock_rop`** (VERIFIED, `local_free`) — Stochastic Inventory Safety Stock & Reorder Point: Calculate inventory Safety Stock and Reorder Point from daily demand std, lead time, and service level Z-score.
- **`business.ops.sprint_capacity_plan`** (VERIFIED, `local_free`) — Engineering Team Effective Sprint Capacity Planner: Compute net deliverable team engineering hours subtracting PTO, ceremony overhead, and on-call reserve.
- **`business.ops.tiered_volume_pricing`** (VERIFIED, `local_free`) — Graduated Volume Tier Pricing Calculator: Compute total order cost and effective unit price across graduated quantity pricing tiers.
- **`business.ops.unit_price_compare`** (VERIFIED, `local_free`) — Procurement Vendor Unit-Cost Comparator: Normalize vendor quotes across different pack quantities and shipping fees to rank lowest effective unit cost.
- **`business.planning.capacity_hiring_ramp`** (VERIFIED, `local_free`) — Quarterly New-Hire Onboarding Ramp Effective FTE Projector: Project effective ramped sales/engineering FTE across future quarters factoring multi-quarter ramp productivity.
- **`business.planning.okr_progress`** (VERIFIED, `local_free`) — OKR Objective & Key-Result Rollup Scorer: Compute normalized [0.0..1.0] progress for each Key Result, weighted Objective score, and at-risk KRs.
- **`business.planning_analytics.arpu_expansion_mix_shift`** (VERIFIED, `local_free`) — MRR Growth Decomposition: Customer Volume vs ARPU Mix Effect: Decompose total MRR change across periods into customer-count volume delta and per-account ARPU expansion/mix effect.
- **`business.planning_analytics.cohort_ltv_cac_sensitivity`** (VERIFIED, `local_free`) — SaaS LTV:CAC Ratio Churn vs CAC Sensitivity Matrix: Generate 2D LTV:CAC ratio grid across candidate monthly churn percentages and customer acquisition costs.
- **`business.planning_analytics.deferred_revenue_asc606_schedule`** (VERIFIED, `local_free`) — ASC 606 Prepaid Contract Deferred-to-Recognized Revenue Schedule: Compute monthly recognized SaaS revenue and ending deferred revenue liability over a prepaid contract term.
- **`business.planning_analytics.gross_margin_mix_bridge`** (VERIFIED, `local_free`) — SKU Gross Margin Price-Volume-Mix Variance Bridge: Compute prior vs current period aggregate gross profit and blended gross margin % bps change cleanly.
- **`business.planning_analytics.pricing_tier_anchor_spread`** (VERIFIED, `local_free`) — Good/Better/Best SaaS Tier Price Ratio & Decoy Gap Auditor: Audit SaaS tier prices for monotonic upgrade progression and step-up multiples across Good/Better/Best plans.
- **`business.planning_analytics.tam_sam_som_funnel`** (VERIFIED, `local_free`) — TAM > SAM > SOM Market Sizing Consistency & Share Checker: Verify Total/Serviceable/Obtainable market estimates satisfy TAM >= SAM >= SOM and compute implied share ratios.
- **`business.pricing.van_westendorp_psm`** (VERIFIED, `local_free`) — Van Westendorp Price Sensitivity Meter Analyzer: Compute median acceptable price band (PMC to PME) and Optimal Price Point (OPP) from Van Westendorp survey responses.
- **`business.sales.magic_number_saas`** (VERIFIED, `local_free`) — SaaS Go-to-Market Magic Number Efficiency Calculator: Evaluate quarterly net new ARR growth divided by prior-quarter S&M spend to score GTM scalability.
- **`business.sales.weighted_pipeline_forecast`** (VERIFIED, `local_free`) — Weighted Sales Pipeline Revenue Forecaster: Calculate stage-probability-weighted expected revenue and unweighted pipeline total across deals.

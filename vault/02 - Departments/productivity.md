---
department_id: productivity
title: "Everyday Productivity"
target_tools: 3500
registered_tools: 55
verified_tools: 55
tags: [department, productivity]
---

# Everyday Productivity (`productivity`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 3,500
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/productivity`

## Taxonomy Subcategories & Families

### Scheduling, Timetables & Task Planning (`time_tasks` — Target: 1,000)
Families: `timetable_gen`, `task_prioritization`, `habit_streak`, `pomodoro_plan`, `calendar_ics`, `study_schedule`

### Budgets, Expenses, Recipes & Travel (`personal_finance_home` — Target: 1,200)
Families: `budget_planner`, `expense_categorizer`, `subscription_audit`, `unit_converter`, `recipe_scaler`, `packing_list`

### Writing, Resumes, Notes & Cleanup (`writing_organization` — Target: 1,300)
Families: `grammar_style_check`, `text_diff_summary`, `resume_ats_check`, `contact_vcard`, `reminder_schedule`, `duplicate_finder`

## Implemented Capabilities

- **`productivity.finance.budget_50_30_20`** (VERIFIED, `local_free`) — Personal Budget Analyzer (50/30/20): Compare categorized personal expenses (needs, wants, savings) against income using the 50/30/20 rule.
- **`productivity.finance.compound_interest`** (VERIFIED, `local_free`) — Compound Interest & Contribution Growth Calculator: Compute final balance, total contributions, and interest earned with monthly compounding and monthly deposits.
- **`productivity.finance.debt_avalanche_plan`** (VERIFIED, `local_free`) — Debt Avalanche vs Snowball Interest Comparison: Compare total months and total interest paid under Avalanche (highest APR first) vs Snowball (lowest balance first).
- **`productivity.finance.emergency_fund_target`** (VERIFIED, `local_free`) — Household Emergency Reserve Coverage Estimator: Compute liquid savings runway in months against essential living costs and remaining target shortfall.
- **`productivity.finance.expense_split_settle`** (VERIFIED, `local_free`) — Group Expense Equal-Split Settlement Solver: Compute fair per-person share and minimal debtor->creditor transfer instructions for shared group expenses.
- **`productivity.finance.mortgage_extra_payment`** (VERIFIED, `local_free`) — Mortgage Prepayment Months & Interest Savings Simulator: Simulate base amortization vs extra monthly principal payments to calculate interest saved and months shortened.
- **`productivity.finance.savings_goal_monthly_deposit`** (VERIFIED, `local_free`) — Target Savings Goal Monthly Deposit Solver: Solve exact monthly contribution needed to grow current balance to a target goal over N months at annual APR.
- **`productivity.finance.subscription_annual_rollup`** (VERIFIED, `local_free`) — Mixed-Cadence Recurring Subscription Spend Rollup: Normalize weekly, monthly, quarterly, and annual subscriptions into total yearly cost and monthly equivalent.
- **`productivity.finance.subscription_audit`** (VERIFIED, `local_free`) — Recurring Subscription Cost Auditor: Normalize recurring subscriptions across weekly, monthly, and annual billing cycles into annualized cost.
- **`productivity.health.ergonomic_break_plan`** (VERIFIED, `local_free`) — Workday Eye & Movement Break Scheduler: Generate 20-20-20 eye micro-breaks and hourly stretch intervals across a deep-work session.
- **`productivity.kitchen.nutrition_macro_calc`** (VERIFIED, `local_free`) — Meal Macronutrient & Caloric Split Calculator: Sum meal protein/carb/fat grams using Atwater factors (4/4/9 kcal/g) and return calorie percentage splits.
- **`productivity.kitchen.recipe_scale`** (VERIFIED, `local_free`) — Recipe Ingredient Scaler: Scale recipe ingredient quantities proportionally from base servings to target servings.
- **`productivity.meetings.agenda_timebox`** (VERIFIED, `local_free`) — Proportional Meeting Agenda Timebox Scheduler: Distribute total meeting minutes across weighted agenda topics with minute offsets.
- **`productivity.notes.action_item_extract`** (VERIFIED, `local_free`) — Markdown Open Task & Owner Action Extractor: Extract unchecked Markdown '- [ ]' items along with inline @owner tags into structured action records.
- **`productivity.notes.obsidian_frontmatter_lint`** (VERIFIED, `local_free`) — Obsidian Note Frontmatter & Tag Linter: Validate Obsidian Markdown YAML frontmatter for valid YAML, non-empty tags, and valid tag naming rules.
- **`productivity.notes.wikilink_graph_audit`** (VERIFIED, `local_free`) — Obsidian Markdown Wikilink Broken-Link Auditor: Scan a mapping of Obsidian note names -> Markdown bodies to find unresolved [[wikilinks]] and orphan notes.
- **`productivity.personal_finance_home.budget_envelope_variance`** (VERIFIED, `local_free`) — Monthly Budget Envelope Planned vs Actual Variance Auditor: Compare planned envelope allocations against actual spend per category and flag overspent buckets.
- **`productivity.personal_finance_home.compound_fire_years`** (VERIFIED, `local_free`) — Target Nest-Egg Compound Savings Horizon (Years to Goal): Compute months and years required for current balance + monthly contributions at annual return % to reach target goal.
- **`productivity.personal_finance_home.debt_snowball_vs_avalanche`** (VERIFIED, `local_free`) — Debt Snowball vs Avalanche Payoff Interest & Months Comparator: Simulate month-by-month debt payoff comparing smallest-balance Snowball vs highest-APR Avalanche total interest.
- **`productivity.personal_finance_home.electricity_kwh_tier_bill`** (VERIFIED, `local_free`) — Progressive Slab-Tiered Household Electricity Utility Bill Estimator: Compute household electric bill across progressive kWh slab rates plus fixed meter charge.
- **`productivity.personal_finance_home.loan_emi_extra_payoff`** (VERIFIED, `local_free`) — Amortized Loan Extra Monthly Payment Payoff & Interest Saver: Compare standard fixed loan amortization against extra monthly principal payments to compute months & interest saved.
- **`productivity.personal_finance_home.rent_vs_buy_horizon_compare`** (VERIFIED, `local_free`) — Multi-Year Rent vs Home Purchase Net Cost & Equity Comparator: Compare cumulative net cost after home equity & opportunity-cost compounding over an N-year holding horizon.
- **`productivity.personal_finance_home.tip_tax_bill_split_exact`** (VERIFIED, `local_free`) — Cent-Exact Tax+Tip Proportional Itemized Bill Splitter: Split tax and tip proportionally across participant subtotals using largest-remainder cent reconciliation so shares sum exactly.
- **`productivity.personal_finance_home.unit_price_best_buy`** (VERIFIED, `local_free`) — Grocery & Household Normalized Unit-Price Best-Buy Comparator: Normalize heterogeneous weight/volume options (g, kg, oz, lb, ml, l) into cost per 100g/100ml ranking best value.
- **`productivity.schedule.free_slot_intersect`** (VERIFIED, `local_free`) — Dual-Calendar Open Meeting Slot Finder: Compute available [start, end] minute windows across a workday given two busy interval lists and min duration.
- **`productivity.schedule.ical_generate`** (VERIFIED, `local_free`) — RFC 5545 iCalendar (.ics) Event Generator: Generate a standard RFC 5545 .ics calendar VEVENT block from event title, start ISO time, and duration.
- **`productivity.schedule.ics_event_duration`** (VERIFIED, `local_free`) — iCalendar (.ics) Meeting Hours Time Auditor: Parse VEVENT DTSTART and DTEND timestamps from .ics iCalendar text to sum scheduled meeting hours.
- **`productivity.schedule.pomodoro_block_pack`** (VERIFIED, `local_free`) — Pomodoro Deep-Work Session & Break Timeline Builder: Generate alternating 25-min focus and 5-min short / 15-min long break blocks starting at a given minute.
- **`productivity.schedule.timetable_pack`** (VERIFIED, `local_free`) — Priority Daily Timetable Scheduler: Pack prioritized tasks with durations into available daily time windows without overlaps.
- **`productivity.schedule.timezone_offset_convert`** (VERIFIED, `local_free`) — UTC Offset Timestamp Converter: Convert an ISO timestamp from source UTC hour offset to target UTC hour offset without external tzdata dependencies.
- **`productivity.study.gpa_weighted_calc`** (VERIFIED, `local_free`) — Credit-Weighted Term & Cumulative GPA Calculator: Compute 4.0-scale weighted GPA across course credit hours and letter grades (A through F).
- **`productivity.study.pomodoro_plan`** (VERIFIED, `local_free`) — Pomodoro Focus & Break Session Planner: Generate a structured Pomodoro study/focus timeline with short breaks and periodic long breaks.
- **`productivity.study.reading_pace_plan`** (VERIFIED, `local_free`) — Book / Course Reading Pace Planner: Calculate daily pages/chapters required and estimated daily minutes to finish reading material by a target day count.
- **`productivity.tasks.eisenhower_prioritize`** (VERIFIED, `local_free`) — Eisenhower Matrix Task Quadrant Classifier: Classify backlog tasks into Do First, Schedule, Delegate, or Eliminate buckets by urgency and importance.
- **`productivity.tasks.markdown_checklist_stats`** (VERIFIED, `local_free`) — Markdown Task Checklist Progress Counter: Parse Markdown '- [ ]' and '- [x]' task items and compute completion count, open items, and completion percentage.
- **`productivity.text.duplicate_lines`** (VERIFIED, `local_free`) — Order-Preserving Line Deduplicator: Remove duplicate lines from text while preserving first-seen order and reporting removed line counts.
- **`productivity.text.word_frequency_clean`** (VERIFIED, `local_free`) — Stopword-Filtered Word Frequency Analyzer: Extract top-K content keywords from text after removing common English stopwords.
- **`productivity.time.habit_streak_longest`** (VERIFIED, `local_free`) — Habit Log Consecutive Streak & Longest Run Analyzer: Analyze completed ISO dates to compute longest consecutive-day habit streak, current trailing streak, and total days.
- **`productivity.time.workdays_between_dates`** (VERIFIED, `local_free`) — Business Workdays Counter with Holiday Exclusions: Count business weekdays cleanly between two ISO YYYY-MM-DD dates inclusive while excluding specified holidays.
- **`productivity.time_tasks.eisenhower_matrix_bucket`** (VERIFIED, `local_free`) — Eisenhower Importance vs Urgency 4-Quadrant Task Sorter: Classify personal/team tasks (importance >=3, urgency >=3) cleanly into do_now, schedule, delegate, or eliminate.
- **`productivity.time_tasks.meeting_cost_calculator`** (VERIFIED, `local_free`) — Team Meeting Salary-Time Cost & Opportunity Hour Estimator: Compute total attendee-hours and fully loaded meeting cost across attendees, durations, and hourly rates.
- **`productivity.time_tasks.streak_adherence_weekly_pct`** (VERIFIED, `local_free`) — Habit Check-In Sequence Longest Streak & Weekly Adherence: Compute current streak, longest consecutive streak, and weekly completion rate from boolean day logs.
- **`productivity.time_tasks.time_entry_billable_rollup`** (VERIFIED, `local_free`) — Timesheet Entry Project Rollup & Billable Utilization Calculator: Summarize timesheet minutes by project into billable hours, utilization %, and invoice totals.
- **`productivity.time_tasks.timeblock_utilization_audit`** (VERIFIED, `local_free`) — Calendar Deep-Work Focus vs Meeting Fragmentation Audit: Summarize daily calendar blocks into deep_work vs meeting minutes and flag maker-schedule focus share %.
- **`productivity.time_tasks.timezone_ics_event_summary`** (VERIFIED, `local_free`) — Calendar Category Time-Allocation Rollup Analyzer: Summarize calendar events by category reporting hours per category and total scheduled hours.
- **`productivity.travel.packing_checklist`** (VERIFIED, `local_free`) — Trip Packing Checklist Generator: Generate a deterministic packing checklist scaled by trip length, climate, and trip purpose.
- **`productivity.travel.timezone_meeting_overlap`** (VERIFIED, `local_free`) — Multi-Timezone Working-Hours Meeting Overlap Finder: Find overlapping UTC hours during which all global participants fall inside [work_start..work_end] local hours.
- **`productivity.writing.markdown_heading_slugs`** (VERIFIED, `local_free`) — GitHub-Style Unique Markdown Anchor Slug Generator: Extract Markdown headings and compute collision-deduplicated #anchor-1 GitHub-compatible TOC links cleanly.
- **`productivity.writing.reading_time_stats`** (VERIFIED, `local_free`) — Document Reading & Speaking Duration Estimator: Compute exact word count, silent reading minutes (238 WPM), spoken talk minutes (135 WPM), and paragraph count.
- **`productivity.writing.resume_ats_match`** (VERIFIED, `local_free`) — Resume-to-Job ATS Keyword Matcher: Compare resume text against a job description to compute keyword match percentage and missing target terms.
- **`productivity.writing_organization.flash_outline_word_targets`** (VERIFIED, `local_free`) — Structured Long-Form Article Section Word-Count Budget Allocator: Distribute a total article word budget proportionally across weighted outline sections cleanly.
- **`productivity.writing_organization.grocery_aisle_dedup_merge`** (VERIFIED, `local_free`) — Multi-Recipe Grocery Ingredient Consolidation & Aisle Sorter: Merge ingredient entries summing matching (item, unit) quantities and grouping alphabetically by store aisle.
- **`productivity.writing_organization.kanban_wip_limit_check`** (VERIFIED, `local_free`) — Kanban Column WIP Limit & Aging Stalled-Card Auditor: Audit Kanban board columns against WIP limits and flag in-progress cards aging past stale_days cleanly.
- **`productivity.writing_organization.obsidian_daily_note_scaffold`** (VERIFIED, `local_free`) — Obsidian Daily Note Frontmatter & Wikilink Markdown Generator: Generate clean Obsidian daily note Markdown with YAML frontmatter, focus goals, and wikilink backlinks.
- **`productivity.writing_organization.reading_time_wpm_est`** (VERIFIED, `local_free`) — Document Word Count & Multi-Pace Reading Time Estimator: Estimate careful, average, and skim reading durations from text word counts and WPM speeds.

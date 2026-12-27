---
department_id: design
title: "Graphics and UI/UX"
target_tools: 2500
registered_tools: 55
verified_tools: 55
tags: [department, design]
---

# Graphics and UI/UX (`design`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 2,500
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/design`

## Taxonomy Subcategories & Families

### Color Science, Palettes & WCAG Contrast (`color_accessibility` — Target: 900)
Families: `wcag_contrast`, `palette_harmony`, `color_blind_sim`, `hex_oklch_convert`

### SVG, Icons, Grids & Design Tokens (`vector_layout` — Target: 850)
Families: `svg_optimize`, `svg_badge_gen`, `modular_type_scale`, `token_export`, `grid_calculator`

### Local Raster Image Processing (`image_processing` — Target: 750)
Families: `image_resize`, `image_histogram`, `thumbnail_gen`, `dominant_colors`, `image_diff`

## Implemented Capabilities

- **`design.a11y.cvd_contrast_audit`** (VERIFIED, `local_free`) — Color-Vision Deficiency Pairwise Contrast Verifier: Transform foreground/background colors under protanopia/deuteranopia matrices and verify AA readability.
- **`design.assets.social_card_png`** (VERIFIED, `local_free`) — Editorial OpenGraph Social & Hero Card Renderer: Generate a crisp 1200x630 editorial summary PNG card with headline, eyebrow badge, and KPI metric tiles.
- **`design.charts.matplotlib_render`** (VERIFIED, `local_free`) — Editorial Matplotlib PNG/SVG Chart Renderer: Render clean editorial bar or line charts to PNG or SVG via Matplotlib using warm minimal styling.
- **`design.charts.svg_donut_chart`** (VERIFIED, `local_free`) — Vector Inline SVG Proportional Donut Chart Renderer: Render an inline vector <svg> donut chart from labeled category counts using stroke-dasharray segments.
- **`design.color.colorblind_simulate`** (VERIFIED, `local_free`) — Color Vision Deficiency Simulator: Transform a hex color through linear-RGB CVD simulation matrices (protanopia, deuteranopia, tritanopia).
- **`design.color.hex_oklch_convert`** (VERIFIED, `local_free`) — sRGB Hex to Perceptual OKLCH Converter: Convert an sRGB hex color to perceptual OKLab and OKLCH (Lightness, Chroma, Hue degrees) coordinates.
- **`design.color.mix_srgb_interpolated`** (VERIFIED, `local_free`) — Linear-Space sRGB Multi-Stop Gradient Swatch Interpolator: Interpolate N smooth intermediate hex color stops in linearized sRGB light space between two #RRGGBB colors.
- **`design.color.palette_harmony`** (VERIFIED, `local_free`) — HSL Harmonic Color Palette Generator: Generate complementary, analogous, triadic, and tint/shade swatches from a base hex color.
- **`design.color.relative_luminance_sort`** (VERIFIED, `local_free`) — WCAG Relative Luminance Palette Ramp Sorter: Sort arbitrary HEX color swatches from lightest to darkest by WCAG 2.2 linearized relative luminance Y.
- **`design.color.tint_shade_ramp`** (VERIFIED, `local_free`) — 50-900 Brand Color Tonal Scale Generator: Synthesize a 10-step (50..900) HEX tint and shade ramp anchored around a brand primary HEX color.
- **`design.color.wcag_contrast`** (VERIFIED, `local_free`) — WCAG 2.2 Color Contrast Checker: Compute exact WCAG 2.2 contrast ratio between foreground and background hex colors and evaluate AA/AAA compliance.
- **`design.color.wcag_large_text_matrix`** (VERIFIED, `local_free`) — UI Palette Foreground-Background WCAG Matrix Evaluator: Compute pairwise WCAG contrast ratios across foreground & background HEX palettes returning AAA/AA/Fail grades.
- **`design.color_accessibility.color_delta_e_cie76`** (VERIFIED, `local_free`) — Perceptual CIELAB CIE76 Delta-E Color Distance Calculator: Compute D65 sRGB->CIELAB coordinates and Euclidean CIE76 Delta-E perceptual difference between two #HEX colors.
- **`design.color_accessibility.color_hex_rgb_hsl_batch`** (VERIFIED, `local_free`) — Design System Token Map CSS Custom-Property Exporter: Convert named HEX color design tokens cleanly into CSS :root custom properties (--name) with RGB channels.
- **`design.color_accessibility.complementary_triadic_palette`** (VERIFIED, `local_free`) — HSL Seed Color Complementary & Triadic Harmony Generator: Compute exact HSL-rotated complementary (+180deg) and triadic (+120deg, +240deg) #RRGGBB swatches from seed hex.
- **`design.color_accessibility.hsv_hsl_color_convert`** (VERIFIED, `local_free`) — sRGB HEX to HSL & HSV Exact Design Token Converter: Convert #RRGGBB colors into CSS HSL (deg, %, %) and HSV/HSB (deg, %, %) values cleanly.
- **`design.color_accessibility.oklch_lightness_ramp_gen`** (VERIFIED, `local_free`) — Perceptual Linear-Light Stepped Monochromatic #HEX Color Ramp: Generate N perceptual tint-to-shade #HEX stops smoothly interpolated in linear sRGB space around a brand seed.
- **`design.color_accessibility.wcag_aa_aaa_matrix`** (VERIFIED, `local_free`) — Theme Palette Pairwise WCAG AA (4.5:1) & AAA (7.0:1) Matrix: Compute pairwise WCAG contrast ratios across named palette HEX tokens classifying AA & AAA accessible pairings.
- **`design.color_accessibility.wcag_focus_indicator_area`** (VERIFIED, `local_free`) — WCAG 2.2 Focus Appearance 2px Perimeter Area Verifier: Verify UI focus outline stroke thickness and area satisfy WCAG 2.2 SC 2.4.13 minimum >= 2px perimeter pixel area.
- **`design.color_accessibility.wcag_ui_component_3to1`** (VERIFIED, `local_free`) — WCAG 2.2 SC 1.4.11 Non-Text UI Control Contrast Auditor: Compute exact WCAG relative-luminance contrast ratio between UI border/icon fill hex and background against 3.0:1.
- **`design.components.elevation_tokens`** (VERIFIED, `local_free`) — Surface Elevation & Layered Shadow Token Generator: Generate physical Y-offset, blur, spread, and 1px hairline border CSS elevation tokens across surface levels.
- **`design.image.aspect_pad_crop_box`** (VERIFIED, `local_free`) — Center-Anchored Exact Aspect Ratio Image Crop Box Calculator: Calculate pixel-exact centered crop box [x1, y1, x2, y2] inside a source canvas to match a target aspect ratio.
- **`design.image.channel_stats_pillow`** (VERIFIED, `local_free`) — Image RGB Per-Channel Brightness & Spread Analyzer: Compute RGB channel means, standard deviations, and dynamic extrema via Pillow ImageStat.
- **`design.image.dominant_palette`** (VERIFIED, `local_free`) — Image Dominant Color Palette Extractor: Quantize a local image with Pillow median-cut to extract its top-K dominant hex colors.
- **`design.image.histogram_luma`** (VERIFIED, `local_free`) — Image Luminance Histogram & Exposure Analyzer: Compute mean luminance, shadow clipping (<10), and highlight clipping (>245) percentages via Pillow and NumPy.
- **`design.image.opencv_edge_stats`** (VERIFIED, `local_free`) — OpenCV Image Sharpness & Edge Density Analyzer: Measure image focus sharpness (Laplacian variance) and Canny edge pixel density using OpenCV.
- **`design.image.pillow_resize_stats`** (VERIFIED, `local_free`) — Local Image Resize & Metadata Tool: Inspect a local raster image via Pillow and optionally write a Lanczos-resized copy preserving aspect ratio.
- **`design.image.visual_regression_diff`** (VERIFIED, `local_free`) — Visual Regression PSNR & Pixel-Diff Comparator: Compare two UI screenshot images pixel-by-pixel via Pillow + NumPy to measure changed percentage and PSNR dB.
- **`design.image_processing.image_aspect_bucket_classify`** (VERIFIED, `local_free`) — Canvas Orientation & Nearest Canonical Ratio Classifier: Classify width x height dimensions into landscape/portrait/square orientation and nearest canonical aspect ratio.
- **`design.image_processing.image_histogram_entropy_pil`** (VERIFIED, `local_free`) — Pillow Luminance Shannon Entropy & Dynamic Contrast Meter: Compute 8-bit grayscale Shannon entropy (0-8 bits/pixel) via Pillow to assess tonal richness vs flat compression.
- **`design.image_processing.image_thumbnail_fit_dims`** (VERIFIED, `local_free`) — Pillow Aspect-Preserving Image Thumbnail Contain-Box Solver: Inspect real image dimensions via Pillow and compute exact aspect-preserving thumbnail size fitting inside max_w x max_h.
- **`design.image_processing.pillow_png_alpha_border_check`** (VERIFIED, `local_free`) — Pillow Transparent PNG Edge-Bleed & Trim Margin Inspector: Inspect outer 1px border alpha pixels of an image to detect clipped graphics or empty transparent margins.
- **`design.layout.aspect_ratio_snap`** (VERIFIED, `local_free`) — UI Frame Dimension & Aspect Ratio Snapper: Snap candidate width/height dimensions onto standard editorial aspect ratios with grid alignment.
- **`design.layout.grid_columns_calc`** (VERIFIED, `local_free`) — Responsive Editorial Grid Geometry Calculator: Calculate exact column width, content width, and multi-span widths for an N-column responsive layout grid.
- **`design.svg.badge_shield_build`** (VERIFIED, `local_free`) — Editorial Flat SVG Status Shield Renderer: Generate a crisp inline flat two-panel SVG status badge without external badge services.
- **`design.svg.sparkline_path`** (VERIFIED, `local_free`) — Inline SVG Sparkline Vector Generator: Normalize a numeric time-series into a crisp inline <svg> polyline sparkline scaled cleanly inside viewBox.
- **`design.tokens.css_raw_color_lint`** (VERIFIED, `local_free`) — CSS Raw Hardcoded Color vs Design Token Auditor: Detect hardcoded hex/rgb literals used outside ':root' CSS custom property definitions.
- **`design.tokens.spacing_scale_audit`** (VERIFIED, `local_free`) — 8pt/4pt Design Spacing Grid Adherence Auditor: Audit pixel spacing measurements extracted from CSS against a base spacing unit (4px or 8px).
- **`design.tokens.w3c_to_tailwind`** (VERIFIED, `local_free`) — W3C Design Tokens to Tailwind v4 @theme Compiler: Compile W3C Design Token JSON ($value/$type) into a Tailwind CSS v4 @theme block.
- **`design.typography.fluid_clamp_css`** (VERIFIED, `local_free`) — Responsive CSS clamp() Fluid Typography Generator: Calculate linear viewport interpolation parameters to emit exact CSS font-size: clamp(min, preferred, max).
- **`design.typography.font_metrics_inspect`** (VERIFIED, `local_free`) — TTF/OTF Font Table & Glyph Metrics Inspector: Inspect OpenType/TrueType font metrics (unitsPerEm, ascender, descender, glyph count, family) using fontTools.
- **`design.typography.line_length_cpl`** (VERIFIED, `local_free`) — Editorial Prose Measure (Characters-Per-Line) Ergonomics Checker: Estimate characters per line from column pixel width and body font size against the 45-75 CPL readability band.
- **`design.typography.modular_scale`** (VERIFIED, `local_free`) — Modular Typography Scale Generator: Compute a typographic size and line-height hierarchy from a base pixel size and modular ratio.
- **`design.vector.grid_gutter_breakpoint_check`** (VERIFIED, `local_free`) — Multi-Breakpoint Editorial Layout Column Parity Validator: Validate that viewport column width >= minimum touch/card threshold across responsive breakpoints.
- **`design.vector.svg_badge`** (VERIFIED, `local_free`) — Flat Editorial SVG Status Badge Generator: Generate a crisp, zero-gradient flat SVG badge for documentation or status headers.
- **`design.vector.svg_clean_inline_style`** (VERIFIED, `local_free`) — SVG Security Sanitizer & Explicit Dimension Normalizer: Strip embedded <script> tags and on* event handler attributes cleanly from SVG markup via lxml.
- **`design.vector.svg_optimize`** (VERIFIED, `local_free`) — SVG Markup Cleaner & Size Optimizer: Strip XML comments, editor metadata tags, and redundant whitespace from SVG markup and compute byte savings.
- **`design.vector.svg_viewbox_normalize`** (VERIFIED, `local_free`) — SVG ViewBox & Coordinate Geometry Inspector: Parse SVG root viewBox, width/height, path primitive count, and intrinsic aspect ratio cleanly.
- **`design.vector_layout.css_box_shadow_parse_tokens`** (VERIFIED, `local_free`) — CSS Box-Shadow Minimalist Opacity & Blur Spread Auditor: Audit CSS box-shadow values rejecting heavy opaque shadows (alpha > 0.16) or harsh blur/spread slop.
- **`design.vector_layout.css_grid_subgrid_span_audit`** (VERIFIED, `local_free`) — CSS Grid Card Span Symmetry & Orphan Last-Row Gap Detector: Audit total grid items and card column spans against track counts to detect dangling partial rows.
- **`design.vector_layout.golden_ratio_layout_split`** (VERIFIED, `local_free`) — Golden Ratio (1.618) Editorial Two-Column Proportion Splitter: Split a container width cleanly by Golden Ratio phi into main column px and sidebar column px minus gutter.
- **`design.vector_layout.spacing_8pt_grid_snap`** (VERIFIED, `local_free`) — 4pt/8pt Design System Spatial Grid Drift & Snapper: Snap pixel spacing tokens cleanly onto base grid multiples (e.g. 4px or 8px) and report off-grid anomalies.
- **`design.vector_layout.svg_path_bbox_estimate`** (VERIFIED, `local_free`) — SVG Path M/L Coordinate Tight Bounding-Box Estimator: Parse absolute SVG path M/L coordinate pairs to compute [min_x, min_y, max_x, max_y] viewBox bounds.
- **`design.vector_layout.svg_path_count_complexity`** (VERIFIED, `local_free`) — SVG DOM Element & Path Primitive Weight Auditor: Inspect SVG markup via lxml counting total XML elements, <path> shapes, and flagging inline bloat.
- **`design.vector_layout.typography_line_height_ratio`** (VERIFIED, `local_free`) — Editorial Typography Font Size, Line Height & Baseline Rhythm: Derive crisp CSS unitless line-height and 4px baseline-aligned px height from font size and measure CPL.

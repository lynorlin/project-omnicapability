---
department_id: web_development
title: "Website Development"
target_tools: 3500
registered_tools: 55
verified_tools: 55
tags: [department, web_development]
---

# Website Development (`web_development`)

Back to [[00 - Home MOC]] | [[18-Layer System Architecture]]

- **Target Allocation:** 3,500
- **Currently Registered:** 55
- **Verified Countable:** 55
- **Module Directory:** `capabilities/web_development`

## Taxonomy Subcategories & Families

### Semantic HTML, CSS & Accessibility (`frontend_markup` — Target: 1,100)
Families: `html_audit`, `css_specificity`, `design_tokens`, `contrast_check`, `aria_audit`, `responsive_breakpoints`

### Backend APIs, Auth & Real-Time (`web_backend_apis` — Target: 1,200)
Families: `rest_scaffold`, `graphql_schema_parse`, `jwt_inspection`, `cors_audit`, `rate_limit_policy`, `openapi_validate`

### SEO, Structured Data & Web Performance (`seo_performance` — Target: 1,200)
Families: `sitemap_gen`, `json_ld_gen`, `robots_txt_check`, `bundle_budget`, `meta_tag_audit`, `asset_manifest`

## Implemented Capabilities

- **`web.api.graphql_sdl_inspect`** (VERIFIED, `local_free`) — GraphQL SDL Schema Inspector: Parse GraphQL Schema Definition Language (SDL) text to extract types, queries, mutations, and enums.
- **`web.api.openapi_coverage_audit`** (VERIFIED, `local_free`) — OpenAPI Spec Completeness Auditor: Audit an OpenAPI JSON document for operations missing operationId, summary/description, or 4xx/5xx error responses.
- **`web.api.pagination_cursor_codec`** (VERIFIED, `local_free`) — HMAC-Signed Keyset Pagination Cursor Codec: Encode or verify an opaque base64url + HMAC-SHA256 keyset pagination cursor cleanly.
- **`web.api.rate_limit_simulate`** (VERIFIED, `local_free`) — Token-Bucket API Rate Limiter Simulator: Simulate a token-bucket rate limiter over request timestamps in seconds, reporting allowed vs HTTP 429 throttled counts.
- **`web.backend.cache_control_parse`** (VERIFIED, `local_free`) — HTTP Cache-Control Header Analyzer: Parse HTTP Cache-Control directives and evaluate public CDN cacheability, max-age TTL, and contradictions.
- **`web.backend.cookie_security_audit`** (VERIFIED, `local_free`) — Set-Cookie Security Header Auditor: Audit HTTP Set-Cookie header strings for missing Secure, HttpOnly, and SameSite attributes.
- **`web.backend.cors_policy_audit`** (VERIFIED, `local_free`) — CORS Configuration Security Auditor: Audit CORS allow_origins and allow_credentials policies for wildcard+credential or insecure HTTP risks.
- **`web.backend.etag_weak_strong_match`** (VERIFIED, `local_free`) — HTTP RFC 9110 If-None-Match Weak/Strong ETag Evaluator: Evaluate HTTP If-None-Match request header against current resource ETag cleanly under RFC 9110 weak comparison.
- **`web.backend.jwt_inspect`** (VERIFIED, `local_free`) — JWT Structural & Security Inspector: Decode a JWT token's header and payload locally without verifying signatures, flagging alg=none or missing exp claims.
- **`web.backend.openapi_breaking_diff`** (VERIFIED, `local_free`) — OpenAPI Schema Breaking-Change Diff Detector: Compare baseline and candidate OpenAPI specification paths/methods to flag removed endpoints or deleted operations.
- **`web.backend.rate_header_rfc_build`** (VERIFIED, `local_free`) — IETF Draft RateLimit HTTP Headers Builder: Construct standard RateLimit-Limit, RateLimit-Remaining, RateLimit-Reset, and Retry-After HTTP headers cleanly.
- **`web.backend.webhook_replay_verify`** (VERIFIED, `local_free`) — Timestamped Webhook Replay & HMAC Signature Verifier: Verify Stripe-style t=timestamp,v1=sig headers for HMAC-SHA256 authenticity and replay tolerance window.
- **`web.frontend.aria_live_audit`** (VERIFIED, `local_free`) — HTML Dynamic Status & ARIA Live-Region Auditor: Inspect HTML alert/status widgets via lxml for aria-live ('polite'|'assertive') and role='status'|'alert'.
- **`web.frontend.css_clamp_fluid_verify`** (VERIFIED, `local_free`) — Fluid CSS clamp(min, vw, max) Viewport Slope Verifier: Compute exact linear CSS clamp(minPx, slope*vw + intercept, maxPx) formula and sample rendered sizes at breakpoints.
- **`web.frontend.css_contrast_token_audit`** (VERIFIED, `local_free`) — CSS Custom Property Foreground-Background Contrast Audit: Extract HEX custom properties (--bg, --fg, --accent) from CSS text and verify paired contrast meets WCAG AA.
- **`web.frontend.css_grid_track_calc`** (VERIFIED, `local_free`) — Responsive CSS Grid Column Width & Gutter Calculator: Compute exact per-column rendered pixel widths inside a CSS Grid given container width, columns, and gap px.
- **`web.frontend.css_specificity`** (VERIFIED, `local_free`) — CSS Selector Specificity Calculator: Compute W3C CSS Selectors Level 4 specificity tuples (id, class/attr/pseudo-class, type/pseudo-element) and rank selectors.
- **`web.frontend.css_token_compile`** (VERIFIED, `local_free`) — Design Token to CSS Variable Compiler: Compile a nested design token dictionary into clean :root CSS custom properties.
- **`web.frontend.html_a11y_audit`** (VERIFIED, `local_free`) — HTML Accessibility (WCAG) Auditor: Audit HTML markup for missing html[lang], missing img[alt], unlabelled inputs, and skipped heading hierarchy.
- **`web.frontend.html_landmarks_check`** (VERIFIED, `local_free`) — HTML5 Semantic Landmarks Auditor: Check HTML documents for core semantic landmarks (<header>, <nav>, <main>, <footer>) for screen-reader navigation.
- **`web.frontend.responsive_srcset_build`** (VERIFIED, `local_free`) — Responsive HTML Image srcset & sizes Markup Builder: Generate responsive <img srcset='...' sizes='...'> HTML markup cleanly from width breakpoints.
- **`web.frontend.svg_icon_sprite_build`** (VERIFIED, `local_free`) — Inline SVG <symbol> Icon Sprite Sheet Bundler: Compile named SVG path icons into a single accessible hidden <svg><symbol> sprite sheet for <use href='#id'> reuse.
- **`web.frontend_markup.aria_button_vs_link_lint`** (VERIFIED, `local_free`) — HTML Interactive Button vs Link & Clickable Div Accessibility Linter: Flag clickable <div> elements lacking role/tabindex and <a> anchors missing href for keyboard navigation.
- **`web.frontend_markup.csp_inline_script_audit`** (VERIFIED, `local_free`) — HTML Inline Script & Event Handler Nonce Migration Linter: Detect inline <script> blocks without src/nonce attributes and inline DOM on*= event attributes in HTML.
- **`web.frontend_markup.dark_mode_css_vars_pair`** (VERIFIED, `local_free`) — CSS Light & Dark Theme Custom Property Generator: Generate semantic :root and [data-theme='dark'] CSS custom property blocks from light/dark token pairs.
- **`web.frontend_markup.form_autocomplete_attr_lint`** (VERIFIED, `local_free`) — HTML Form Input Autocomplete & Label Association Linter: Audit HTML <input> tags for missing type/name or password/email autocomplete attributes (WCAG 1.3.5).
- **`web.frontend_markup.html_heading_outline_lint`** (VERIFIED, `local_free`) — HTML Document <h1>..<h6> Outline & Skip-Level Auditor: Audit HTML heading sequence ensuring single <h1> landmark and zero skipped heading levels per WCAG 1.3.1.
- **`web.frontend_markup.srcset_sizes_breakpoint_lint`** (VERIFIED, `local_free`) — HTML Responsive <img srcset sizes> Width Descriptor Linter: Validate srcset candidate width descriptors ('400w, 800w') are strictly ascending positive widths with matching sizes attribute.
- **`web.frontend_markup.table_scope_headers_lint`** (VERIFIED, `local_free`) — HTML Accessible Data Table <th> Scope Attribute Auditor: Audit HTML <table> markup for <th> header cells missing scope attributes (WCAG 1.3.1 Info and Relationships).
- **`web.perf.asset_bundle_budget`** (VERIFIED, `local_free`) — Frontend JS/CSS/Media Asset Budget Checker: Audit frontend asset sizes in KB by type (js, css, image, font) against strict web performance budgets.
- **`web.perf.lcp_ttfb_budget_audit`** (VERIFIED, `local_free`) — Core Web Vitals LCP Phase Breakdown & Budget Auditor: Sum TTFB, resource load delay, resource load duration, and render delay into LCP ms against the 2500ms Core Web Vitals bar.
- **`web.security.cors_preflight_eval`** (VERIFIED, `local_free`) — CORS Preflight Origin & Credentials Simulator: Evaluate whether a CORS policy permits an incoming Origin + HTTP method safely without wildcard+credentials bugs.
- **`web.security.csrf_samesite_audit`** (VERIFIED, `local_free`) — Session Cookie SameSite & CSRF Token Posture Auditor: Audit session cookie flags (SameSite, HttpOnly, Secure) and CSRF synchronizer token flags against OWASP rules.
- **`web.seo.breadcrumb_jsonld_build`** (VERIFIED, `local_free`) — Schema.org BreadcrumbList JSON-LD Markup Builder: Generate valid schema.org BreadcrumbList JSON-LD structured data script markup from ordered navigation crumbs.
- **`web.seo.canonical_link_audit`** (VERIFIED, `local_free`) — HTML <link rel='canonical'> Uniqueness & HTTPS Auditor: Verify HTML <head> defines exactly one absolute HTTPS rel='canonical' URL via lxml.
- **`web.seo.hreflang_matrix_audit`** (VERIFIED, `local_free`) — Multilingual Hreflang Reciprocity Validator: Check URL-to-hreflang link mappings for x-default fallback and reciprocal bi-directional confirmations.
- **`web.seo.json_ld_generate`** (VERIFIED, `local_free`) — Schema.org JSON-LD Structured Data Generator: Generate valid Schema.org JSON-LD metadata blocks for SoftwareApplication, Article, or Organization.
- **`web.seo.meta_audit`** (VERIFIED, `local_free`) — HTML Head SEO Metadata Auditor: Check title length, meta description presence/length, canonical link, and viewport meta tag in HTML.
- **`web.seo.open_graph_validate`** (VERIFIED, `local_free`) — HTML OpenGraph & Social Meta Tag Auditor: Extract and validate OpenGraph meta tags (og:title, og:description, og:image, og:type) from HTML via lxml.
- **`web.seo.robots_disallow_path_eval`** (VERIFIED, `local_free`) — RFC 9309 robots.txt Longest-Match Crawler Path Evaluator: Evaluate whether a crawler user-agent is permitted to fetch a target URL path under RFC 9309 longest-match precedence.
- **`web.seo.robots_txt_audit`** (VERIFIED, `local_free`) — robots.txt Directive Parser & Path Tester: Parse robots.txt User-agent, Allow, Disallow, and Sitemap rules and evaluate whether a URL path is crawlable.
- **`web.seo.sitemap_xml_generate`** (VERIFIED, `local_free`) — XML Sitemap Generator: Generate an XML sitemap conforming to sitemaps.org protocol from a list of URL entries.
- **`web.seo.url_canonicalize`** (VERIFIED, `local_free`) — SEO URL Query Canonicalizer: Normalize URLs by lowercasing scheme/host, stripping tracking params (utm_*, fbclid, gclid), and sorting query params.
- **`web.seo_performance.critical_css_size_budget`** (VERIFIED, `local_free`) — Above-the-Fold Critical CSS Inline 14KB TCP-Window Budget Check: Minify CSS payload length in bytes and check fit within first-RTT 14KB HTTP slow-start window.
- **`web.seo_performance.jsonld_article_schema_lint`** (VERIFIED, `local_free`) — Schema.org Article JSON-LD Rich-Snippet Readiness Auditor: Audit Article/BlogPosting JSON-LD dicts verifying required SEO properties (headline, datePublished, author, image).
- **`web.seo_performance.jsonld_faqpage_schema_build`** (VERIFIED, `local_free`) — Schema.org FAQPage JSON-LD Rich Snippet Markup Generator: Compile validated question/answer pairs into Google Search compliant Schema.org FAQPage JSON-LD.
- **`web.seo_performance.meta_viewport_a11y_check`** (VERIFIED, `local_free`) — HTML Meta Viewport Pinch-to-Zoom WCAG 1.4.4 Auditor: Verify viewport meta directives do not disable user pinch-to-zoom (user-scalable=no or maximum-scale<=1.0).
- **`web.web_backend_apis.bearer_scope_authorize`** (VERIFIED, `local_free`) — OAuth2 Bearer Token Least-Privilege Scope Gatekeeper: Enforce RFC 6749 space-delimited OAuth2 token scopes against route required_scopes rejecting insufficient privileges.
- **`web.web_backend_apis.cache_control_ttl_eval`** (VERIFIED, `local_free`) — HTTP Cache-Control CDN vs Browser TTL Policy Evaluator: Parse RFC 9111 Cache-Control directives reporting browser max-age, shared CDN s-maxage, no-store, and cacheability.
- **`web.web_backend_apis.cors_vary_origin_cache_check`** (VERIFIED, `local_free`) — CORS Allow-Origin Dynamic Vary Header CDN Cache Poisoning Audit: Verify HTTP responses returning dynamic Access-Control-Allow-Origin also emit Vary: Origin to prevent CDN poisoning.
- **`web.web_backend_apis.cursor_pagination_slice`** (VERIFIED, `local_free`) — Keyset Cursor Pagination Slicer & Next/Prev Cursor Generator: Slice deterministically sorted records by opaque cursor token without offset drift.
- **`web.web_backend_apis.idempotency_key_conflict_eval`** (VERIFIED, `local_free`) — REST API Idempotency-Key Replay vs Payload Mismatch Evaluator: Evaluate incoming Idempotency-Key and canonical request body against stored keys returning 'execute_new', 'replay_cached', or 'conflict_422'.
- **`web.web_backend_apis.jwt_claims_time_window_check`** (VERIFIED, `local_free`) — JWT Standard Time Claims (exp / nbf / iat) Window Validator: Validate JWT numeric date claims (exp, nbf, iat) against reference Unix epoch with configurable clock skew.
- **`web.web_backend_apis.openapi_param_collision_check`** (VERIFIED, `local_free`) — OpenAPI Path Template {Param} vs Declared Parameter Auditor: Verify OpenAPI route path template variables ('/users/{id}') match declared in='path' parameter names cleanly.
- **`web.web_backend_apis.webhook_exponential_retry_plan`** (VERIFIED, `local_free`) — HTTP Webhook Exponential Retry Schedule & Retry-After Respecter: Compute retry delays after 429/503 responses honoring HTTP Retry-After seconds or capped exponential backoff.

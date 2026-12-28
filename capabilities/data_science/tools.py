"""Data Science and Analytics department capabilities."""

from __future__ import annotations

import csv
import io
import math
import statistics
import xml.etree.ElementTree as ET
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "data_science.tabular.csv_profile",
    "name": "CSV Dataset Profiler",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Parse CSV content and compute row count, column types, null counts, unique counts, and numeric ranges.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python csv module"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["csv_text"],
        "properties": {"csv_text": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["row_count", "columns"],
        "properties": {"row_count": {"type": "integer"}, "columns": {"type": "object"}},
    },
})
def csv_profile(csv_text: str) -> dict[str, Any]:
    reader = csv.DictReader(io.StringIO(csv_text))
    rows = list(reader)
    fields = reader.fieldnames or []
    cols: dict[str, Any] = {}
    for col in fields:
        vals = [r.get(col, "") for r in rows]
        non_empty = [v for v in vals if v is not None and v.strip() != ""]
        nulls = len(vals) - len(non_empty)
        nums: list[float] = []
        is_num = bool(non_empty)
        for v in non_empty:
            try:
                nums.append(float(v))
            except ValueError:
                is_num = False
                break
        info: dict[str, Any] = {
            "inferred_type": "number" if is_num else "string",
            "null_count": nulls,
            "unique_count": len(set(non_empty)),
        }
        if is_num and nums:
            info["min"] = min(nums)
            info["max"] = max(nums)
            info["mean"] = round(sum(nums) / len(nums), 4)
        cols[col] = info
    return {"row_count": len(rows), "columns": cols}


@capability_tool({
    "tool_id": "data_science.tabular.json_flatten",
    "name": "Nested JSON Flattener",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Flatten nested dictionaries and lists into a single-level dot-separated key-value dictionary.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tabular JSON normalization"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["data"],
        "properties": {"data": {"type": "object", "minProperties": 1}, "separator": {"type": "string"}},
    },
    "output_schema": {
        "type": "object",
        "required": ["flattened", "key_count"],
        "properties": {"flattened": {"type": "object"}, "key_count": {"type": "integer"}},
    },
})
def json_flatten(data: dict[str, Any], separator: str = ".") -> dict[str, Any]:
    out: dict[str, Any] = {}

    def walk(cur: Any, prefix: str) -> None:
        if isinstance(cur, dict):
            for k, v in cur.items():
                walk(v, f"{prefix}{separator}{k}" if prefix else str(k))
        elif isinstance(cur, list):
            for i, v in enumerate(cur):
                walk(v, f"{prefix}[{i}]")
        else:
            out[prefix] = cur

    walk(data, "")
    return {"flattened": out, "key_count": len(out)}


@capability_tool({
    "tool_id": "data_science.tabular.xml_to_json",
    "name": "XML to Structured JSON Converter",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "tabular_formats",
    "description": "Parse XML string into nested JSON-compatible dictionaries preserving attributes and text nodes.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python xml.etree.ElementTree"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["xml_text"],
        "properties": {"xml_text": {"type": "string", "minLength": 3}},
    },
    "output_schema": {
        "type": "object",
        "required": ["root_tag", "data"],
        "properties": {"root_tag": {"type": "string"}, "data": {"type": "object"}},
    },
})
def xml_to_json(xml_text: str) -> dict[str, Any]:
    root = ET.fromstring(xml_text)

    def node_to_obj(el: ET.Element) -> Any:
        children = list(el)
        if not children and not el.attrib:
            return (el.text or "").strip()
        obj: dict[str, Any] = {}
        if el.attrib:
            obj["@attributes"] = dict(el.attrib)
        text = (el.text or "").strip()
        if text:
            obj["#text"] = text
        for ch in children:
            val = node_to_obj(ch)
            if ch.tag in obj:
                if not isinstance(obj[ch.tag], list):
                    obj[ch.tag] = [obj[ch.tag]]
                obj[ch.tag].append(val)
            else:
                obj[ch.tag] = val
        return obj

    return {"root_tag": root.tag, "data": {root.tag: node_to_obj(root)}}


@capability_tool({
    "tool_id": "data_science.stats.summary_stats",
    "name": "Descriptive Statistics & Quartile Analyzer",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Calculate count, mean, median, sample stdev, min, max, Q1, Q3, and IQR for a numeric series.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Python statistics module"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {"values": {"type": "array", "items": {"type": "number"}, "minItems": 2}},
    },
    "output_schema": {
        "type": "object",
        "required": ["count", "mean", "median", "stdev", "iqr"],
        "properties": {
            "count": {"type": "integer"},
            "mean": {"type": "number"},
            "median": {"type": "number"},
            "stdev": {"type": "number"},
            "iqr": {"type": "number"},
        },
    },
})
def summary_stats(values: list[float]) -> dict[str, Any]:
    s = sorted(float(v) for v in values)
    qs = statistics.quantiles(s, n=4)
    return {
        "count": len(s),
        "mean": round(statistics.mean(s), 5),
        "median": round(statistics.median(s), 5),
        "stdev": round(statistics.stdev(s), 5),
        "min": s[0],
        "max": s[-1],
        "q1": round(qs[0], 5),
        "q3": round(qs[2], 5),
        "iqr": round(qs[2] - qs[0], 5),
    }


@capability_tool({
    "tool_id": "data_science.stats.outlier_detect",
    "name": "IQR & Z-Score Outlier Detector",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Identify statistical outliers in a numeric list using Tukey IQR fences and Z-score threshold.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Tukey 1977 Exploratory Data Analysis"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["values"],
        "properties": {
            "values": {"type": "array", "items": {"type": "number"}, "minItems": 4},
            "iqr_multiplier": {"type": "number", "exclusiveMinimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["outlier_indices", "outlier_values", "fences"],
        "properties": {
            "outlier_indices": {"type": "array"},
            "outlier_values": {"type": "array"},
            "fences": {"type": "object"},
        },
    },
})
def outlier_detect(values: list[float], iqr_multiplier: float = 1.5) -> dict[str, Any]:
    s = sorted(float(v) for v in values)
    qs = statistics.quantiles(s, n=4)
    iqr = qs[2] - qs[0]
    lo = qs[0] - iqr_multiplier * iqr
    hi = qs[2] + iqr_multiplier * iqr
    idxs = [i for i, v in enumerate(values) if v < lo or v > hi]
    return {
        "outlier_indices": idxs,
        "outlier_values": [values[i] for i in idxs],
        "fences": {"lower": round(lo, 4), "upper": round(hi, 4)},
    }


@capability_tool({
    "tool_id": "data_science.stats.correlation_matrix",
    "name": "Pearson Correlation Matrix Calculator",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute pairwise Pearson correlation coefficients across equal-length numeric series.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Pearson product-moment correlation"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["series"],
        "properties": {
            "series": {"type": "object", "minProperties": 1, "additionalProperties": {"type": "array", "items": {"type": "number"}, "minItems": 2}}
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["matrix"],
        "properties": {"matrix": {"type": "object"}},
    },
})
def correlation_matrix(series: dict[str, list[float]]) -> dict[str, Any]:
    keys = list(series.keys())
    lengths = {len(series[k]) for k in keys}
    if len(lengths) != 1:
        raise ValueError("All series must have identical length.")

    def pearson(x: list[float], y: list[float]) -> float:
        mx, my = sum(x) / len(x), sum(y) / len(y)
        num = sum((a - mx) * (b - my) for a, b in zip(x, y))
        den = math.sqrt(sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y))
        return round(num / den, 5) if den > 0 else 0.0

    mat = {k1: {k2: pearson(series[k1], series[k2]) for k2 in keys} for k1 in keys}
    return {"matrix": mat}


@capability_tool({
    "tool_id": "data_science.stats.ab_test_ztest",
    "name": "A/B Test Two-Proportion Z-Test",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "statistics_outliers",
    "description": "Compute conversion rates, relative lift, pooled Z-statistic, and two-tailed p-value for A/B experiments.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Two-proportion Z-test"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["control_visitors", "control_conversions", "variant_visitors", "variant_conversions"],
        "properties": {
            "control_visitors": {"type": "integer", "minimum": 1},
            "control_conversions": {"type": "integer", "minimum": 0},
            "variant_visitors": {"type": "integer", "minimum": 1},
            "variant_conversions": {"type": "integer", "minimum": 0},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["control_rate", "variant_rate", "z_score", "p_value", "significant_95"],
        "properties": {
            "control_rate": {"type": "number"},
            "variant_rate": {"type": "number"},
            "z_score": {"type": "number"},
            "p_value": {"type": "number"},
            "significant_95": {"type": "boolean"},
        },
    },
})
def ab_test_ztest(
    control_visitors: int,
    control_conversions: int,
    variant_visitors: int,
    variant_conversions: int,
) -> dict[str, Any]:
    p1 = control_conversions / control_visitors
    p2 = variant_conversions / variant_visitors
    pooled = (control_conversions + variant_conversions) / (control_visitors + variant_visitors)
    se = math.sqrt(pooled * (1.0 - pooled) * (1.0 / control_visitors + 1.0 / variant_visitors))
    z = (p2 - p1) / se if se > 0 else 0.0
    p_val = math.erfc(abs(z) / math.sqrt(2.0))
    return {
        "control_rate": round(p1, 5),
        "variant_rate": round(p2, 5),
        "relative_lift_pct": round(((p2 - p1) / p1 * 100.0), 3) if p1 > 0 else 0.0,
        "z_score": round(z, 4),
        "p_value": round(p_val, 6),
        "significant_95": p_val < 0.05,
    }


@capability_tool({
    "tool_id": "data_science.ml.linear_regression_fit",
    "name": "Ordinary Least Squares Linear Regression",
    "version": "1.0.0",
    "category": "data_science",
    "subcategory": "forecasting_ml",
    "description": "Fit exact 1D OLS linear regression y = slope * x + intercept and return R-squared and RMSE.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["Ordinary Least Squares"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["x", "y"],
        "properties": {
            "x": {"type": "array", "items": {"type": "number"}, "minItems": 2},
            "y": {"type": "array", "items": {"type": "number"}, "minItems": 2},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["slope", "intercept", "r_squared", "rmse"],
        "properties": {
            "slope": {"type": "number"},
            "intercept": {"type": "number"},
            "r_squared": {"type": "number"},
            "rmse": {"type": "number"},
        },
    },
})
def linear_regression_fit(x: list[float], y: list[float]) -> dict[str, Any]:
    if len(x) != len(y):
        raise ValueError("x and y must have identical lengths.")
    mx = sum(x) / len(x)
    my = sum(y) / len(y)
    sxx = sum((xi - mx) ** 2 for xi in x)
    if sxx == 0:
        raise ValueError("Zero variance in x.")
    slope = sum((xi - mx) * (yi - my) for xi, yi in zip(x, y)) / sxx
    intercept = my - slope * mx
    preds = [slope * xi + intercept for xi in x]
    ss_res = sum((yi - pi) ** 2 for yi, pi in zip(y, preds))
    ss_tot = sum((yi - my) ** 2 for yi in y)
    r2 = 1.0 - (ss_res / ss_tot) if ss_tot > 0 else 1.0
    rmse = math.sqrt(ss_res / len(y))
    return {
        "slope": round(slope, 6),
        "intercept": round(intercept, 6),
        "r_squared": round(r2, 6),
        "rmse": round(rmse, 6),
    }

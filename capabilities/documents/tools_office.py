"""Office (.xlsx, .pptx) and lxml XML/HTML extraction capabilities for Documents & Files."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from core.runtime.engine import capability_tool


@capability_tool({
    "tool_id": "documents.spreadsheets.xlsx_build",
    "name": "Excel (.xlsx) Workbook Builder",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Create a real multi-row .xlsx spreadsheet with headers, tabular values, and optional Excel formulas via XlsxWriter.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["XlsxWriter OOXML Spreadsheet Engine"],
    "dependencies": ["xlsxwriter"],
    "permissions": ["filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["output_path", "sheet_name", "headers", "rows"],
        "properties": {
            "output_path": {"type": "string", "minLength": 1},
            "sheet_name": {"type": "string", "minLength": 1},
            "headers": {"type": "array", "items": {"type": "string"}, "minItems": 1},
            "rows": {"type": "array", "items": {"type": "array"}},
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "row_count"],
        "properties": {"output_path": {"type": "string"}, "row_count": {"type": "integer"}},
    },
})
def xlsx_build(output_path: str, sheet_name: str, headers: list[str], rows: list[list[Any]]) -> dict[str, Any]:
    if not output_path.strip():
        raise ValueError("output_path must not be empty.")
    if not sheet_name.strip():
        raise ValueError("sheet_name must not be empty.")
    import xlsxwriter

    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    wb = xlsxwriter.Workbook(str(out))
    try:
        ws = wb.add_worksheet(sheet_name[:31])
        bold = wb.add_format({"bold": True})
        for col_i, h in enumerate(headers):
            ws.write(0, col_i, h, bold)
        for row_i, row in enumerate(rows, start=1):
            for col_i, val in enumerate(row):
                ws.write(row_i, col_i, val)
    finally:
        wb.close()
    return {"output_path": str(out), "row_count": len(rows)}


@capability_tool({
    "tool_id": "documents.presentations.pptx_build",
    "name": "PowerPoint (.pptx) Presentation Builder",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Generate a real .pptx PowerPoint presentation file from structured slide titles and bullet points via python-pptx.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["python-pptx OpenXML Presentation Library"],
    "dependencies": ["python-pptx"],
    "permissions": ["filesystem:write"],
    "cost_classification": "local_free",
    "security_classification": "workspace_write",
    "input_schema": {
        "type": "object",
        "required": ["output_path", "slides"],
        "properties": {
            "output_path": {"type": "string", "minLength": 1},
            "slides": {
                "type": "array",
                "minItems": 1,
                "items": {
                    "type": "object",
                    "required": ["title"],
                    "properties": {"title": {"type": "string"}, "bullets": {"type": "array", "items": {"type": "string"}}},
                },
            },
        },
    },
    "output_schema": {
        "type": "object",
        "required": ["output_path", "slide_count"],
        "properties": {"output_path": {"type": "string"}, "slide_count": {"type": "integer"}},
    },
})
def pptx_build(output_path: str, slides: list[dict[str, Any]]) -> dict[str, Any]:
    if not output_path.strip():
        raise ValueError("output_path must not be empty.")
    from pptx import Presentation

    prs = Presentation()
    for idx, s in enumerate(slides):
        layout = prs.slide_layouts[0 if idx == 0 else 1]
        slide = prs.slides.add_slide(layout)
        if slide.shapes.title:
            slide.shapes.title.text = s["title"]
        bullets = s.get("bullets") or []
        if bullets and len(slide.placeholders) > 1:
            tf = slide.placeholders[1].text_frame
            tf.text = bullets[0]
            for b in bullets[1:]:
                p = tf.add_paragraph()
                p.text = b
    out = Path(output_path)
    out.parent.mkdir(parents=True, exist_ok=True)
    prs.save(str(out))
    return {"output_path": str(out), "slide_count": len(prs.slides)}


@capability_tool({
    "tool_id": "documents.presentations.pptx_inspect",
    "name": "PowerPoint (.pptx) Slide Text Extractor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Extract slide titles, text paragraphs, and slide count from a local .pptx presentation via python-pptx.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["python-pptx"],
    "dependencies": ["python-pptx"],
    "permissions": ["filesystem:read"],
    "cost_classification": "local_free",
    "security_classification": "safe_read_only",
    "input_schema": {
        "type": "object",
        "required": ["pptx_path"],
        "properties": {"pptx_path": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["slide_count", "slides"],
        "properties": {"slide_count": {"type": "integer"}, "slides": {"type": "array"}},
    },
})
def pptx_inspect(pptx_path: str) -> dict[str, Any]:
    if not pptx_path.strip():
        raise ValueError("pptx_path must not be empty.")
    from pptx import Presentation

    prs = Presentation(pptx_path)
    out = []
    for idx, slide in enumerate(prs.slides, start=1):
        texts = [sh.text.strip() for sh in slide.shapes if getattr(sh, "has_text_frame", False) and sh.text.strip()]
        out.append({"slide": idx, "texts": texts})
    return {"slide_count": len(prs.slides), "slides": out}


@capability_tool({
    "tool_id": "documents.xml.xpath_query",
    "name": "Safe lxml XPath XML Query Engine",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Evaluate XPath 1.0 expressions over XML documents with entity resolution disabled (XXE-safe) via lxml.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["lxml.etree XXE-safe XMLParser"],
    "dependencies": ["lxml"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["xml_text", "xpath"],
        "properties": {"xml_text": {"type": "string", "minLength": 3}, "xpath": {"type": "string", "minLength": 1}},
    },
    "output_schema": {
        "type": "object",
        "required": ["matches", "count"],
        "properties": {"matches": {"type": "array"}, "count": {"type": "integer"}},
    },
})
def xpath_query(xml_text: str, xpath: str) -> dict[str, Any]:
    from lxml import etree

    parser = etree.XMLParser(resolve_entities=False, no_network=True)
    root = etree.fromstring(xml_text.encode("utf-8"), parser=parser)
    raw = root.xpath(xpath)
    matches = [
        (el.text or "").strip() if isinstance(el, etree._Element) else str(el)
        for el in raw
    ]
    return {"matches": matches, "count": len(matches)}


@capability_tool({
    "tool_id": "documents.xml.html_extract_tables",
    "name": "HTML Table Structured Extractor",
    "version": "1.0.0",
    "category": "documents",
    "subcategory": "markdown_html_text",
    "description": "Parse HTML <table> elements cleanly into JSON row matrices via lxml.html.",
    "implementation_status": "verified",
    "verification_status": "verified",
    "source_references": ["lxml.html table extraction"],
    "dependencies": ["lxml"],
    "permissions": ["none"],
    "cost_classification": "local_free",
    "security_classification": "local_compute",
    "input_schema": {
        "type": "object",
        "required": ["html"],
        "properties": {"html": {"type": "string", "minLength": 5}},
    },
    "output_schema": {
        "type": "object",
        "required": ["tables", "table_count"],
        "properties": {"tables": {"type": "array"}, "table_count": {"type": "integer"}},
    },
})
def html_extract_tables(html: str) -> dict[str, Any]:
    from lxml import html as lhtml

    doc = lhtml.fromstring(html)
    tables = []
    for tbl in doc.xpath("self::table | .//table"):
        rows = []
        for tr in tbl.xpath(".//tr"):
            cells = [" ".join(c.text_content().split()) for c in tr.xpath("./th|./td")]
            if cells:
                rows.append(cells)
        tables.append(rows)
    return {"tables": tables, "table_count": len(tables)}

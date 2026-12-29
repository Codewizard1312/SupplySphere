"""PBIR visualContainer JSON builder helpers (Microsoft Fabric PBIR 2.x schema)."""

from __future__ import annotations

import uuid
from typing import Any

VISUAL_SCHEMA = "https://developer.microsoft.com/json-schemas/fabric/item/report/definition/visualContainer/2.0.0/schema.json"

THEME_BG = "#0B1220"
SIDEBAR_BG = "#101A2D"
CARD_BG = "#142238"
ACCENT = "#22D3EE"
ACCENT_BLUE = "#3B82F6"
TEXT_PRIMARY = "#F1F5F9"
TEXT_MUTED = "#94A3B8"
BORDER = "#1E2F4A"


def uid() -> str:
    return uuid.uuid4().hex[:20]


def _lit(val: str) -> dict[str, Any]:
    return {"expr": {"Literal": {"Value": val}}}


def _color(hex_code: str) -> dict[str, Any]:
    return {"solid": {"color": _lit(f"'{hex_code}'")}}


def _col_field(table: str, col: str) -> dict[str, Any]:
    return {
        "field": {
            "Column": {
                "Expression": {"SourceRef": {"Entity": table}},
                "Property": col,
            }
        },
        "queryRef": f"{table}.{col}",
        "nativeQueryRef": col,
    }


def _meas_field(measure: str, table: str = "_Measures") -> dict[str, Any]:
    return {
        "field": {
            "Measure": {
                "Expression": {"SourceRef": {"Entity": table}},
                "Property": measure,
            }
        },
        "queryRef": f"{table}.{measure}",
        "nativeQueryRef": measure,
    }


def _base_container(x: float, y: float, w: float, h: float, z: int, vtype: str, title: str | None = None,
                    bg: str = CARD_BG, border: str = BORDER, radius: int = 8) -> dict[str, Any]:
    vc: dict[str, Any] = {
        "$schema": VISUAL_SCHEMA,
        "name": uid(),
        "position": {"x": x, "y": y, "z": z, "height": h, "width": w, "tabOrder": z},
        "visual": {
            "visualType": vtype,
            "visualContainerObjects": {
                "background": [{"properties": {"show": _lit("true"), "color": _color(bg), "transparency": _lit("0D")}}],
                "border": [{"properties": {"show": _lit("true"), "color": _color(border), "radius": _lit(f"{radius}D"), "width": _lit("1D")}}],
            },
            "drillFilterOtherVisuals": True,
        },
    }
    if title is not None:
        vc["visual"]["visualContainerObjects"]["title"] = [{
            "properties": {
                "show": _lit("true"),
                "text": _lit(f"'{title.replace(chr(39), chr(39)*2)}'"),
                "fontColor": _color(TEXT_PRIMARY),
                "fontSize": _lit("11D"),
                "fontFamily": _lit("'Segoe UI Semibold'"),
            }
        }]
    else:
        vc["visual"]["visualContainerObjects"]["title"] = [{"properties": {"show": _lit("false")}}]
    return vc


def make_rect(x: float, y: float, w: float, h: float, z: int, fill: str, border: str = BORDER, radius: int = 0) -> dict[str, Any]:
    vc = _base_container(x, y, w, h, z, "shape", title=None, bg=fill, border=border, radius=radius)
    vc["visual"]["objects"] = {
        "shape": [{"properties": {"tileShape": _lit("'rectangle'")}}],
        "fill": [{"properties": {"show": _lit("true"), "fillColor": _color(fill)}}],
        "outline": [{"properties": {"show": _lit("false")}}],
    }
    return vc


def make_textbox(x: float, y: float, w: float, h: float, z: int, text: str, font_size: int = 16,
                 color: str = TEXT_PRIMARY, bold: bool = False, bg: str | None = None) -> dict[str, Any]:
    vc = _base_container(x, y, w, h, z, "textbox", title=None,
                         bg=bg if bg else THEME_BG, border=bg if bg else THEME_BG, radius=0)
    if bg is None:
        vc["visual"]["visualContainerObjects"]["background"] = [{"properties": {"show": _lit("false")}}]
        vc["visual"]["visualContainerObjects"]["border"] = [{"properties": {"show": _lit("false")}}]
    vc["visual"]["objects"] = {
        "general": [{
            "properties": {
                "paragraphs": [{
                    "textRuns": [{
                        "value": text,
                        "textStyle": {
                            "fontFamily": "Segoe UI Bold" if bold else "Segoe UI",
                            "fontSize": f"{font_size}pt",
                            "color": color,
                            "fontWeight": "bold" if bold else "normal",
                        },
                    }]
                }]
            }
        }]
    }
    return vc


def make_nav_button(x: float, y: float, w: float, h: float, z: int, label: str, target_page_id: str,
                    active: bool = False) -> dict[str, Any]:
    fill = "#18314F" if active else SIDEBAR_BG
    border = ACCENT if active else SIDEBAR_BG
    txt_col = ACCENT if active else "#CBD5E1"
    vc = _base_container(x, y, w, h, z, "actionButton", title=None, bg=fill, border=border, radius=6)
    vc["visual"]["objects"] = {
        "text": [{
            "properties": {
                "show": _lit("true"),
                "text": _lit(f"'{label.replace(chr(39), chr(39)*2)}'"),
                "fontColor": _color(txt_col),
                "fontSize": _lit("9.5D"),
                "fontFamily": _lit("'Segoe UI Semibold'" if active else "'Segoe UI'"),
                "horizontalAlignment": _lit("'left'"),
            }
        }],
        "fill": [{"properties": {"show": _lit("true"), "fillColor": _color(fill)}}],
        "outline": [{"properties": {"show": _lit("true" if active else "false"), "lineColor": _color(ACCENT)}}],
        "icon": [{"properties": {"show": _lit("false")}}],
    }
    vc["visual"]["visualContainerObjects"]["visualLink"] = [{
        "properties": {
            "show": _lit("true"),
            "type": _lit("'PageNavigation'"),
            "navigationSection": _lit(f"'{target_page_id}'"),
        }
    }]
    return vc


def make_bookmark_button(x: float, y: float, w: float, h: float, z: int, label: str, bookmark_id: str) -> dict[str, Any]:
    vc = _base_container(x, y, w, h, z, "actionButton", title=None, bg="#162A44", border=ACCENT, radius=6)
    vc["visual"]["objects"] = {
        "text": [{
            "properties": {
                "show": _lit("true"),
                "text": _lit(f"'{label}'"),
                "fontColor": _color(ACCENT),
                "fontSize": _lit("9D"),
                "fontFamily": _lit("'Segoe UI Semibold'"),
            }
        }],
        "fill": [{"properties": {"show": _lit("true"), "fillColor": _color("#162A44")}}],
        "icon": [{"properties": {"show": _lit("false")}}],
    }
    vc["visual"]["visualContainerObjects"]["visualLink"] = [{
        "properties": {
            "show": _lit("true"),
            "type": _lit("'Bookmark'"),
            "bookmark": _lit(f"'{bookmark_id}'"),
        }
    }]
    return vc


def make_kpi_card(x: float, y: float, w: float, h: float, z: int, measure: str, label: str,
                  accent: str = ACCENT) -> dict[str, Any]:
    vc = _base_container(x, y, w, h, z, "card", title=label, bg=CARD_BG, border=BORDER, radius=8)
    vc["visual"]["query"] = {
        "queryState": {
            "Values": {"projections": [_meas_field(measure)]}
        }
    }
    vc["visual"]["objects"] = {
        "labels": [{
            "properties": {
                "color": _color(TEXT_PRIMARY),
                "fontSize": _lit("19D"),
                "fontFamily": _lit("'Segoe UI Bold'"),
            }
        }],
        "categoryLabels": [{"properties": {"show": _lit("false")}}],
    }
    vc["visual"]["visualContainerObjects"]["title"] = [{
        "properties": {
            "show": _lit("true"),
            "text": _lit(f"'{label.replace(chr(39), chr(39)*2)}'"),
            "fontColor": _color(accent),
            "fontSize": _lit("9.5D"),
            "fontFamily": _lit("'Segoe UI Semibold'"),
        }
    }]
    return vc


def make_slicer(x: float, y: float, w: float, h: float, z: int, table: str, col: str, title: str,
                mode: str = "Dropdown") -> dict[str, Any]:
    vc = _base_container(x, y, w, h, z, "slicer", title=title, bg=SIDEBAR_BG, border=BORDER, radius=6)
    vc["visual"]["query"] = {"queryState": {"Values": {"projections": [_col_field(table, col)]}}}
    vc["visual"]["objects"] = {
        "data": [{"properties": {"mode": _lit(f"'{mode}'")}}],
        "header": [{"properties": {"show": _lit("false")}}],
        "items": [{"properties": {"fontColor": _color(TEXT_PRIMARY), "background": _color(SIDEBAR_BG), "textSize": _lit("9D")}}],
    }
    vc["visual"]["visualContainerObjects"]["title"] = [{
        "properties": {"show": _lit("true"), "text": _lit(f"'{title}'"), "fontColor": _color(ACCENT), "fontSize": _lit("8.5D")}
    }]
    return vc


def make_chart(x: float, y: float, w: float, h: float, z: int, vtype: str, title: str,
               category: tuple[str, str] | None, measures: list[str],
               series: tuple[str, str] | None = None,
               extra_x: str | None = None, extra_y: str | None = None) -> dict[str, Any]:
    vc = _base_container(x, y, w, h, z, vtype, title=title, bg=CARD_BG, border=BORDER, radius=8)
    qs: dict[str, Any] = {}
    if vtype == "scatterChart":
        if category:
            qs["Category"] = {"projections": [_col_field(*category)]}
        if extra_x:
            qs["X"] = {"projections": [_meas_field(extra_x)]}
        if extra_y:
            qs["Y"] = {"projections": [_meas_field(extra_y)]}
        if measures:
            qs["Size"] = {"projections": [_meas_field(measures[0])]}
        if series:
            qs["Series"] = {"projections": [_col_field(*series)]}
    elif vtype == "donutChart":
        if category:
            qs["Category"] = {"projections": [_col_field(*category)]}
        qs["Y"] = {"projections": [_meas_field(m) for m in measures]}
    else:
        if category:
            qs["Category"] = {"projections": [_col_field(*category)]}
        qs["Y"] = {"projections": [_meas_field(m) for m in measures]}
        if series:
            qs["Series"] = {"projections": [_col_field(*series)]}
    vc["visual"]["query"] = {"queryState": qs}
    return vc


def make_table(x: float, y: float, w: float, h: float, z: int, title: str,
               fields: list[tuple[str, str, bool]]) -> dict[str, Any]:
    """fields: list of (table, col_or_measure, is_measure)."""
    vc = _base_container(x, y, w, h, z, "tableEx", title=title, bg=CARD_BG, border=BORDER, radius=8)
    projs = [_meas_field(name, tbl) if is_m else _col_field(tbl, name) for tbl, name, is_m in fields]
    vc["visual"]["query"] = {"queryState": {"Values": {"projections": projs}}}
    return vc

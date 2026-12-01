"""Reusable helpers for native, fully editable finance-deck PowerPoint slides.

All geometry arguments are in inches.  Diagram node geometry is normalized to
0..1 inside the box supplied to :func:`add_shape_diagram`: ``x``/``y`` are the
top-left corner (unless ``anchor`` is ``"center"``) and ``w``/``h`` are sizes.

Everything produced here is a real PowerPoint shape, text box, connector, or
chart -- there are no screenshots or embedded raster images.
"""

import os

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import (
    XL_CHART_TYPE,
    XL_LABEL_POSITION,
    XL_LEGEND_POSITION,
    XL_MARKER_STYLE,
)
from pptx.enum.dml import MSO_LINE_DASH_STYLE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, MSO_AUTO_SIZE, PP_ALIGN
from pptx.oxml import parse_xml
from pptx.oxml.ns import nsdecls
from pptx.oxml.xmlchemy import OxmlElement
from pptx.util import Inches, Pt

NAVY = "0B1B33"
TEAL = "19B3A6"
AMBER = "F2A900"
RED = "E5484D"
PURPLE = "8B5CF6"
OFFWHITE = "F5F7FA"

PALETTE = (TEAL, AMBER, RED, PURPLE, OFFWHITE)
MUTED = "93A5BC"
GRID = "1F3858"
FONT = "Aptos"
SLIDE_W = 13.333
SLIDE_H = 7.5

_NODE_SHAPES = {
    "box": MSO_SHAPE.ROUNDED_RECTANGLE,
    "diamond": MSO_SHAPE.DIAMOND,
    "oval": MSO_SHAPE.OVAL,
    "note": MSO_SHAPE.ROUNDED_RECTANGLE,
    "terminal": MSO_SHAPE.ROUNDED_RECTANGLE,
}
_NODE_COLORS = {
    "box": TEAL,
    "diamond": AMBER,
    "oval": PURPLE,
    "note": AMBER,
    "terminal": TEAL,
}
_DASHES = {
    "solid": MSO_LINE_DASH_STYLE.SOLID,
    "dash": MSO_LINE_DASH_STYLE.DASH,
    "dashed": MSO_LINE_DASH_STYLE.DASH,
    "long": MSO_LINE_DASH_STYLE.LONG_DASH,
    "dot": MSO_LINE_DASH_STYLE.ROUND_DOT,
    "dotted": MSO_LINE_DASH_STYLE.ROUND_DOT,
    "dashdot": MSO_LINE_DASH_STYLE.DASH_DOT,
    "dash_dot": MSO_LINE_DASH_STYLE.DASH_DOT,
}
_CHART_TYPES = {
    "bar": XL_CHART_TYPE.COLUMN_CLUSTERED,
    "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
    "horizontal_bar": XL_CHART_TYPE.BAR_CLUSTERED,
    "line": XL_CHART_TYPE.LINE_MARKERS,
    "pie": XL_CHART_TYPE.PIE,
    "radar": XL_CHART_TYPE.RADAR,
    "stacked_bar": XL_CHART_TYPE.COLUMN_STACKED,
    "horizontal_stacked_bar": XL_CHART_TYPE.BAR_STACKED,
}


def _rgb(value, default=OFFWHITE):
    """Coerce a hex string, RGBColor, or 3-tuple into RGBColor."""
    if isinstance(value, RGBColor):
        return value
    if isinstance(value, (tuple, list)) and len(value) == 3:
        try:
            return RGBColor(int(value[0]), int(value[1]), int(value[2]))
        except (TypeError, ValueError):
            return RGBColor.from_string(default)
    text = str(value or "").strip().lstrip("#")
    if len(text) == 6:
        try:
            return RGBColor.from_string(text)
        except (ValueError, TypeError):
            pass
    return RGBColor.from_string(default)


def _blend(first, second, amount):
    """Mix two colors; amount=0 keeps first, amount=1 keeps second."""
    a, b = _rgb(first), _rgb(second)
    amount = max(0.0, min(1.0, float(amount)))
    return RGBColor(*[
        int(round(a[i] * (1.0 - amount) + b[i] * amount)) for i in range(3)
    ])


def _contrast(color):
    """Return a readable text color for a filled shape."""
    rgb = _rgb(color)
    luminance = (0.2126 * rgb[0] + 0.7152 * rgb[1] + 0.0722 * rgb[2]) / 255.0
    return NAVY if luminance > 0.58 else OFFWHITE


def _float(value, default=0.0):
    try:
        return float(value)
    except (TypeError, ValueError):
        return default


def _value(value):
    """Finance-friendly numeric coercion: None/invalid become 0.0."""
    if isinstance(value, (int, float)):
        return float(value)
    text = str(value or "").strip().replace(",", "").replace("$", "")
    if text.endswith("%"):
        text = text[:-1]
    return _float(text, 0.0)


def _font(run, size, color, bold=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bool(bold)
    run.font.color.rgb = _rgb(color)


def _shape_text(shape, text, size, color, bold=False,
                align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, margin=0.06):
    """Replace a shape's text frame with one styled paragraph."""
    frame = shape.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.vertical_anchor = anchor
    frame.margin_left = Inches(margin)
    frame.margin_right = Inches(margin)
    frame.margin_top = Inches(0.02)
    frame.margin_bottom = Inches(0.02)
    paragraph = frame.paragraphs[0]
    paragraph.alignment = align
    paragraph.space_before = Pt(0)
    paragraph.space_after = Pt(0)
    _font(paragraph.add_run(), size, color, bold)
    paragraph.runs[0].text = str(text if text is not None else "")
    return shape


def _textbox(slide, x, y, cx, cy, text, size, color, bold=False,
             align=PP_ALIGN.LEFT, anchor=MSO_ANCHOR.MIDDLE, margin=0.02):
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(cx), Inches(cy)
    )
    return _shape_text(box, text, size, color, bold, align, anchor, margin)


def new_wide_slide(prs):
    """Append a blank 13.333x7.5 inch slide with a dark navy background."""
    prs.slide_width = Inches(SLIDE_W)
    prs.slide_height = Inches(SLIDE_H)
    layout = prs.slide_layouts[6] if len(prs.slide_layouts) > 6 \
        else prs.slide_layouts[-1]
    slide = prs.slides.add_slide(layout)
    background = slide.background.fill
    background.solid()
    background.fore_color.rgb = _rgb(NAVY)
    return slide


def add_slide_chrome(slide, title, kicker, part, page_no, total, accent=None):
    """Add kicker, title, part tag, accent rule, and footer. Returns slide."""
    accent_rgb = _rgb(accent, TEAL)
    heading = str(title or "")
    title_size = 30 if len(heading) <= 48 else (25 if len(heading) <= 72 else 21)

    _textbox(slide, 0.62, 0.24, 9.6, 0.32,
             str(kicker or "").upper(), 12, AMBER, True)
    _textbox(slide, 0.62, 0.60, 11.7, 0.82,
             heading, title_size, OFFWHITE, True)

    rule = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.62), Inches(1.51),
        Inches(12.08), Inches(0.035)
    )
    rule.fill.solid()
    rule.fill.fore_color.rgb = accent_rgb
    rule.line.fill.background()

    tag = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(10.55), Inches(0.22),
        Inches(2.15), Inches(0.48)
    )
    tag.fill.solid()
    tag.fill.fore_color.rgb = accent_rgb
    tag.line.fill.background()
    _shape_text(tag, str(part or ""), 11, _contrast(accent_rgb), True,
                PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, 0.04)

    footer = "PART {}".format(part) if part else ""
    _textbox(slide, 0.62, 7.02, 6.0, 0.28, footer, 9, MUTED)
    _textbox(slide, 10.30, 7.02, 2.40, 0.28,
             "{} / {}".format(page_no, total), 9, MUTED,
             align=PP_ALIGN.RIGHT)
    return slide


def add_shape_diagram(slide, spec, x, y, cx, cy):
    """Render a normalized node/edge spec with native shapes and connectors.

    Returns the list of created shapes in paint order (connectors, nodes, then
    edge labels).  Unknown node kinds fall back to rounded rectangles.
    """
    spec = spec or {}
    nodes = []
    for index, node in enumerate(spec.get("nodes") or []):
        if not isinstance(node, dict):
            continue
        nx = _float(node.get("x"), 0.5)
        ny = _float(node.get("y"), 0.5)
        nw = _float(node.get("w"), 0.2)
        nh = _float(node.get("h"), 0.15)
        if nw <= 0 or nh <= 0:
            continue
        centered = str(node.get("anchor", "topleft")).lower() in ("center", "centre")
        left = nx - nw / 2.0 if centered else nx
        top = ny - nh / 2.0 if centered else ny
        px, py = x + left * cx, y + top * cy
        pw, ph = nw * cx, nh * cy
        nodes.append({
            "node": node,
            "id": str(node.get("id", "node{}".format(index + 1))),
            "kind": str(node.get("kind") or "box").lower(),
            "x": px, "y": py, "w": pw, "h": ph,
            "mid_x": px + pw / 2.0, "mid_y": py + ph / 2.0,
        })

    by_id = {item["id"]: item for item in nodes}
    edges = [edge for edge in (spec.get("edges") or [])
             if isinstance(edge, dict)]
    created = []

    # Connectors first, so nodes sit on top of the lines they join.
    for edge in edges:
        source = by_id.get(str(edge.get("from")))
        target = by_id.get(str(edge.get("to")))
        if source is None or target is None:
            continue
        curved = str(edge.get("curve", "")).lower() in ("1", "true", "yes")
        connector = slide.shapes.add_connector(
            MSO_CONNECTOR.CURVE if curved else MSO_CONNECTOR.STRAIGHT,
            Inches(source["mid_x"]), Inches(source["mid_y"]),
            Inches(target["mid_x"]), Inches(target["mid_y"]),
        )
        connector.line.color.rgb = _rgb(edge.get("color"), MUTED)
        connector.line.width = Pt(1.8)
        dash = str(edge.get("dash") or "").lower()
        if dash:
            connector.line.dash_style = _DASHES.get(
                dash, MSO_LINE_DASH_STYLE.SOLID
            )
        # python-pptx has no public arrowhead API; DrawingML tailEnd is the
        # arrow at the destination end of the connector.
        arrow = OxmlElement("a:tailEnd")
        arrow.set("type", "triangle")
        arrow.set("w", "med")
        arrow.set("len", "med")
        connector.line._get_or_add_ln().append(arrow)
        created.append(connector)

    for index, item in enumerate(nodes):
        node, kind = item["node"], item["kind"]
        shape = slide.shapes.add_shape(
            _NODE_SHAPES.get(kind, MSO_SHAPE.ROUNDED_RECTANGLE),
            Inches(item["x"]), Inches(item["y"]),
            Inches(item["w"]), Inches(item["h"]),
        )
        base = _rgb(node.get("color"), _NODE_COLORS.get(kind, TEAL))
        if kind == "note":
            fill, outline = _blend(NAVY, AMBER, 0.20), AMBER
        else:
            fill, outline = base, _blend(base, OFFWHITE, 0.30)
        shape.fill.solid()
        shape.fill.fore_color.rgb = fill
        shape.line.color.rgb = _rgb(outline, MUTED)
        shape.line.width = Pt(2.0 if kind == "terminal" else 1.1)
        size = int(round(min(18, max(8, min(item["w"] * 14,
                                             item["h"] * 30)))))
        _shape_text(shape, node.get("label", ""), size, _contrast(fill), True,
                    PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE, 0.05)
        created.append(shape)

    # Labels painted last so they stay legible over crossing connectors.
    for edge in edges:
        label = edge.get("label")
        if label is None or not str(label).strip():
            continue
        source = by_id.get(str(edge.get("from")))
        target = by_id.get(str(edge.get("to")))
        if source is None or target is None:
            continue
        text = str(label)
        mid_x = (source["mid_x"] + target["mid_x"]) / 2.0
        mid_y = (source["mid_y"] + target["mid_y"]) / 2.0
        width = min(2.0, max(0.55, 0.11 * len(text) + 0.30))
        tag = _textbox(slide, mid_x - width / 2.0, mid_y - 0.16,
                       width, 0.32, text, 9, MUTED, True,
                       PP_ALIGN.CENTER)
        tag.fill.solid()
        tag.fill.fore_color.rgb = _rgb(NAVY)
        tag.line.fill.background()
        created.append(tag)

    return created


def _chart_background_xml(rgb):
    return parse_xml(
        '<c:spPr {}><a:solidFill><a:srgbClr val="{}"/></a:solidFill>'
        '<a:ln><a:noFill/></a:ln></c:spPr>'.format(nsdecls("c", "a"), str(rgb))
    )


def _style_chart_background(chart):
    """Match the chart and plot areas to the navy slide background."""
    space = chart._chartSpace
    for old in space.xpath("./c:spPr"):
        space.remove(old)
    space.insert_element_before(
        _chart_background_xml(NAVY), "c:txPr", "c:externalData",
        "c:printSettings", "c:userShapes", "c:extLst",
    )
    areas = space.xpath("./c:chart/c:plotArea")
    if areas:
        area = areas[0]
        for old in area.xpath("./c:spPr"):
            area.remove(old)
        area.insert_element_before(
            _chart_background_xml(NAVY), "c:dTable", "c:extLst"
        )


def _style_axis(axis, fmt=None, grid=True):
    try:
        axis.format.line.color.rgb = _rgb(GRID)
        axis.format.line.width = Pt(0.75)
    except (AttributeError, ValueError):
        pass
    try:
        labels = axis.tick_labels
        labels.font.name = FONT
        labels.font.size = Pt(10)
        labels.font.color.rgb = _rgb(MUTED)
        if fmt:
            labels.number_format = str(fmt)
            labels.number_format_is_linked = False
    except (AttributeError, ValueError):
        pass
    if grid:
        try:
            axis.has_major_gridlines = True
            lines = axis.major_gridlines.format.line
            lines.color.rgb = _rgb(GRID)
            lines.width = Pt(0.5)
        except (AttributeError, ValueError):
            pass


def add_native_chart(slide, spec, x, y, cx, cy):
    """Add an editable native chart. Returns the chart GraphicFrame.

    ``kind`` accepts bar (clustered columns), line, pie, radar, stacked_bar,
    and the explicit horizontal_bar / horizontal_stacked_bar variants.
    Missing or non-numeric values become zero; empty categories get a single
    placeholder slot so the chart still opens cleanly.
    """
    spec = spec or {}
    kind = str(spec.get("kind") or "bar").strip().lower().replace(" ", "_")
    chart_type = _CHART_TYPES.get(kind, XL_CHART_TYPE.COLUMN_CLUSTERED)

    categories = [str(c) if c is not None else ""
                  for c in (spec.get("categories") or [])]
    series_specs = [s for s in (spec.get("series") or [])
                    if isinstance(s, dict)]
    lengths = [len(s.get("values") or []) for s in series_specs]
    count = max([len(categories)] + lengths + [0]) or 1
    categories += [""] * (count - len(categories))

    data = CategoryChartData()
    data.categories = categories[:count]
    for index, series_spec in enumerate(series_specs):
        values = [_value(v) for v in (series_spec.get("values") or [])]
        values += [0.0] * (count - len(values))
        data.add_series(
            str(series_spec.get("name") or "Series {}".format(index + 1)),
            values[:count],
        )
    if not series_specs:
        data.add_series("", [0.0] * count)

    frame = slide.shapes.add_chart(
        chart_type, Inches(x), Inches(y), Inches(cx), Inches(cy), data
    )
    chart = frame.chart
    _style_chart_background(chart)

    chart.font.name = FONT
    chart.font.size = Pt(11)
    chart.font.color.rgb = _rgb(OFFWHITE)

    if spec.get("title"):
        chart.has_title = True
        title_frame = chart.chart_title.text_frame
        title_frame.text = str(spec["title"])
        for run in title_frame.paragraphs[0].runs:
            _font(run, 13, OFFWHITE, True)
    else:
        chart.has_title = False

    show_legend = spec.get("legend")
    if show_legend is None:
        show_legend = len(series_specs) > 1 or kind == "pie"
    chart.has_legend = bool(show_legend)
    if chart.has_legend:
        chart.legend.position = (
            XL_LEGEND_POSITION.RIGHT if kind == "pie"
            else XL_LEGEND_POSITION.BOTTOM
        )
        chart.legend.include_in_layout = False
        chart.legend.font.name = FONT
        chart.legend.font.size = Pt(10)
        chart.legend.font.color.rgb = _rgb(OFFWHITE)

    fmt = spec.get("number_format")
    show_labels = bool(spec.get("show_labels"))
    for plot in chart.plots:
        try:
            plot.gap_width = 55
        except (AttributeError, ValueError):
            pass
        plot.has_data_labels = show_labels
        if not show_labels:
            continue
        labels = plot.data_labels
        labels.font.name = FONT
        labels.font.size = Pt(9)
        labels.font.color.rgb = _rgb(OFFWHITE)
        if fmt:
            labels.number_format = str(fmt)
            labels.number_format_is_linked = False
        if kind == "pie":
            labels.show_percentage = True
            labels.show_value = False
            labels.show_category_name = True
        else:
            labels.show_value = True
        try:
            labels.position = (
                XL_LABEL_POSITION.BEST_FIT if kind in ("pie", "radar")
                else XL_LABEL_POSITION.OUTSIDE_END
            )
        except (AttributeError, ValueError):
            pass

    axes = []
    for name in ("category_axis", "value_axis"):
        try:
            axes.append((name, getattr(chart, name)))
        except (AttributeError, ValueError):
            continue  # Pie and some other charts have no category axis.
    for name, axis in axes:
        value_axis = name == "value_axis"
        _style_axis(axis, fmt if value_axis else None, grid=value_axis)

    colors = list(spec.get("colors") or []) or list(PALETTE)
    point_colors = [_rgb(c, TEAL) for c in colors] or [_rgb(TEAL)]
    for index, series in enumerate(chart.series):
        color = _rgb(colors[index % len(colors)], PALETTE[index % len(PALETTE)])
        if kind == "line":
            series.format.line.color.rgb = color
            series.format.line.width = Pt(2.5)
            try:
                marker = series.marker
                marker.style = XL_MARKER_STYLE.CIRCLE
                marker.size = 6
                marker.format.fill.solid()
                marker.format.fill.fore_color.rgb = color
                marker.format.line.color.rgb = color
            except (AttributeError, ValueError):
                pass
        else:
            series.format.fill.solid()
            series.format.fill.fore_color.rgb = color
        if kind == "pie":
            for point_index, point in enumerate(series.points):
                point.format.fill.solid()
                point.format.fill.fore_color.rgb = \
                    point_colors[point_index % len(point_colors)]
    return frame


def add_kpi(slide, label, value, sub, x, y, cx, cy, color=None):
    """Add a native KPI card; returns the card shape."""
    accent = _rgb(color, TEAL)
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
        Inches(cx), Inches(cy)
    )
    card.fill.solid()
    card.fill.fore_color.rgb = _blend(NAVY, accent, 0.12)
    card.line.color.rgb = _blend(accent, NAVY, 0.25)
    card.line.width = Pt(1.0)

    stripe = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x), Inches(y + 0.07),
        Inches(0.055), Inches(max(0.1, cy - 0.14))
    )
    stripe.fill.solid()
    stripe.fill.fore_color.rgb = accent
    stripe.line.fill.background()

    _textbox(slide, x + 0.18, y + 0.08, cx - 0.32, 0.26,
             str(label or "").upper(), 10, MUTED, True)
    _textbox(slide, x + 0.18, y + 0.33, cx - 0.32,
             max(0.38, cy * 0.43), str(value if value is not None else ""),
             int(max(18, min(40, cy * 28))), accent, True)
    _textbox(slide, x + 0.18, y + cy - 0.36, cx - 0.32, 0.28,
             str(sub or ""), 10, OFFWHITE)
    return card


def add_nav_button(slide, label, x, y, cx, cy, target_slide=None, color=None):
    """Add a native button; optionally wire a slide-jump click action."""
    accent = _rgb(color, TEAL)
    button = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
        Inches(cx), Inches(cy)
    )
    button.fill.solid()
    button.fill.fore_color.rgb = accent
    button.line.color.rgb = _blend(accent, OFFWHITE, 0.30)
    button.line.width = Pt(1.0)
    _shape_text(button, label, int(max(10, min(16, cy * 26))),
                _contrast(accent), True, PP_ALIGN.CENTER, MSO_ANCHOR.MIDDLE,
                0.04)
    if target_slide is not None:
        button.click_action.target_slide = target_slide
    return button


def add_bullets(slide, items, x, y, cx, cy, size=18, color=None,
                spacing=1.15):
    """Add a native bulleted text box using real DrawingML bullet characters."""
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(cx), Inches(cy)
    )
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.auto_size = MSO_AUTO_SIZE.NONE
    frame.margin_left = Inches(0.05)
    frame.margin_right = Inches(0.05)
    frame.margin_top = Inches(0.03)
    frame.margin_bottom = Inches(0.03)

    text_color = _rgb(color, OFFWHITE)
    size = _float(size, 18)
    spacing = _float(spacing, 1.15)
    lines = []
    for item in (items or []):
        text = str(item).strip()
        if text.startswith("•"):
            text = text[1:].strip()
        if text:
            lines.append(text)
    if not lines:
        lines = [""]

    for index, text in enumerate(lines):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.level = 0
        paragraph.line_spacing = spacing
        paragraph.space_after = Pt(max(2.0, size * 0.25 * spacing))
        properties = paragraph._p.get_or_add_pPr()
        properties.set("marL", str(Inches(0.28)))
        properties.set("indent", str(-Inches(0.18)))
        bullet_font = OxmlElement("a:buFont")
        bullet_font.set("typeface", FONT)
        properties.append(bullet_font)
        bullet = OxmlElement("a:buChar")
        bullet.set("char", "•")
        properties.append(bullet)
        _font(paragraph.add_run(), size, text_color)
        paragraph.runs[0].text = text
    return box


def add_callout(slide, text, x, y, cx, cy, color=None):
    """Add a highlighted native note with an accent bar; returns the shape."""
    accent = _rgb(color, AMBER)
    note = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE, Inches(x), Inches(y),
        Inches(cx), Inches(cy)
    )
    note.fill.solid()
    note.fill.fore_color.rgb = _blend(NAVY, accent, 0.20)
    note.line.color.rgb = _blend(accent, NAVY, 0.20)
    note.line.width = Pt(1.2)

    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(x), Inches(y),
        Inches(0.075), Inches(cy)
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()
    _shape_text(note, text, int(max(11, min(17, cy * 15))),
                _contrast(note.fill.fore_color.rgb), False,
                PP_ALIGN.LEFT, MSO_ANCHOR.MIDDLE, 0.16)
    return note


def _self_test():
    from pptx.enum.shapes import MSO_SHAPE_TYPE

    path = "/tmp/opencode/pptx_native_selftest.pptx"
    os.makedirs(os.path.dirname(path), exist_ok=True)
    prs = Presentation()
    first = new_wide_slide(prs)
    second = new_wide_slide(prs)
    third = new_wide_slide(prs)
    add_slide_chrome(first, "Agent landscape: 2026", "Market structure",
                     "PART 1", 1, 3)
    add_slide_chrome(second, "Signals we actually track", "Evidence",
                     "PART 2", 2, 3, accent=PURPLE)
    add_slide_chrome(third, "What to do next", "Decisions",
                     "PART 3", 3, 3, accent=AMBER)

    diagram = {
        "nodes": [
            {"id": "src", "label": "Public filings", "x": 0.02, "y": 0.40,
             "w": 0.20, "h": 0.16, "kind": "terminal"},
            {"id": "gate", "label": "Quality gate", "x": 0.32, "y": 0.38,
             "w": 0.18, "h": 0.20, "kind": "diamond", "color": AMBER},
            {"id": "agent", "label": "Research agent", "x": 0.62, "y": 0.40,
             "w": 0.20, "h": 0.16, "kind": "box"},
            {"id": "note", "label": "Human review", "x": 0.62, "y": 0.70,
             "w": 0.20, "h": 0.14, "kind": "note"},
            {"id": "out", "label": "Signal", "x": 0.85, "y": 0.40,
             "w": 0.13, "h": 0.16, "kind": "oval", "color": PURPLE},
        ],
        "edges": [
            {"from": "src", "to": "gate", "label": "ingest", "dash": "dash"},
            {"from": "gate", "to": "agent", "label": "pass", "curve": True},
            {"from": "agent", "to": "out", "color": TEAL},
            {"from": "agent", "to": "note", "dash": "dotted",
             "color": AMBER},
        ],
    }
    add_shape_diagram(first, diagram, 0.60, 1.85, 7.40, 4.80)
    add_native_chart(first, {
        "kind": "bar", "title": "Coverage by sector",
        "categories": ["Banks", "Insurers", "Asset mgrs"],
        "series": [{"name": "Coverage", "values": [72, 54, 91]}],
        "colors": [TEAL], "number_format": "0\\%", "show_labels": True,
        "legend": False,
    }, 8.15, 1.85, 4.55, 3.00)
    add_kpi(first, "Active agents", "27", "+6 vs. Q1",
            8.15, 5.05, 2.15, 1.35, color=TEAL)
    add_kpi(first, "Median latency", "1.8s", "p95 4.2s",
            10.55, 5.05, 2.15, 1.35, color=AMBER)
    add_nav_button(first, "Next \u2192", 11.30, 6.55, 1.40, 0.40,
                   target_slide=second)

    categories = ["Q1", "Q2", "Q3", "Q4"]
    two_series = [
        {"name": "Alpha", "values": [3, 5, 4, 8]},
        {"name": "Beta", "values": [2, None, 6, 7]},
    ]
    add_native_chart(second, {"kind": "line", "title": "Line",
                              "categories": categories, "series": two_series,
                              "colors": [TEAL, AMBER], "show_labels": False},
                     0.60, 1.75, 5.90, 2.40)
    add_native_chart(second, {"kind": "pie", "title": "Pie",
                              "categories": ["A", "B", "C"],
                              "series": [{"name": "Mix", "values": [4, 3, 3]}],
                              "colors": [TEAL, AMBER, RED], "show_labels": True},
                     6.75, 1.75, 5.90, 2.40)
    add_native_chart(second, {"kind": "radar", "title": "Radar",
                              "categories": ["Speed", "Cost", "Risk", "Scale"],
                              "series": two_series, "colors": [PURPLE, TEAL]},
                     0.60, 4.25, 5.90, 2.40)
    add_native_chart(second, {"kind": "stacked_bar", "title": "Stacked",
                              "categories": categories, "series": two_series,
                              "colors": [TEAL, PURPLE],
                              "number_format": "#,##0", "show_labels": True},
                     6.75, 4.25, 5.90, 2.40)

    add_bullets(third, [
        "Instrument every agent decision with a trace id.",
        "Review the quality gate before expanding coverage.",
        "Track latency and cost together, never in isolation.",
    ], 0.70, 1.90, 11.9, 2.6, size=19, spacing=1.2)
    add_callout(third, "Decision: fund the three agents that clear the gate "
                       "for two consecutive quarters.", 0.70, 4.85,
                11.9, 1.05, color=AMBER)

    prs.save(path)
    reopened = Presentation(path)
    counts = {
        "slides": len(reopened.slides), "shapes": 0, "auto_shapes": 0,
        "connectors": 0, "charts": 0, "text_boxes": 0,
    }
    chart_types = []
    jump_ok = False
    for slide in reopened.slides:
        for shape in slide.shapes:
            counts["shapes"] += 1
            if shape.shape_type == MSO_SHAPE_TYPE.CHART:
                counts["charts"] += 1
                chart_types.append(str(shape.chart.chart_type))
            elif shape.shape_type == MSO_SHAPE_TYPE.LINE:
                counts["connectors"] += 1
            elif shape.shape_type == MSO_SHAPE_TYPE.AUTO_SHAPE:
                counts["auto_shapes"] += 1
            elif shape.shape_type == MSO_SHAPE_TYPE.TEXT_BOX:
                counts["text_boxes"] += 1
            if "Next" in getattr(shape, "text", ""):
                target = shape.click_action.target_slide
                jump_ok = target is not None and \
                    target.slide_id == reopened.slides[1].slide_id

    assert counts["charts"] >= 5, counts
    assert counts["connectors"] >= 4, counts
    assert counts["auto_shapes"] >= 5, counts
    assert counts["text_boxes"] >= 1, counts
    assert jump_ok, "nav button slide jump was not preserved"
    print("wrote {}".format(path))
    print("slides={slides} shapes={shapes} auto_shapes={auto_shapes} "
          "connectors={connectors} charts={charts} "
          "text_boxes={text_boxes}".format(**counts))
    print("native chart types: {}".format(", ".join(sorted(set(chart_types)))))
    print("nav_button_jump_ok={}".format(jump_ok))
    print("SELF-TEST OK")


if __name__ == "__main__":
    _self_test()

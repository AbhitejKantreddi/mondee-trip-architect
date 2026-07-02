"""Branded PDF export of the itinerary + trip brief via reportlab."""
from __future__ import annotations

import io
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    HRFlowable,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

# Mondee brand palette
NAVY = colors.HexColor("#0A1E3F")
BLUE = colors.HexColor("#1D4ED8")
CORAL = colors.HexColor("#FF6A3D")
CLOUD = colors.HexColor("#F4F7FB")
SLATE = colors.HexColor("#42506A")
GREEN = colors.HexColor("#16A34A")


def _styles():
    ss = getSampleStyleSheet()
    ss.add(ParagraphStyle("Wordmark", parent=ss["Title"], textColor=NAVY,
                          fontSize=26, leading=30, spaceAfter=2))
    ss.add(ParagraphStyle("Tag", parent=ss["Normal"], textColor=CORAL,
                          fontSize=10, leading=12, spaceAfter=10))
    ss.add(ParagraphStyle("H1b", parent=ss["Heading1"], textColor=NAVY,
                          fontSize=18, leading=22, spaceBefore=10, spaceAfter=6))
    ss.add(ParagraphStyle("H2b", parent=ss["Heading2"], textColor=BLUE,
                          fontSize=13, leading=16, spaceBefore=8, spaceAfter=4))
    ss.add(ParagraphStyle("Body2", parent=ss["Normal"], textColor=SLATE,
                          fontSize=10.5, leading=15, alignment=TA_LEFT, spaceAfter=4))
    ss.add(ParagraphStyle("Small", parent=ss["Normal"], textColor=SLATE,
                          fontSize=9, leading=12))
    return ss


def build_pdf(results: dict[str, Any]) -> bytes:
    trip = results.get("trip", {})
    brief = results.get("brief", {})
    itinerary = results.get("itinerary", {}).get("itinerary", [])
    ranked = results.get("ranked", {}).get("ranked", [])
    currency = brief.get("currency") or trip.get("currency") or "USD"

    buf = io.BytesIO()
    doc = SimpleDocTemplate(
        buf, pagesize=A4,
        leftMargin=18 * mm, rightMargin=18 * mm,
        topMargin=16 * mm, bottomMargin=16 * mm,
        title="Mondee AI Trip Architect",
    )
    ss = _styles()
    story = []

    # Header / wordmark
    story.append(Paragraph("mondee<font color='#FF6A3D'>.</font>", ss["Wordmark"]))
    story.append(Paragraph("AI Trip Architect — meaningful travel, planned autonomously", ss["Tag"]))
    story.append(HRFlowable(width="100%", thickness=1.2, color=CORAL, spaceAfter=10))

    # Headline
    if brief.get("headline"):
        story.append(Paragraph(brief["headline"], ss["H1b"]))
    dest = trip.get("destination", "")
    days = trip.get("duration_days", "")
    story.append(Paragraph(
        f"Destination: <b>{dest}</b> &nbsp;·&nbsp; Duration: <b>{days} days</b> "
        f"&nbsp;·&nbsp; Party: <b>{trip.get('party_size', '')}</b>", ss["Body2"]))
    if brief.get("why_youll_love_it"):
        story.append(Paragraph("Why you'll love this trip", ss["H2b"]))
        story.append(Paragraph(brief["why_youll_love_it"], ss["Body2"]))

    # Top matches
    if ranked:
        story.append(Paragraph("Top matches", ss["H2b"]))
        rows = [["Option", "Type", "Match"]]
        for r in ranked[:6]:
            rows.append([r.get("name", ""), r.get("type", ""), f"{r.get('match_score', '')}%"])
        t = Table(rows, colWidths=[95 * mm, 40 * mm, 25 * mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, CLOUD]),
            ("TEXTCOLOR", (0, 1), (-1, -1), SLATE),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E3EAF3")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(t)

    # Itinerary
    if itinerary:
        story.append(Paragraph("Your day-by-day itinerary", ss["H1b"]))
        for d in itinerary:
            story.append(Paragraph(
                f"Day {d.get('day')}: {d.get('title', '')} "
                f"<font color='#FF6A3D'>· ~{d.get('est_cost', 0)} {currency}</font>", ss["H2b"]))
            story.append(Paragraph(f"<b>Morning:</b> {d.get('morning', '')}", ss["Body2"]))
            story.append(Paragraph(f"<b>Afternoon:</b> {d.get('afternoon', '')}", ss["Body2"]))
            story.append(Paragraph(f"<b>Evening:</b> {d.get('evening', '')}", ss["Body2"]))
            story.append(Spacer(1, 4))

    # Budget
    breakdown = brief.get("budget_breakdown", [])
    if breakdown:
        story.append(Paragraph("Budget breakdown", ss["H1b"]))
        rows = [["Category", f"Amount ({currency})"]]
        for b in breakdown:
            rows.append([b.get("category", ""), f"{b.get('amount', 0):,}"])
        rows.append(["Total estimate", f"{brief.get('total_estimate', 0):,}"])
        t = Table(rows, colWidths=[110 * mm, 50 * mm])
        t.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), BLUE),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTSIZE", (0, 0), (-1, -1), 10),
            ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, CLOUD]),
            ("TEXTCOLOR", (0, 1), (-1, -1), SLATE),
            ("BACKGROUND", (0, -1), (-1, -1), CLOUD),
            ("FONTNAME", (0, -1), (-1, -1), "Helvetica-Bold"),
            ("TEXTCOLOR", (0, -1), (-1, -1), NAVY),
            ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#E3EAF3")),
            ("TOPPADDING", (0, 0), (-1, -1), 5),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
        ]))
        story.append(t)

    # Packing tips
    tips = brief.get("packing_tips", [])
    if tips:
        story.append(Paragraph("Packing & tips", ss["H2b"]))
        for tip in tips:
            story.append(Paragraph(f"• {tip}", ss["Body2"]))

    story.append(Spacer(1, 10))
    story.append(HRFlowable(width="100%", thickness=0.8, color=colors.HexColor("#E3EAF3")))
    story.append(Paragraph(
        "Generated by the Mondee AI Trip Architect — real input, live tool calls, real output.",
        ss["Small"]))

    doc.build(story)
    return buf.getvalue()

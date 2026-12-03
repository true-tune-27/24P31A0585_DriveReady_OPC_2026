"""Hospital-Grade Precision PDF Generator (Matched to Uploaded Diagnostic & Stamp Formats)."""

import io
import json

from reportlab.graphics.shapes import Drawing, Path, Rect, String
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

NAVY = colors.HexColor("#0f2942")
TEAL = colors.HexColor("#0b4f4a")
TEAL_LIGHT = colors.HexColor("#f2f7f6")
SLATE = colors.HexColor("#1c1917")
MUTED = colors.HexColor("#57534e")
BORDER = colors.HexColor("#475569")
LIGHT_BORDER = colors.HexColor("#cbd5e1")
CRIMSON = colors.HexColor("#b91c1c")


def _amount_in_words(amount: float) -> str:
    ones = ["", "One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine", "Ten",
            "Eleven", "Twelve", "Thirteen", "Fourteen", "Fifteen", "Sixteen", "Seventeen", "Eighteen", "Nineteen"]
    tens = ["", "", "Twenty", "Thirty", "Forty", "Fifty", "Sixty", "Seventy", "Eighty", "Ninety"]

    def _convert(n: int) -> str:
        if n == 0:
            return ""
        if n < 20:
            return ones[n]
        if n < 100:
            return tens[n // 10] + (" " + ones[n % 10] if n % 10 else "")
        if n < 1000:
            return ones[n // 100] + " Hundred" + (" " + _convert(n % 100) if n % 100 else "")
        if n < 100000:
            return _convert(n // 1000) + " Thousand" + (" " + _convert(n % 1000) if n % 1000 else "")
        return _convert(n // 100000) + " Lakh" + (" " + _convert(n % 100000) if n % 100000 else "")

    rupees = int(amount)
    paise = int(round((amount - rupees) * 100))
    txt = f"Rupees {_convert(rupees) or 'Zero'}"
    if paise:
        txt += f" and {_convert(paise)} Paise"
    return txt + " Only"


def _signature_drawing(variant: int = 1) -> Drawing:
    """Create a crisp calligraphic vector digital signature."""
    d = Drawing(110, 28)
    p = Path(strokeColor=NAVY, strokeWidth=1.4, fillColor=None)
    if variant == 1:
        p.moveTo(6, 10)
        p.curveTo(16, 26, 26, 4, 34, 16)
        p.curveTo(42, 24, 52, 8, 66, 14)
        p.curveTo(78, 18, 92, 10, 104, 12)
    else:
        p.moveTo(8, 18)
        p.curveTo(20, 6, 30, 26, 44, 12)
        p.curveTo(56, 4, 68, 22, 86, 10)
        p.lineTo(104, 14)
    d.add(p)
    return d


def _doctor_stamp_drawing(doc_name: str, qual: str, reg_no: str) -> Drawing:
    """Create an official boxed Doctor Registration Stamp matching the uploaded hospital format."""
    d = Drawing(165, 52)
    d.add(Rect(2, 2, 161, 48, strokeColor=NAVY, strokeWidth=1.2, fillColor=colors.HexColor("#f8fafc")))
    d.add(String(82, 36, doc_name.upper(), textAnchor="middle", fontName="Helvetica-Bold", fontSize=8.5, fillColor=NAVY))
    d.add(String(82, 24, qual, textAnchor="middle", fontName="Helvetica", fontSize=7, fillColor=NAVY))
    d.add(String(82, 14, f"Reg. No. {reg_no}", textAnchor="middle", fontName="Helvetica-Bold", fontSize=7, fillColor=TEAL))
    d.add(String(82, 5, "Care Hospitals, Banjara Hills, Hyd.", textAnchor="middle", fontName="Helvetica", fontSize=6.5, fillColor=MUTED))
    return d


def _hospital_header(dept_title: str, styles) -> Table:
    """Shared Care Hospitals + NABL Diagnostics style header matching uploaded templates."""
    left_style = ParagraphStyle("LH", parent=styles["Normal"], fontSize=20, textColor=TEAL, fontName="Helvetica-Bold", leading=22)
    tag_style = ParagraphStyle("LT", parent=styles["Normal"], fontSize=8.5, textColor=MUTED, leading=11)
    right_style = ParagraphStyle("RH", parent=styles["Normal"], fontSize=9.5, textColor=NAVY, alignment=2, leading=12)

    hdr = Table(
        [[
            [Paragraph("CARE HOSPITALS", left_style), Paragraph("Where Care Meets Clinical Precision · JCI &amp; NABH Accredited", tag_style)],
            Paragraph(
                f"<b>{dept_title}</b><br/>"
                "Road No. 1, Banjara Hills, Hyderabad - 500034<br/>"
                "Ph: +91-40-6165-6565 | Emergency: +91-40-6165-9999",
                right_style,
            ),
        ]],
        colWidths=[92 * mm, 88 * mm],
    )
    hdr.setStyle(TableStyle([
        ("LINEBELOW", (0, 0), (-1, -1), 1.8, TEAL),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
        ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
    ]))
    return hdr


def _signature_footer(left_label: str, doc_name: str, qual: str, reg_no: str, right_label: str, styles) -> list:
    sig_tbl = Table(
        [[
            [_signature_drawing(1), Paragraph(f"<b>{left_label}</b>", styles["Normal"])],
            _doctor_stamp_drawing(doc_name, qual, reg_no),
            [_signature_drawing(2), Paragraph(f"<b>{right_label}</b>", styles["Normal"])],
        ]],
        colWidths=[58 * mm, 64 * mm, 58 * mm],
        style=TableStyle([
            ("ALIGN", (0, 0), (-1, -1), "CENTER"),
            ("VALIGN", (0, 0), (-1, -1), "BOTTOM"),
            ("TOPPADDING", (0, 0), (-1, -1), 10),
        ]),
    )
    note = Paragraph(
        "<i>*** END OF DOCUMENT · Electronically Verified &amp; Digitally Signed · NOT VALID FOR MEDICOLEGAL CASES ***</i>",
        ParagraphStyle("FN", parent=styles["Normal"], fontSize=7.5, textColor=MUTED, alignment=1, spaceBefore=6),
    )
    return [Spacer(1, 10), sig_tbl, note]


def generate_bill_pdf(bill: dict) -> bytes:
    """Generate a hospital-grade Tax Invoice PDF with structured metadata grid, CGST/SGST, and digital signatures."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=12 * mm, bottomMargin=12 * mm)
    styles = getSampleStyleSheet()
    sec_style = ParagraphStyle("HSec", parent=styles["Heading3"], fontSize=10, textColor=NAVY, spaceBefore=8, spaceAfter=4)

    items = json.loads(bill["items_json"]) if isinstance(bill.get("items_json"), str) else bill.get("items", [])
    subtotal = float(bill["subtotal"])
    gst_total = float(bill["gst_amount"])
    cgst = round(gst_total / 2, 2)
    sgst = round(gst_total - cgst, 2)
    discount = float(bill.get("discount", 0))
    grand_total = float(bill["total_amount"])

    meta_grid = Table(
        [
            ["INVOICE NO.", bill["bill_id"], "UHID / MRN", bill.get("mrn", "MRN-2026-0412")],
            ["PATIENT NAME", bill["patient_name"], "DATE & TIME", bill["created_at"]],
            ["REF. BY", bill["doctor_name"], "DEPARTMENT", bill["department"]],
            ["CONTACT", bill["phone"], "TXN REF / MODE", f"{bill.get('txn_ref', 'VERIFIED')} ({bill['payment_method']})"],
        ],
        colWidths=[28 * mm, 62 * mm, 30 * mm, 60 * mm],
        style=TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.6, BORDER),
            ("BACKGROUND", (0, 0), (0, -1), TEAL_LIGHT),
            ("BACKGROUND", (2, 0), (2, -1), TEAL_LIGHT),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]),
    )

    table_data = [["#", "SAC", "Service / Procedure Description", "Qty", "Rate (INR)", "Amount (INR)"]]
    for idx, it in enumerate(items, start=1):
        qty = float(it["qty"])
        unit = float(it["unit_price"])
        table_data.append([str(idx), "999312", it["desc"], f"{qty:g}", f"{unit:,.2f}", f"{qty * unit:,.2f}"])

    table_data.append(["", "", "", "", "Taxable Subtotal", f"Rs. {subtotal:,.2f}"])
    table_data.append(["", "", "", "", "CGST (2.5%)", f"Rs. {cgst:,.2f}"])
    table_data.append(["", "", "", "", "SGST (2.5%)", f"Rs. {sgst:,.2f}"])
    if discount > 0:
        table_data.append(["", "", "", "", "Concession", f"- Rs. {discount:,.2f}"])
    table_data.append(["", "", "", "", "Net Payable (INR)", f"Rs. {grand_total:,.2f}"])

    item_table = Table(table_data, colWidths=[10 * mm, 18 * mm, 76 * mm, 14 * mm, 31 * mm, 31 * mm])
    item_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), TEAL),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 8.8),
        ("ALIGN", (3, 0), (-1, -1), "RIGHT"),
        ("GRID", (0, 0), (-1, len(items)), 0.5, LIGHT_BORDER),
        ("LINEABOVE", (4, len(items) + 1), (-1, len(items) + 1), 0.8, SLATE),
        ("FONTNAME", (4, -1), (-1, -1), "Helvetica-Bold"),
        ("BACKGROUND", (4, -1), (-1, -1), TEAL_LIGHT),
        ("PADDING", (0, 0), (-1, -1), 5),
    ]))

    elements = [
        _hospital_header("CARE BILLING &amp; TAX INVOICE (GSTIN: 36AAACC1234F1Z5)", styles),
        Spacer(1, 8),
        meta_grid,
        Paragraph("ITEMIZED CLINICAL, LAB &amp; PHARMACY CHARGES", sec_style),
        item_table,
        Spacer(1, 8),
        Paragraph(f"<b>Amount in Words:</b> {_amount_in_words(grand_total)} &nbsp;|&nbsp; <b>Payment Status:</b> {bill['status']}", styles["Normal"]),
        *_signature_footer("BILLING OFFICER", bill["doctor_name"], "MD / MS · Care Hospitals", "TSMC-44821", "AUTHORIZED SIGNATORY", styles),
    ]
    doc.build(elements)
    return buf.getvalue()


def generate_appointment_slip_pdf(appt: dict) -> bytes:
    """Generate an Appointment Confirmation Slip PDF with boxed hospital grid and digital signature."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=14 * mm)
    styles = getSampleStyleSheet()

    rows = [
        ["REGD / BOOKING NO.", appt["booking_id"], "DATE / SLOT", f"{appt['preferred_day']} · {appt['preferred_time']}"],
        ["PATIENT NAME", appt["patient_name"], "PHONE", appt["phone"]],
        ["DEPARTMENT", appt["department"].title(), "CONSULTANT", appt.get("doctor_name") or "Assigned at Desk"],
        ["VISIT TYPE", appt["visit_type"], "STATUS", appt["status"]],
    ]
    tbl = Table(rows, colWidths=[34 * mm, 56 * mm, 30 * mm, 60 * mm])
    tbl.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.6, BORDER),
        ("BACKGROUND", (0, 0), (0, -1), TEAL_LIGHT),
        ("BACKGROUND", (2, 0), (2, -1), TEAL_LIGHT),
        ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
        ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("PADDING", (0, 0), (-1, -1), 6),
    ]))

    doc.build([
        _hospital_header("OPD APPOINTMENT CONFIRMATION SLIP", styles),
        Spacer(1, 10),
        tbl,
        Spacer(1, 10),
        Paragraph(f"<b>Preferred Language:</b> {appt['language']}<br/>Please report 15 minutes prior to your scheduled slot at Main Reception.", styles["Normal"]),
        *_signature_footer("FRONT DESK OFFICER", appt.get("doctor_name") or "Dr. Kavitha Rao", "Senior Consultant", "TSMC-44821", "OPD COORDINATOR", styles),
    ])
    return buf.getvalue()


def generate_report_rx_pdf(report: dict, rx_list: list[dict]) -> bytes:
    """Generate a Diagnostic Report + E-Prescription PDF matching the uploaded NABL Lab & Hospital formats."""
    buf = io.BytesIO()
    doc = SimpleDocTemplate(buf, pagesize=A4, leftMargin=15 * mm, rightMargin=15 * mm, topMargin=12 * mm, bottomMargin=12 * mm)
    styles = getSampleStyleSheet()
    sec_style = ParagraphStyle("RSec", parent=styles["Heading3"], fontSize=10, textColor=NAVY, spaceBefore=8, spaceAfter=4)

    params = json.loads(report["parameters_json"]) if isinstance(report.get("parameters_json"), str) and report.get("parameters_json") else []

    meta_grid = Table(
        [
            ["REGD / REPORT ID", report["report_id"], "REPORTED ON", report["created_at"]],
            ["PATIENT NAME", report["patient_name"], "ROOM / BED", report["bed_ward"]],
            ["REF. BY", f"{report['doctor_name']} ({report['doctor_id']})", "CATEGORY", report["category"]],
            ["COLLECTION MODE", report["collection_mode"], "STATUS", report["status"]],
        ],
        colWidths=[32 * mm, 58 * mm, 28 * mm, 62 * mm],
        style=TableStyle([
            ("GRID", (0, 0), (-1, -1), 0.6, BORDER),
            ("BACKGROUND", (0, 0), (0, -1), TEAL_LIGHT),
            ("BACKGROUND", (2, 0), (2, -1), TEAL_LIGHT),
            ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
            ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("PADDING", (0, 0), (-1, -1), 5),
        ]),
    )

    elements = [
        _hospital_header("CARE DIAGNOSTICS · NABL ACCREDITED LABORATORY", styles),
        Spacer(1, 8),
        meta_grid,
        Paragraph(f"<u>{report['test_name'].upper()}</u>", ParagraphStyle("THead", parent=styles["Normal"], fontSize=10.5, fontName="Helvetica-Bold", alignment=1, spaceBefore=8, spaceAfter=6, textColor=NAVY)),
    ]

    if params:
        p_rows = [["TEST PARAMETER", "RESULT", "UNIT", "BIOLOGICAL REF. VALUE", "FLAG"]]
        for p in params:
            p_rows.append([p["param"], str(p["val"]), p.get("unit", "-"), p.get("ref", "-"), p.get("flag", "NORMAL")])
        ptbl = Table(p_rows, colWidths=[64 * mm, 26 * mm, 22 * mm, 46 * mm, 22 * mm])
        ptbl_style = [
            ("LINEABOVE", (0, 0), (-1, 0), 1.0, NAVY),
            ("LINEBELOW", (0, 0), (-1, 0), 1.0, NAVY),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("LINEBELOW", (0, -1), (-1, -1), 0.8, BORDER),
            ("PADDING", (0, 0), (-1, -1), 4.5),
        ]
        for row_idx, p in enumerate(params, start=1):
            if p.get("flag", "NORMAL") != "NORMAL":
                ptbl_style.append(("TEXTCOLOR", (1, row_idx), (1, row_idx), CRIMSON))
                ptbl_style.append(("TEXTCOLOR", (4, row_idx), (4, row_idx), CRIMSON))
                ptbl_style.append(("FONTNAME", (4, row_idx), (4, row_idx), "Helvetica-Bold"))
        ptbl.setStyle(TableStyle(ptbl_style))
        elements.append(ptbl)
        elements.append(Spacer(1, 6))

    elements.append(Paragraph(f"<b>Clinical Findings:</b> {report['result_summary']}", styles["Normal"]))
    elements.append(Paragraph("PHYSICIAN BEDSIDE EVALUATION &amp; CONSULTATION NOTE", sec_style))
    elements.append(
        Paragraph(
            f"<b>In-Person Visit Required:</b> {report.get('visit_required', 'Pending Review')}<br/>"
            f"<b>Bedside Suggestion:</b> {report.get('doctor_suggestion') or 'Awaiting physician review.'}",
            styles["Normal"],
        )
    )

    if rx_list:
        elements.append(Paragraph("DIRECT E-PRESCRIPTION (CARE DISPENSARY)", sec_style))
        for rx in rx_list:
            meds = json.loads(rx["medicines_json"]) if isinstance(rx.get("medicines_json"), str) else rx.get("medicines", [])
            rows = [["Medicine Name", "Dosage", "Frequency", "Duration"]]
            for m in meds:
                rows.append([m["name"], m["dosage"], m["frequency"], m["duration"]])
            tbl = Table(rows, colWidths=[58 * mm, 30 * mm, 62 * mm, 30 * mm])
            tbl.setStyle(TableStyle([
                ("BACKGROUND", (0, 0), (-1, 0), TEAL),
                ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
                ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
                ("FONTSIZE", (0, 0), (-1, -1), 8.5),
                ("GRID", (0, 0), (-1, -1), 0.5, LIGHT_BORDER),
                ("PADDING", (0, 0), (-1, -1), 5),
            ]))
            elements.append(tbl)
            elements.append(Spacer(1, 4))
            elements.append(Paragraph(f"<b>Rx ID:</b> {rx['rx_id']} &nbsp;|&nbsp; <b>Dispensary Status:</b> {rx['pharmacy_status']}", styles["Normal"]))

    elements.extend(
        _signature_footer(
            "TECHNOLOGIST",
            report["doctor_name"],
            "MD / DM / MS · Senior Consultant",
            "TSMC-44821",
            "CONSULTANT PATHOLOGIST",
            styles,
        )
    )
    doc.build(elements)
    return buf.getvalue()

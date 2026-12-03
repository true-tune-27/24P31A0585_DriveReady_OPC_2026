"""Care Hospitals Management System — FastAPI Backend & PDF Endpoints."""

import asyncio
import json
import os
from uuid import uuid4

from fastapi import FastAPI, Form, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from ai_bots import run_web_bot
from database import create_appointment, create_bill, get_conn
from pdf_generator import generate_appointment_slip_pdf, generate_bill_pdf, generate_report_rx_pdf
from voice_agent import run_voice_turn

app = FastAPI(title="Care Hospitals Management System")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

STATIC_DIR = os.path.join(os.path.dirname(__file__), "static")
os.makedirs(STATIC_DIR, exist_ok=True)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


class LoginReq(BaseModel):
    username: str
    password: str


class AppointmentReq(BaseModel):
    patient_username: str = "walkin"
    patient_name: str
    department: str
    preferred_day: str
    preferred_time: str
    phone: str
    language: str = "English"
    visit_type: str = "OPD"
    status: str = "Pending Approval"


class StatusReq(BaseModel):
    status: str


class BillItem(BaseModel):
    desc: str
    qty: float = 1
    unit_price: float


class BillReq(BaseModel):
    patient_name: str
    phone: str
    department: str
    doctor_name: str
    items: list[BillItem]
    discount: float = 0.0
    payment_method: str = "UPI"
    status: str = "Paid"
    patient_username: str = ""
    booking_id: str = ""


class CallbackReq(BaseModel):
    patient_username: str = ""
    caller_name: str
    phone: str
    preferred_time: str
    reason: str
    language: str = "English"


class OperationReq(BaseModel):
    doctor_id: str
    patient_name: str
    procedure_name: str
    scheduled_date: str
    scheduled_time: str
    ot_room: str
    notes: str = ""


class LeaveReq(BaseModel):
    doctor_id: str
    doctor_name: str
    start_date: str
    end_date: str
    reason: str
    cover_doctor: str


class ChatReq(BaseModel):
    username: str
    message: str
    language: str = "English"


class VoiceCallReq(BaseModel):
    call_id: str
    speech: str
    language: str = "English"


class LabParam(BaseModel):
    param: str
    val: str
    unit: str = ""
    ref: str = ""
    flag: str = "NORMAL"


class ReportCreateReq(BaseModel):
    patient_username: str = "patient1"
    patient_name: str
    bed_ward: str
    doctor_id: str
    category: str
    test_name: str
    result_summary: str
    collection_mode: str = "Bedside Sample Collection"
    parameters: list[LabParam] = []


class BatchReportItem(BaseModel):
    category: str
    test_name: str
    result_summary: str
    parameters: list[LabParam] = []
    unit_price: float = 0.0


class BatchReportReq(BaseModel):
    patient_username: str = "patient1"
    patient_name: str
    bed_ward: str
    doctor_id: str
    collection_mode: str = "Bedside Phlebotomy / Portable Scan"
    auto_bill: bool = True
    reports: list[BatchReportItem]


class MedicineItem(BaseModel):
    name: str
    dosage: str
    frequency: str
    duration: str


class ReportReviewReq(BaseModel):
    doctor_suggestion: str
    visit_required: str
    advice: str = ""
    medicines: list[MedicineItem] = []


class MedicineStockReq(BaseModel):
    name: str
    category: str
    batch_no: str
    placement: str
    expiry_date: str
    stock_qty: int
    unit_price: float


class ToggleMedReq(BaseModel):
    index: int
    delivered: bool


@app.get("/")
def serve_home():
    return FileResponse(os.path.join(STATIC_DIR, "index.html"))


@app.post("/api/login")
def login(req: LoginReq):
    with get_conn() as conn:
        user = conn.execute(
            "SELECT username, role, full_name, phone, doctor_id, mrn, age_gender, blood_group FROM users WHERE username = ? AND password = ?",
            (req.username.strip(), req.password.strip()),
        ).fetchone()
    if not user:
        raise HTTPException(status_code=401, detail="Invalid username or password")
    return dict(user)


@app.get("/api/dashboard")
def dashboard(username: str):
    with get_conn() as conn:
        user_row = conn.execute(
            "SELECT username, role, full_name, phone, doctor_id, mrn, age_gender, blood_group FROM users WHERE username = ?",
            (username.strip(),),
        ).fetchone()
        if not user_row:
            raise HTTPException(status_code=404, detail="User not found")
        user = dict(user_row)
        role = user["role"]

        doctors = [dict(r) for r in conn.execute("SELECT * FROM doctors").fetchall()]

        if role == "patient":
            appts = [dict(r) for r in conn.execute("SELECT * FROM appointments WHERE patient_username = ? ORDER BY created_at DESC", (username,)).fetchall()]
            bills = [dict(r) for r in conn.execute("SELECT * FROM bills WHERE patient_username = ? ORDER BY created_at DESC", (username,)).fetchall()]
            callbacks = [dict(r) for r in conn.execute("SELECT * FROM callbacks WHERE patient_username = ? ORDER BY created_at DESC", (username,)).fetchall()]
            reports = [dict(r) for r in conn.execute("SELECT * FROM diagnostic_reports WHERE patient_username = ? ORDER BY created_at DESC", (username,)).fetchall()]
            rxs = [dict(r) for r in conn.execute("SELECT * FROM prescriptions WHERE patient_username = ? ORDER BY created_at DESC", (username,)).fetchall()]
            ops, leaves = [], []
        elif role == "doctor":
            doc_id = user["doctor_id"]
            appts = [dict(r) for r in conn.execute("SELECT * FROM appointments WHERE doctor_id = ? ORDER BY created_at DESC", (doc_id,)).fetchall()]
            ops = [dict(r) for r in conn.execute("SELECT * FROM operations WHERE doctor_id = ? ORDER BY scheduled_date DESC", (doc_id,)).fetchall()]
            leaves = [dict(r) for r in conn.execute("SELECT * FROM leave_requests WHERE doctor_id = ? ORDER BY created_at DESC", (doc_id,)).fetchall()]
            reports = [dict(r) for r in conn.execute("SELECT * FROM diagnostic_reports WHERE doctor_id = ? ORDER BY created_at DESC", (doc_id,)).fetchall()]
            rxs = [dict(r) for r in conn.execute("SELECT * FROM prescriptions WHERE doctor_id = ? ORDER BY created_at DESC", (doc_id,)).fetchall()]
            bills, callbacks = [], []
        else:  # reception, chairman, dispensary, lab
            appts = [dict(r) for r in conn.execute("SELECT * FROM appointments ORDER BY created_at DESC").fetchall()]
            bills = [dict(r) for r in conn.execute("SELECT * FROM bills ORDER BY created_at DESC").fetchall()]
            callbacks = [dict(r) for r in conn.execute("SELECT * FROM callbacks ORDER BY created_at DESC").fetchall()]
            ops = [dict(r) for r in conn.execute("SELECT * FROM operations ORDER BY scheduled_date DESC").fetchall()]
            leaves = [dict(r) for r in conn.execute("SELECT * FROM leave_requests ORDER BY created_at DESC").fetchall()]
            reports = [dict(r) for r in conn.execute("SELECT * FROM diagnostic_reports ORDER BY created_at DESC").fetchall()]
            rxs = [dict(r) for r in conn.execute("SELECT * FROM prescriptions ORDER BY created_at DESC").fetchall()]

        med_stock = [dict(r) for r in conn.execute("SELECT * FROM medicine_stock ORDER BY med_id").fetchall()] if role in {"dispensary", "reception", "chairman"} else []

    for b in bills:
        b["items"] = json.loads(b["items_json"])
    for rx in rxs:
        rx["medicines"] = json.loads(rx["medicines_json"])
    for rep in reports:
        rep["parameters"] = json.loads(rep["parameters_json"]) if rep.get("parameters_json") else []

    return {
        "user": user,
        "doctors": doctors,
        "appointments": appts,
        "bills": bills,
        "callbacks": callbacks,
        "operations": ops,
        "leave_requests": leaves,
        "diagnostic_reports": reports,
        "prescriptions": rxs,
        "medicine_stock": med_stock,
    }


@app.post("/api/appointments")
def add_appointment(req: AppointmentReq):
    return create_appointment(
        patient_username=req.patient_username,
        patient_name=req.patient_name,
        department=req.department,
        preferred_day=req.preferred_day,
        preferred_time=req.preferred_time,
        phone=req.phone,
        language=req.language,
        visit_type=req.visit_type,
        status=req.status,
    )


@app.post("/api/appointments/{booking_id}/status")
def set_appointment_status(booking_id: str, req: StatusReq):
    with get_conn() as conn:
        conn.execute("UPDATE appointments SET status = ? WHERE booking_id = ?", (req.status, booking_id))
    return {"ok": True}


@app.get("/api/appointments/{booking_id}/slip.pdf")
def download_slip_pdf(booking_id: str):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM appointments WHERE booking_id = ?", (booking_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Appointment not found")
    pdf_bytes = generate_appointment_slip_pdf(dict(row))
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{booking_id}_Slip.pdf"'},
    )


@app.post("/api/bills")
def add_bill(req: BillReq):
    return create_bill(
        patient_name=req.patient_name,
        phone=req.phone,
        department=req.department,
        doctor_name=req.doctor_name,
        items=[i.model_dump() for i in req.items],
        discount=req.discount,
        payment_method=req.payment_method,
        status=req.status,
        patient_username=req.patient_username,
        booking_id=req.booking_id,
    )


@app.post("/api/bills/{bill_id}/pay")
def mark_bill_paid(bill_id: str):
    with get_conn() as conn:
        conn.execute("UPDATE bills SET status = 'Paid' WHERE bill_id = ?", (bill_id,))
    return {"ok": True}


@app.get("/api/bills/{bill_id}/pdf")
def download_bill_pdf(bill_id: str, inline: bool = False):
    with get_conn() as conn:
        row = conn.execute("SELECT * FROM bills WHERE bill_id = ?", (bill_id,)).fetchone()
    if not row:
        raise HTTPException(status_code=404, detail="Bill not found")
    pdf_bytes = generate_bill_pdf(dict(row))
    disp = "inline" if inline else "attachment"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'{disp}; filename="{bill_id}_CareHospitals.pdf"'},
    )


@app.post("/api/callbacks")
def add_callback(req: CallbackReq):
    tid = f"CALL-{str(uuid4())[:4].upper()}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO callbacks VALUES (?, ?, ?, ?, ?, ?, ?, 'Open', datetime('now','localtime'))",
            (tid, req.patient_username, req.caller_name, req.phone, req.preferred_time, req.reason, req.language),
        )
    return {"ticket_id": tid}


@app.post("/api/callbacks/{ticket_id}/complete")
def complete_callback(ticket_id: str):
    with get_conn() as conn:
        conn.execute("UPDATE callbacks SET status = 'Completed' WHERE ticket_id = ?", (ticket_id,))
    return {"ok": True}


@app.post("/api/operations")
def add_operation(req: OperationReq):
    op_id = f"OP-{str(uuid4())[:4].upper()}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO operations VALUES (?, ?, ?, ?, ?, ?, ?, 'Scheduled', ?)",
            (op_id, req.doctor_id, req.patient_name, req.procedure_name, req.scheduled_date, req.scheduled_time, req.ot_room, req.notes),
        )
    return {"op_id": op_id}


@app.post("/api/operations/{op_id}/status")
def set_operation_status(op_id: str, req: StatusReq):
    with get_conn() as conn:
        conn.execute("UPDATE operations SET status = ? WHERE op_id = ?", (req.status, op_id))
    return {"ok": True}


@app.post("/api/leaves")
def add_leave(req: LeaveReq):
    lid = f"LVE-{str(uuid4())[:4].upper()}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO leave_requests VALUES (?, ?, ?, ?, ?, ?, ?, 'Pending Chairman', datetime('now','localtime'))",
            (lid, req.doctor_id, req.doctor_name, req.start_date, req.end_date, req.reason, req.cover_doctor),
        )
    return {"leave_id": lid}


@app.post("/api/leaves/{leave_id}/decide")
def decide_leave(leave_id: str, req: StatusReq):
    with get_conn() as conn:
        conn.execute("UPDATE leave_requests SET status = ? WHERE leave_id = ?", (req.status, leave_id))
        row = conn.execute("SELECT doctor_id FROM leave_requests WHERE leave_id = ?", (leave_id,)).fetchone()
        if row and req.status == "Approved":
            conn.execute("UPDATE doctors SET status = 'On Leave' WHERE doctor_id = ?", (row["doctor_id"],))
    return {"ok": True}


@app.post("/api/doctors/{doctor_id}/status")
def set_doctor_status(doctor_id: str, req: StatusReq):
    with get_conn() as conn:
        conn.execute("UPDATE doctors SET status = ? WHERE doctor_id = ?", (req.status, doctor_id))
    return {"ok": True}


LAB_CATALOG_PRICES = {
    "blood lab": 450.0,
    "x-ray / radiology": 600.0,
    "ecg / echo": 1200.0,
    "mri / ct": 4800.0,
}


@app.post("/api/reports")
def create_diagnostic_report(req: ReportCreateReq):
    prefix = "XRAY" if "x-ray" in req.category.lower() or "radiology" in req.category.lower() else "LAB"
    rid = f"{prefix}-{str(uuid4())[:4].upper()}"
    with get_conn() as conn:
        doc = conn.execute("SELECT name FROM doctors WHERE doctor_id = ?", (req.doctor_id,)).fetchone()
        doc_name = doc["name"] if doc else "Dr. Priya Nair"
        conn.execute(
            "INSERT INTO diagnostic_reports VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Ready for Doctor Review', '', 'Pending Review', datetime('now','localtime'), ?, '')",
            (rid, req.patient_username, req.patient_name, req.bed_ward, req.doctor_id, doc_name, req.category, req.test_name, req.result_summary, req.collection_mode, json.dumps([p.model_dump() for p in req.parameters])),
        )
    return {"report_id": rid}


@app.post("/api/reports/batch")
def create_batch_reports(req: BatchReportReq):
    """Upload 1, 2, 3, or more Lab/X-Ray reports at once and optionally generate an accurate combined Lab Bill."""
    if not req.reports:
        raise HTTPException(status_code=400, detail="At least 1 report is required.")
    created_ids = []
    bill_items = []
    with get_conn() as conn:
        doc = conn.execute("SELECT name FROM doctors WHERE doctor_id = ?", (req.doctor_id,)).fetchone()
        doc_name = doc["name"] if doc else "Dr. Priya Nair"
        patient = conn.execute("SELECT phone FROM users WHERE username = ?", (req.patient_username,)).fetchone()
        phone = patient["phone"] if patient else "9876543210"
        for item in req.reports:
            prefix = "XRAY" if "x-ray" in item.category.lower() or "radiology" in item.category.lower() else "LAB"
            rid = f"{prefix}-{str(uuid4())[:4].upper()}"
            conn.execute(
                "INSERT INTO diagnostic_reports VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 'Ready for Doctor Review', '', 'Pending Review', datetime('now','localtime'), ?, '')",
                (rid, req.patient_username, req.patient_name, req.bed_ward, req.doctor_id, doc_name, item.category, item.test_name, item.result_summary, req.collection_mode, json.dumps([p.model_dump() for p in item.parameters])),
            )
            created_ids.append(rid)
            price = float(item.unit_price) if float(item.unit_price) > 0 else LAB_CATALOG_PRICES.get(item.category.lower(), 500.0)
            bill_items.append({"desc": f"{item.category}: {item.test_name} ({rid})", "qty": 1, "unit_price": price})

    bill_id = ""
    if req.auto_bill and bill_items:
        bill = create_bill(
            patient_name=req.patient_name,
            phone=phone,
            department="Diagnostics & Lab",
            doctor_name=doc_name,
            items=bill_items,
            discount=0.0,
            payment_method="Pending Settlement",
            status="Pending",
            patient_username=req.patient_username,
            booking_id=",".join(created_ids),
        )
        bill_id = bill["bill_id"]
        with get_conn() as conn:
            for rid in created_ids:
                conn.execute("UPDATE diagnostic_reports SET billed_id = ? WHERE report_id = ?", (bill_id, rid))

    return {"report_ids": created_ids, "bill_id": bill_id}


@app.post("/api/reports/{report_id}/send-bill")
def send_lab_report_bill(report_id: str):
    """Send an accurate Lab/X-Ray bill to Billing Dept with duplicate-bill protection."""
    with get_conn() as conn:
        rep = conn.execute("SELECT * FROM diagnostic_reports WHERE report_id = ?", (report_id,)).fetchone()
        if not rep:
            raise HTTPException(status_code=404, detail="Report not found")
        if rep["billed_id"]:
            return {"bill_id": rep["billed_id"], "already_billed": True}
        patient = conn.execute("SELECT phone FROM users WHERE username = ?", (rep["patient_username"],)).fetchone()
        phone = patient["phone"] if patient else "9876543210"

    price = LAB_CATALOG_PRICES.get(rep["category"].lower(), 500.0)
    bill = create_bill(
        patient_name=rep["patient_name"],
        phone=phone,
        department="Diagnostics & Lab",
        doctor_name=rep["doctor_name"],
        items=[{"desc": f"{rep['category']}: {rep['test_name']} ({rep['report_id']})", "qty": 1, "unit_price": price}],
        discount=0.0,
        payment_method="Pending Settlement",
        status="Pending",
        patient_username=rep["patient_username"],
        booking_id=rep["report_id"],
    )
    with get_conn() as conn:
        conn.execute("UPDATE diagnostic_reports SET billed_id = ? WHERE report_id = ?", (bill["bill_id"], report_id))
    return bill


@app.post("/api/reports/{report_id}/review")
def review_report_and_prescribe(report_id: str, req: ReportReviewReq):
    with get_conn() as conn:
        rep = conn.execute("SELECT * FROM diagnostic_reports WHERE report_id = ?", (report_id,)).fetchone()
        if not rep:
            raise HTTPException(status_code=404, detail="Report not found")
        conn.execute(
            "UPDATE diagnostic_reports SET status = 'Reviewed by Doctor', doctor_suggestion = ?, visit_required = ? WHERE report_id = ?",
            (req.doctor_suggestion, req.visit_required, report_id),
        )
        rx_id = None
        if req.medicines:
            rx_id = f"RX-{str(uuid4())[:4].upper()}"
            conn.execute(
                "INSERT INTO prescriptions VALUES (?, ?, ?, ?, ?, ?, ?, ?, 'Sent to Care Pharmacy', datetime('now','localtime'), '')",
                (
                    rx_id,
                    report_id,
                    rep["patient_username"],
                    rep["patient_name"],
                    rep["doctor_id"],
                    rep["doctor_name"],
                    json.dumps([{**m.model_dump(), "delivered": False} for m in req.medicines]),
                    req.advice or req.doctor_suggestion,
                ),
            )
    return {"ok": True, "rx_id": rx_id}


@app.post("/api/prescriptions/{rx_id}/dispense")
def dispense_prescription(rx_id: str):
    with get_conn() as conn:
        conn.execute("UPDATE prescriptions SET pharmacy_status = 'Dispensed to Bed' WHERE rx_id = ?", (rx_id,))
    return {"ok": True}


@app.post("/api/prescriptions/{rx_id}/toggle-item")
def toggle_rx_medicine_delivery(rx_id: str, req: ToggleMedReq):
    with get_conn() as conn:
        row = conn.execute("SELECT medicines_json FROM prescriptions WHERE rx_id = ?", (rx_id,)).fetchone()
        if not row:
            raise HTTPException(status_code=404, detail="Prescription not found")
        meds = json.loads(row["medicines_json"])
        if 0 <= req.index < len(meds):
            meds[req.index]["delivered"] = req.delivered
        all_done = all(m.get("delivered") for m in meds) if meds else False
        new_status = "Dispensed to Bed" if all_done else "Partially Packed"
        conn.execute(
            "UPDATE prescriptions SET medicines_json = ?, pharmacy_status = ? WHERE rx_id = ?",
            (json.dumps(meds), new_status, rx_id),
        )
    return {"ok": True, "pharmacy_status": new_status}


@app.post("/api/prescriptions/{rx_id}/send-bill")
def send_rx_bill_to_billing(rx_id: str):
    """Dispensary sends priced Doctor Prescription directly to Billing Department."""
    with get_conn() as conn:
        rx = conn.execute("SELECT * FROM prescriptions WHERE rx_id = ?", (rx_id,)).fetchone()
        if not rx:
            raise HTTPException(status_code=404, detail="Prescription not found")
        if rx["billed_id"]:
            return {"bill_id": rx["billed_id"], "already_billed": True}
        stock_rows = conn.execute("SELECT name, unit_price FROM medicine_stock").fetchall()
        price_map = {r["name"].lower(): float(r["unit_price"]) for r in stock_rows}
        meds = json.loads(rx["medicines_json"])
        items = []
        for m in meds:
            mname = m["name"]
            unit_p = price_map.get(mname.lower(), 25.0)
            # Parse days from duration string e.g. '14 Days' -> qty
            days = 10
            for tok in str(m.get("duration", "10")).split():
                if tok.isdigit():
                    days = int(tok)
                    break
            items.append({"desc": f"Rx Medicine: {mname} ({m['duration']})", "qty": days, "unit_price": unit_p})
        patient = conn.execute("SELECT phone FROM users WHERE username = ?", (rx["patient_username"],)).fetchone()
        phone = patient["phone"] if patient else "9876543210"

    bill = create_bill(
        patient_name=rx["patient_name"],
        phone=phone,
        department="Medicine Dispensary",
        doctor_name=rx["doctor_name"],
        items=items,
        discount=0.0,
        payment_method="Pending Settlement",
        status="Pending",
        patient_username=rx["patient_username"],
        booking_id=rx["rx_id"],
    )
    with get_conn() as conn:
        conn.execute("UPDATE prescriptions SET billed_id = ? WHERE rx_id = ?", (bill["bill_id"], rx_id))
    return bill


@app.post("/api/medicine-stock")
def add_medicine_stock(req: MedicineStockReq):
    mid = f"MED-{str(uuid4())[:4].upper()}"
    with get_conn() as conn:
        conn.execute(
            "INSERT INTO medicine_stock VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
            (mid, req.name, req.category, req.batch_no, req.placement, req.expiry_date, req.stock_qty, req.unit_price),
        )
    return {"med_id": mid}


@app.get("/api/reports/{report_id}/pdf")
def download_report_pdf(report_id: str, inline: bool = False):
    with get_conn() as conn:
        rep = conn.execute("SELECT * FROM diagnostic_reports WHERE report_id = ?", (report_id,)).fetchone()
        if not rep:
            raise HTTPException(status_code=404, detail="Report not found")
        rxs = [dict(r) for r in conn.execute("SELECT * FROM prescriptions WHERE report_id = ?", (report_id,)).fetchall()]
    pdf_bytes = generate_report_rx_pdf(dict(rep), rxs)
    disp = "inline" if inline else "attachment"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'{disp}; filename="{report_id}_CareHospitals.pdf"'},
    )


@app.post("/api/chat")
async def chat_with_bot(req: ChatReq):
    with get_conn() as conn:
        user_row = conn.execute(
            "SELECT username, role, full_name, phone, doctor_id FROM users WHERE username = ?",
            (req.username.strip(),),
        ).fetchone()
    if not user_row:
        raise HTTPException(status_code=404, detail="User not found")
    try:
        reply = await asyncio.to_thread(run_web_bot, dict(user_row), req.message, req.language)
        return {"reply": reply}
    except Exception as exc:
        return {"reply": f"⚠️ AI Bot note: {exc}. You can still use all portal forms and buttons directly!"}


@app.post("/api/voice-call")
async def web_voice_call(req: VoiceCallReq):
    """Live Browser Voice Call endpoint for the AI Customer Care Phone Agent."""
    try:
        reply = await asyncio.to_thread(run_voice_turn, req.call_id, req.speech, req.language)
        return {"reply": reply}
    except Exception as exc:
        return {"reply": f"I'm sorry, our voice desk had a brief hiccup: {exc}. Please try again."}


@app.post("/voice/incoming")
def twilio_incoming_call():
    """Twilio Webhook: Answers incoming phone calls with Care Hospitals AI Voice Agent."""
    twiml = """<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Gather input="speech" action="/voice/respond" method="POST" speechTimeout="auto">
    <Say voice="Polly.Aditi">Welcome to Care Hospitals Customer Care. I am your AI voice assistant. How may I help you today?</Say>
  </Gather>
  <Say voice="Polly.Aditi">I did not hear anything. Please call back anytime. Goodbye.</Say>
</Response>"""
    return Response(content=twiml, media_type="application/xml")


@app.post("/voice/respond")
async def twilio_respond_call(CallSid: str = Form("twilio-call"), SpeechResult: str = Form("")):
    """Twilio Webhook: Processes caller speech through our AI Voice Agent and replies."""
    if not SpeechResult.strip():
        reply_text = "Sorry, I didn't catch that. Could you please repeat your request?"
    else:
        reply_text = await asyncio.to_thread(run_voice_turn, CallSid, SpeechResult, "English")
    safe = reply_text.replace("&", "and").replace("<", "").replace(">", "")
    twiml = f"""<?xml version="1.0" encoding="UTF-8"?>
<Response>
  <Gather input="speech" action="/voice/respond" method="POST" speechTimeout="auto">
    <Say voice="Polly.Aditi">{safe}</Say>
  </Gather>
  <Say voice="Polly.Aditi">Thank you for calling Care Hospitals. Goodbye.</Say>
</Response>"""
    return Response(content=twiml, media_type="application/xml")

let state = { user: null, data: null, activeTab: "overview" };

function showToast(msg) {
  const t = document.getElementById("toast");
  t.textContent = msg;
  t.classList.remove("hidden");
  setTimeout(() => t.classList.add("hidden"), 2800);
}

function pillClass(status) {
  const s = (status || "").toLowerCase();
  if (["confirmed", "paid", "completed", "approved", "on duty"].includes(s)) return "pill pill-green";
  if (["pending approval", "pending", "pending chairman", "scheduled", "open"].includes(s)) return "pill pill-yellow";
  if (["declined", "cancelled", "on leave"].includes(s)) return "pill pill-red";
  return "pill pill-blue";
}

function openLoginModal(prefillUser = "", prefillPass = "") {
  document.getElementById("login-modal").classList.remove("hidden");
  if (prefillUser) {
    document.getElementById("login-username").value = prefillUser;
    document.getElementById("login-password").value = prefillPass;
  }
}

function closeLoginModal() {
  document.getElementById("login-modal").classList.add("hidden");
}

function quickLogin(u, p) {
  document.getElementById("login-username").value = u;
  document.getElementById("login-password").value = p;
  document.getElementById("login-form").requestSubmit();
}

document.getElementById("login-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const username = document.getElementById("login-username").value.trim();
  const password = document.getElementById("login-password").value.trim();
  const errEl = document.getElementById("login-error");
  errEl.classList.add("hidden");

  const res = await fetch("/api/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (!res.ok) {
    errEl.textContent = "Invalid credentials. Try one of the quick demo logins below.";
    errEl.classList.remove("hidden");
    return;
  }
  state.user = await res.json();
  closeLoginModal();
  document.getElementById("public-view").classList.add("hidden");
  document.getElementById("app-view").classList.remove("hidden");
  setupPortal();
  await refreshDashboard();
});

function logout() {
  state = { user: null, data: null, activeTab: "overview" };
  document.getElementById("bot-messages").innerHTML = "";
  document.getElementById("app-view").classList.add("hidden");
  document.getElementById("public-view").classList.remove("hidden");
}

function setupPortal() {
  const u = state.user;
  document.getElementById("user-name-label").textContent = u.full_name;
  document.getElementById("user-meta-label").textContent = `${u.role.toUpperCase()} · ${u.username}`;
  document.getElementById("role-badge").textContent = `${u.role} Portal`;

  const navMap = {
    patient: [
      { id: "overview", label: "🏠 Patient Overview" },
      { id: "book", label: "📅 Book Appointment" },
      { id: "bills", label: "💳 My Bills & PDFs" },
      { id: "doctors", label: "👨‍⚕️ Doctors Directory" },
    ],
    reception: [
      { id: "overview", label: "🏥 Reception Desk" },
      { id: "billing", label: "🧾 Generate Bill (PDF)" },
      { id: "callbacks", label: "📞 Phone Callbacks" },
      { id: "doctors", label: "👨‍⚕️ Doctors Duty" },
    ],
    doctor: [
      { id: "overview", label: "🩺 My Dashboard" },
      { id: "operations", label: "🔪 My Surgeries / OT" },
      { id: "leaves", label: "📝 Leave to Chairman" },
    ],
    chairman: [
      { id: "overview", label: "🏛️ Chairman Overview" },
      { id: "leaves", label: "✅ Leave Approvals" },
      { id: "billing", label: "💰 Revenue & Bills" },
      { id: "doctors", label: "👨‍⚕️ Team & OT Status" },
    ],
  };

  const nav = document.getElementById("sidebar-nav");
  nav.innerHTML = "";
  (navMap[u.role] || []).forEach((item, idx) => {
    const btn = document.createElement("button");
    btn.className = "nav-item" + (idx === 0 ? " active" : "");
    btn.textContent = item.label;
    btn.onclick = () => {
      document.querySelectorAll(".nav-item").forEach((b) => b.classList.remove("active"));
      btn.classList.add("active");
      state.activeTab = item.id;
      renderTab();
    };
    nav.appendChild(btn);
  });

  // Bot setup per role
  const botMeta = {
    patient: {
      title: "Patient AI Bot",
      sub: "Appointments · Callbacks · 5 Languages",
      chips: ["Check Cardiology fee", "Show my appointments & bills", "Book Pediatrics tomorrow 4 PM", "Request callback today 5 PM"],
      greet: `Hello ${u.full_name}! I'm Care Hospitals Patient AI Bot. Ask me about fees, doctors, appointments, or Phone Call Bookings in any of our 5 languages!`,
    },
    reception: {
      title: "Receptionist AI Bot",
      sub: "Approvals · Callbacks · Duty Roster",
      chips: ["List pending approvals", "List open callbacks", "Check doctors duty status"],
      greet: `Welcome ${u.full_name}. I can help you review pending bookings, approve/decline appointments, and check callbacks.`,
    },
    doctor: {
      title: "Private Doctor AI Bot",
      sub: `Isolated Session · ${u.doctor_id}`,
      chips: ["How many operations for Ramesh Babu?", "Show my scheduled surgeries", "Show my OPD patients"],
      greet: `Welcome ${u.full_name}. This session is strictly private to ${u.doctor_id}. Ask about your surgeries, OPD patients, or Chairman leave requests.`,
    },
    chairman: {
      title: "Hospital Executive AI",
      sub: "Management Assistant",
      chips: ["Check doctors duty status", "List pending approvals"],
      greet: `Welcome ${u.full_name}. Use the dashboard to review revenue, surgeries, and doctor leave requests.`,
    },
  }[u.role];

  document.getElementById("bot-title").textContent = botMeta.title;
  document.getElementById("bot-subtitle").textContent = botMeta.sub;
  const chipsEl = document.getElementById("bot-chips");
  chipsEl.innerHTML = "";
  botMeta.chips.forEach((c) => {
    const b = document.createElement("button");
    b.className = "chip-btn";
    b.textContent = c;
    b.onclick = () => sendBotMessage(c);
    chipsEl.appendChild(b);
  });
  const msgs = document.getElementById("bot-messages");
  msgs.innerHTML = `<div class="msg msg-bot">${botMeta.greet}</div>`;
}

async function refreshDashboard() {
  const res = await fetch(`/api/dashboard?username=${encodeURIComponent(state.user.username)}`);
  state.data = await res.json();
  renderTab();
}

function renderTab() {
  const area = document.getElementById("content-area");
  const role = state.user.role;
  const tab = state.activeTab;
  const d = state.data;

  document.getElementById("page-title").textContent =
    tab.charAt(0).toUpperCase() + tab.slice(1);

  if (role === "patient") {
    if (tab === "overview") area.innerHTML = renderPatientOverview(d);
    else if (tab === "book") area.innerHTML = renderPatientBook(d);
    else if (tab === "bills") area.innerHTML = renderBillsTable(d.bills, false);
    else area.innerHTML = renderDoctorsTable(d.doctors, false);
  } else if (role === "reception") {
    if (tab === "overview") area.innerHTML = renderReceptionOverview(d);
    else if (tab === "billing") area.innerHTML = renderBillingManager(d);
    else if (tab === "callbacks") area.innerHTML = renderCallbacksTable(d.callbacks, true);
    else area.innerHTML = renderDoctorsTable(d.doctors, true);
  } else if (role === "doctor") {
    if (tab === "overview") area.innerHTML = renderDoctorOverview(d);
    else if (tab === "operations") area.innerHTML = renderDoctorOperations(d);
    else area.innerHTML = renderDoctorLeaves(d);
  } else if (role === "chairman") {
    if (tab === "overview") area.innerHTML = renderChairmanOverview(d);
    else if (tab === "leaves") area.innerHTML = renderChairmanLeaves(d.leave_requests);
    else if (tab === "billing") area.innerHTML = renderBillsTable(d.bills, false);
    else area.innerHTML = renderDoctorsTable(d.doctors, true);
  }
}

/* ---------- PATIENT VIEWS ---------- */
function renderPatientOverview(d) {
  const totalDue = d.bills.filter((b) => b.status !== "Paid").reduce((s, b) => s + b.total_amount, 0);
  return `
    <div class="kpi-grid">
      <div class="kpi-card"><small>My Appointments</small><strong>${d.appointments.length}</strong></div>
      <div class="kpi-card"><small>My Invoices</small><strong>${d.bills.length}</strong></div>
      <div class="kpi-card"><small>Pending Due</small><strong>₹${totalDue.toFixed(0)}</strong></div>
      <div class="kpi-card"><small>Phone Callbacks</small><strong>${d.callbacks.length}</strong></div>
    </div>
    <div class="card">
      <div class="card-header"><h3>My Appointments</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>ID</th><th>Department</th><th>Doctor</th><th>Slot</th><th>Status</th><th>Slip PDF</th></tr></thead>
        <tbody>
          ${d.appointments.map((a) => `
            <tr>
              <td><b>${a.booking_id}</b></td>
              <td>${a.department}</td>
              <td>${a.doctor_name || "-"}</td>
              <td>${a.preferred_day} · ${a.preferred_time}</td>
              <td><span class="${pillClass(a.status)}">${a.status}</span></td>
              <td><button class="btn btn-outline btn-sm" onclick="openPdf('/api/appointments/${a.booking_id}/slip.pdf','Appointment Slip ${a.booking_id}')">📄 Slip PDF</button></td>
            </tr>`).join("")}
        </tbody>
      </table></div>
    </div>
    ${renderBillsTable(d.bills, false)}
  `;
}

function renderPatientBook(d) {
  return `
    <div class="grid-2">
      <div class="card">
        <div class="card-header"><h3>Book OPD Appointment</h3></div>
        <form class="form-stack" onsubmit="submitPatientAppt(event)">
          <label><span>Department</span>
            <select id="p-dept">
              <option value="cardiology">Cardiology (₹1,200)</option>
              <option value="general checkup">General Checkup (₹500)</option>
              <option value="pediatrics">Pediatrics (₹700)</option>
              <option value="orthopedics">Orthopedics (₹900)</option>
              <option value="dermatology">Dermatology (₹800)</option>
              <option value="blood test">Blood Test (₹400)</option>
            </select>
          </label>
          <label><span>Preferred Date</span><input id="p-day" type="date" required /></label>
          <label><span>Preferred Time</span><input id="p-time" type="text" value="11:00 AM" required /></label>
          <button class="btn btn-primary" type="submit">Submit Appointment Request</button>
        </form>
      </div>
      <div class="card">
        <div class="card-header"><h3>Request Phone Call Booking (Customer Care)</h3></div>
        <form class="form-stack" onsubmit="submitPatientCallback(event)">
          <label><span>Preferred Callback Window</span><input id="cb-time" type="text" placeholder="e.g. Today 5:00 PM" required /></label>
          <label><span>Reason / Inquiry</span><input id="cb-reason" type="text" placeholder="e.g. Insurance or Appointment Help" required /></label>
          <button class="btn btn-primary" type="submit">Schedule Phone Callback</button>
        </form>
      </div>
    </div>
  `;
}

/* ---------- RECEPTION VIEWS ---------- */
function renderReceptionOverview(d) {
  const pending = d.appointments.filter((a) => a.status === "Pending Approval");
  const paidRev = d.bills.filter((b) => b.status === "Paid").reduce((s, b) => s + b.total_amount, 0);
  return `
    <div class="kpi-grid">
      <div class="kpi-card"><small>Pending Approvals</small><strong>${pending.length}</strong></div>
      <div class="kpi-card"><small>Total Appointments</small><strong>${d.appointments.length}</strong></div>
      <div class="kpi-card"><small>Open Callbacks</small><strong>${d.callbacks.filter((c) => c.status === "Open").length}</strong></div>
      <div class="kpi-card"><small>Collected Revenue</small><strong>₹${paidRev.toLocaleString()}</strong></div>
    </div>

    <div class="card">
      <div class="card-header"><h3>Appointment Queue &amp; Approvals</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>ID</th><th>Patient</th><th>Dept / Doctor</th><th>Slot</th><th>Type</th><th>Status</th><th>Actions</th></tr></thead>
        <tbody>
          ${d.appointments.map((a) => `
            <tr>
              <td><b>${a.booking_id}</b></td>
              <td>${a.patient_name}<br/><small class="muted">${a.phone}</small></td>
              <td>${a.department} · ${a.doctor_name || ""}</td>
              <td>${a.preferred_day} ${a.preferred_time}</td>
              <td>${a.visit_type}</td>
              <td><span class="${pillClass(a.status)}">${a.status}</span></td>
              <td class="row gap-sm">
                ${a.status === "Pending Approval" ? `
                  <button class="btn btn-success btn-sm" onclick="setApptStatus('${a.booking_id}','Confirmed')">Approve</button>
                  <button class="btn btn-danger btn-sm" onclick="setApptStatus('${a.booking_id}','Declined')">Decline</button>
                ` : `
                  <button class="btn btn-outline btn-sm" onclick="openPdf('/api/appointments/${a.booking_id}/slip.pdf','Slip ${a.booking_id}')">Slip PDF</button>
                `}
              </td>
            </tr>`).join("")}
        </tbody>
      </table></div>
    </div>

    <div class="card">
      <div class="card-header"><h3>Register Walk-In Patient</h3></div>
      <form class="grid-2" onsubmit="submitWalkin(event)">
        <label><span>Patient Name</span><input id="w-name" required /></label>
        <label><span>Phone</span><input id="w-phone" required /></label>
        <label><span>Department</span>
          <select id="w-dept">
            <option value="general checkup">General Checkup</option>
            <option value="cardiology">Cardiology</option>
            <option value="pediatrics">Pediatrics</option>
            <option value="orthopedics">Orthopedics</option>
            <option value="blood test">Blood Test</option>
          </select>
        </label>
        <label><span>Slot Time</span><input id="w-time" value="Walk-In Now" required /></label>
        <button class="btn btn-primary" type="submit">Register Walk-In</button>
      </form>
    </div>
  `;
}

function renderBillingManager(d) {
  return `
    <div class="card">
      <div class="card-header"><h3>Create Itemized Hospital Bill (Generates Real PDF)</h3></div>
      <form class="form-stack" onsubmit="submitBill(event)">
        <div class="grid-2">
          <label><span>Patient Name</span><input id="b-name" value="Ravi Kumar" required /></label>
          <label><span>Phone</span><input id="b-phone" value="9876543210" required /></label>
          <label><span>Department</span><input id="b-dept" value="Cardiology" required /></label>
          <label><span>Doctor Name</span><input id="b-doc" value="Dr. Priya Nair" required /></label>
          <label><span>Payment Mode</span>
            <select id="b-mode"><option>UPI</option><option>Card</option><option>Cash</option><option>Insurance</option></select>
          </label>
          <label><span>Discount (INR)</span><input id="b-disc" type="number" value="0" min="0" /></label>
        </div>
        <div id="bill-items-list" class="form-stack">
          <div class="grid-2 bill-item-row">
            <input class="bi-desc" placeholder="Service description" value="Cardiology Consultation" required />
            <div class="row gap-sm">
              <input class="bi-qty" type="number" value="1" min="1" style="width:80px" required />
              <input class="bi-price" type="number" value="1200" min="0" placeholder="Unit Price" required />
            </div>
          </div>
          <div class="grid-2 bill-item-row">
            <input class="bi-desc" placeholder="Service description" value="ECG & Lab Diagnostics" required />
            <div class="row gap-sm">
              <input class="bi-qty" type="number" value="1" min="1" style="width:80px" required />
              <input class="bi-price" type="number" value="850" min="0" placeholder="Unit Price" required />
            </div>
          </div>
        </div>
        <div class="row gap-sm">
          <button type="button" class="btn btn-outline btn-sm" onclick="addBillItemRow()">+ Add Line Item</button>
          <button type="submit" class="btn btn-primary">Generate Bill &amp; Open PDF</button>
        </div>
      </form>
    </div>
    ${renderBillsTable(d.bills, true)}
  `;
}

function renderBillsTable(bills, canMarkPaid) {
  return `
    <div class="card">
      <div class="card-header"><h3>Hospital Bills &amp; PDF Invoices</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>Invoice</th><th>Patient</th><th>Department</th><th>Total (incl. 5% GST)</th><th>Mode</th><th>Status</th><th>PDF</th></tr></thead>
        <tbody>
          ${bills.map((b) => `
            <tr>
              <td><b>${b.bill_id}</b></td>
              <td>${b.patient_name}<br/><small class="muted">${b.phone}</small></td>
              <td>${b.department} · ${b.doctor_name}</td>
              <td><b>₹${Number(b.total_amount).toLocaleString()}</b></td>
              <td>${b.payment_method}</td>
              <td><span class="${pillClass(b.status)}">${b.status}</span></td>
              <td class="row gap-sm">
                <button class="btn btn-primary btn-sm" onclick="openPdf('/api/bills/${b.bill_id}/pdf?inline=true','Invoice ${b.bill_id}','/api/bills/${b.bill_id}/pdf')">📄 View / PDF</button>
                ${canMarkPaid && b.status !== "Paid" ? `<button class="btn btn-success btn-sm" onclick="markPaid('${b.bill_id}')">Mark Paid</button>` : ""}
              </td>
            </tr>`).join("")}
        </tbody>
      </table></div>
    </div>
  `;
}

/* ---------- DOCTOR VIEWS (PRIVATE) ---------- */
function renderDoctorOverview(d) {
  const scheduled = d.operations.filter((o) => o.status !== "Completed").length;
  const completed = d.operations.filter((o) => o.status === "Completed").length;
  return `
    <div class="kpi-grid">
      <div class="kpi-card"><small>My Total Operations</small><strong>${d.operations.length}</strong></div>
      <div class="kpi-card"><small>Scheduled / In-OT</small><strong>${scheduled}</strong></div>
      <div class="kpi-card"><small>Completed Surgeries</small><strong>${completed}</strong></div>
      <div class="kpi-card"><small>My OPD Queue</small><strong>${d.appointments.length}</strong></div>
    </div>
    ${renderDoctorOperations(d)}
    <div class="card">
      <div class="card-header"><h3>My OPD Patients</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>ID</th><th>Patient</th><th>Slot</th><th>Type</th><th>Status</th></tr></thead>
        <tbody>
          ${d.appointments.map((a) => `
            <tr><td><b>${a.booking_id}</b></td><td>${a.patient_name}</td><td>${a.preferred_day} ${a.preferred_time}</td><td>${a.visit_type}</td><td><span class="${pillClass(a.status)}">${a.status}</span></td></tr>`).join("")}
        </tbody>
      </table></div>
    </div>
  `;
}

function renderDoctorOperations(d) {
  return `
    <div class="card">
      <div class="card-header"><h3>My Operations &amp; OT Schedule (Private to ${state.user.doctor_id})</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>OP ID</th><th>Patient</th><th>Procedure</th><th>Date &amp; Time</th><th>OT Room</th><th>Status</th><th>Update</th></tr></thead>
        <tbody>
          ${d.operations.map((o) => `
            <tr>
              <td><b>${o.op_id}</b></td>
              <td>${o.patient_name}</td>
              <td>${o.procedure_name}</td>
              <td>${o.scheduled_date} · ${o.scheduled_time}</td>
              <td>${o.ot_room}</td>
              <td><span class="${pillClass(o.status)}">${o.status}</span></td>
              <td class="row gap-sm">
                ${o.status !== "Completed" ? `<button class="btn btn-success btn-sm" onclick="setOpStatus('${o.op_id}','Completed')">Mark Completed</button>` : ""}
              </td>
            </tr>`).join("")}
        </tbody>
      </table></div>
    </div>
  `;
}

function renderDoctorLeaves(d) {
  return `
    <div class="card">
      <div class="card-header"><h3>Request Leave Permission from Chairman</h3></div>
      <form class="grid-2" onsubmit="submitLeave(event)">
        <label><span>Start Date</span><input id="l-start" type="date" required /></label>
        <label><span>End Date</span><input id="l-end" type="date" required /></label>
        <label><span>Covering Doctor</span><input id="l-cover" value="Dr. Kavitha Rao" required /></label>
        <label><span>Reason</span><input id="l-reason" placeholder="e.g. Medical Conference" required /></label>
        <button class="btn btn-primary" type="submit">Send to Chairman</button>
      </form>
    </div>
    <div class="card">
      <div class="card-header"><h3>My Leave History</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>Leave ID</th><th>Dates</th><th>Cover Doctor</th><th>Reason</th><th>Status</th></tr></thead>
        <tbody>
          ${d.leave_requests.map((l) => `
            <tr><td><b>${l.leave_id}</b></td><td>${l.start_date} → ${l.end_date}</td><td>${l.cover_doctor}</td><td>${l.reason}</td><td><span class="${pillClass(l.status)}">${l.status}</span></td></tr>`).join("")}
        </tbody>
      </table></div>
    </div>
  `;
}

/* ---------- CHAIRMAN VIEWS ---------- */
function renderChairmanOverview(d) {
  const rev = d.bills.reduce((s, b) => s + b.total_amount, 0);
  const pendingLeaves = d.leave_requests.filter((l) => l.status === "Pending Chairman").length;
  return `
    <div class="kpi-grid">
      <div class="kpi-card"><small>Total Billing Volume</small><strong>₹${rev.toLocaleString()}</strong></div>
      <div class="kpi-card"><small>Pending Leave Requests</small><strong>${pendingLeaves}</strong></div>
      <div class="kpi-card"><small>Active Surgeries</small><strong>${d.operations.length}</strong></div>
      <div class="kpi-card"><small>Doctors On Duty</small><strong>${d.doctors.filter((x) => x.status === "On Duty").length}</strong></div>
    </div>
    ${renderChairmanLeaves(d.leave_requests)}
    ${renderDoctorsTable(d.doctors, true)}
  `;
}

function renderChairmanLeaves(leaves) {
  return `
    <div class="card">
      <div class="card-header"><h3>Doctor Leave Requests for Chairman Approval</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>Leave ID</th><th>Doctor</th><th>Dates</th><th>Cover</th><th>Reason</th><th>Status</th><th>Decision</th></tr></thead>
        <tbody>
          ${leaves.map((l) => `
            <tr>
              <td><b>${l.leave_id}</b></td>
              <td>${l.doctor_name} (${l.doctor_id})</td>
              <td>${l.start_date} → ${l.end_date}</td>
              <td>${l.cover_doctor}</td>
              <td>${l.reason}</td>
              <td><span class="${pillClass(l.status)}">${l.status}</span></td>
              <td class="row gap-sm">
                ${l.status === "Pending Chairman" ? `
                  <button class="btn btn-success btn-sm" onclick="decideLeave('${l.leave_id}','Approved')">Approve</button>
                  <button class="btn btn-danger btn-sm" onclick="decideLeave('${l.leave_id}','Declined')">Decline</button>
                ` : "-"}
              </td>
            </tr>`).join("")}
        </tbody>
      </table></div>
    </div>
  `;
}

function renderCallbacksTable(cbs, canClose) {
  return `
    <div class="card">
      <div class="card-header"><h3>Customer Care · Phone Call Bookings</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>Ticket</th><th>Caller</th><th>Phone</th><th>Window</th><th>Language</th><th>Reason</th><th>Status</th><th>Action</th></tr></thead>
        <tbody>
          ${cbs.map((c) => `
            <tr>
              <td><b>${c.ticket_id}</b></td><td>${c.caller_name}</td><td>${c.phone}</td><td>${c.preferred_time}</td><td>${c.language}</td><td>${c.reason}</td>
              <td><span class="${pillClass(c.status)}">${c.status}</span></td>
              <td>${canClose && c.status === "Open" ? `<button class="btn btn-success btn-sm" onclick="closeCallback('${c.ticket_id}')">Complete</button>` : "-"}</td>
            </tr>`).join("")}
        </tbody>
      </table></div>
    </div>
  `;
}

function renderDoctorsTable(docs, canToggle) {
  return `
    <div class="card">
      <div class="card-header"><h3>Care Hospitals Doctors Directory</h3></div>
      <div class="table-wrap"><table>
        <thead><tr><th>ID</th><th>Doctor</th><th>Department</th><th>Timings &amp; Room</th><th>Languages</th><th>Fee</th><th>Status</th></tr></thead>
        <tbody>
          ${docs.map((x) => `
            <tr>
              <td><b>${x.doctor_id}</b></td>
              <td>${x.name}<br/><small class="muted">${x.qualification}</small></td>
              <td>${x.department}</td>
              <td>${x.days} · ${x.timings}<br/><small class="muted">${x.room}</small></td>
              <td>${x.languages}</td>
              <td>₹${x.fee}</td>
              <td><span class="${pillClass(x.status)}">${x.status}</span></td>
            </tr>`).join("")}
        </tbody>
      </table></div>
    </div>
  `;
}

/* ---------- ACTIONS ---------- */
async function setApptStatus(id, status) {
  await fetch(`/api/appointments/${id}/status`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status }) });
  showToast(`Appointment ${id} -> ${status}`);
  refreshDashboard();
}

async function submitPatientAppt(e) {
  e.preventDefault();
  await fetch("/api/appointments", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_username: state.user.username,
      patient_name: state.user.full_name,
      department: document.getElementById("p-dept").value,
      preferred_day: document.getElementById("p-day").value,
      preferred_time: document.getElementById("p-time").value,
      phone: state.user.phone || "9876543210",
      language: document.getElementById("lang-select").value,
    }),
  });
  showToast("Appointment submitted for Reception approval!");
  state.activeTab = "overview";
  refreshDashboard();
}

async function submitPatientCallback(e) {
  e.preventDefault();
  await fetch("/api/callbacks", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_username: state.user.username,
      caller_name: state.user.full_name,
      phone: state.user.phone || "9876543210",
      preferred_time: document.getElementById("cb-time").value,
      reason: document.getElementById("cb-reason").value,
      language: document.getElementById("lang-select").value,
    }),
  });
  showToast("Phone Call Booking scheduled!");
  state.activeTab = "overview";
  refreshDashboard();
}

async function submitWalkin(e) {
  e.preventDefault();
  await fetch("/api/appointments", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_username: "walkin",
      patient_name: document.getElementById("w-name").value,
      phone: document.getElementById("w-phone").value,
      department: document.getElementById("w-dept").value,
      preferred_day: "Today",
      preferred_time: document.getElementById("w-time").value,
      visit_type: "Walk-In",
      status: "Confirmed",
    }),
  });
  showToast("Walk-In patient registered!");
  refreshDashboard();
}

function addBillItemRow() {
  const list = document.getElementById("bill-items-list");
  const row = document.createElement("div");
  row.className = "grid-2 bill-item-row";
  row.innerHTML = `<input class="bi-desc" placeholder="Service description" required /><div class="row gap-sm"><input class="bi-qty" type="number" value="1" min="1" style="width:80px" required /><input class="bi-price" type="number" placeholder="Unit Price" min="0" required /></div>`;
  list.appendChild(row);
}

async function submitBill(e) {
  e.preventDefault();
  const items = [...document.querySelectorAll(".bill-item-row")].map((r) => ({
    desc: r.querySelector(".bi-desc").value,
    qty: Number(r.querySelector(".bi-qty").value),
    unit_price: Number(r.querySelector(".bi-price").value),
  }));
  const res = await fetch("/api/bills", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_name: document.getElementById("b-name").value,
      phone: document.getElementById("b-phone").value,
      department: document.getElementById("b-dept").value,
      doctor_name: document.getElementById("b-doc").value,
      payment_method: document.getElementById("b-mode").value,
      discount: Number(document.getElementById("b-disc").value || 0),
      items,
      status: "Paid",
    }),
  });
  const bill = await res.json();
  showToast(`Bill ${bill.bill_id} generated!`);
  await refreshDashboard();
  openPdf(`/api/bills/${bill.bill_id}/pdf?inline=true`, `Invoice ${bill.bill_id}`, `/api/bills/${bill.bill_id}/pdf`);
}

async function markPaid(billId) {
  await fetch(`/api/bills/${billId}/pay`, { method: "POST" });
  showToast(`Bill ${billId} marked Paid!`);
  refreshDashboard();
}

async function closeCallback(tid) {
  await fetch(`/api/callbacks/${tid}/complete`, { method: "POST" });
  showToast(`Callback ${tid} completed!`);
  refreshDashboard();
}

async function setOpStatus(opId, status) {
  await fetch(`/api/operations/${opId}/status`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status }) });
  showToast(`Operation ${opId} -> ${status}`);
  refreshDashboard();
}

async function submitLeave(e) {
  e.preventDefault();
  await fetch("/api/leaves", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      doctor_id: state.user.doctor_id,
      doctor_name: state.user.full_name,
      start_date: document.getElementById("l-start").value,
      end_date: document.getElementById("l-end").value,
      cover_doctor: document.getElementById("l-cover").value,
      reason: document.getElementById("l-reason").value,
    }),
  });
  showToast("Leave request sent to Chairman!");
  refreshDashboard();
}

async function decideLeave(lid, status) {
  await fetch(`/api/leaves/${lid}/decide`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ status }) });
  showToast(`Leave ${lid} ${status}`);
  refreshDashboard();
}

/* ---------- PDF MODAL & AI BOT ---------- */
function openPdf(inlineUrl, title, downloadUrl = null) {
  document.getElementById("pdf-modal-title").textContent = title;
  document.getElementById("pdf-frame").src = inlineUrl;
  document.getElementById("pdf-download-link").href = downloadUrl || inlineUrl;
  document.getElementById("pdf-modal").classList.remove("hidden");
}

function closePdfModal() {
  document.getElementById("pdf-frame").src = "";
  document.getElementById("pdf-modal").classList.add("hidden");
}

function toggleBotPanel() {
  document.getElementById("bot-panel").classList.toggle("hidden");
}

document.getElementById("bot-form").addEventListener("submit", async (e) => {
  e.preventDefault();
  const inp = document.getElementById("bot-input");
  const text = inp.value.trim();
  if (!text) return;
  inp.value = "";
  await sendBotMessage(text);
});

async function sendBotMessage(text) {
  const msgs = document.getElementById("bot-messages");
  msgs.innerHTML += `<div class="msg msg-user">${text}</div>`;
  const thinking = document.createElement("div");
  thinking.className = "msg msg-bot";
  thinking.textContent = "Thinking...";
  msgs.appendChild(thinking);
  msgs.scrollTop = msgs.scrollHeight;

  const res = await fetch("/api/chat", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      username: state.user.username,
      message: text,
      language: document.getElementById("lang-select").value,
    }),
  });
  const data = await res.json();
  thinking.textContent = data.reply;
  msgs.scrollTop = msgs.scrollHeight;
  refreshDashboard();
}

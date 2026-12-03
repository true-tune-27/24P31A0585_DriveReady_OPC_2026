const { useState, useEffect, useMemo } = React;

/* Clean 1.5px-stroke architectural SVG icon set (zero emojis) */
function Icon({ name, className = "w-5 h-5" }) {
  const props = { className, viewBox: "0 0 24 24", fill: "none", stroke: "currentColor", strokeWidth: "1.6", strokeLinecap: "round", strokeLinejoin: "round" };
  switch (name) {
    case "heart": return <svg {...props}><path d="M19 14c1.49-1.46 3-3.21 3-5.5A5.5 5.5 0 0 0 16.5 3c-1.76 0-3 .5-4.5 2-1.5-1.5-2.74-2-4.5-2A5.5 5.5 0 0 0 2 8.5c0 2.3 1.5 4.05 3 5.5l7 7Z"/></svg>;
    case "activity": return <svg {...props}><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>;
    case "stethoscope": return <svg {...props}><path d="M4.8 2.3A.3.3 0 1 0 5 2H4a2 2 0 0 0-2 2v5a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6V4a2 2 0 0 0-2-2h-1a.2.2 0 1 0 .3.3"/><path d="M8 15v1a6 6 0 0 0 6 6v0a6 6 0 0 0 6-6v-4"/><circle cx="20" cy="10" r="2"/></svg>;
    case "shield": return <svg {...props}><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>;
    case "flask": return <svg {...props}><path d="M9 3h6"/><path d="M10 3v6l-5 9a2 2 0 0 0 1.7 3h10.6a2 2 0 0 0 1.7-3l-5-9V3"/></svg>;
    case "phone": return <svg {...props}><path d="M22 16.92v3a2 2 0 0 1-2.18 2 19.79 19.79 0 0 1-8.63-3.07 19.5 19.5 0 0 1-6-6 19.79 19.79 0 0 1-3.07-8.67A2 2 0 0 1 4.11 2h3a2 2 0 0 1 2 1.72 12.84 12.84 0 0 0 .7 2.81 2 2 0 0 1-.45 2.11L8.09 9.91a16 16 0 0 0 6 6l1.27-1.27a2 2 0 0 1 2.11-.45 12.84 12.84 0 0 0 2.81.7A2 2 0 0 1 22 16.92z"/></svg>;
    case "calendar": return <svg {...props}><rect width="18" height="18" x="3" y="4" rx="2"/><path d="M16 2v4M8 2v4M3 10h18"/></svg>;
    case "file": return <svg {...props}><path d="M14.5 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7.5L14.5 2z"/><polyline points="14 2 14 8 20 8"/><path d="M8 13h8M8 17h5"/></svg>;
    case "user": return <svg {...props}><path d="M19 21v-2a4 4 0 0 0-4-4H9a4 4 0 0 0-4 4v2"/><circle cx="12" cy="7" r="4"/></svg>;
    case "building": return <svg {...props}><rect width="16" height="20" x="4" y="2" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M8 10h.01M16 10h.01M8 14h.01M16 14h.01"/></svg>;
    case "mic": return <svg {...props}><path d="M12 2a3 3 0 0 0-3 3v7a3 3 0 0 0 6 0V5a3 3 0 0 0-3-3Z"/><path d="M19 10v2a7 7 0 0 1-14 0v-2"/><line x1="12" x2="12" y1="19" y2="22"/></svg>;
    case "arrow": return <svg {...props}><path d="M5 12h14"/><path d="m12 5 7 7-7 7"/></svg>;
    case "check": return <svg {...props}><polyline points="20 6 9 17 4 12"/></svg>;
    case "search": return <svg {...props}><circle cx="11" cy="11" r="8"/><path d="m21 21-4.3-4.3"/></svg>;
    case "chat": return <svg {...props}><path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/></svg>;
    case "x": return <svg {...props}><path d="M18 6 6 18M6 6l12 12"/></svg>;
    default: return <svg {...props}><circle cx="12" cy="12" r="9"/></svg>;
  }
}

const SPECIALTIES = [
  { id: "cardiology", name: "Cardiology", fee: 1200, icon: "heart", code: "DEPT-01", desc: "Interventional cardiology, 2D Echo, electrophysiology & pacemaker clinic." },
  { id: "orthopedics", name: "Orthopedics", fee: 900, icon: "activity", code: "DEPT-02", desc: "Robotic joint replacement, spine reconstruction & sports arthroscopy." },
  { id: "pediatrics", name: "Pediatrics", fee: 700, icon: "shield", code: "DEPT-03", desc: "Level-III NICU, developmental wellness, immunization & adolescent care." },
  { id: "general checkup", name: "Internal Medicine", fee: 500, icon: "stethoscope", code: "DEPT-04", desc: "Preventive executive health, metabolic disorders & chronic care." },
  { id: "dermatology", name: "Dermatology", fee: 800, icon: "user", code: "DEPT-05", desc: "Clinical dermatology, allergy immunology & laser therapeutics." },
  { id: "blood test", name: "Diagnostics & Lab", fee: 400, icon: "flask", code: "DEPT-06", desc: "NABL-accredited automated pathology with 6-hour digital reporting." },
];

const SYMPTOMS = [
  { label: "Chest discomfort or blood pressure", dept: "Cardiology", doc: "Dr. Priya Nair", fee: 1200, room: "Heart Wing 204", wait: "10 min" },
  { label: "Joint, knee or spine pain", dept: "Orthopedics", doc: "Dr. Vikram Singh", fee: 900, room: "Ortho Block 302", wait: "20 min" },
  { label: "Pediatric fever or vaccination", dept: "Pediatrics", doc: "Dr. Arjun Reddy", fee: 700, room: "Child Care 108", wait: "15 min" },
  { label: "Routine checkup or diabetes", dept: "Internal Medicine", doc: "Dr. Kavitha Rao", fee: 500, room: "OPD Suite 101", wait: "10 min" },
  { label: "Preventive blood & thyroid panel", dept: "Diagnostics & Lab", doc: "Dr. Meera Iyer", fee: 400, room: "Diagnostics G-02", wait: "5 min" },
];

const DOCTORS_PUBLIC = [
  { id: "DOC-102", name: "Dr. Priya Nair", dept: "cardiology", exp: "14 Years", rating: "4.9", qual: "MBBS, DM (Cardiology)", room: "Heart Wing · Suite 204", lang: "English, Hindi, Tamil", status: "On Duty", img: "/static/images/doctor_cardiology.jpg" },
  { id: "DOC-104", name: "Dr. Vikram Singh", dept: "orthopedics", exp: "16 Years", rating: "4.8", qual: "MBBS, MS (Orthopedics)", room: "Ortho Block · Suite 302", lang: "English, Hindi", status: "In Surgery", img: "/static/images/doctor_ortho.jpg" },
  { id: "DOC-101", name: "Dr. Kavitha Rao", dept: "general checkup", exp: "12 Years", rating: "4.9", qual: "MBBS, MD (Internal Med)", room: "OPD Pavilion · Suite 101", lang: "English, Telugu, Hindi", status: "On Duty", img: "/static/images/doctor_physician.jpg" },
];

const PACKAGES = [
  { name: "Executive Cardiac Screening", price: 2999, tag: "Recommended", tests: ["Senior Cardiologist Consultation", "2D Echocardiography & 12-Lead ECG", "Lipid Profile & High-Sensitivity Troponin", "Fasting Glucose & Complete Hemogram"] },
  { name: "Comprehensive Wellness Panel", price: 1999, tag: "Annual Care", tests: ["Internal Medicine Consultation", "Hepatic & Renal Function Panels", "Thyroid Stimulating Hormone (TSH)", "Complete Blood Count & Urinalysis"] },
  { name: "Senior Citizen Longevity", price: 2499, tag: "Ages 60+", tests: ["Cardiology & Orthopedic Screening", "Bone Mineral, Calcium & Vitamin D", "HbA1c Glycemic Control Panel", "Clinical Nutrition Consultation"] },
];

const TESTIMONIALS = [
  { name: "Ramesh Babu", dept: "Cardiology · Angioplasty", quote: "From scheduling with Dr. Priya Nair to downloading our itemized GST invoice after discharge, every touchpoint felt calm, transparent, and deeply professional." },
  { name: "Sravani Devi", dept: "Pediatrics · Telugu Care", quote: "Speaking with Customer Care in Telugu and receiving a confirmed callback within ten minutes gave our entire family immediate peace of mind." },
  { name: "Karthik Varma", dept: "Orthopedics · Reconstruction", quote: "Zero confusion at reception, clear surgical timelines, and modern recovery suites that rival international hospitals." },
];

const FAQS = [
  { q: "What are Care Hospitals OPD and Emergency hours?", a: "Outpatient consultations operate Monday through Saturday, 9:00 AM to 6:00 PM. Our Emergency, Trauma Center, and Care Pharmacy operate 24 hours a day, 365 days a year." },
  { q: "Which cashless insurance providers are accepted?", a: "Cashless inpatient hospitalization is supported across Star Health, HDFC Ergo, ICICI Lombard, and Niva Bupa. OPD consultations accept UPI, cards, and direct settlement." },
  { q: "How quickly are diagnostic lab reports issued?", a: "Routine hematology and biochemistry reports are verified within 6 hours and published directly inside your Patient Portal." },
  { q: "Which languages are supported by the Care AI Desk?", a: "Our Patient Portal, AI Voice Helpline, and Reception support English, Telugu, Hindi, Tamil, and Kannada." },
];

const pillStyle = (status = "") => {
  const s = status.toLowerCase();
  if (["confirmed", "paid", "completed", "approved", "on duty"].includes(s)) return "bg-emerald-50 text-emerald-800 border border-emerald-200";
  if (["pending approval", "pending", "pending chairman", "scheduled", "open"].includes(s)) return "bg-amber-50 text-amber-800 border border-amber-200";
  if (["declined", "cancelled", "on leave"].includes(s)) return "bg-rose-50 text-rose-800 border border-rose-200";
  return "bg-sky-50 text-sky-800 border border-sky-200";
};

function TypingDots() {
  return (
    <div className="inline-flex items-center gap-1.5 px-3.5 py-2.5 rounded-2xl bg-white border border-stone-200">
      <span className="w-1.5 h-1.5 rounded-full bg-care-700 dot-1" />
      <span className="w-1.5 h-1.5 rounded-full bg-care-700 dot-2" />
      <span className="w-1.5 h-1.5 rounded-full bg-care-700 dot-3" />
    </div>
  );
}

function App() {
  const [user, setUser] = useState(null);
  const [data, setData] = useState(null);
  const [loginOpen, setLoginOpen] = useState(false);
  const [loginUser, setLoginUser] = useState("");
  const [loginPass, setLoginPass] = useState("");
  const [loginErr, setLoginErr] = useState("");
  const [toast, setToast] = useState("");
  const [pdfModal, setPdfModal] = useState(null);
  const [lang, setLang] = useState("English");

  const notify = (msg) => {
    setToast(msg);
    setTimeout(() => setToast(""), 3000);
  };

  const handleLogin = async (u = loginUser, p = loginPass) => {
    setLoginErr("");
    const res = await fetch("/api/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: u.trim(), password: p.trim() }),
    });
    if (!res.ok) {
      setLoginErr("Invalid credentials. Select one of the verified demo accounts below.");
      return;
    }
    const logged = await res.json();
    setUser(logged);
    setLoginOpen(false);
    await loadDashboard(logged.username);
  };

  const loadDashboard = async (uname = user?.username) => {
    if (!uname) return;
    const res = await fetch(`/api/dashboard?username=${encodeURIComponent(uname)}`);
    setData(await res.json());
  };

  const openLogin = (u = "", p = "") => {
    setLoginUser(u);
    setLoginPass(p);
    setLoginErr("");
    setLoginOpen(true);
  };

  return (
    <div className="min-h-screen">
      {!user ? (
        <PublicWebsite onOpenLogin={openLogin} />
      ) : (
        <HMSWorkspace
          user={user}
          data={data}
          lang={lang}
          setLang={setLang}
          onRefresh={() => loadDashboard(user.username)}
          onLogout={() => { setUser(null); setData(null); }}
          onOpenPdf={(url, title, dl) => setPdfModal({ url, title, dl: dl || url })}
          notify={notify}
        />
      )}

      {/* Architectural Login Modal */}
      {loginOpen && (
        <div className="fixed inset-0 z-50 bg-stone-950/60 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-2xl w-full max-w-md p-7 animate-fadeUp border border-stone-200">
            <div className="flex items-center justify-between mb-6">
              <div className="flex items-center gap-3">
                <div className="w-10 h-10 rounded-xl bg-care-700 text-white grid place-items-center font-serif text-2xl">+</div>
                <div>
                  <h3 className="font-bold text-base text-stone-900">Care Hospitals Clinical Portal</h3>
                  <p className="text-xs text-stone-500">Unified Patient, Reception, Physician &amp; Executive Access</p>
                </div>
              </div>
              <button onClick={() => setLoginOpen(false)} className="p-1.5 rounded-lg text-stone-400 hover:text-stone-700 hover:bg-stone-100"><Icon name="x" className="w-4 h-4" /></button>
            </div>

            <form onSubmit={(e) => { e.preventDefault(); handleLogin(); }} className="space-y-4">
              <div>
                <label className="block text-xs font-semibold text-stone-700 mb-1.5">Username or Physician ID</label>
                <input value={loginUser} onChange={(e) => setLoginUser(e.target.value)} placeholder="patient1, reception, DOC-102, chairman" className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 focus:border-care-700 outline-none text-sm" required />
              </div>
              <div>
                <label className="block text-xs font-semibold text-stone-700 mb-1.5">Password or PIN</label>
                <input type="password" value={loginPass} onChange={(e) => setLoginPass(e.target.value)} placeholder="Enter password or PIN" className="w-full px-3.5 py-2.5 rounded-xl border border-stone-200 focus:border-care-700 outline-none text-sm" required />
              </div>
              {loginErr && <p className="text-xs text-rose-600 font-medium">{loginErr}</p>}
              <button type="submit" className="w-full py-2.5 rounded-xl bg-care-700 hover:bg-care-800 text-white font-semibold text-sm transition">Sign In</button>
            </form>

            <div className="mt-6 pt-5 border-t border-stone-100">
              <p className="text-[11px] font-semibold uppercase tracking-widest text-stone-400 mb-2.5">Verified Demo Accounts</p>
              <div className="grid grid-cols-2 gap-2">
                <button onClick={() => handleLogin("patient1", "care123")} className="px-3 py-2.5 rounded-xl border border-stone-200 hover:border-care-700 hover:bg-care-50 text-stone-800 text-xs font-semibold text-left transition">Patient · Ravi Kumar</button>
                <button onClick={() => handleLogin("reception", "care123")} className="px-3 py-2.5 rounded-xl border border-stone-200 hover:border-care-700 hover:bg-care-50 text-stone-800 text-xs font-semibold text-left transition">Reception &amp; Billing</button>
                <button onClick={() => handleLogin("DOC-102", "1022")} className="px-3 py-2.5 rounded-xl border border-stone-200 hover:border-care-700 hover:bg-care-50 text-stone-800 text-xs font-semibold text-left transition">Dr. Priya Nair</button>
                <button onClick={() => handleLogin("chairman", "care123")} className="px-3 py-2.5 rounded-xl border border-stone-200 hover:border-care-700 hover:bg-care-50 text-stone-800 text-xs font-semibold text-left transition">Chairman Office</button>
                <button onClick={() => handleLogin("pharmacy", "care123")} className="px-3 py-2.5 rounded-xl border border-stone-200 hover:border-care-700 hover:bg-care-50 text-stone-800 text-xs font-semibold text-left transition">Medicine Dispensary</button>
                <button onClick={() => handleLogin("labdesk", "care123")} className="px-3 py-2.5 rounded-xl border border-stone-200 hover:border-care-700 hover:bg-care-50 text-stone-800 text-xs font-semibold text-left transition">Lab Dispensary</button>
              </div>
            </div>
          </div>
        </div>
      )}

      {/* PDF Modal */}
      {pdfModal && (
        <div className="fixed inset-0 z-50 bg-stone-950/70 backdrop-blur-sm flex items-center justify-center p-4">
          <div className="bg-white rounded-2xl shadow-2xl w-full max-w-4xl h-[86vh] flex flex-col overflow-hidden animate-fadeUp border border-stone-200">
            <div className="px-5 py-3.5 border-b border-stone-200 flex items-center justify-between">
              <strong className="text-stone-900 text-sm">{pdfModal.title}</strong>
              <div className="flex gap-2">
                <a href={pdfModal.dl} download className="px-3.5 py-1.5 rounded-lg bg-care-700 text-white text-xs font-semibold hover:bg-care-800">Download PDF</a>
                <button onClick={() => setPdfModal(null)} className="px-3.5 py-1.5 rounded-lg border border-stone-200 text-xs font-semibold hover:bg-stone-50">Close</button>
              </div>
            </div>
            <iframe src={pdfModal.url} className="flex-1 w-full border-0" />
          </div>
        </div>
      )}

      {toast && (
        <div className="fixed bottom-5 left-1/2 -translate-x-1/2 z-50 bg-stone-900 text-white px-5 py-2.5 rounded-full shadow-xl text-xs font-semibold animate-fadeUp">
          {toast}
        </div>
      )}
    </div>
  );
}

function PublicWebsite({ onOpenLogin }) {
  const [deptFilter, setDeptFilter] = useState("all");
  const [searchDoc, setSearchDoc] = useState("");
  const [selectedSymptom, setSelectedSymptom] = useState(0);
  const [openFaq, setOpenFaq] = useState(0);
  const [pubChatOpen, setPubChatOpen] = useState(false);
  const [pubMsgs, setPubMsgs] = useState([
    { from: "bot", text: "Welcome to Care Hospitals. Ask about outpatient timings, consultation fees, specialist availability, or insurance." },
  ]);
  const [pubInput, setPubInput] = useState("");
  const [pubThinking, setPubThinking] = useState(false);
  const [callOpen, setCallOpen] = useState(false);

  const [heightCm, setHeightCm] = useState(170);
  const [weightKg, setWeightKg] = useState(68);
  const bmi = useMemo(() => {
    const m = Number(heightCm) / 100;
    return m ? (Number(weightKg) / (m * m)).toFixed(1) : "0.0";
  }, [heightCm, weightKg]);
  const bmiTag = bmi < 18.5 ? "Underweight" : bmi < 25 ? "Optimal Range" : bmi < 30 ? "Overweight" : "Consult Physician";

  const filteredDocs = useMemo(() => {
    return DOCTORS_PUBLIC.filter((d) => {
      const matchDept = deptFilter === "all" || d.dept === deptFilter;
      const matchText = !searchDoc.trim() || d.name.toLowerCase().includes(searchDoc.toLowerCase()) || d.dept.includes(searchDoc.toLowerCase());
      return matchDept && matchText;
    });
  }, [deptFilter, searchDoc]);

  const sendPublicChat = async (text) => {
    if (!text.trim()) return;
    setPubMsgs((m) => [...m, { from: "user", text }]);
    setPubInput("");
    setPubThinking(true);
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: "patient1", message: text, language: "English" }),
    });
    const out = await res.json();
    setPubThinking(false);
    setPubMsgs((m) => [...m, { from: "bot", text: out.reply }]);
  };

  const activeSym = SYMPTOMS[selectedSymptom];

  return (
    <div className="bg-[#fafaf9]">
      {/* Minimalist Utility Strip */}
      <div className="bg-care-900 text-stone-200 text-xs py-2 px-6">
        <div className="max-w-7xl mx-auto flex flex-wrap justify-between items-center gap-2">
          <span className="tracking-wide text-stone-300">Road No. 1, Banjara Hills, Hyderabad · 24/7 Trauma &amp; Cardiac Emergency</span>
          <div className="flex items-center gap-6">
            <span className="text-stone-200 font-medium">Emergency Dispatch: <strong className="text-white">+91-40-6165-9999</strong></span>
            <button onClick={() => setCallOpen(true)} className="inline-flex items-center gap-1.5 text-care-200 hover:text-white font-semibold transition">
              <Icon name="phone" className="w-3.5 h-3.5" /> AI Voice Helpline: +91-40-6165-6565
            </button>
          </div>
        </div>
      </div>

      {/* Editorial Sticky Header */}
      <header className="sticky top-0 z-40 glass-nav border-b border-stone-200/80">
        <div className="max-w-7xl mx-auto px-6 py-4 flex items-center justify-between gap-4">
          <div className="flex items-center gap-3">
            <div className="w-9 h-9 rounded-lg bg-care-700 text-white grid place-items-center font-serif text-2xl">+</div>
            <div>
              <strong className="block text-base font-bold text-stone-900 tracking-tight">CARE HOSPITALS</strong>
              <span className="text-[10px] font-semibold text-stone-500 uppercase tracking-[0.18em]">JCI &amp; NABH Accredited</span>
            </div>
          </div>
          <nav className="hidden md:flex items-center gap-8 text-sm font-medium text-stone-600">
            <a href="#triage" className="hover:text-care-700 transition">Symptom Guide</a>
            <a href="#specialties" className="hover:text-care-700 transition">Centers of Excellence</a>
            <a href="#doctors" className="hover:text-care-700 transition">Physicians</a>
            <a href="#packages" className="hover:text-care-700 transition">Wellness</a>
            <a href="#faq" className="hover:text-care-700 transition">FAQs</a>
          </nav>
          <div className="flex items-center gap-3">
            <button onClick={() => onOpenLogin()} className="px-4 py-2 rounded-lg border border-stone-300 bg-white text-xs font-semibold text-stone-800 hover:border-stone-400 transition">Portal Login</button>
            <button onClick={() => onOpenLogin("patient1", "care123")} className="px-4 py-2 rounded-lg bg-care-700 hover:bg-care-800 text-white text-xs font-semibold transition">Book Consultation</button>
          </div>
        </div>
      </header>

      {/* Luxury Editorial Hero */}
      <section className="border-b border-stone-200 bg-white">
        <div className="max-w-7xl mx-auto px-6 py-16 lg:py-24 grid lg:grid-cols-12 gap-12 items-center">
          <div className="lg:col-span-6 space-y-7 animate-fadeUp">
            <div className="inline-flex items-center gap-2 text-[11px] font-bold uppercase tracking-[0.2em] text-care-700">
              <span className="w-6 h-[1px] bg-care-700" />
              Multispecialty Clinical Excellence
            </div>
            <h1 className="font-serif text-5xl lg:text-6xl text-stone-900 leading-[1.06] tracking-tight">
              Precision medicine, delivered with <span className="italic text-care-700">human warmth.</span>
            </h1>
            <p className="text-base text-stone-600 leading-relaxed max-w-xl">
              Seamless outpatient scheduling, 24/7 multilingual AI voice triage, transparent itemized GST billing in PDF, and real-time surgical coordination across six centers of excellence.
            </p>
            <div className="flex flex-wrap gap-3 pt-1">
              <button onClick={() => setCallOpen(true)} className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl bg-care-700 hover:bg-care-800 text-white font-semibold text-sm transition">
                <Icon name="phone" className="w-4 h-4" /> Call AI Customer Care
              </button>
              <button onClick={() => onOpenLogin("patient1", "care123")} className="inline-flex items-center gap-2 px-6 py-3.5 rounded-xl border border-stone-300 bg-white hover:border-care-700 text-stone-800 font-semibold text-sm transition">
                <Icon name="calendar" className="w-4 h-4" /> Book OPD Visit
              </button>
              <button onClick={() => onOpenLogin()} className="inline-flex items-center gap-2 px-5 py-3.5 rounded-xl bg-stone-900 hover:bg-stone-800 text-white font-semibold text-sm transition">
                Clinical Portal <Icon name="arrow" className="w-4 h-4" />
              </button>
            </div>

            <div className="grid grid-cols-2 sm:grid-cols-4 gap-6 pt-8 border-t border-stone-200">
              <div><strong className="font-serif text-3xl text-stone-900">50,000+</strong><span className="block text-xs text-stone-500 mt-0.5">Patients Treated</span></div>
              <div><strong className="font-serif text-3xl text-stone-900">98.4%</strong><span className="block text-xs text-stone-500 mt-0.5">Surgical Outcomes</span></div>
              <div><strong className="font-serif text-3xl text-stone-900">6 Hours</strong><span className="block text-xs text-stone-500 mt-0.5">Lab Turnaround</span></div>
              <div><strong className="font-serif text-3xl text-stone-900">5 Langs</strong><span className="block text-xs text-stone-500 mt-0.5">Voice &amp; Concierge</span></div>
            </div>
          </div>

          <div className="lg:col-span-6 relative">
            <div className="rounded-2xl overflow-hidden border border-stone-200 shadow-2xl bg-stone-900">
              <img src="/static/images/icu_facility.jpg" alt="Care Hospitals Modular Surgical & ICU Suite" className="w-full h-[460px] object-cover" />
            </div>
            <div className="hidden sm:flex items-center justify-between gap-6 bg-white/95 backdrop-blur px-6 py-4 rounded-xl shadow-xl border border-stone-200 absolute -bottom-6 left-6 right-6">
              <div className="flex items-center gap-3">
                <span className="w-2.5 h-2.5 rounded-full bg-emerald-600" />
                <div>
                  <p className="text-xs font-bold text-stone-900">24/7 Critical Care &amp; Outpatient Desk Open</p>
                  <p className="text-[11px] text-stone-500">Cashless Insurance · Instant PDF Tax Invoices</p>
                </div>
              </div>
              <button onClick={() => setCallOpen(true)} className="text-xs font-bold text-care-700 hover:underline shrink-0">Speak Now →</button>
            </div>
          </div>
        </div>
      </section>

      {/* Symptom Triage Bar */}
      <section id="triage" className="bg-care-900 text-white py-12 mt-6 sm:mt-0">
        <div className="max-w-7xl mx-auto px-6 grid lg:grid-cols-12 gap-8 items-center">
          <div className="lg:col-span-7 space-y-4">
            <span className="text-[11px] font-bold uppercase tracking-[0.2em] text-care-200">Clinical Triage Guide</span>
            <h2 className="font-serif text-3xl">Select your primary symptom for specialist routing</h2>
            <div className="flex flex-wrap gap-2">
              {SYMPTOMS.map((s, idx) => (
                <button key={s.label} onClick={() => setSelectedSymptom(idx)} className={`px-4 py-2 rounded-lg text-xs font-semibold transition ${selectedSymptom === idx ? "bg-white text-care-900" : "bg-care-800/80 text-stone-200 hover:bg-care-800 border border-care-700"}`}>
                  {s.label}
                </button>
              ))}
            </div>
          </div>
          <div className="lg:col-span-5 bg-white text-stone-900 rounded-xl p-6 flex items-center justify-between gap-4 shadow-xl">
            <div>
              <span className="text-[10px] font-bold uppercase tracking-widest text-care-700">Recommended Specialist</span>
              <h3 className="text-lg font-bold mt-1">{activeSym.doc}</h3>
              <p className="text-xs text-stone-500 mt-0.5">{activeSym.dept} · {activeSym.room} · Est. wait {activeSym.wait}</p>
              <p className="text-sm font-bold text-care-700 mt-2">₹{activeSym.fee} Consultation Fee</p>
            </div>
            <button onClick={() => onOpenLogin("patient1", "care123")} className="px-4 py-2.5 rounded-lg bg-care-700 hover:bg-care-800 text-white font-semibold text-xs shrink-0 transition">
              Schedule
            </button>
          </div>
        </div>
      </section>

      {/* Centers of Excellence */}
      <section id="specialties" className="max-w-7xl mx-auto px-6 py-20">
        <div className="flex flex-col md:flex-row md:items-end justify-between mb-12 gap-4">
          <div>
            <span className="text-[11px] font-bold uppercase tracking-[0.2em] text-care-700">Centers of Excellence</span>
            <h2 className="font-serif text-4xl text-stone-900 mt-2">Specialized Clinical Departments</h2>
          </div>
          <p className="text-sm text-stone-500 max-w-md">Transparent consultation pricing across every department with immediate digital appointment slips.</p>
        </div>
        <div className="grid sm:grid-cols-2 lg:grid-cols-3 gap-6">
          {SPECIALTIES.map((s) => (
            <div key={s.id} className="group bg-white rounded-2xl border border-stone-200 p-7 hover:border-care-700 hover:shadow-lg transition flex flex-col">
              <div className="flex items-center justify-between mb-5">
                <div className="w-11 h-11 rounded-xl bg-care-50 text-care-700 grid place-items-center group-hover:bg-care-700 group-hover:text-white transition">
                  <Icon name={s.icon} className="w-5 h-5" />
                </div>
                <span className="text-[11px] font-semibold text-stone-400 tracking-wider">{s.code}</span>
              </div>
              <h3 className="text-lg font-bold text-stone-900">{s.name}</h3>
              <p className="text-sm text-stone-500 mt-2 leading-relaxed flex-1">{s.desc}</p>
              <div className="flex items-center justify-between pt-5 mt-6 border-t border-stone-100">
                <span className="text-stone-900 font-bold text-sm">₹{s.fee} <span className="font-normal text-stone-400">/ Visit</span></span>
                <button onClick={() => onOpenLogin("patient1", "care123")} className="inline-flex items-center gap-1 text-xs font-bold text-care-700 hover:text-care-900">
                  Book Slot <Icon name="arrow" className="w-3.5 h-3.5" />
                </button>
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Senior Physicians (100% Photorealistic Gemini Portraits) */}
      <section id="doctors" className="bg-white border-y border-stone-200 py-20">
        <div className="max-w-7xl mx-auto px-6">
          <div className="flex flex-col md:flex-row md:items-end justify-between gap-4 mb-10">
            <div>
              <span className="text-[11px] font-bold uppercase tracking-[0.2em] text-care-700">Medical Leadership</span>
              <h2 className="font-serif text-4xl text-stone-900 mt-2">Our Senior Consultants</h2>
            </div>
            <div className="flex flex-wrap gap-2 items-center">
              <div className="relative">
                <input value={searchDoc} onChange={(e) => setSearchDoc(e.target.value)} placeholder="Filter physician..." className="pl-9 pr-3.5 py-2 rounded-lg border border-stone-200 bg-[#fafaf9] text-xs outline-none focus:border-care-700" />
                <span className="absolute left-3 top-2.5 text-stone-400"><Icon name="search" className="w-3.5 h-3.5" /></span>
              </div>
              {["all", "cardiology", "orthopedics", "general checkup"].map((f) => (
                <button key={f} onClick={() => setDeptFilter(f)} className={`px-3.5 py-2 rounded-lg text-xs font-semibold capitalize transition ${deptFilter === f ? "bg-care-700 text-white" : "bg-[#fafaf9] border border-stone-200 text-stone-600 hover:border-stone-300"}`}>
                  {f === "all" ? "All" : f === "general checkup" ? "Internal Med" : f}
                </button>
              ))}
            </div>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            {filteredDocs.map((d) => (
              <div key={d.id} className="group bg-[#fafaf9] rounded-2xl border border-stone-200 overflow-hidden hover:shadow-xl transition">
                <div className="relative overflow-hidden bg-stone-200">
                  <img src={d.img} alt={d.name} className="w-full h-80 object-cover object-top group-hover:scale-[1.02] transition duration-500" />
                  <span className={`absolute top-4 left-4 px-3 py-1 rounded-full text-[11px] font-bold ${pillStyle(d.status)}`}>{d.status}</span>
                </div>
                <div className="p-6 space-y-2.5 bg-white">
                  <div className="flex justify-between items-start">
                    <div>
                      <h3 className="font-bold text-stone-900 text-lg">{d.name}</h3>
                      <p className="text-xs text-stone-500">{d.qual} · {d.exp}</p>
                    </div>
                    <span className="text-xs font-bold text-stone-700 bg-stone-100 px-2 py-1 rounded-md">{d.rating} / 5</span>
                  </div>
                  <p className="text-xs font-semibold text-care-700">{d.room}</p>
                  <p className="text-xs text-stone-400">Languages: {d.lang}</p>
                  <button onClick={() => onOpenLogin("patient1", "care123")} className="w-full mt-2 py-2.5 rounded-xl border border-stone-300 hover:bg-care-700 hover:text-white hover:border-care-700 text-stone-800 text-xs font-bold transition">
                    Schedule Consultation
                  </button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* Preventive Health Plans + BMI Wellness Estimator */}
      <section id="packages" className="max-w-7xl mx-auto px-6 py-20 space-y-12">
        <div className="text-center max-w-2xl mx-auto">
          <span className="text-[11px] font-bold uppercase tracking-[0.2em] text-care-700">Preventive Health</span>
          <h2 className="font-serif text-4xl text-stone-900 mt-2">Curated Health Checkup Plans</h2>
        </div>
        <div className="grid md:grid-cols-3 gap-6">
          {PACKAGES.map((pkg, idx) => (
            <div key={pkg.name} className={`rounded-2xl border p-7 flex flex-col transition ${idx === 0 ? "bg-care-900 text-white border-care-800 shadow-xl" : "bg-white text-stone-900 border-stone-200"}`}>
              <div className="flex justify-between items-center mb-4">
                <span className={`px-3 py-1 rounded-full text-[11px] font-bold ${idx === 0 ? "bg-care-700 text-care-100" : "bg-stone-100 text-stone-700"}`}>{pkg.tag}</span>
                <strong className="font-serif text-3xl">₹{pkg.price.toLocaleString()}</strong>
              </div>
              <h3 className="text-lg font-bold mb-5">{pkg.name}</h3>
              <ul className={`space-y-3 text-sm flex-1 mb-7 ${idx === 0 ? "text-stone-200" : "text-stone-600"}`}>
                {pkg.tests.map((t) => (
                  <li key={t} className="flex items-start gap-2.5">
                    <span className={`mt-0.5 ${idx === 0 ? "text-care-200" : "text-care-700"}`}><Icon name="check" className="w-4 h-4" /></span>
                    <span>{t}</span>
                  </li>
                ))}
              </ul>
              <button onClick={() => onOpenLogin("patient1", "care123")} className={`w-full py-3 rounded-xl text-xs font-bold transition ${idx === 0 ? "bg-white text-care-900 hover:bg-stone-100" : "bg-stone-900 text-white hover:bg-care-700"}`}>
                Reserve Package
              </button>
            </div>
          ))}
        </div>

        <div className="bg-white border border-stone-200 rounded-2xl p-7 grid md:grid-cols-12 gap-6 items-center">
          <div className="md:col-span-5">
            <span className="text-[11px] font-bold uppercase tracking-[0.2em] text-care-700">Wellness Metric</span>
            <h3 className="font-serif text-2xl text-stone-900 mt-1">Body Mass Index (BMI) Calculator</h3>
            <p className="text-xs text-stone-500 mt-1">Adjust height and weight to evaluate your baseline metabolic range.</p>
          </div>
          <div className="md:col-span-4 space-y-3 text-xs font-semibold text-stone-700">
            <div>Height: <span className="text-care-700 font-bold">{heightCm} cm</span><input type="range" min="130" max="210" value={heightCm} onChange={(e) => setHeightCm(e.target.value)} className="w-full accent-care-700 mt-1" /></div>
            <div>Weight: <span className="text-care-700 font-bold">{weightKg} kg</span><input type="range" min="35" max="140" value={weightKg} onChange={(e) => setWeightKg(e.target.value)} className="w-full accent-care-700 mt-1" /></div>
          </div>
          <div className="md:col-span-3 bg-[#fafaf9] rounded-xl p-5 text-center border border-stone-200">
            <span className="text-xs text-stone-500">Calculated BMI</span>
            <strong className="block font-serif text-4xl text-care-700 my-1">{bmi}</strong>
            <span className="inline-block px-3 py-0.5 rounded-full bg-care-50 text-care-800 border border-care-200 text-[11px] font-bold">{bmiTag}</span>
          </div>
        </div>
      </section>

      {/* Testimonials */}
      <section className="bg-white border-y border-stone-200 py-20">
        <div className="max-w-7xl mx-auto px-6">
          <div className="text-center mb-12">
            <span className="text-[11px] font-bold uppercase tracking-[0.2em] text-care-700">Patient Voices</span>
            <h2 className="font-serif text-4xl text-stone-900 mt-2">Outcomes &amp; Experiences</h2>
          </div>
          <div className="grid md:grid-cols-3 gap-6">
            {TESTIMONIALS.map((t) => (
              <div key={t.name} className="bg-[#fafaf9] rounded-2xl border border-stone-200 p-7 flex flex-col justify-between">
                <p className="font-serif text-xl text-stone-800 leading-snug mb-6">"{t.quote}"</p>
                <div className="pt-4 border-t border-stone-200">
                  <strong className="block text-sm text-stone-900">{t.name}</strong>
                  <span className="text-xs text-care-700 font-semibold">{t.dept}</span>
                </div>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* FAQ Accordion */}
      <section id="faq" className="max-w-4xl mx-auto px-6 py-20">
        <h2 className="font-serif text-4xl text-center text-stone-900 mb-10">Frequently Asked Questions</h2>
        <div className="space-y-3">
          {FAQS.map((item, i) => (
            <div key={i} className="bg-white border border-stone-200 rounded-xl overflow-hidden">
              <button onClick={() => setOpenFaq(openFaq === i ? -1 : i)} className="w-full px-6 py-4 text-left font-semibold text-sm text-stone-900 flex justify-between items-center">
                <span>{item.q}</span>
                <span className="text-care-700 text-lg font-normal">{openFaq === i ? "−" : "+"}</span>
              </button>
              {openFaq === i && <div className="px-6 pb-4 text-sm text-stone-600 leading-relaxed">{item.a}</div>}
            </div>
          ))}
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-stone-950 text-stone-400 py-10 px-6">
        <div className="max-w-7xl mx-auto flex flex-wrap justify-between items-center gap-4 text-xs">
          <div><strong className="text-white text-sm tracking-wide">CARE HOSPITALS</strong> · Banjara Hills, Hyderabad · Clinical AI Management Platform</div>
          <div className="flex flex-wrap gap-2">
            <button onClick={() => onOpenLogin("patient1", "care123")} className="px-3 py-1.5 rounded-lg bg-stone-900 border border-stone-800 hover:border-stone-700 text-stone-200">Patient Portal</button>
            <button onClick={() => onOpenLogin("reception", "care123")} className="px-3 py-1.5 rounded-lg bg-stone-900 border border-stone-800 hover:border-stone-700 text-stone-200">Reception Desk</button>
            <button onClick={() => onOpenLogin("DOC-102", "1022")} className="px-3 py-1.5 rounded-lg bg-stone-900 border border-stone-800 hover:border-stone-700 text-stone-200">Physician Login</button>
            <button onClick={() => onOpenLogin("chairman", "care123")} className="px-3 py-1.5 rounded-lg bg-stone-900 border border-stone-800 hover:border-stone-700 text-stone-200">Chairman Office</button>
          </div>
        </div>
      </footer>

      {/* Floating Concierge & Voice Buttons */}
      <div className="fixed bottom-5 right-5 z-40 flex items-center gap-2.5">
        {!pubChatOpen && (
          <button onClick={() => setCallOpen(true)} className="px-4 py-3 rounded-full bg-stone-900 hover:bg-stone-800 text-white font-semibold text-xs shadow-2xl inline-flex items-center gap-2 transition">
            <Icon name="phone" className="w-4 h-4 text-care-200" /> Call +91-40-6165-6565
          </button>
        )}
        {pubChatOpen ? (
          <div className="w-80 sm:w-96 bg-white rounded-2xl shadow-2xl border border-stone-200 overflow-hidden flex flex-col h-[430px] animate-fadeUp">
            <div className="bg-care-800 text-white px-4 py-3.5 flex justify-between items-center">
              <div><strong className="block text-sm">Care Concierge</strong><span className="text-[11px] text-care-200">Fees · Physicians · Appointments</span></div>
              <button onClick={() => setPubChatOpen(false)} className="text-stone-300 hover:text-white"><Icon name="x" className="w-4 h-4" /></button>
            </div>
            <div className="flex-1 overflow-y-auto p-3.5 space-y-2.5 bg-[#fafaf9]">
              {pubMsgs.map((m, i) => (
                <div key={i} className={`max-w-[86%] px-3.5 py-2.5 rounded-2xl text-xs leading-relaxed ${m.from === "user" ? "ml-auto bg-care-700 text-white" : "bg-white border border-stone-200 text-stone-800"}`}>{m.text}</div>
              ))}
              {pubThinking && <TypingDots />}
            </div>
            <form onSubmit={(e) => { e.preventDefault(); sendPublicChat(pubInput); }} className="p-2.5 border-t border-stone-200 flex gap-2 bg-white">
              <input value={pubInput} onChange={(e) => setPubInput(e.target.value)} placeholder="Ask Care Concierge..." className="flex-1 px-3 py-2 rounded-xl border border-stone-200 text-xs outline-none focus:border-care-700" />
              <button className="px-3.5 py-2 rounded-xl bg-care-700 text-white text-xs font-semibold">Send</button>
            </form>
          </div>
        ) : (
          <button onClick={() => setPubChatOpen(true)} className="px-5 py-3 rounded-full bg-care-700 hover:bg-care-800 text-white font-semibold text-xs shadow-2xl inline-flex items-center gap-2 transition">
            <Icon name="chat" className="w-4 h-4" /> Ask Care AI
          </button>
        )}
      </div>

      {callOpen && <VoiceCallModal onClose={() => { window.speechSynthesis?.cancel(); setCallOpen(false); }} />}
    </div>
  );
}

function VoiceCallModal({ onClose }) {
  const [callId] = useState(() => "call-" + Math.random().toString(36).slice(2, 8));
  const [seconds, setSeconds] = useState(0);
  const [lang, setLang] = useState("English");
  const [listening, setListening] = useState(false);
  const [mutedVoice, setMutedVoice] = useState(false);
  const [textCmd, setTextCmd] = useState("");
  const [log, setLog] = useState([
    { who: "ai", text: "Hello. Welcome to Care Hospitals Customer Care on +91-40-6165-6565. I am your AI Voice Receptionist. How may I assist you today?" },
  ]);

  const speak = (text) => {
    if (mutedVoice || !window.speechSynthesis) return;
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.rate = 1.02;
    window.speechSynthesis.speak(u);
  };

  useEffect(() => {
    speak(log[0].text);
    const timer = setInterval(() => setSeconds((s) => s + 1), 1000);
    return () => { clearInterval(timer); window.speechSynthesis?.cancel(); };
  }, []);

  const sendSpokenText = async (speech) => {
    if (!speech.trim()) return;
    setLog((l) => [...l, { who: "caller", text: speech }]);
    setTextCmd("");
    const res = await fetch("/api/voice-call", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ call_id: callId, speech, language: lang }),
    });
    const out = await res.json();
    setLog((l) => [...l, { who: "ai", text: out.reply }]);
    speak(out.reply);
  };

  const startMic = () => {
    const SR = window.SpeechRecognition || window.webkitSpeechRecognition;
    if (!SR) {
      alert("Microphone speech recognition is supported in Chrome/Edge. You can also type below.");
      return;
    }
    const rec = new SR();
    rec.lang = lang.includes("Hindi") ? "hi-IN" : lang.includes("Telugu") ? "te-IN" : lang.includes("Tamil") ? "ta-IN" : lang.includes("Kannada") ? "kn-IN" : "en-IN";
    setListening(true);
    rec.onresult = (e) => { setListening(false); sendSpokenText(e.results[0][0].transcript); };
    rec.onerror = () => setListening(false);
    rec.onend = () => setListening(false);
    rec.start();
  };

  const mm = String(Math.floor(seconds / 60)).padStart(2, "0");
  const ss = String(seconds % 60).padStart(2, "0");

  return (
    <div className="fixed inset-0 z-50 bg-stone-950/75 backdrop-blur-md flex items-center justify-center p-4">
      <div className="bg-stone-900 text-white rounded-2xl shadow-2xl w-full max-w-md overflow-hidden border border-stone-700 animate-fadeUp">
        <div className="bg-care-800 p-5 text-center">
          <span className="inline-flex items-center gap-1.5 px-3 py-0.5 rounded-full bg-emerald-500/20 text-emerald-200 text-[11px] font-bold tracking-wider">
            <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" /> CONNECTED · {mm}:{ss}
          </span>
          <h3 className="text-lg font-bold mt-2">Care Hospitals Voice Desk</h3>
          <p className="text-xs text-care-200">+91-40-6165-6565 · Automated Customer Care</p>
          <div className="mt-3 flex justify-center gap-2">
            <select value={lang} onChange={(e) => setLang(e.target.value)} className="px-3 py-1 rounded-lg bg-stone-900/60 border border-white/20 text-xs text-white">
              <option value="English">English</option>
              <option value="Telugu (తెలుగు)">Telugu</option>
              <option value="Hindi (हिन्दी)">Hindi</option>
              <option value="Tamil (தமிழ்)">Tamil</option>
              <option value="Kannada (ಕನ್ನಡ)">Kannada</option>
            </select>
            <button onClick={() => setMutedVoice(!mutedVoice)} className="px-3 py-1 rounded-lg bg-stone-900/60 border border-white/20 text-xs">
              {mutedVoice ? "Voice Muted" : "Voice Active"}
            </button>
          </div>
        </div>

        <div className="h-64 overflow-y-auto p-4 space-y-2.5 bg-stone-950/70">
          {log.map((m, i) => (
            <div key={i} className={`max-w-[88%] px-3.5 py-2.5 rounded-2xl text-xs leading-relaxed ${m.who === "caller" ? "ml-auto bg-care-700 text-white" : "bg-stone-800 text-stone-100 border border-stone-700"}`}>
              <span className="block text-[10px] opacity-60 mb-0.5">{m.who === "caller" ? "Caller" : "Care AI"}</span>
              {m.text}
            </div>
          ))}
        </div>

        <div className="p-3 bg-stone-900 border-t border-stone-800 space-y-2.5">
          <div className="flex flex-wrap gap-1.5">
            {["Cardiology consultation fee?", "Is Dr. Priya on duty?", "Book General Checkup tomorrow 10 AM for Ravi, 9876543210"].map((q) => (
              <button key={q} onClick={() => sendSpokenText(q)} className="px-2.5 py-1 rounded-lg bg-stone-800 hover:bg-stone-700 text-[11px] text-care-200">{q}</button>
            ))}
          </div>
          <form onSubmit={(e) => { e.preventDefault(); sendSpokenText(textCmd); }} className="flex gap-2">
            <input value={textCmd} onChange={(e) => setTextCmd(e.target.value)} placeholder="Type or tap Speak..." className="flex-1 px-3 py-2 rounded-xl bg-stone-800 border border-stone-700 text-xs text-white outline-none" />
            <button type="submit" className="px-3 py-2 rounded-xl bg-care-700 text-xs font-semibold">Send</button>
          </form>
          <div className="flex justify-center gap-3 pt-1">
            <button onClick={startMic} className={`inline-flex items-center gap-2 px-5 py-2.5 rounded-xl text-xs font-bold transition ${listening ? "bg-amber-500 text-stone-950 animate-pulse" : "bg-emerald-600 hover:bg-emerald-500 text-white"}`}>
              <Icon name="mic" className="w-4 h-4" /> {listening ? "Listening..." : "Tap to Speak"}
            </button>
            <button onClick={onClose} className="px-5 py-2.5 rounded-xl bg-rose-600 hover:bg-rose-500 text-white text-xs font-bold">End Call</button>
          </div>
        </div>
      </div>
    </div>
  );
}

function HMSWorkspace({ user, data, lang, setLang, onRefresh, onLogout, onOpenPdf, notify }) {
  const [tab, setTab] = useState("overview");
  const [botOpen, setBotOpen] = useState(true);
  const [messages, setMessages] = useState([]);
  const [botInput, setBotInput] = useState("");
  const [thinking, setThinking] = useState(false);

  const [apptSearch, setApptSearch] = useState("");
  const [apptFilter, setApptFilter] = useState("All");
  const [reviewTarget, setReviewTarget] = useState(null);
  const [revSuggestion, setRevSuggestion] = useState("");
  const [revVisit, setRevVisit] = useState("No - Bedside Managed");
  const [revMeds, setRevMeds] = useState([{ name: "", dosage: "1 Tablet", frequency: "Twice daily after food", duration: "5 Days" }]);

  // Lab Dispensary Flexible Multi-Report Uploader (1, 2, 3 or more reports)
  const [labPatientUser, setLabPatientUser] = useState("patient1");
  const [labPatientName, setLabPatientName] = useState("Ravi Kumar");
  const [labBed, setLabBed] = useState("Bed 204 · Cardiac Ward");
  const [labDocId, setLabDocId] = useState("DOC-102");
  const [labAutoBill, setLabAutoBill] = useState(true);
  const [labBatch, setLabBatch] = useState([
    { category: "Blood Lab", test_name: "Complete Blood Count (CBC)", result_summary: "WBC 9,200 /uL; Hb 13.6 g/dL; Platelets 2.3 Lakh/uL", unit_price: 450, parameters: [{ param: "Hemoglobin (Hb)", val: "13.6", unit: "g/dL", ref: "13.0 - 17.0", flag: "NORMAL" }] },
  ]);

  const [bName, setBName] = useState("Ravi Kumar");
  const [bPhone, setBPhone] = useState("9876543210");
  const [bDept, setBDept] = useState("Cardiology");
  const [bDoc, setBDoc] = useState("Dr. Priya Nair");
  const [bMode, setBMode] = useState("UPI");
  const [bDisc, setBDisc] = useState(0);
  const [bItems, setBItems] = useState([
    { desc: "Cardiology Consultation", qty: 1, unit_price: 1200 },
    { desc: "ECG & Lab Diagnostics", qty: 1, unit_price: 850 },
  ]);

  const subtotal = bItems.reduce((s, i) => s + Number(i.qty || 0) * Number(i.unit_price || 0), 0);
  const gst = subtotal * 0.05;
  const grandTotal = Math.max(0, subtotal + gst - Number(bDisc || 0));

  useEffect(() => {
    const greet = {
      patient: `Hello ${user.full_name}. Ask me to book appointments, check invoices, or schedule a Phone Call Booking in 5 languages.`,
      reception: `Welcome ${user.full_name}. Ask me to review pending approvals, manage callbacks, or check physician duty.`,
      doctor: `Private Workspace (${user.doctor_id}). Ask about your surgical counts, OT schedule, or Chairman leave requests.`,
      chairman: `Welcome ${user.full_name}. Review clinical KPIs, department revenue, and physician leave requests.`,
    }[user.role];
    setMessages([{ from: "bot", text: greet }]);
  }, [user.username]);

  const navItems = {
    patient: [
      { id: "overview", label: "Overview", icon: "building" },
      { id: "reports", label: "Labs, X-Rays & Rx", icon: "flask" },
      { id: "book", label: "Book & Callback", icon: "calendar" },
      { id: "bills", label: "Invoices (PDF)", icon: "file" },
      { id: "doctors", label: "Physicians", icon: "stethoscope" },
    ],
    reception: [
      { id: "overview", label: "Reception Desk", icon: "building" },
      { id: "diagnostics", label: "Labs, X-Rays & Pharmacy", icon: "flask" },
      { id: "billing", label: "Bill Generator", icon: "file" },
      { id: "callbacks", label: "Phone Callbacks", icon: "phone" },
      { id: "doctors", label: "Physician Duty", icon: "stethoscope" },
    ],
    doctor: [
      { id: "overview", label: "Clinical Desk", icon: "stethoscope" },
      { id: "reports", label: "Labs, X-Rays & Rx", icon: "flask" },
      { id: "operations", label: "Surgeries & OT", icon: "activity" },
      { id: "leaves", label: "Leave Requests", icon: "calendar" },
    ],
    chairman: [
      { id: "overview", label: "Executive Overview", icon: "building" },
      { id: "leaves", label: "Leave Approvals", icon: "shield" },
      { id: "bills", label: "Revenue & Bills", icon: "file" },
      { id: "doctors", label: "Medical Team", icon: "stethoscope" },
    ],
    dispensary: [
      { id: "overview", label: "Rx & Medical Delivery", icon: "clipboard" },
      { id: "stock", label: "Stock Ledger & Placement", icon: "flask" },
      { id: "bills", label: "Sent to Billing", icon: "file" },
    ],
    lab: [
      { id: "overview", label: "Lab & X-Ray Dispatch", icon: "flask" },
      { id: "bills", label: "Lab Billing", icon: "file" },
    ],
  }[user.role];

  const sendBot = async (text) => {
    if (!text.trim()) return;
    setMessages((m) => [...m, { from: "user", text }]);
    setBotInput("");
    setThinking(true);
    const res = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username: user.username, message: text, language: lang }),
    });
    const out = await res.json();
    setThinking(false);
    setMessages((m) => [...m, { from: "bot", text: out.reply }]);
    onRefresh();
  };

  const apiPost = async (url, body, msg) => {
    await fetch(url, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify(body) });
    notify(msg);
    onRefresh();
  };

  const startBillFromAppt = (a) => {
    const fee = SPECIALTIES.find((s) => s.id === a.department)?.fee || 500;
    setBName(a.patient_name);
    setBPhone(a.phone);
    setBDept(a.department);
    setBDoc(a.doctor_name || "Dr. Kavitha Rao");
    setBItems([{ desc: `${a.department} Consultation (${a.doctor_name || "OPD"})`, qty: 1, unit_price: fee }]);
    setTab("billing");
    notify(`Pre-filled invoice for ${a.patient_name}`);
  };

  if (!data) return <div className="p-10 text-center text-stone-500 text-sm">Loading Care Hospitals Workspace...</div>;

  const filteredAppts = data.appointments.filter((a) => {
    const matchStatus = apptFilter === "All" || a.status === apptFilter;
    const matchText = !apptSearch.trim() || a.patient_name.toLowerCase().includes(apptSearch.toLowerCase()) || a.booking_id.toLowerCase().includes(apptSearch.toLowerCase()) || a.phone.includes(apptSearch);
    return matchStatus && matchText;
  });

  const deptRevenue = {};
  (data.bills || []).forEach((b) => {
    deptRevenue[b.department] = (deptRevenue[b.department] || 0) + Number(b.total_amount || 0);
  });
  const maxRev = Math.max(1, ...Object.values(deptRevenue));

  return (
    <div className="flex min-h-screen bg-[#fafaf9]">
      <aside className="w-60 bg-stone-950 text-stone-300 flex flex-col p-4 shrink-0">
        <div className="flex items-center gap-2.5 pb-4 border-b border-stone-800">
          <div className="w-9 h-9 rounded-lg bg-care-700 text-white grid place-items-center font-serif text-2xl">+</div>
          <div>
            <strong className="block text-white text-sm tracking-wide">CARE HOSPITALS</strong>
            <span className="text-[10px] text-care-200 uppercase tracking-[0.16em]">{user.role} Portal</span>
          </div>
        </div>
        <nav className="flex-1 mt-4 space-y-1">
          {navItems.map((n) => (
            <button key={n.id} onClick={() => setTab(n.id)} className={`w-full flex items-center gap-2.5 text-left px-3 py-2.5 rounded-lg text-xs font-semibold transition ${tab === n.id ? "bg-care-700 text-white" : "text-stone-400 hover:bg-stone-900 hover:text-stone-100"}`}>
              <Icon name={n.icon} className="w-4 h-4" />
              <span>{n.label}</span>
            </button>
          ))}
        </nav>
        <div className="pt-4 border-t border-stone-800 space-y-3">
          <div><strong className="block text-xs text-white">{user.full_name}</strong><span className="text-[11px] text-stone-500">{user.username}</span></div>
          <button onClick={onLogout} className="w-full py-2 rounded-lg border border-stone-800 text-xs font-semibold text-stone-300 hover:bg-stone-900">Return to Website</button>
        </div>
      </aside>

      <main className="flex-1 min-w-0 flex flex-col">
        <header className="bg-white border-b border-stone-200 px-6 py-3.5 flex items-center justify-between">
          <div>
            <h2 className="text-base font-bold text-stone-900 capitalize">{tab}</h2>
            <p className="text-xs text-stone-500">
              {user.mrn ? `${user.mrn} · ${user.age_gender} · Blood Group ${user.blood_group}` : "Care Hospitals Management System"}
            </p>
          </div>
          <div className="flex items-center gap-2.5">
            {user.role === "doctor" && (
              <select
                onChange={(e) => apiPost(`/api/doctors/${user.doctor_id}/status`, { status: e.target.value }, `Status updated to ${e.target.value}`)}
                defaultValue={data.doctors.find((d) => d.doctor_id === user.doctor_id)?.status || "On Duty"}
                className="px-3 py-1.5 rounded-lg border border-stone-200 bg-care-50 text-care-800 text-xs font-bold"
              >
                <option value="On Duty">On Duty</option>
                <option value="In Surgery">In Surgery</option>
                <option value="On Leave">On Leave</option>
              </select>
            )}
            <select value={lang} onChange={(e) => setLang(e.target.value)} className="px-3 py-1.5 rounded-lg border border-stone-200 text-xs font-semibold bg-white">
              <option value="English">English</option>
              <option value="Telugu (తెలుగు)">Telugu</option>
              <option value="Hindi (हिन्दी)">Hindi</option>
              <option value="Tamil (தமிழ்)">Tamil</option>
              <option value="Kannada (ಕನ್ನಡ)">Kannada</option>
            </select>
            <button onClick={() => setBotOpen(!botOpen)} className="inline-flex items-center gap-1.5 px-3.5 py-1.5 rounded-lg bg-care-700 text-white text-xs font-semibold hover:bg-care-800">
              <Icon name="chat" className="w-3.5 h-3.5" /> {botOpen ? "Hide Assistant" : "Open Assistant"}
            </button>
          </div>
        </header>

        <div className="p-6 space-y-6">
          <div className="grid grid-cols-2 lg:grid-cols-4 gap-4">
            {user.role === "patient" && (<><KPI label="Appointments" val={data.appointments.length} /><KPI label="Invoices" val={data.bills.length} /><KPI label="Balance Due" val={`₹${data.bills.filter((b) => b.status !== "Paid").reduce((s, b) => s + b.total_amount, 0).toFixed(0)}`} /><KPI label="Callbacks" val={data.callbacks.length} /></>)}
            {user.role === "reception" && (<><KPI label="Pending Approvals" val={data.appointments.filter((a) => a.status === "Pending Approval").length} /><KPI label="Total Appointments" val={data.appointments.length} /><KPI label="Open Callbacks" val={data.callbacks.filter((c) => c.status === "Open").length} /><KPI label="Collected Revenue" val={`₹${data.bills.filter((b) => b.status === "Paid").reduce((s, b) => s + b.total_amount, 0).toLocaleString()}`} /></>)}
            {user.role === "doctor" && (<><KPI label="Total Operations" val={data.operations.length} /><KPI label="Scheduled / In-OT" val={data.operations.filter((o) => o.status !== "Completed").length} /><KPI label="Completed Surgeries" val={data.operations.filter((o) => o.status === "Completed").length} /><KPI label="OPD Queue" val={data.appointments.length} /></>)}
            {user.role === "chairman" && (<><KPI label="Total Billing" val={`₹${data.bills.reduce((s, b) => s + b.total_amount, 0).toLocaleString()}`} /><KPI label="Pending Leaves" val={data.leave_requests.filter((l) => l.status === "Pending Chairman").length} /><KPI label="Total Surgeries" val={data.operations.length} /><KPI label="Physicians On Duty" val={data.doctors.filter((d) => d.status === "On Duty").length} /></>)}
            {user.role === "dispensary" && (<><KPI label="Doctor Prescriptions" val={(data.prescriptions || []).length} /><KPI label="Stock Items" val={(data.medicine_stock || []).length} /><KPI label="Low Stock Alerts" val={(data.medicine_stock || []).filter((m) => m.stock_qty < 50).length} /><KPI label="Billed Rx" val={(data.prescriptions || []).filter((r) => r.billed_id).length} /></>)}
            {user.role === "lab" && (<><KPI label="Total Reports" val={(data.diagnostic_reports || []).length} /><KPI label="Awaiting Doctor" val={(data.diagnostic_reports || []).filter((r) => r.status !== "Reviewed by Doctor").length} /><KPI label="Reviewed Reports" val={(data.diagnostic_reports || []).filter((r) => r.status === "Reviewed by Doctor").length} /><KPI label="Lab Invoices" val={(data.bills || []).filter((b) => b.department.includes("Lab") || b.department.includes("Diag")).length} /></>)}
          </div>

          {user.role === "chairman" && tab === "overview" && Object.keys(deptRevenue).length > 0 && (
            <div className="bg-white rounded-2xl border border-stone-200 p-5">
              <h3 className="font-bold text-stone-900 text-sm mb-4">Department Revenue Breakdown</h3>
              <div className="space-y-3">
                {Object.entries(deptRevenue).map(([dept, amt]) => (
                  <div key={dept} className="space-y-1">
                    <div className="flex justify-between text-xs font-semibold"><span>{dept}</span><span className="text-care-700">₹{amt.toLocaleString()}</span></div>
                    <div className="w-full h-2 rounded-full bg-stone-100 overflow-hidden"><div className="h-full bg-care-700 rounded-full" style={{ width: `${Math.round((amt / maxRev) * 100)}%` }} /></div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {(tab === "overview" && (user.role === "patient" || user.role === "reception" || user.role === "doctor")) && (
            <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
              <div className="flex flex-wrap items-center justify-between gap-3">
                <h3 className="font-bold text-stone-900 text-sm">{user.role === "doctor" ? "Assigned OPD Queue" : "Appointments"}</h3>
                {user.role === "reception" && (
                  <div className="flex flex-wrap gap-2 items-center">
                    <input value={apptSearch} onChange={(e) => setApptSearch(e.target.value)} placeholder="Search patient / ID / phone..." className="px-3 py-1.5 rounded-lg border border-stone-200 text-xs outline-none focus:border-care-700" />
                    {["All", "Pending Approval", "Confirmed", "Checked-In"].map((f) => (
                      <button key={f} onClick={() => setApptFilter(f)} className={`px-2.5 py-1 rounded-lg text-[11px] font-semibold ${apptFilter === f ? "bg-care-700 text-white" : "bg-stone-100 text-stone-600"}`}>{f}</button>
                    ))}
                  </div>
                )}
              </div>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead><tr className="text-left text-[11px] uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">ID</th><th>Patient</th><th>Department / Physician</th><th>Slot</th><th>Status</th><th>Action</th></tr></thead>
                  <tbody>
                    {filteredAppts.map((a) => (
                      <tr key={a.booking_id} className="border-b border-stone-100 hover:bg-stone-50">
                        <td className="py-3 font-bold text-xs">{a.booking_id}</td>
                        <td>{a.patient_name}<div className="text-xs text-stone-400">{a.phone}</div></td>
                        <td className="capitalize text-xs">{a.department} · {a.doctor_name}</td>
                        <td className="text-xs">{a.preferred_day} {a.preferred_time}</td>
                        <td><span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(a.status)}`}>{a.status}</span></td>
                        <td className="py-2 flex flex-wrap gap-1.5">
                          {user.role === "reception" && a.status === "Pending Approval" ? (
                            <><button onClick={() => apiPost(`/api/appointments/${a.booking_id}/status`, { status: "Confirmed" }, "Approved")} className="px-2.5 py-1 rounded-lg bg-emerald-700 text-white text-xs font-semibold">Approve</button><button onClick={() => apiPost(`/api/appointments/${a.booking_id}/status`, { status: "Declined" }, "Declined")} className="px-2.5 py-1 rounded-lg bg-rose-700 text-white text-xs font-semibold">Decline</button></>
                          ) : (
                            <>
                              <button onClick={() => onOpenPdf(`/api/appointments/${a.booking_id}/slip.pdf`, `Appointment Slip ${a.booking_id}`)} className="px-2.5 py-1 rounded-lg border border-stone-200 text-xs font-semibold hover:bg-stone-50">Slip PDF</button>
                              {user.role === "reception" && <button onClick={() => startBillFromAppt(a)} className="px-2.5 py-1 rounded-lg bg-care-50 text-care-800 border border-care-200 text-xs font-bold hover:bg-care-100">Bill Patient</button>}
                            </>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {user.role === "patient" && tab === "book" && (
            <div className="grid md:grid-cols-2 gap-6">
              <form onSubmit={(e) => { e.preventDefault(); apiPost("/api/appointments", { patient_username: user.username, patient_name: user.full_name, department: e.target.dept.value, preferred_day: e.target.day.value, preferred_time: e.target.time.value, phone: user.phone || "9876543210", language: lang }, "Appointment submitted"); setTab("overview"); }} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
                <h3 className="font-bold text-stone-900 text-sm">Book OPD Appointment</h3>
                <select name="dept" className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm">{SPECIALTIES.map((s) => <option key={s.id} value={s.id}>{s.name} (₹{s.fee})</option>)}</select>
                <input name="day" type="date" required className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <input name="time" defaultValue="11:00 AM" required className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <button className="w-full py-2.5 rounded-xl bg-care-700 text-white text-xs font-bold">Submit Request</button>
              </form>
              <form onSubmit={(e) => { e.preventDefault(); apiPost("/api/callbacks", { patient_username: user.username, caller_name: user.full_name, phone: user.phone || "9876543210", preferred_time: e.target.ctime.value, reason: e.target.creason.value, language: lang }, "Callback scheduled"); setTab("overview"); }} className="bg-white rounded-2xl border border-stone-200 p-5 space-y-3">
                <h3 className="font-bold text-stone-900 text-sm">Request Customer Care Callback</h3>
                <input name="ctime" placeholder="Preferred Callback Time (e.g. Today 5 PM)" required className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <input name="creason" placeholder="Reason or Inquiry" required className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <button className="w-full py-2.5 rounded-xl bg-stone-900 text-white text-xs font-bold">Schedule Callback</button>
              </form>
            </div>
          )}

          {user.role === "reception" && tab === "billing" && (
            <div className="bg-white rounded-2xl border border-stone-200 p-6 space-y-4">
              <h3 className="font-bold text-stone-900 text-base">Generate Itemized Tax Invoice (PDF)</h3>
              <div className="grid sm:grid-cols-3 gap-3">
                <input value={bName} onChange={(e) => setBName(e.target.value)} placeholder="Patient Name" className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <input value={bPhone} onChange={(e) => setBPhone(e.target.value)} placeholder="Phone" className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <input value={bDept} onChange={(e) => setBDept(e.target.value)} placeholder="Department" className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <input value={bDoc} onChange={(e) => setBDoc(e.target.value)} placeholder="Physician Name" className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <select value={bMode} onChange={(e) => setBMode(e.target.value)} className="px-3 py-2 rounded-xl border border-stone-200 text-sm"><option>UPI</option><option>Card</option><option>Cash</option><option>Insurance</option></select>
                <input type="number" value={bDisc} onChange={(e) => setBDisc(e.target.value)} placeholder="Discount (INR)" className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
              </div>
              <div className="space-y-2">
                {bItems.map((it, idx) => (
                  <div key={idx} className="grid grid-cols-12 gap-2">
                    <input value={it.desc} onChange={(e) => { const c = [...bItems]; c[idx].desc = e.target.value; setBItems(c); }} className="col-span-7 px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                    <input type="number" value={it.qty} onChange={(e) => { const c = [...bItems]; c[idx].qty = e.target.value; setBItems(c); }} className="col-span-2 px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                    <input type="number" value={it.unit_price} onChange={(e) => { const c = [...bItems]; c[idx].unit_price = e.target.value; setBItems(c); }} className="col-span-3 px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                  </div>
                ))}
              </div>
              <div className="flex flex-wrap items-center justify-between gap-4 pt-3 border-t border-stone-100">
                <button type="button" onClick={() => setBItems([...bItems, { desc: "", qty: 1, unit_price: 0 }])} className="px-3.5 py-2 rounded-xl border border-stone-200 text-xs font-semibold">+ Add Line Item</button>
                <div className="text-right text-sm"><span className="text-stone-500 mr-4">Subtotal: ₹{subtotal.toFixed(2)} · GST (5%): ₹{gst.toFixed(2)}</span><strong className="text-lg text-care-700">Grand Total: ₹{grandTotal.toFixed(2)}</strong></div>
                <button onClick={async () => { const res = await fetch("/api/bills", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ patient_name: bName, phone: bPhone, department: bDept, doctor_name: bDoc, items: bItems, discount: Number(bDisc || 0), payment_method: bMode, status: "Paid" }) }); const bill = await res.json(); notify(`Invoice ${bill.bill_id} created`); await onRefresh(); onOpenPdf(`/api/bills/${bill.bill_id}/pdf?inline=true`, `Invoice ${bill.bill_id}`, `/api/bills/${bill.bill_id}/pdf`); }} className="px-5 py-2.5 rounded-xl bg-care-700 hover:bg-care-800 text-white text-xs font-bold">Generate Bill &amp; Preview PDF</button>
              </div>
            </div>
          )}

          {((tab === "bills" || tab === "billing") || (user.role === "patient" && tab === "overview")) && (
            <div className="bg-white rounded-2xl border border-stone-200 p-5">
              <h3 className="font-bold text-stone-900 text-sm mb-3">Hospital Invoices &amp; PDFs</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-sm">
                  <thead><tr className="text-left text-[11px] uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">Invoice</th><th>Patient</th><th>Department</th><th>Total</th><th>Mode</th><th>Status</th><th>PDF</th></tr></thead>
                  <tbody>
                    {data.bills.map((b) => (
                      <tr key={b.bill_id} className="border-b border-stone-100">
                        <td className="py-3 font-bold text-xs">{b.bill_id}</td><td>{b.patient_name}</td><td className="text-xs">{b.department} · {b.doctor_name}</td><td className="font-bold">₹{Number(b.total_amount).toLocaleString()}</td><td className="text-xs">{b.payment_method}</td>
                        <td><span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(b.status)}`}>{b.status}</span></td>
                        <td className="py-2 flex gap-1.5">
                          <button onClick={() => onOpenPdf(`/api/bills/${b.bill_id}/pdf?inline=true`, `Invoice ${b.bill_id}`, `/api/bills/${b.bill_id}/pdf`)} className="px-3 py-1 rounded-lg bg-care-700 text-white text-xs font-semibold">View PDF</button>
                          {user.role === "reception" && b.status !== "Paid" && <button onClick={() => apiPost(`/api/bills/${b.bill_id}/pay`, {}, `Marked ${b.bill_id} Paid`)} className="px-2.5 py-1 rounded-lg bg-emerald-700 text-white text-xs font-semibold">Mark Paid</button>}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {(user.role === "doctor" && (tab === "overview" || tab === "operations")) && (
            <div className="space-y-5">
              {tab === "operations" && (
                <form onSubmit={(e) => { e.preventDefault(); apiPost("/api/operations", { doctor_id: user.doctor_id, patient_name: e.target.pname.value, procedure_name: e.target.proc.value, scheduled_date: e.target.sdate.value, scheduled_time: e.target.stime.value, ot_room: e.target.ot.value }, "Surgery scheduled"); e.target.reset(); }} className="bg-white rounded-2xl border border-stone-200 p-5 grid sm:grid-cols-3 gap-3">
                  <h3 className="sm:col-span-3 font-bold text-stone-900 text-sm">Schedule New Surgery / Operation</h3>
                  <input name="pname" placeholder="Patient Name" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                  <input name="proc" placeholder="Procedure (e.g. Stent Placement)" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                  <input name="sdate" type="date" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                  <input name="stime" defaultValue="10:30 AM" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                  <select name="ot" className="px-3 py-2 rounded-xl border border-stone-200 text-sm"><option>OT-1</option><option>OT-2</option><option>OT-3</option></select>
                  <button className="py-2 rounded-xl bg-care-700 text-white text-xs font-bold">Schedule OT</button>
                </form>
              )}
              <div className="bg-white rounded-2xl border border-stone-200 p-5">
                <h3 className="font-bold text-stone-900 text-sm mb-3">My Operations &amp; OT Schedule ({user.doctor_id})</h3>
                <table className="w-full text-sm">
                  <thead><tr className="text-left text-[11px] uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">OP ID</th><th>Patient</th><th>Procedure</th><th>Date &amp; Time</th><th>OT</th><th>Status</th><th>Action</th></tr></thead>
                  <tbody>
                    {data.operations.map((o) => (
                      <tr key={o.op_id} className="border-b border-stone-100">
                        <td className="py-3 font-bold text-xs">{o.op_id}</td><td>{o.patient_name}</td><td>{o.procedure_name}</td><td className="text-xs">{o.scheduled_date} {o.scheduled_time}</td><td className="text-xs">{o.ot_room}</td>
                        <td><span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(o.status)}`}>{o.status}</span></td>
                        <td>{o.status !== "Completed" && <button onClick={() => apiPost(`/api/operations/${o.op_id}/status`, { status: "Completed" }, "Operation marked Completed")} className="px-2.5 py-1 rounded-lg bg-emerald-700 text-white text-xs font-semibold">Complete</button>}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {user.role === "doctor" && tab === "leaves" && (
            <form onSubmit={(e) => { e.preventDefault(); apiPost("/api/leaves", { doctor_id: user.doctor_id, doctor_name: user.full_name, start_date: e.target.s.value, end_date: e.target.e.value, cover_doctor: e.target.c.value, reason: e.target.r.value }, "Leave request sent to Chairman"); }} className="bg-white rounded-2xl border border-stone-200 p-5 grid sm:grid-cols-2 gap-3">
              <h3 className="sm:col-span-2 font-bold text-stone-900 text-sm">Request Leave Permission from Chairman</h3>
              <input name="s" type="date" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
              <input name="e" type="date" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
              <input name="c" defaultValue="Dr. Kavitha Rao" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
              <input name="r" placeholder="Reason" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
              <button className="sm:col-span-2 py-2.5 rounded-xl bg-care-700 text-white text-xs font-bold">Submit Leave to Chairman</button>
            </form>
          )}

          {((user.role === "chairman" && (tab === "overview" || tab === "leaves")) || (user.role === "doctor" && tab === "leaves")) && (
            <div className="bg-white rounded-2xl border border-stone-200 p-5">
              <h3 className="font-bold text-stone-900 text-sm mb-3">Physician Leave Requests</h3>
              <table className="w-full text-sm">
                <thead><tr className="text-left text-[11px] uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">ID</th><th>Physician</th><th>Dates</th><th>Cover</th><th>Reason</th><th>Status</th>{user.role === "chairman" && <th>Decision</th>}</tr></thead>
                <tbody>
                  {data.leave_requests.map((l) => (
                    <tr key={l.leave_id} className="border-b border-stone-100">
                      <td className="py-3 font-bold text-xs">{l.leave_id}</td><td>{l.doctor_name}</td><td className="text-xs">{l.start_date} → {l.end_date}</td><td>{l.cover_doctor}</td><td>{l.reason}</td>
                      <td><span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(l.status)}`}>{l.status}</span></td>
                      {user.role === "chairman" && (
                        <td className="py-2 flex gap-1.5">
                          {l.status === "Pending Chairman" && (<><button onClick={() => apiPost(`/api/leaves/${l.leave_id}/decide`, { status: "Approved" }, "Leave Approved")} className="px-2.5 py-1 rounded-lg bg-emerald-700 text-white text-xs font-semibold">Approve</button><button onClick={() => apiPost(`/api/leaves/${l.leave_id}/decide`, { status: "Declined" }, "Leave Declined")} className="px-2.5 py-1 rounded-lg bg-rose-700 text-white text-xs font-semibold">Decline</button></>)}
                        </td>
                      )}
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {tab === "callbacks" && (
            <div className="bg-white rounded-2xl border border-stone-200 p-5">
              <h3 className="font-bold text-stone-900 text-sm mb-3">Customer Care Phone Call Bookings</h3>
              <table className="w-full text-sm">
                <thead><tr className="text-left text-[11px] uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">Ticket</th><th>Caller</th><th>Phone</th><th>Window</th><th>Reason</th><th>Status</th><th>Action</th></tr></thead>
                <tbody>
                  {data.callbacks.map((c) => (
                    <tr key={c.ticket_id} className="border-b border-stone-100">
                      <td className="py-3 font-bold text-xs">{c.ticket_id}</td><td>{c.caller_name}</td><td>{c.phone}</td><td className="text-xs">{c.preferred_time}</td><td>{c.reason}</td>
                      <td><span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(c.status)}`}>{c.status}</span></td>
                      <td>{c.status === "Open" && <button onClick={() => apiPost(`/api/callbacks/${c.ticket_id}/complete`, {}, "Callback completed")} className="px-2.5 py-1 rounded-lg bg-emerald-700 text-white text-xs font-semibold">Complete</button>}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {tab === "doctors" && (
            <div className="bg-white rounded-2xl border border-stone-200 p-5">
              <h3 className="font-bold text-stone-900 text-sm mb-3">Care Hospitals Physicians Directory</h3>
              <table className="w-full text-sm">
                <thead><tr className="text-left text-[11px] uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">ID</th><th>Physician</th><th>Department</th><th>Timings &amp; Room</th><th>Fee</th><th>Status</th></tr></thead>
                <tbody>
                  {data.doctors.map((d) => (
                    <tr key={d.doctor_id} className="border-b border-stone-100">
                      <td className="py-3 font-bold text-xs">{d.doctor_id}</td><td>{d.name}<div className="text-xs text-stone-400">{d.qualification}</div></td><td className="capitalize">{d.department}</td><td className="text-xs">{d.days} · {d.timings} ({d.room})</td><td>₹{d.fee}</td>
                      <td><span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(d.status)}`}>{d.status}</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}

          {/* LABS, X-RAYS & DIRECT E-PRESCRIPTION (PATIENT & DOCTOR) */}
          {tab === "reports" && (
            <div className="space-y-6">
              {user.role === "doctor" && reviewTarget && (
                <div className="bg-white rounded-2xl border-2 border-care-700 p-6 space-y-4 shadow-lg animate-fadeUp">
                  <div className="flex justify-between items-center">
                    <div>
                      <span className="text-[11px] font-bold uppercase tracking-wider text-care-700">Direct Bedside Review &amp; E-Prescription</span>
                      <h3 className="font-bold text-stone-900 text-base">{reviewTarget.report_id} · {reviewTarget.patient_name} ({reviewTarget.bed_ward})</h3>
                    </div>
                    <button onClick={() => setReviewTarget(null)} className="text-xs font-semibold text-stone-500 hover:text-stone-900">Cancel</button>
                  </div>
                  <div className="p-3.5 rounded-xl bg-[#fafaf9] border border-stone-200 text-xs text-stone-700">
                    <strong>{reviewTarget.test_name}:</strong> {reviewTarget.result_summary}
                  </div>
                  <div className="grid sm:grid-cols-2 gap-3">
                    <div>
                      <label className="block text-xs font-semibold text-stone-700 mb-1">Bedside / Clinical Suggestion</label>
                      <input value={revSuggestion} onChange={(e) => setRevSuggestion(e.target.value)} placeholder="e.g. Stay in Bed 204; no need to visit OPD. Take prescribed medicine." className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                    </div>
                    <div>
                      <label className="block text-xs font-semibold text-stone-700 mb-1">Does Patient Need to Visit Doctor?</label>
                      <select value={revVisit} onChange={(e) => setRevVisit(e.target.value)} className="w-full px-3 py-2 rounded-xl border border-stone-200 text-sm">
                        <option value="No - Bedside Managed">No - Bedside / Home Managed (No Roaming)</option>
                        <option value="Yes - Visit Doctor Desk">Yes - Visit Doctor Consultation Room</option>
                      </select>
                    </div>
                  </div>
                  <div className="space-y-2">
                    <div className="flex justify-between items-center">
                      <label className="text-xs font-semibold text-stone-700">Prescribe Medicines (Sent Directly to Care Pharmacy &amp; Patient)</label>
                      <button type="button" onClick={() => setRevMeds([...revMeds, { name: "", dosage: "1 Tablet", frequency: "Once daily", duration: "5 Days" }])} className="text-xs font-bold text-care-700">+ Add Medicine</button>
                    </div>
                    {revMeds.map((m, idx) => (
                      <div key={idx} className="grid grid-cols-12 gap-2">
                        <input value={m.name} onChange={(e) => { const c = [...revMeds]; c[idx].name = e.target.value; setRevMeds(c); }} placeholder="Medicine Name (e.g. Paracetamol 500mg)" className="col-span-4 px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                        <input value={m.dosage} onChange={(e) => { const c = [...revMeds]; c[idx].dosage = e.target.value; setRevMeds(c); }} placeholder="Dosage" className="col-span-2 px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                        <input value={m.frequency} onChange={(e) => { const c = [...revMeds]; c[idx].frequency = e.target.value; setRevMeds(c); }} placeholder="Frequency" className="col-span-4 px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                        <input value={m.duration} onChange={(e) => { const c = [...revMeds]; c[idx].duration = e.target.value; setRevMeds(c); }} placeholder="Days" className="col-span-2 px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                      </div>
                    ))}
                  </div>
                  <button
                    onClick={async () => {
                      const meds = revMeds.filter((m) => m.name.trim());
                      await apiPost(`/api/reports/${reviewTarget.report_id}/review`, {
                        doctor_suggestion: revSuggestion || "Reviewed; follow prescribed regimen.",
                        visit_required: revVisit,
                        advice: revSuggestion,
                        medicines: meds,
                      }, `Suggestion & Prescription sent for ${reviewTarget.patient_name}`);
                      setReviewTarget(null);
                    }}
                    className="px-5 py-2.5 rounded-xl bg-care-700 hover:bg-care-800 text-white text-xs font-bold"
                  >
                    Send Bedside Suggestion &amp; E-Prescription
                  </button>
                </div>
              )}

              <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
                <h3 className="font-bold text-stone-900 text-sm">Connected Lab, X-Ray &amp; Diagnostic Reports</h3>
                <div className="space-y-3">
                  {(data.diagnostic_reports || []).map((r) => (
                    <div key={r.report_id} className="p-4 rounded-xl border border-stone-200 bg-[#fafaf9] flex flex-col md:flex-row md:items-center justify-between gap-4">
                      <div className="space-y-1">
                        <div className="flex flex-wrap items-center gap-2">
                          <span className="font-bold text-xs text-stone-900">{r.report_id}</span>
                          <span className="px-2 py-0.5 rounded-md bg-stone-200 text-stone-700 text-[11px] font-semibold">{r.category}</span>
                          <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(r.status === "Reviewed by Doctor" ? "Confirmed" : "Pending")}`}>{r.status}</span>
                          <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${r.visit_required.startsWith("No") ? "bg-emerald-50 text-emerald-800 border border-emerald-200" : r.visit_required.startsWith("Yes") ? "bg-rose-50 text-rose-800 border border-rose-200" : "bg-stone-100 text-stone-600"}`}>
                            Visit: {r.visit_required}
                          </span>
                        </div>
                        <p className="text-sm font-bold text-stone-900">{r.test_name} — <span className="font-normal text-stone-600">{r.patient_name} ({r.bed_ward})</span></p>
                        <p className="text-xs text-stone-600"><strong>Findings:</strong> {r.result_summary}</p>
                        {(r.parameters || []).length > 0 && (
                          <div className="mt-2 overflow-x-auto bg-white rounded-lg border border-stone-200">
                            <table className="w-full text-[11px]">
                              <thead><tr className="bg-stone-100 text-stone-500 uppercase"><th className="px-2.5 py-1.5 text-left">Parameter</th><th className="px-2.5 py-1.5 text-left">Observed</th><th className="px-2.5 py-1.5 text-left">Ref Range</th><th className="px-2.5 py-1.5 text-left">Flag</th></tr></thead>
                              <tbody>
                                {r.parameters.map((p, pi) => (
                                  <tr key={pi} className="border-t border-stone-100">
                                    <td className="px-2.5 py-1 font-medium">{p.param}</td>
                                    <td className="px-2.5 py-1 font-bold">{p.val} {p.unit}</td>
                                    <td className="px-2.5 py-1 text-stone-500">{p.ref}</td>
                                    <td className={`px-2.5 py-1 font-bold ${p.flag === "NORMAL" ? "text-emerald-700" : "text-rose-700"}`}>{p.flag}</td>
                                  </tr>
                                ))}
                              </tbody>
                            </table>
                          </div>
                        )}
                        {r.doctor_suggestion && <p className="text-xs text-care-800 bg-care-50 px-3 py-1.5 rounded-lg border border-care-200 mt-1"><strong>{r.doctor_name} Suggestion:</strong> {r.doctor_suggestion}</p>}
                      </div>
                      <div className="flex flex-wrap gap-2 shrink-0">
                        <button onClick={() => onOpenPdf(`/api/reports/${r.report_id}/pdf?inline=true`, `Report & Rx ${r.report_id}`, `/api/reports/${r.report_id}/pdf`)} className="px-3 py-1.5 rounded-lg border border-stone-300 bg-white text-xs font-semibold hover:bg-stone-50">Report &amp; Rx PDF</button>
                        {user.role === "doctor" && (
                          <button onClick={() => { setReviewTarget(r); setRevSuggestion(r.doctor_suggestion || ""); }} className="px-3 py-1.5 rounded-lg bg-care-700 text-white text-xs font-semibold hover:bg-care-800">
                            {r.status === "Reviewed by Doctor" ? "Update Rx" : "Review & Prescribe"}
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                </div>
              </div>

              <div className="bg-white rounded-2xl border border-stone-200 p-5">
                <h3 className="font-bold text-stone-900 text-sm mb-3">Direct E-Prescriptions &amp; Bedside Pharmacy Delivery</h3>
                <div className="space-y-3">
                  {(data.prescriptions || []).map((rx) => (
                    <div key={rx.rx_id} className="p-4 rounded-xl border border-stone-200 flex flex-col gap-2">
                      <div className="flex justify-between items-center">
                        <span className="text-xs font-bold">{rx.rx_id} · Report {rx.report_id} · {rx.doctor_name}</span>
                        <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(rx.pharmacy_status === "Dispensed to Bed" ? "Confirmed" : "Pending")}`}>{rx.pharmacy_status}</span>
                      </div>
                      <div className="grid sm:grid-cols-2 gap-2">
                        {(rx.medicines || []).map((m, i) => (
                          <div key={i} className="text-xs bg-[#fafaf9] px-3 py-2 rounded-lg border border-stone-200">
                            <strong>{m.name}</strong> — {m.dosage} · {m.frequency} ({m.duration})
                          </div>
                        ))}
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          )}

          {/* RECEPTION / LAB TECH & CARE PHARMACY DESK */}
          {user.role === "reception" && tab === "diagnostics" && (
            <div className="space-y-6">
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  apiPost("/api/reports", {
                    patient_username: e.target.puser.value,
                    patient_name: e.target.pname.value,
                    bed_ward: e.target.bed.value,
                    doctor_id: e.target.docid.value,
                    category: e.target.cat.value,
                    test_name: e.target.tname.value,
                    result_summary: e.target.res.value,
                    collection_mode: e.target.cmode.value,
                  }, "Diagnostic report sent directly to Physician");
                  e.target.reset();
                }}
                className="bg-white rounded-2xl border border-stone-200 p-6 grid sm:grid-cols-3 gap-3"
              >
                <h3 className="sm:col-span-3 font-bold text-stone-900 text-base">Send Bedside Lab / X-Ray Report Directly to Doctor</h3>
                <select name="puser" className="px-3 py-2 rounded-xl border border-stone-200 text-sm">
                  <option value="patient1">patient1 (Ravi Kumar)</option>
                  <option value="patient2">patient2 (Sravani Devi)</option>
                </select>
                <input name="pname" defaultValue="Ravi Kumar" placeholder="Patient Name" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <input name="bed" defaultValue="Bed 204 · Cardiac Ward" placeholder="Bed / Ward / Home" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <select name="docid" className="px-3 py-2 rounded-xl border border-stone-200 text-sm">
                  {data.doctors.map((d) => <option key={d.doctor_id} value={d.doctor_id}>{d.name} ({d.department})</option>)}
                </select>
                <select name="cat" className="px-3 py-2 rounded-xl border border-stone-200 text-sm">
                  <option>Blood Lab</option><option>X-Ray / Radiology</option><option>ECG / Echo</option><option>MRI / CT</option>
                </select>
                <input name="cmode" defaultValue="Bedside Sample Collection" placeholder="Collection Mode" required className="px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <input name="tname" placeholder="Test / Scan Name (e.g. Chest X-Ray)" required className="sm:col-span-3 px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <input name="res" placeholder="Clinical Findings / Lab Values" required className="sm:col-span-3 px-3 py-2 rounded-xl border border-stone-200 text-sm" />
                <button className="sm:col-span-3 py-2.5 rounded-xl bg-care-700 text-white text-xs font-bold">Route Report Straight to Doctor</button>
              </form>

              <div className="bg-white rounded-2xl border border-stone-200 p-5">
                <h3 className="font-bold text-stone-900 text-sm mb-3">Care Pharmacy — Bedside Medicine Dispatch</h3>
                <table className="w-full text-sm">
                  <thead><tr className="text-left text-[11px] uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">Rx ID</th><th>Patient</th><th>Doctor</th><th>Medicines</th><th>Status</th><th>Action</th></tr></thead>
                  <tbody>
                    {(data.prescriptions || []).map((rx) => (
                      <tr key={rx.rx_id} className="border-b border-stone-100">
                        <td className="py-3 font-bold text-xs">{rx.rx_id}</td><td>{rx.patient_name}</td><td className="text-xs">{rx.doctor_name}</td>
                        <td className="text-xs">{(rx.medicines || []).map((m) => m.name).join(", ")}</td>
                        <td><span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(rx.pharmacy_status === "Dispensed to Bed" ? "Confirmed" : "Pending")}`}>{rx.pharmacy_status}</span></td>
                        <td>{rx.pharmacy_status !== "Dispensed to Bed" && <button onClick={() => apiPost(`/api/prescriptions/${rx.rx_id}/dispense`, {}, `${rx.rx_id} dispensed to bedside`)} className="px-2.5 py-1 rounded-lg bg-emerald-700 text-white text-xs font-semibold">Dispense to Bed</button>}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}

          {/* MEDICINE DISPENSARY PORTAL */}
          {user.role === "dispensary" && tab === "overview" && (
            <div className="space-y-6">
              <div className="bg-white rounded-2xl border border-stone-200 p-5 space-y-4">
                <div>
                  <h3 className="font-bold text-stone-900 text-base">Doctor Prescriptions · Dispensary Pricing &amp; Delivery Checkboxes</h3>
                  <p className="text-xs text-stone-500">Prices and rack placements are visible only to Dispensary &amp; Billing. Check off medicines as packed, then send the bill directly to Billing Dept.</p>
                </div>
                {(data.prescriptions || []).map((rx) => {
                  const stockMap = Object.fromEntries((data.medicine_stock || []).map((s) => [s.name.toLowerCase(), s]));
                  let rxTotal = 0;
                  return (
                    <div key={rx.rx_id} className="p-5 rounded-xl border border-stone-200 bg-[#fafaf9] space-y-3">
                      <div className="flex flex-wrap justify-between items-center gap-2">
                        <div>
                          <span className="font-bold text-sm text-stone-900">{rx.rx_id} · {rx.patient_name}</span>
                          <span className="text-xs text-stone-500 ml-2">Prescribed by {rx.doctor_name} (Report {rx.report_id})</span>
                        </div>
                        <div className="flex items-center gap-2">
                          <span className={`px-2.5 py-0.5 rounded-full text-[11px] font-bold ${pillStyle(rx.pharmacy_status === "Dispensed to Bed" ? "Confirmed" : "Pending")}`}>{rx.pharmacy_status}</span>
                          {rx.billed_id ? (
                            <button onClick={() => onOpenPdf(`/api/bills/${rx.billed_id}/pdf?inline=true`, `Bill ${rx.billed_id}`, `/api/bills/${rx.billed_id}/pdf`)} className="px-3 py-1 rounded-lg bg-care-700 text-white text-xs font-semibold">Billed ({rx.billed_id}) · View PDF</button>
                          ) : (
                            <button onClick={async () => { const r = await fetch(`/api/prescriptions/${rx.rx_id}/send-bill`, { method: "POST" }); const b = await r.json(); notify(`Bill ${b.bill_id} sent directly to Billing Dept`); onRefresh(); }} className="px-3 py-1.5 rounded-lg bg-care-700 hover:bg-care-800 text-white text-xs font-bold">Send Bill to Billing Dept</button>
                          )}
                        </div>
                      </div>
                      <div className="overflow-x-auto bg-white rounded-xl border border-stone-200">
                        <table className="w-full text-xs">
                          <thead><tr className="bg-stone-100 text-stone-500 uppercase"><th className="px-3 py-2 text-left">Delivered</th><th className="px-3 py-2 text-left">Medicine</th><th className="px-3 py-2 text-left">Rack / Placement</th><th className="px-3 py-2 text-left">Qty / Days</th><th className="px-3 py-2 text-right">Unit Price</th><th className="px-3 py-2 text-right">Line Total</th></tr></thead>
                          <tbody>
                            {(rx.medicines || []).map((m, idx) => {
                              const st = stockMap[m.name.toLowerCase()];
                              const unitP = st ? Number(st.unit_price) : 25;
                              const days = parseInt(String(m.duration || "10").match(/\d+/)?.[0] || "10", 10);
                              const lineTotal = unitP * days;
                              rxTotal += lineTotal;
                              return (
                                <tr key={idx} className="border-t border-stone-100">
                                  <td className="px-3 py-2">
                                    <input
                                      type="checkbox"
                                      checked={!!m.delivered}
                                      onChange={(e) => apiPost(`/api/prescriptions/${rx.rx_id}/toggle-item`, { index: idx, delivered: e.target.checked }, e.target.checked ? `${m.name} checked for delivery` : `${m.name} unchecked`)}
                                      className="w-4 h-4 accent-care-700 cursor-pointer"
                                    />
                                  </td>
                                  <td className="px-3 py-2 font-semibold">{m.name}<div className="text-[11px] text-stone-400">{m.dosage} · {m.frequency}</div></td>
                                  <td className="px-3 py-2 text-care-700 font-semibold">{st ? st.placement : "General Shelf"}</td>
                                  <td className="px-3 py-2">{days} units ({m.duration})</td>
                                  <td className="px-3 py-2 text-right">₹{unitP.toFixed(2)}</td>
                                  <td className="px-3 py-2 text-right font-bold">₹{lineTotal.toFixed(2)}</td>
                                </tr>
                              );
                            })}
                          </tbody>
                        </table>
                      </div>
                      <div className="flex justify-between items-center text-xs pt-1">
                        <span className="text-stone-500">Clinical Advice: {rx.advice}</span>
                        <strong className="text-sm text-care-800">Estimated Rx Total (excl. 5% GST): ₹{rxTotal.toFixed(2)}</strong>
                      </div>
                    </div>
                  );
                })}
              </div>
            </div>
          )}

          {user.role === "dispensary" && tab === "stock" && (
            <div className="space-y-6">
              <form
                onSubmit={(e) => {
                  e.preventDefault();
                  apiPost("/api/medicine-stock", {
                    name: e.target.mname.value,
                    category: e.target.mcat.value,
                    batch_no: e.target.mbatch.value,
                    placement: e.target.mplace.value,
                    expiry_date: e.target.mexp.value,
                    stock_qty: Number(e.target.mqty.value),
                    unit_price: Number(e.target.mprice.value),
                  }, "Medicine added to Stock Ledger");
                  e.target.reset();
                }}
                className="bg-white rounded-2xl border border-stone-200 p-5 grid sm:grid-cols-4 gap-3"
              >
                <h3 className="sm:col-span-4 font-bold text-stone-900 text-sm">Add / Restock Medicine &amp; Rack Placement</h3>
                <input name="mname" placeholder="Medicine Name" required className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                <input name="mcat" placeholder="Category (e.g. Cardiac)" required className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                <input name="mbatch" placeholder="Batch No (e.g. BCH-2026)" required className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                <input name="mplace" placeholder="Placement (e.g. Rack A-3)" required className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                <input name="mexp" placeholder="Expiry (YYYY-MM)" required className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                <input name="mqty" type="number" placeholder="Stock Qty" required className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                <input name="mprice" type="number" step="0.5" placeholder="Unit Price (INR)" required className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                <button className="py-2 rounded-xl bg-care-700 text-white text-xs font-bold">+ Add to Ledger</button>
              </form>

              <div className="bg-white rounded-2xl border border-stone-200 p-5">
                <h3 className="font-bold text-stone-900 text-sm mb-3">Medicine Stock Ledger &amp; Rack Placement</h3>
                <div className="overflow-x-auto">
                  <table className="w-full text-xs">
                    <thead><tr className="text-left uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">ID</th><th>Medicine</th><th>Category</th><th>Batch</th><th>Rack Placement</th><th>Expiry</th><th>Stock Qty</th><th>Unit Price</th></tr></thead>
                    <tbody>
                      {(data.medicine_stock || []).map((m) => (
                        <tr key={m.med_id} className="border-b border-stone-100">
                          <td className="py-2.5 font-bold">{m.med_id}</td>
                          <td className="font-semibold">{m.name}</td>
                          <td>{m.category}</td>
                          <td>{m.batch_no}</td>
                          <td className="font-semibold text-care-700">{m.placement}</td>
                          <td>{m.expiry_date}</td>
                          <td><span className={`px-2 py-0.5 rounded-full font-bold ${m.stock_qty < 50 ? "bg-rose-50 text-rose-700 border border-rose-200" : "bg-emerald-50 text-emerald-700"}`}>{m.stock_qty}</span></td>
                          <td className="font-bold">₹{Number(m.unit_price).toFixed(2)}</td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {/* LAB DISPENSARY PORTAL */}
          {user.role === "lab" && tab === "overview" && (
            <div className="space-y-6">
              <div className="bg-white rounded-2xl border border-stone-200 p-6 space-y-4">
                <div className="flex flex-wrap justify-between items-center gap-2">
                  <div>
                    <h3 className="font-bold text-stone-900 text-base">Lab Dispensary · Flexible Multi-Report Uploader (1, 2, 3+ Reports)</h3>
                    <p className="text-xs text-stone-500">Add as many Lab, X-Ray, ECG, or MRI reports as needed for a patient, route directly to the Doctor, and auto-generate an accurate combined GST invoice.</p>
                  </div>
                  <button
                    type="button"
                    onClick={() => setLabBatch([...labBatch, { category: "X-Ray / Radiology", test_name: "", result_summary: "", unit_price: 600, parameters: [] }])}
                    className="px-3.5 py-2 rounded-xl bg-care-50 text-care-800 border border-care-200 text-xs font-bold hover:bg-care-100"
                  >
                    + Add Another Report ({labBatch.length})
                  </button>
                </div>

                <div className="grid sm:grid-cols-4 gap-3">
                  <select value={labPatientUser} onChange={(e) => { setLabPatientUser(e.target.value); setLabPatientName(e.target.value === "patient1" ? "Ravi Kumar" : "Sravani Devi"); }} className="px-3 py-2 rounded-xl border border-stone-200 text-xs">
                    <option value="patient1">patient1 (Ravi Kumar)</option>
                    <option value="patient2">patient2 (Sravani Devi)</option>
                  </select>
                  <input value={labPatientName} onChange={(e) => setLabPatientName(e.target.value)} placeholder="Patient Name" className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                  <input value={labBed} onChange={(e) => setLabBed(e.target.value)} placeholder="Bed / Ward / Home" className="px-3 py-2 rounded-xl border border-stone-200 text-xs" />
                  <select value={labDocId} onChange={(e) => setLabDocId(e.target.value)} className="px-3 py-2 rounded-xl border border-stone-200 text-xs">
                    {data.doctors.map((d) => <option key={d.doctor_id} value={d.doctor_id}>{d.name} ({d.department})</option>)}
                  </select>
                </div>

                <div className="space-y-3">
                  {labBatch.map((rep, rIdx) => (
                    <div key={rIdx} className="p-4 rounded-xl border border-stone-200 bg-[#fafaf9] space-y-2.5">
                      <div className="flex justify-between items-center">
                        <strong className="text-xs text-care-800">Report #{rIdx + 1}</strong>
                        {labBatch.length > 1 && (
                          <button type="button" onClick={() => setLabBatch(labBatch.filter((_, i) => i !== rIdx))} className="text-xs text-rose-700 font-semibold">Remove</button>
                        )}
                      </div>
                      <div className="grid sm:grid-cols-4 gap-2">
                        <select
                          value={rep.category}
                          onChange={(e) => {
                            const c = [...labBatch];
                            c[rIdx].category = e.target.value;
                            c[rIdx].unit_price = e.target.value === "Blood Lab" ? 450 : e.target.value === "X-Ray / Radiology" ? 600 : e.target.value === "ECG / Echo" ? 1200 : 4800;
                            setLabBatch(c);
                          }}
                          className="px-3 py-2 rounded-xl border border-stone-200 bg-white text-xs"
                        >
                          <option>Blood Lab</option><option>X-Ray / Radiology</option><option>ECG / Echo</option><option>MRI / CT</option>
                        </select>
                        <input value={rep.test_name} onChange={(e) => { const c = [...labBatch]; c[rIdx].test_name = e.target.value; setLabBatch(c); }} placeholder="Test / Scan Name" className="sm:col-span-2 px-3 py-2 rounded-xl border border-stone-200 bg-white text-xs" />
                        <input type="number" value={rep.unit_price} onChange={(e) => { const c = [...labBatch]; c[rIdx].unit_price = e.target.value; setLabBatch(c); }} placeholder="Fee (INR)" className="px-3 py-2 rounded-xl border border-stone-200 bg-white text-xs" />
                      </div>
                      <input value={rep.result_summary} onChange={(e) => { const c = [...labBatch]; c[rIdx].result_summary = e.target.value; setLabBatch(c); }} placeholder="Observed Lab Values / Radiology Findings" className="w-full px-3 py-2 rounded-xl border border-stone-200 bg-white text-xs" />
                      <div className="flex flex-wrap items-center justify-between gap-2 pt-1">
                        <input type="file" multiple className="text-[11px] text-stone-500" title="Optional scan/report attachment" />
                        <button
                          type="button"
                          onClick={() => {
                            const c = [...labBatch];
                            c[rIdx].parameters = [...(c[rIdx].parameters || []), { param: "", val: "", unit: "", ref: "", flag: "NORMAL" }];
                            setLabBatch(c);
                          }}
                          className="text-[11px] font-bold text-care-700"
                        >
                          + Add Lab Parameter Row
                        </button>
                      </div>
                      {(rep.parameters || []).map((p, pIdx) => (
                        <div key={pIdx} className="grid grid-cols-12 gap-1.5">
                          <input value={p.param} onChange={(e) => { const c = [...labBatch]; c[rIdx].parameters[pIdx].param = e.target.value; setLabBatch(c); }} placeholder="Parameter" className="col-span-4 px-2 py-1.5 rounded-lg border border-stone-200 bg-white text-[11px]" />
                          <input value={p.val} onChange={(e) => { const c = [...labBatch]; c[rIdx].parameters[pIdx].val = e.target.value; setLabBatch(c); }} placeholder="Result" className="col-span-2 px-2 py-1.5 rounded-lg border border-stone-200 bg-white text-[11px]" />
                          <input value={p.unit} onChange={(e) => { const c = [...labBatch]; c[rIdx].parameters[pIdx].unit = e.target.value; setLabBatch(c); }} placeholder="Unit" className="col-span-2 px-2 py-1.5 rounded-lg border border-stone-200 bg-white text-[11px]" />
                          <input value={p.ref} onChange={(e) => { const c = [...labBatch]; c[rIdx].parameters[pIdx].ref = e.target.value; setLabBatch(c); }} placeholder="Normal Value" className="col-span-2 px-2 py-1.5 rounded-lg border border-stone-200 bg-white text-[11px]" />
                          <select value={p.flag} onChange={(e) => { const c = [...labBatch]; c[rIdx].parameters[pIdx].flag = e.target.value; setLabBatch(c); }} className="col-span-2 px-2 py-1.5 rounded-lg border border-stone-200 bg-white text-[11px]"><option>NORMAL</option><option>HIGH</option><option>LOW</option></select>
                        </div>
                      ))}
                    </div>
                  ))}
                </div>

                <div className="flex flex-wrap justify-between items-center gap-3 pt-2 border-t border-stone-100">
                  <label className="inline-flex items-center gap-2 text-xs font-semibold text-stone-700 cursor-pointer">
                    <input type="checkbox" checked={labAutoBill} onChange={(e) => setLabAutoBill(e.target.checked)} className="w-4 h-4 accent-care-700" />
                    Auto-send accurate combined Lab Bill to Billing Dept (Subtotal: ₹{labBatch.reduce((s, r) => s + Number(r.unit_price || 0), 0).toFixed(2)} + 5% GST)
                  </label>
                  <button
                    type="button"
                    onClick={async () => {
                      const valid = labBatch.filter((r) => r.test_name.trim() && r.result_summary.trim());
                      if (!valid.length) { notify("Enter Test Name & Findings for at least 1 report"); return; }
                      const res = await fetch("/api/reports/batch", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify({
                          patient_username: labPatientUser,
                          patient_name: labPatientName,
                          bed_ward: labBed,
                          doctor_id: labDocId,
                          auto_bill: labAutoBill,
                          reports: valid.map((r) => ({ ...r, unit_price: Number(r.unit_price || 0), parameters: (r.parameters || []).filter((p) => p.param.trim()) })),
                        }),
                      });
                      const out = await res.json();
                      notify(`Uploaded ${out.report_ids.length} report(s)${out.bill_id ? ` & Sent Bill ${out.bill_id}` : ""}`);
                      onRefresh();
                    }}
                    className="px-5 py-2.5 rounded-xl bg-care-700 hover:bg-care-800 text-white text-xs font-bold"
                  >
                    Upload {labBatch.length} Report(s) Directly to Doctor
                  </button>
                </div>
              </div>

              <div className="bg-white rounded-2xl border border-stone-200 p-5">
                <h3 className="font-bold text-stone-900 text-sm mb-3">Lab &amp; Radiology Report Queue</h3>
                <table className="w-full text-xs">
                  <thead><tr className="text-left uppercase tracking-wider text-stone-400 border-b border-stone-200"><th className="py-2">Report</th><th>Patient</th><th>Location</th><th>Test</th><th>Physician</th><th>Status</th><th>Actions</th></tr></thead>
                  <tbody>
                    {(data.diagnostic_reports || []).map((r) => (
                      <tr key={r.report_id} className="border-b border-stone-100">
                        <td className="py-2.5 font-bold">{r.report_id}</td><td>{r.patient_name}</td><td>{r.bed_ward}</td><td>{r.test_name}</td><td>{r.doctor_name}</td>
                        <td><span className={`px-2.5 py-0.5 rounded-full font-bold ${pillStyle(r.status === "Reviewed by Doctor" ? "Confirmed" : "Pending")}`}>{r.status}</span></td>
                        <td className="py-2 flex gap-1.5">
                          <button onClick={() => onOpenPdf(`/api/reports/${r.report_id}/pdf?inline=true`, `Report ${r.report_id}`, `/api/reports/${r.report_id}/pdf`)} className="px-2.5 py-1 rounded-lg border border-stone-300 font-semibold">PDF</button>
                          {r.billed_id ? (
                            <button onClick={() => onOpenPdf(`/api/bills/${r.billed_id}/pdf?inline=true`, `Bill ${r.billed_id}`, `/api/bills/${r.billed_id}/pdf`)} className="px-2.5 py-1 rounded-lg bg-emerald-700 text-white font-semibold">Billed ({r.billed_id})</button>
                          ) : (
                            <button onClick={async () => { const res = await fetch(`/api/reports/${r.report_id}/send-bill`, { method: "POST" }); const b = await res.json(); notify(`Accurate Lab Bill ${b.bill_id} sent to Billing Dept`); onRefresh(); }} className="px-2.5 py-1 rounded-lg bg-care-700 text-white font-semibold">Send Bill</button>
                          )}
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </main>

      {botOpen && (
        <aside className="w-80 lg:w-96 bg-white border-l border-stone-200 flex flex-col h-screen sticky top-0 shrink-0">
          <div className="bg-care-800 text-white px-4 py-3.5 flex items-center justify-between">
            <div><strong className="block text-sm">Care Clinical Assistant</strong><span className="text-[11px] text-care-200">{user.role.toUpperCase()} · {lang}</span></div>
            <button onClick={() => setBotOpen(false)} className="text-stone-300 hover:text-white"><Icon name="x" className="w-4 h-4" /></button>
          </div>
          <div className="flex-1 overflow-y-auto p-4 space-y-2.5 bg-[#fafaf9]">
            {messages.map((m, idx) => (
              <div key={idx} className={`max-w-[88%] px-3.5 py-2.5 rounded-2xl text-xs leading-relaxed whitespace-pre-wrap ${m.from === "user" ? "ml-auto bg-care-700 text-white rounded-br-sm" : "bg-white border border-stone-200 text-stone-800 rounded-bl-sm"}`}>{m.text}</div>
            ))}
            {thinking && <TypingDots />}
          </div>
          <form onSubmit={(e) => { e.preventDefault(); sendBot(botInput); }} className="p-3 border-t border-stone-200 flex gap-2 bg-white">
            <input value={botInput} onChange={(e) => setBotInput(e.target.value)} placeholder="Ask Care Assistant..." className="flex-1 px-3 py-2 rounded-xl border border-stone-200 text-xs outline-none focus:border-care-700" />
            <button type="submit" className="px-3.5 py-2 rounded-xl bg-care-700 text-white text-xs font-semibold">Send</button>
          </form>
        </aside>
      )}
    </div>
  );
}

function KPI({ label, val }) {
  return (
    <div className="bg-white rounded-2xl border border-stone-200 p-4">
      <span className="text-xs font-semibold text-stone-500">{label}</span>
      <strong className="block font-serif text-3xl text-care-700 mt-1">{val}</strong>
    </div>
  );
}

ReactDOM.createRoot(document.getElementById("root")).render(<App />);

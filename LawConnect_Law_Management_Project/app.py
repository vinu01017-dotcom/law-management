from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
import sqlite3, os
from werkzeug.security import generate_password_hash, check_password_hash
from functools import wraps

app = Flask(__name__)
app.secret_key = os.environ.get("SECRET_KEY", "change-this-secret-key-for-production")
DB = os.path.join(os.path.dirname(__file__), "law_management.db")

CASE_INFO = {
    "Family Law": {"article": "Family law covers marriage, divorce, maintenance, child custody and related family disputes. The appropriate legal route depends on the facts and applicable personal law.", "sections": ["Hindu Marriage Act, 1955 – relevant provisions may apply", "Family Courts Act, 1984 – establishment and procedure of Family Courts", "Code of Civil Procedure, 1908 – applicable civil procedure"]},
    "Criminal Law": {"article": "Criminal law concerns conduct defined as offences and the process of investigation, bail, trial and appeal. The facts and date of the alleged incident matter when identifying applicable law.", "sections": ["Bharatiya Nyaya Sanhita, 2023 – substantive criminal offences", "Bharatiya Nagarik Suraksha Sanhita, 2023 – criminal procedure", "Bharatiya Sakshya Adhiniyam, 2023 – evidence law"]},
    "Property Law": {"article": "Property disputes may involve ownership, title documents, possession, partition, inheritance, sale deeds or tenancy. A lawyer should review the documents before advising on remedies.", "sections": ["Transfer of Property Act, 1882 – transfer principles", "Registration Act, 1908 – registration of documents", "Specific Relief Act, 1963 – certain civil remedies"]},
    "Consumer Law": {"article": "Consumer law provides remedies for qualifying defects in goods, deficiencies in services and unfair trade practices. The correct forum and limitation period depend on the claim.", "sections": ["Consumer Protection Act, 2019 – consumer rights and remedies", "Consumer Protection (Jurisdiction of the District Commission, State Commission and National Commission) Rules, 2021"]},
    "Employment Law": {"article": "Employment disputes can concern wages, termination, workplace conditions and statutory benefits. Applicable laws depend on the employment relationship, establishment and relevant commencement rules.", "sections": ["Industrial Disputes Act, 1947 – may apply depending on current legal position", "Payment of Wages Act, 1936 – may apply depending on current legal position", "Applicable labour codes and state rules"]},
    "Other": {"article": "The legal steps depend on the facts, location, documents and relief sought. Organise relevant records and consult a qualified advocate for case-specific advice.", "sections": ["Applicable central and state legislation must be identified from the facts"]}
}

def db():
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def init_db():
    with db() as con:
        con.executescript("""
        CREATE TABLE IF NOT EXISTS users(
          id INTEGER PRIMARY KEY AUTOINCREMENT, name TEXT NOT NULL, email TEXT UNIQUE NOT NULL,
          password TEXT NOT NULL, role TEXT NOT NULL CHECK(role IN ('client','advocate')),
          phone TEXT DEFAULT '', specialization TEXT DEFAULT '', experience TEXT DEFAULT ''
        );
        CREATE TABLE IF NOT EXISTS cases(
          id INTEGER PRIMARY KEY AUTOINCREMENT, client_id INTEGER NOT NULL, advocate_id INTEGER,
          case_type TEXT NOT NULL, description TEXT NOT NULL, status TEXT NOT NULL DEFAULT 'Pending',
          created_at TEXT DEFAULT CURRENT_TIMESTAMP, updated_at TEXT DEFAULT CURRENT_TIMESTAMP,
          FOREIGN KEY(client_id) REFERENCES users(id), FOREIGN KEY(advocate_id) REFERENCES users(id)
        );
        """)
        count = con.execute("SELECT COUNT(*) FROM users").fetchone()[0]
        if count == 0:
            con.execute("INSERT INTO users(name,email,password,role,phone,specialization,experience) VALUES(?,?,?,?,?,?,?)",
                        ("Demo Client","client@demo.com",generate_password_hash("client123"),"client","9876543210","",""))
            con.execute("INSERT INTO users(name,email,password,role,phone,specialization,experience) VALUES(?,?,?,?,?,?,?)",
                        ("Ananya Rao","advocate@demo.com",generate_password_hash("advocate123"),"advocate","9876501234","Family & Civil Law","8 years"))
            con.execute("INSERT INTO users(name,email,password,role,phone,specialization,experience) VALUES(?,?,?,?,?,?,?)",
                        ("Rahul Menon","rahul@demo.com",generate_password_hash("advocate123"),"advocate","9876505678","Criminal Law","6 years"))
            con.execute("INSERT INTO users(name,email,password,role,phone,specialization,experience) VALUES(?,?,?,?,?,?,?)",
                        ("Meera Iyer","meera@demo.com",generate_password_hash("advocate123"),"advocate","9876509999","Property & Consumer Law","10 years"))

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if "user_id" not in session: return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def role_required(role):
    def deco(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            if session.get("role") != role: return redirect(url_for("dashboard"))
            return fn(*args, **kwargs)
        return wrapper
    return deco

@app.route("/")
def index():
    return redirect(url_for("dashboard") if "user_id" in session else url_for("login"))

@app.route("/register", methods=["GET","POST"])
def register():
    if request.method == "POST":
        name=request.form.get("name","").strip(); email=request.form.get("email","").strip().lower()
        password=request.form.get("password",""); role=request.form.get("role","client")
        phone=request.form.get("phone","").strip(); specialization=request.form.get("specialization","").strip()
        if not name or not email or len(password)<6 or role not in ("client","advocate"):
            flash("Enter valid details. Password must contain at least 6 characters.","error")
        else:
            try:
                with db() as con:
                    con.execute("INSERT INTO users(name,email,password,role,phone,specialization) VALUES(?,?,?,?,?,?)",
                                (name,email,generate_password_hash(password),role,phone,specialization))
                flash("Account created. Please sign in.","success"); return redirect(url_for("login"))
            except sqlite3.IntegrityError: flash("That email is already registered.","error")
    return render_template("register.html")

@app.route("/login", methods=["GET","POST"])
def login():
    if request.method=="POST":
        email=request.form.get("email","").strip().lower(); password=request.form.get("password","")
        with db() as con: user=con.execute("SELECT * FROM users WHERE email=?",(email,)).fetchone()
        if user and check_password_hash(user["password"],password):
            session.clear(); session.update(user_id=user["id"],name=user["name"],role=user["role"])
            return redirect(url_for("dashboard"))
        flash("Invalid email or password.","error")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear(); return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    if session["role"]=="client": return redirect(url_for("client_dashboard"))
    return redirect(url_for("advocate_dashboard"))

@app.route("/client")
@login_required
@role_required("client")
def client_dashboard():
    with db() as con:
        cases=con.execute("""SELECT c.*,u.name AS advocate_name,u.phone AS advocate_phone
          FROM cases c LEFT JOIN users u ON c.advocate_id=u.id WHERE c.client_id=? ORDER BY c.created_at DESC""",(session["user_id"],)).fetchall()
        advocates=con.execute("SELECT * FROM users WHERE role='advocate' ORDER BY name").fetchall()
    return render_template("client.html",cases=cases,advocates=advocates,case_types=list(CASE_INFO.keys()),info=CASE_INFO)

@app.route("/case/create", methods=["POST"])
@login_required
@role_required("client")
def create_case():
    case_type=request.form.get("case_type","Other"); description=request.form.get("description","").strip()
    if case_type not in CASE_INFO: case_type="Other"
    if len(description)<10:
        flash("Please provide a little more detail (at least 10 characters).","error")
    else:
        with db() as con: con.execute("INSERT INTO cases(client_id,case_type,description) VALUES(?,?,?)",(session["user_id"],case_type,description))
        flash("Your case request has been submitted.","success")
    return redirect(url_for("client_dashboard"))

@app.route("/advocate")
@login_required
@role_required("advocate")
def advocate_dashboard():
    with db() as con:
        pending=con.execute("""SELECT c.*,u.name AS client_name,u.phone AS client_phone FROM cases c
          JOIN users u ON c.client_id=u.id WHERE c.status='Pending' ORDER BY c.created_at DESC""").fetchall()
        history=con.execute("""SELECT c.*,u.name AS client_name FROM cases c JOIN users u ON c.client_id=u.id
          WHERE c.advocate_id=? ORDER BY c.updated_at DESC""",(session["user_id"],)).fetchall()
        stats=con.execute("""SELECT COUNT(*) total, SUM(status='Solved') solved, SUM(status='Accepted') active
          FROM cases WHERE advocate_id=?""",(session["user_id"],)).fetchone()
    return render_template("advocate.html",pending=pending,history=history,stats=stats)

@app.route("/case/<int:case_id>/<action>", methods=["POST"])
@login_required
@role_required("advocate")
def case_action(case_id,action):
    with db() as con:
        case=con.execute("SELECT * FROM cases WHERE id=?",(case_id,)).fetchone()
        if not case or case["status"]!="Pending":
            flash("This case is no longer available.","error")
        elif action=="accept":
            con.execute("UPDATE cases SET advocate_id=?,status='Accepted',updated_at=CURRENT_TIMESTAMP WHERE id=?",(session["user_id"],case_id))
            flash("Case accepted and added to your history.","success")
        elif action=="reject":
            # Rejected requests are closed and remain visible to the client.
            con.execute("UPDATE cases SET status='Rejected',updated_at=CURRENT_TIMESTAMP WHERE id=?",(case_id,))
            flash("Case request rejected.","success")
    return redirect(url_for("advocate_dashboard"))

@app.route("/case/<int:case_id>/solve",methods=["POST"])
@login_required
@role_required("advocate")
def solve_case(case_id):
    with db() as con:
        con.execute("UPDATE cases SET status='Solved',updated_at=CURRENT_TIMESTAMP WHERE id=? AND advocate_id=?",(case_id,session["user_id"]))
    flash("Case marked as solved.","success"); return redirect(url_for("advocate_dashboard"))

@app.route("/api/chat",methods=["POST"])
@login_required
def chat():
    message=request.json.get("message","").lower()
    if any(x in message for x in ["hello","hi","hey"]): answer="Hello! I’m your demo legal assistant. Tell me the general type of legal issue you are facing."
    elif "divorce" in message or "family" in message: answer="Family disputes may involve family court procedures, maintenance or custody. Keep relevant documents ready and speak with a qualified family-law advocate."
    elif "property" in message or "land" in message: answer="For a property matter, collect title deeds, sale agreements, tax receipts and relevant correspondence. A local advocate can review ownership and limitation issues."
    elif "criminal" in message or "police" in message or "fir" in message: answer="For a criminal matter, preserve documents and communications and seek advice from a qualified criminal-law advocate promptly. If someone is in immediate danger, contact local emergency services."
    elif "section" in message or "law" in message: answer="The applicable legal section depends on the facts, date and jurisdiction. The information on this demo site is general and should be verified with an advocate."
    else: answer="Thanks for sharing. This is a simple demonstration chatbot, not a real AI or legal adviser. Please describe the issue to a qualified advocate for case-specific guidance."
    return jsonify({"reply":answer})

if __name__=="__main__":
    init_db()
    app.run(debug=True)

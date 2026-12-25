import os
from datetime import datetime, date, time
from functools import wraps
from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import text
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "change-this-demo-secret")
db_url = os.environ.get("DATABASE_URL", "sqlite:///careslot_sms.db").strip()

# Render PostgreSQL compatibility
if db_url.startswith("postgres://"):
    db_url = db_url.replace("postgres://", "postgresql://", 1)
if db_url.startswith("postgresql://"):
    db_url = db_url.replace(
        "postgresql://", "postgresql+psycopg2://", 1
    )

# MySQL compatibility (if used)
if db_url.startswith("mysql://"):
    db_url = db_url.replace("mysql://", "mysql+pymysql://", 1)

app.config["SQLALCHEMY_DATABASE_URI"] = db_url
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SQLALCHEMY_ENGINE_OPTIONS"] = {
    "pool_pre_ping": True,
    "pool_recycle": 300,
}
db = SQLAlchemy(app)

class Department(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    description = db.Column(db.String(300), default="")

class Doctor(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    specialty = db.Column(db.String(120), nullable=False)
    department_id = db.Column(db.Integer, db.ForeignKey("department.id"), nullable=False)
    department = db.relationship("Department", backref="doctors")
    public_listing_note = db.Column(db.String(250), default="Listed in publicly available hospital information; verify current schedule with hospital.")

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), nullable=False)
    email = db.Column(db.String(150), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    role = db.Column(db.String(20), default="patient")

class Appointment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    patient_id = db.Column(db.Integer, db.ForeignKey("user.id"), nullable=False)
    doctor_id = db.Column(db.Integer, db.ForeignKey("doctor.id"), nullable=False)
    visit_date = db.Column(db.Date, nullable=False)
    visit_time = db.Column(db.String(20), nullable=False)
    reason = db.Column(db.String(300), default="")
    status = db.Column(db.String(30), default="Pending")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    patient = db.relationship("User")
    doctor = db.relationship("Doctor")

DEPARTMENTS = [
    ("Neurology & Neurosurgery", "Neurological and brain/spine care."),
    ("General Medicine & Diabetology", "General medical consultations and diabetes care."),
    ("Urology & Nephrology", "Urinary tract and kidney care."),
    ("Cardiology", "Heart and cardiovascular care."),
    ("Cardiothoracic Surgery", "Surgical care involving the heart and chest."),
    ("Obstetrics & Gynecology", "Women's health, pregnancy and gynecological care."),
    ("Pulmonology & Sleep Medicine", "Respiratory and sleep-related care."),
    ("Accident & Emergency Care", "Emergency assessment and critical care."),
    ("Plastic & Cosmetic Surgery", "Plastic and reconstructive services."),
    ("Laparoscopic & General Surgery", "General and minimally invasive surgery."),
    ("Dermatology & Cosmetology", "Skin and cosmetic dermatology."),
    ("Dental OPD & OMFS", "Dental and oral/maxillofacial services."),
    ("Pediatrics", "Child health services."),
    ("Orthopaedics & Spine", "Bone, joint and spine care.")
]
DOCTORS = [
    ("Dr. K. Gokula Priya", "Obstetrics & Gynecology", "Obstetrics & Gynecology"),
    ("Dr. R. Anandha Kumar", "Interventional Cardiology", "Cardiology"),
    ("Dr. S.A. Mohammed Minnathullah", "Cardiothoracic Surgery", "Cardiothoracic Surgery"),
    ("Dr. K.B. Reshma", "Pulmonology", "Pulmonology & Sleep Medicine"),
    ("Dr. S. Premkumar", "Emergency & Critical Care", "Accident & Emergency Care"),
    ("Dr. D. Deepa", "Emergency & Critical Care", "Accident & Emergency Care"),
    ("Dr. D. Vijayasarathi", "General & Laparoscopic Surgery", "Laparoscopic & General Surgery"),
    ("Dr. P. Jayapal", "Pediatrics", "Pediatrics"),
    ("Dr. K. Dinesh", "Orthopaedics & Spine", "Orthopaedics & Spine"),
    ("Dr. Vinoj", "Nephrology", "Urology & Nephrology"),
    ("Dr. S. Elangovan", "Urology", "Urology & Nephrology")
]
FACILITIES = [
    "24-hour accident and emergency care", "Neuro / Stroke ICU", "Medical and Paediatric ICU",
    "Dialysis services", "Advanced heart centre", "Operation theatres", "CT scan",
    "Ultrasound and Colour Doppler", "Digital X-ray", "Laboratory services",
    "Physiotherapy and neuro rehabilitation", "Pharmacy", "Ambulance services",
    "Cafeteria and diet kitchen", "In-patient rooms"
]

def seed_data():
    if Department.query.count() == 0:
        for name, desc in DEPARTMENTS:
            db.session.add(Department(name=name, description=desc))
        db.session.commit()
    if Doctor.query.count() == 0:
        for name, specialty, dept_name in DOCTORS:
            dept = Department.query.filter_by(name=dept_name).first()
            if dept:
                db.session.add(Doctor(name=name, specialty=specialty, department_id=dept.id))
        db.session.commit()
    # Create or update the administrator account.
    # Set ADMIN_EMAIL and ADMIN_PASSWORD in Render Environment for production.
    admin_email = os.environ.get("ADMIN_EMAIL", "admin@gmail.com").strip().lower()
    admin_password = os.environ.get("ADMIN_PASSWORD", "admin123")

    admin_user = User.query.filter_by(role="admin").first()
    email_owner = User.query.filter_by(email=admin_email).first()

    if email_owner and email_owner.role != "admin":
        raise RuntimeError(
            "ADMIN_EMAIL is already used by a non-admin account. Choose another admin email."
        )

    if admin_user:
        admin_user.name = "Administrator"
        admin_user.email = admin_email
        admin_user.password_hash = generate_password_hash(admin_password)
    elif email_owner:
        email_owner.name = "Administrator"
        email_owner.password_hash = generate_password_hash(admin_password)
        email_owner.role = "admin"
    else:
        db.session.add(User(
            name="Administrator",
            email=admin_email,
            password_hash=generate_password_hash(admin_password),
            role="admin"
        ))

    db.session.commit()

def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if not session.get("user_id"):
            flash("Please sign in first.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

def admin_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        if session.get("role") != "admin":
            flash("Administrator access is required.", "warning")
            return redirect(url_for("login"))
        return fn(*args, **kwargs)
    return wrapper

@app.context_processor
def inject_globals():
    return {"hospital_name": "Senthil Multi-Speciality Hospital", "today": date.today().isoformat()}

@app.route("/")
def index():
    return render_template("index.html", departments=Department.query.order_by(Department.name).all(),
                           doctors=Doctor.query.order_by(Doctor.name).all(), facilities=FACILITIES)

@app.route("/departments")
def departments():
    return render_template("departments.html", departments=Department.query.order_by(Department.name).all())

@app.route("/doctors")
def doctors():
    dept_id = request.args.get("department", type=int)
    query = Doctor.query
    if dept_id:
        query = query.filter_by(department_id=dept_id)
    return render_template("doctors.html", doctors=query.order_by(Doctor.name).all(),
                           departments=Department.query.order_by(Department.name).all(), selected=dept_id)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        if not name or not email or len(password) < 8:
            flash("Enter your name, a valid email and a password of at least 8 characters.", "danger")
        elif User.query.filter_by(email=email).first():
            flash("That email is already registered.", "danger")
        else:
            user = User(name=name, email=email, password_hash=generate_password_hash(password))
            db.session.add(user); db.session.commit()
            flash("Registration successful. Please sign in.", "success")
            return redirect(url_for("login"))
    return render_template("register.html")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        user = User.query.filter_by(email=email).first()
        if user and check_password_hash(user.password_hash, password):
            session.update(user_id=user.id, user_name=user.name, role=user.role)
            return redirect(url_for("admin" if user.role == "admin" else "my_appointments"))
        flash("Incorrect email or password.", "danger")
    return render_template("login.html")

@app.route("/logout")
def logout():
    session.clear()
    flash("You have signed out.", "success")
    return redirect(url_for("index"))

@app.route("/book", methods=["GET", "POST"])
@login_required
def book():
    doctors = Doctor.query.order_by(Doctor.name).all()
    if request.method == "POST":
        doctor = Doctor.query.get(request.form.get("doctor_id", type=int))
        try:
            visit_date = datetime.strptime(request.form.get("visit_date", ""), "%Y-%m-%d").date()
        except ValueError:
            visit_date = None
        visit_time = request.form.get("visit_time", "")
        reason = request.form.get("reason", "").strip()
        if not doctor or not visit_date or visit_date < date.today() or not visit_time:
            flash("Choose a doctor, a valid future date and a time.", "danger")
        else:
            appt = Appointment(patient_id=session["user_id"], doctor_id=doctor.id,
                               visit_date=visit_date, visit_time=visit_time, reason=reason)
            db.session.add(appt); db.session.commit()
            flash("Appointment request saved. The hospital must confirm the slot.", "success")
            return redirect(url_for("my_appointments"))
    return render_template("book.html", doctors=doctors)

@app.route("/my-appointments")
@login_required
def my_appointments():
    rows = Appointment.query.filter_by(patient_id=session["user_id"]).order_by(Appointment.visit_date.desc()).all()
    return render_template("my_appointments.html", appointments=rows)

@app.route("/admin")
@login_required
@admin_required
def admin():
    appointments = Appointment.query.order_by(Appointment.created_at.desc()).all()
    return render_template("admin.html", appointments=appointments, doctors=Doctor.query.count(),
                           departments=Department.query.count(), patients=User.query.filter_by(role="patient").count())

@app.route("/admin/appointment/<int:appointment_id>/<status>", methods=["POST"])
@login_required
@admin_required
def update_appointment(appointment_id, status):
    if status not in ("Confirmed", "Cancelled", "Completed"):
        flash("Invalid status.", "danger")
    else:
        appt = Appointment.query.get_or_404(appointment_id)
        appt.status = status
        db.session.commit()
        flash("Appointment status updated.", "success")
    return redirect(url_for("admin"))

@app.route("/health")
def health():
    try:
        db.session.execute(text("SELECT 1"))
        return {"status": "ok", "database": "connected"}, 200
    except Exception:
        db.session.rollback()
        app.logger.exception("Database health check failed")
        return {"status": "error", "database": "disconnected"}, 503

with app.app_context():
    db.create_all()
    seed_data()

if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", 5000)), debug=False)

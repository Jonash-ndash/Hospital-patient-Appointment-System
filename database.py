import sqlite3
from pathlib import Path
from contextlib import contextmanager
from hashlib import sha256

DB_PATH = Path(__file__).with_name("hospital.db")

@contextmanager
def get_db():
    conn = sqlite3.connect(DB_PATH, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    try:
        yield conn
        conn.commit()
    finally:
        conn.close()

def init_db():
    with get_db() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            first_name TEXT NOT NULL,
            middle_name TEXT,
            last_name TEXT NOT NULL,
            phone TEXT,
            email TEXT,
            username TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK(role IN ('admin','doctor','patient')),
            status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','rejected')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
        );
        CREATE TABLE IF NOT EXISTS doctors (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            license_no TEXT NOT NULL UNIQUE,
            specialty TEXT NOT NULL,
            department TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS patients (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL UNIQUE,
            patient_no TEXT NOT NULL UNIQUE,
            age INTEGER NOT NULL,
            gender TEXT NOT NULL,
            FOREIGN KEY(user_id) REFERENCES users(id) ON DELETE CASCADE
        );
        CREATE TABLE IF NOT EXISTS appointments (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            patient_id INTEGER NOT NULL,
            doctor_id INTEGER NOT NULL,
            disease TEXT NOT NULL,
            reason TEXT,
            appointment_date TEXT NOT NULL,
            appointment_time TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending' CHECK(status IN ('pending','approved','waiting','serving','completed','cancelled','rejected')),
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
            started_at TEXT,
            completed_at TEXT,
            FOREIGN KEY(patient_id) REFERENCES patients(id),
            FOREIGN KEY(doctor_id) REFERENCES doctors(id)
        );
        CREATE INDEX IF NOT EXISTS idx_appt_doctor_queue ON appointments(doctor_id, appointment_date, appointment_time, id);
        CREATE INDEX IF NOT EXISTS idx_appt_patient ON appointments(patient_id, status);
        """)
        # Upgrade older project databases safely.
        # Some earlier versions stored disease in patients. New registration does
        # not require a disease, so keep the legacy column but give it a default
        # value. This prevents NOT NULL errors when creating new patients.
        doctor_cols = {r[1] for r in db.execute("PRAGMA table_info(doctors)").fetchall()}
        if "department" not in doctor_cols:
            db.execute("ALTER TABLE doctors ADD COLUMN department TEXT NOT NULL DEFAULT 'General Medicine'")

        patient_cols = {r[1] for r in db.execute("PRAGMA table_info(patients)").fetchall()}
        if "disease" not in patient_cols:
            db.execute("ALTER TABLE patients ADD COLUMN disease TEXT NOT NULL DEFAULT ''")

        # Enforce the approval workflow for existing databases from older releases.
        # On the first run of this version, any existing doctor/patient account that
        # was previously marked approved is returned to PENDING so an administrator
        # must explicitly approve it before login. A one-time setting prevents this
        # migration from re-pending accounts that the administrator approves later.
        db.execute("""CREATE TABLE IF NOT EXISTS system_settings (
            key TEXT PRIMARY KEY,
            value TEXT NOT NULL
        )""")
        migrated = db.execute("SELECT value FROM system_settings WHERE key='approval_workflow_v2'").fetchone()
        if not migrated:
            db.execute("UPDATE users SET status='pending' WHERE role IN ('doctor','patient') AND status='approved'")
            db.execute("INSERT OR REPLACE INTO system_settings(key,value) VALUES('approval_workflow_v2','1')")


def hash_password(password):
    return sha256(password.encode("utf-8")).hexdigest()

def seed_admin():
    with get_db() as db:
        row = db.execute("SELECT id FROM users WHERE username='admin'").fetchone()
        if row:
            db.execute("UPDATE users SET role='admin',status='approved',password_hash=? WHERE id=?", (hash_password("Admin@123"), row["id"]))
        else:
            db.execute("""INSERT INTO users(first_name,last_name,username,password_hash,role,status)
                          VALUES (?,?,?,?,?,?)""", ("System", "Administrator", "admin", hash_password("Admin@123"), "admin", "approved"))

def authenticate(username, password, role):
    with get_db() as db:
        return db.execute("""SELECT * FROM users WHERE username=? AND password_hash=? AND role=? AND status='approved'""",
                          (username.strip(), hash_password(password), role)).fetchone()

def username_exists(username):
    with get_db() as db:
        return db.execute("SELECT 1 FROM users WHERE lower(username)=lower(?)", (username.strip(),)).fetchone() is not None

def register_user(data, role, status="pending"):
    username = data["username"].strip()
    if username_exists(username):
        raise ValueError("That username is already in use.")
    with get_db() as db:
        user_id = db.execute("""INSERT INTO users(first_name,middle_name,last_name,phone,email,username,password_hash,role,status)
                              VALUES (?,?,?,?,?,?,?,?,?)""",
                             (data["first_name"].strip(), data.get("middle_name", "").strip(), data["last_name"].strip(),
                              data.get("phone", "").strip(), data.get("email", "").strip(), username,
                              hash_password(data["password"]), role, status)).lastrowid
        if role == "doctor":
            db.execute("INSERT INTO doctors(user_id,license_no,specialty,department) VALUES (?,?,?,?)",
                       (user_id, data["license_no"].strip(), data["specialty"].strip(), data["department"].strip()))
        elif role == "patient":
            # Older releases of this project created patients.disease as a
            # required column. Disease belongs to an appointment, not to the
            # patient's permanent registration details. Keep compatibility
            # with those existing databases by explicitly supplying an empty
            # legacy value when that column is still present.
            patient_cols = {r[1] for r in db.execute("PRAGMA table_info(patients)").fetchall()}
            if "disease" in patient_cols:
                db.execute("INSERT INTO patients(user_id,patient_no,age,gender,disease) VALUES (?,?,?,?,?)",
                           (user_id, data["patient_no"].strip(), int(data["age"]), data["gender"].strip(), ""))
            else:
                db.execute("INSERT INTO patients(user_id,patient_no,age,gender) VALUES (?,?,?,?)",
                           (user_id, data["patient_no"].strip(), int(data["age"]), data["gender"].strip()))
        return user_id

def get_patient_by_user(user_id):
    with get_db() as db:
        return db.execute("""SELECT p.*,u.first_name,u.middle_name,u.last_name,u.phone,u.email,u.username
                            FROM patients p JOIN users u ON p.user_id=u.id WHERE p.user_id=?""", (user_id,)).fetchone()

def get_doctor_by_user(user_id):
    with get_db() as db:
        return db.execute("""SELECT d.*,u.first_name,u.middle_name,u.last_name,u.phone,u.email,u.username
                            FROM doctors d JOIN users u ON d.user_id=u.id WHERE d.user_id=?""", (user_id,)).fetchone()

def list_doctors(department=None):
    with get_db() as db:
        if department and department != "All Departments":
            return db.execute("""SELECT d.*,u.first_name,u.last_name FROM doctors d JOIN users u ON d.user_id=u.id
                                WHERE u.status='approved' AND d.department=? ORDER BY u.first_name,u.last_name""", (department,)).fetchall()
        return db.execute("""SELECT d.*,u.first_name,u.last_name FROM doctors d JOIN users u ON d.user_id=u.id
                            WHERE u.status='approved' ORDER BY u.first_name,u.last_name""").fetchall()

def find_matching_doctors(disease, department=None):
    # Matching is based on the doctor's registered specialty/department.
    mapping = {
        "General Check-up": ["General Medicine"], "Fever / Flu": ["General Medicine", "Pediatrics"],
        "Malaria": ["General Medicine", "Infectious Diseases"], "Hypertension": ["General Medicine", "Cardiology"],
        "Diabetes": ["General Medicine"], "Heart / Cardiac Condition": ["Cardiology"],
        "Asthma / Respiratory Condition": ["Pulmonology", "General Medicine"], "Skin Condition": ["Dermatology"],
        "Eye Problem": ["Ophthalmology"], "Ear, Nose or Throat Problem": ["ENT"],
        "Bone / Joint Problem": ["Orthopedics"], "Stomach / Digestive Problem": ["Gastroenterology", "General Medicine"],
        "Dental Problem": ["Dental"], "Pregnancy / Maternal Care": ["Gynecology / Obstetrics"],
        "Child Health": ["Pediatrics"], "Mental Health Concern": ["Psychiatry"],
        "Injury / Trauma": ["Emergency / Trauma", "Orthopedics"], "Infection": ["Infectious Diseases", "General Medicine"],
        "Kidney / Urinary Problem": ["Urology"], "Other": ["General Medicine"]
    }
    specialties = mapping.get(disease, ["General Medicine"])
    with get_db() as db:
        placeholders = ",".join("?" for _ in specialties)
        sql = f"""SELECT d.*,u.first_name,u.last_name FROM doctors d JOIN users u ON d.user_id=u.id
                   WHERE u.status='approved' AND d.specialty IN ({placeholders})"""
        args = list(specialties)
        if department and department != "All Departments":
            sql += " AND d.department=?"
            args.append(department)
        sql += " ORDER BY u.first_name,u.last_name"
        return db.execute(sql, args).fetchall()

def create_appointment(patient_id, doctor_id, disease, reason, appointment_date, appointment_time):
    with get_db() as db:
        doctor = db.execute("""SELECT d.id FROM doctors d JOIN users u ON d.user_id=u.id
                              WHERE d.id=? AND u.status='approved'""", (doctor_id,)).fetchone()
        if not doctor:
            raise ValueError("The selected doctor is not currently available for booking.")
        duplicate = db.execute("""SELECT 1 FROM appointments WHERE patient_id=? AND appointment_date=?
                                 AND status NOT IN ('cancelled','rejected')""", (patient_id, appointment_date)).fetchone()
        if duplicate:
            raise ValueError("You already have an active appointment on this date.")
        clash = db.execute("""SELECT 1 FROM appointments WHERE doctor_id=? AND appointment_date=? AND appointment_time=?
                             AND status NOT IN ('cancelled','rejected')""", (doctor_id, appointment_date, appointment_time)).fetchone()
        if clash:
            raise ValueError("That doctor already has an appointment at the selected date and time.")
        return db.execute("""INSERT INTO appointments(patient_id,doctor_id,disease,reason,appointment_date,appointment_time,status)
                            VALUES (?,?,?,?,?,?, 'waiting')""",
                          (patient_id, doctor_id, disease, reason.strip(), appointment_date, appointment_time)).lastrowid

def patient_appointments(patient_id):
    with get_db() as db:
        return db.execute("""SELECT a.*,d.specialty,d.department,u.first_name AS doctor_first,u.last_name AS doctor_last
                            FROM appointments a JOIN doctors d ON a.doctor_id=d.id JOIN users u ON d.user_id=u.id
                            WHERE a.patient_id=? ORDER BY a.appointment_date DESC,a.appointment_time DESC,a.id DESC""", (patient_id,)).fetchall()

def doctor_appointments(doctor_id, statuses=None):
    with get_db() as db:
        sql = """SELECT a.*,p.patient_no,p.age,p.gender,u.first_name,u.middle_name,u.last_name,u.phone
                 FROM appointments a JOIN patients p ON a.patient_id=p.id JOIN users u ON p.user_id=u.id
                 WHERE a.doctor_id=?"""
        args = [doctor_id]
        if statuses:
            sql += " AND a.status IN (" + ",".join("?" for _ in statuses) + ")"
            args.extend(statuses)
        sql += " ORDER BY a.appointment_date,a.appointment_time,a.id"
        return db.execute(sql, args).fetchall()

def next_doctor_appointment(doctor_id):
    rows = doctor_appointments(doctor_id, ["waiting", "approved", "serving"])
    return rows[0] if rows else None

def update_appointment_status(appointment_id, status):
    allowed = {"waiting", "approved", "serving", "completed", "cancelled", "rejected"}
    if status not in allowed:
        raise ValueError("Invalid appointment status.")
    with get_db() as db:
        row = db.execute("SELECT * FROM appointments WHERE id=?", (appointment_id,)).fetchone()
        if not row:
            raise ValueError("Appointment not found.")
        if status == "serving":
            active = db.execute("SELECT id FROM appointments WHERE doctor_id=? AND status='serving'", (row["doctor_id"],)).fetchone()
            if active and active["id"] != appointment_id:
                raise ValueError("Finish the current patient before attending the next patient.")
            db.execute("UPDATE appointments SET status='serving',started_at=CURRENT_TIMESTAMP WHERE id=?", (appointment_id,))
        elif status == "completed":
            db.execute("UPDATE appointments SET status='completed',completed_at=CURRENT_TIMESTAMP WHERE id=?", (appointment_id,))
        else:
            db.execute("UPDATE appointments SET status=? WHERE id=?", (status, appointment_id))

def cancel_appointment(appointment_id, patient_id):
    with get_db() as db:
        row = db.execute("SELECT status FROM appointments WHERE id=? AND patient_id=?", (appointment_id, patient_id)).fetchone()
        if not row:
            raise ValueError("Appointment not found.")
        if row["status"] in ("completed", "cancelled", "rejected", "serving"):
            raise ValueError("This appointment can no longer be cancelled.")
        db.execute("UPDATE appointments SET status='cancelled' WHERE id=?", (appointment_id,))

def pending_users():
    with get_db() as db:
        return db.execute("""SELECT u.*,d.license_no,d.specialty,d.department,p.patient_no,p.age,p.gender
                            FROM users u LEFT JOIN doctors d ON d.user_id=u.id LEFT JOIN patients p ON p.user_id=u.id
                            WHERE u.status='pending' ORDER BY u.created_at""").fetchall()

def set_user_status(user_id, status):
    with get_db() as db:
        db.execute("UPDATE users SET status=? WHERE id=?", (status, user_id))

def admin_users():
    with get_db() as db:
        return db.execute("""SELECT u.*,d.license_no,d.specialty,d.department,p.patient_no,p.age,p.gender
                            FROM users u LEFT JOIN doctors d ON d.user_id=u.id LEFT JOIN patients p ON p.user_id=u.id
                            ORDER BY u.role,u.first_name,u.last_name""").fetchall()

def all_appointments():
    with get_db() as db:
        return db.execute("""SELECT a.*,pu.first_name AS patient_first,pu.last_name AS patient_last,
                                   du.first_name AS doctor_first,du.last_name AS doctor_last,d.specialty,d.department
                            FROM appointments a JOIN patients p ON a.patient_id=p.id JOIN users pu ON p.user_id=pu.id
                            JOIN doctors d ON a.doctor_id=d.id JOIN users du ON d.user_id=du.id
                            ORDER BY a.appointment_date DESC,a.appointment_time DESC,a.id DESC""").fetchall()

import re
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import date
from pathlib import Path
import database as db

BG="#eef3f8"; NAVY="#16324f"; BLUE="#2563eb"; GREEN="#16834b"; RED="#c0392b"; PURPLE="#7c3aed"; WHITE="#ffffff"
ROLES=["Administrator","Doctor","Patient"]
DEPARTMENTS=["All Departments","General Medicine","Cardiology","Dermatology","Ophthalmology","ENT","Orthopedics","Pediatrics","Gynecology / Obstetrics","Psychiatry","Dental","Urology","Pulmonology","Neurology","Gastroenterology","Emergency / Trauma","Infectious Diseases"]
SPECIALTIES=DEPARTMENTS[1:]
DISEASES=["General Check-up","Fever / Flu","Malaria","Hypertension","Diabetes","Heart / Cardiac Condition","Asthma / Respiratory Condition","Skin Condition","Eye Problem","Ear, Nose or Throat Problem","Bone / Joint Problem","Stomach / Digestive Problem","Dental Problem","Pregnancy / Maternal Care","Child Health","Mental Health Concern","Injury / Trauma","Infection","Kidney / Urinary Problem","Other"]
PASSWORD_RULE=re.compile(r"^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[^A-Za-z0-9]).{8,}$")

def valid_password(p): return bool(PASSWORD_RULE.match(p))

class HospitalApp(tk.Tk):
    def __init__(self):
        super().__init__(); self.title("Hospital Patient Appointment & Queue Management System"); self.geometry("1240x760"); self.minsize(1050,680); self.configure(bg=BG); self.current_user=None; self.logo=None; self.load_logo(); self.show_welcome()
    def load_logo(self):
        p=Path(__file__).with_name("hospital_logo.png")
        if p.exists():
            try: self.logo=tk.PhotoImage(file=str(p))
            except tk.TclError: self.logo=None
    def clear(self):
        for w in self.winfo_children(): w.destroy()
    def button(self,parent,text,command,bg=BLUE,width=18):
        return tk.Button(parent,text=text,command=command,bg=bg,fg=WHITE,activebackground=bg,activeforeground=WHITE,relief="flat",font=("Segoe UI",10,"bold"),padx=8,pady=7,width=width,cursor="hand2")
    def header(self,parent,title,subtitle=""):
        f=tk.Frame(parent,bg=NAVY); f.pack(fill="x")
        if self.logo: tk.Label(f,image=self.logo,bg=NAVY).pack(side="left",padx=18,pady=8)
        box=tk.Frame(f,bg=NAVY); box.pack(side="left",pady=12)
        tk.Label(box,text=title,bg=NAVY,fg=WHITE,font=("Segoe UI",20,"bold")).pack(anchor="w")
        if subtitle: tk.Label(box,text=subtitle,bg=NAVY,fg="#d8e5f1",font=("Segoe UI",10)).pack(anchor="w")
    def show_welcome(self):
        self.clear(); root=tk.Frame(self,bg=BG); root.pack(fill="both",expand=True)
        left=tk.Frame(root,bg=NAVY,width=500); left.pack(side="left",fill="y")
        if self.logo: tk.Label(left,image=self.logo,bg=NAVY).pack(pady=(95,20))
        tk.Label(left,text="HOSPITAL",bg=NAVY,fg=WHITE,font=("Segoe UI",34,"bold")).pack()
        tk.Label(left,text="Patient Appointment & Queue\nManagement System",bg=NAVY,fg="#d8e5f1",font=("Segoe UI",16),justify="center").pack(pady=10)
        tk.Label(left,text="Secure • Simple • Patient-Centred",bg=NAVY,fg="#9fb5c8",font=("Segoe UI",10)).pack(pady=20)
        card=tk.Frame(root,bg=WHITE,bd=1,relief="solid"); card.place(relx=.70,rely=.5,anchor="center",width=430,height=440)
        tk.Label(card,text="Welcome",bg=WHITE,fg=NAVY,font=("Segoe UI",26,"bold")).pack(pady=(45,8))
        tk.Label(card,text="Choose what you want to do",bg=WHITE,fg="#64748b",font=("Segoe UI",11)).pack(pady=(0,28))
        self.button(card,"LOGIN",self.login_screen,width=28).pack(pady=9)
        self.button(card,"REGISTRATION",self.registration_selector,bg=GREEN,width=28).pack(pady=9)
        self.button(card,"EXIT",self.destroy,bg=RED,width=28).pack(pady=9)
        tk.Label(card,text="Administrator: admin / Admin@123",bg=WHITE,fg="#64748b",font=("Segoe UI",9)).pack(side="bottom",pady=25)
    def login_screen(self):
        self.clear(); self.header(self,"LOGIN","Select your user type, then enter your credentials.")
        card=tk.Frame(self,bg=WHITE,bd=1,relief="solid"); card.place(relx=.5,rely=.52,anchor="center",width=520,height=470)
        tk.Label(card,text="Role",bg=WHITE,fg=NAVY,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=60,pady=(35,4))
        role=ttk.Combobox(card,values=ROLES,state="readonly"); role.pack(fill="x",padx=60,ipady=7); role.current(2)
        tk.Label(card,text="Username",bg=WHITE,fg=NAVY,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=60,pady=(18,4)); user=ttk.Entry(card); user.pack(fill="x",padx=60,ipady=7)
        tk.Label(card,text="Password",bg=WHITE,fg=NAVY,font=("Segoe UI",11,"bold")).pack(anchor="w",padx=60,pady=(18,4))
        pw_frame=tk.Frame(card,bg=WHITE); pw_frame.pack(fill="x",padx=60)
        pw=ttk.Entry(pw_frame,show="•"); pw.pack(side="left",fill="x",expand=True,ipady=7)
        def toggle_login_password():
            if pw.cget("show"):
                pw.configure(show=""); pw_toggle.configure(text="HIDE")
            else:
                pw.configure(show="•"); pw_toggle.configure(text="SHOW")
        pw_toggle=tk.Button(pw_frame,text="SHOW",command=toggle_login_password,bg="#64748b",fg=WHITE,activebackground="#475569",activeforeground=WHITE,relief="flat",font=("Segoe UI",9,"bold"),width=7,cursor="hand2")
        pw_toggle.pack(side="right",padx=(6,0),ipady=5)
        def do_login():
            if not user.get().strip() or not pw.get(): messagebox.showwarning("Login","Enter username and password."); return
            r=role.get().lower(); r={"administrator":"admin","doctor":"doctor","patient":"patient"}[r]
            found=db.authenticate(user.get(),pw.get(),r)
            if not found: messagebox.showerror("Login failed","Invalid credentials, role mismatch, or the account has not yet been approved by an administrator."); return
            self.current_user=found; {"admin":self.admin_dashboard,"doctor":self.doctor_dashboard,"patient":self.patient_dashboard}[r]()
        self.button(card,"LOGIN",do_login,width=24).pack(pady=25); self.button(card,"BACK",self.show_welcome,bg="#64748b",width=24).pack()
    def registration_selector(self):
        self.clear(); self.header(self,"REGISTRATION","Select the account type to register.")
        card=tk.Frame(self,bg=WHITE,bd=1,relief="solid"); card.place(relx=.5,rely=.52,anchor="center",width=520,height=390)
        tk.Label(card,text="Register As",bg=WHITE,fg=NAVY,font=("Segoe UI",12,"bold")).pack(pady=(40,8))
        role=ttk.Combobox(card,values=ROLES,state="readonly"); role.pack(fill="x",padx=70,ipady=8); role.current(2)
        def go():
            selected_role = role.get()
            if not selected_role:
                messagebox.showwarning("Registration", "Select a role first.", parent=card); return
            self.registration_form({"Administrator":"admin","Doctor":"doctor","Patient":"patient"}[selected_role])
        self.button(card,"CONTINUE TO REGISTRATION",go,bg=GREEN,width=28).pack(pady=25); self.button(card,"BACK",self.show_welcome,bg="#64748b",width=28).pack()
    def registration_form(self,role,admin_created=False):
        win=tk.Toplevel(self); win.title(f"{role.title()} Registration"); win.geometry("760x720"); win.configure(bg=BG); win.grab_set()
        self.header(win,f"{role.upper()} REGISTRATION",
                    "Administrator-created accounts are approved immediately." if admin_created
                    else "Complete the details below. Doctor and patient accounts require administrator approval before login.")
        canvas=tk.Canvas(win,bg=BG,highlightthickness=0); canvas.pack(side="left",fill="both",expand=True); bar=ttk.Scrollbar(win,orient="vertical",command=canvas.yview); bar.pack(side="right",fill="y"); canvas.configure(yscrollcommand=bar.set)
        f=tk.Frame(canvas,bg=BG); canvas.create_window((370,0),window=f,anchor="n"); f.bind("<Configure>",lambda e:canvas.configure(scrollregion=canvas.bbox("all")))
        fields={}
        def entry(label,key,password=False):
            tk.Label(f,text=label,bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=60,pady=(10,2))
            if password:
                pf=tk.Frame(f,bg=BG); pf.pack(fill="x",padx=60)
                e=ttk.Entry(pf,show="•"); e.pack(side="left",fill="x",expand=True,ipady=6)
                def toggle_password():
                    if e.cget("show"):
                        e.configure(show=""); toggle.configure(text="HIDE")
                    else:
                        e.configure(show="•"); toggle.configure(text="SHOW")
                toggle=tk.Button(pf,text="SHOW",command=toggle_password,bg="#64748b",fg=WHITE,activebackground="#475569",activeforeground=WHITE,relief="flat",font=("Segoe UI",9,"bold"),width=7,cursor="hand2")
                toggle.pack(side="right",padx=(6,0),ipady=4)
            else:
                e=ttk.Entry(f); e.pack(fill="x",padx=60,ipady=6)
            fields[key]=e
        entry("First Name","first_name"); entry("Middle Name","middle_name"); entry("Last Name","last_name"); entry("Phone","phone"); entry("Email","email"); entry("Username","username"); entry("Password","password",True)
        if role=="doctor":
            entry("Medical License Number","license_no"); self.combo(f,"Professional Specialty",SPECIALTIES,fields,"specialty"); self.combo(f,"Department",SPECIALTIES,fields,"department")
        elif role=="patient":
            entry("Patient Number","patient_no"); entry("Age","age"); self.combo(f,"Gender",["Male","Female","Other"],fields,"gender")
        tk.Label(f,text="Password: minimum 8 characters with uppercase, lowercase, number and special character.",bg=BG,fg=RED,font=("Segoe UI",9)).pack(anchor="w",padx=60,pady=10)
        def submit():
            data={k:v.get().strip() for k,v in fields.items()}
            req=["first_name","last_name","username","password"]+(["license_no","specialty","department"] if role=="doctor" else ["patient_no","age","gender"] if role=="patient" else [])
            if any(not data.get(x) for x in req): messagebox.showwarning("Missing information","Please complete all required fields.",parent=win); return
            if not valid_password(data["password"]): messagebox.showerror("Password","Password does not meet the stated requirements.",parent=win); return
            if role=="patient":
                try:
                    if int(data["age"])<0 or int(data["age"])>120: raise ValueError
                except ValueError: messagebox.showerror("Age","Enter a valid age.",parent=win); return
            try:
                # Public doctor/patient registrations remain pending until an
                # administrator explicitly approves them. Accounts created directly
                # by an administrator are approved immediately.
                registration_status = "approved" if admin_created else "pending"
                db.register_user(data,role,status=registration_status)
                if admin_created:
                    msg = "Administrator account created and approved successfully." if role == "admin" else f"{role.title()} account created and approved successfully."
                else:
                    msg = f"{role.title()} registration submitted successfully. An administrator must approve the account before you can log in."
                messagebox.showinfo("Registration successful", msg, parent=win); win.destroy()
            except Exception as e: messagebox.showerror("Registration failed",str(e),parent=win)
        self.button(f,"SUBMIT REGISTRATION",submit,bg=GREEN,width=25).pack(pady=(15,8)); self.button(f,"CLOSE",win.destroy,bg="#64748b",width=25).pack(pady=(0,25))
    def combo(self,parent,label,values,fields,key):
        tk.Label(parent,text=label,bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",padx=60,pady=(10,2)); c=ttk.Combobox(parent,values=values,state="readonly"); c.pack(fill="x",padx=60,ipady=6); c.current(0); fields[key]=c
    def logout(self): self.current_user=None; self.show_welcome()
    def patient_dashboard(self):
        self.clear(); p=db.get_patient_by_user(self.current_user["id"]); self.header(self,f"PATIENT DASHBOARD — {p['first_name']} {p['last_name']}","Book, review or cancel your appointments.")
        nav=tk.Frame(self,bg=WHITE); nav.pack(fill="x"); self.button(nav,"DASHBOARD",self.patient_dashboard,bg=NAVY).pack(side="left",padx=8,pady=8); self.button(nav,"BOOK APPOINTMENT",self.book_appointment,bg=GREEN,width=20).pack(side="left",padx=8,pady=8); self.button(nav,"LOGOUT",self.logout,bg=RED,width=12).pack(side="right",padx=8,pady=8)
        body=tk.Frame(self,bg=BG); body.pack(fill="both",expand=True,padx=20,pady=18)
        tk.Label(body,text=f"Patient No: {p['patient_no']}   |   Phone: {p['phone'] or '-'}",bg=BG,fg="#64748b").pack(anchor="w",pady=(0,12))
        tk.Label(body,text="MY APPOINTMENTS",bg=BG,fg=NAVY,font=("Segoe UI",15,"bold")).pack(anchor="w")
        tree=self.make_tree(body,("id","doctor","specialty","department","date","time","status"),["ID","Doctor","Specialty","Department","Date","Time","Status"],[55,190,160,180,100,100,120],12)
        for a in db.patient_appointments(p["id"]): tree.insert("","end",values=(a["id"],f"Dr. {a['doctor_first']} {a['doctor_last']}",a["specialty"],a["department"],a["appointment_date"],a["appointment_time"],a["status"].upper()))
        controls=tk.Frame(body,bg=BG); controls.pack(fill="x",pady=10)
        def cancel():
            s=tree.selection()
            if not s: messagebox.showwarning("Select","Select an appointment first."); return
            aid=tree.item(s[0])["values"][0]
            if not messagebox.askyesno("Cancel appointment","Are you sure you want to cancel this appointment?"): return
            try: db.cancel_appointment(aid,p["id"]); messagebox.showinfo("Cancelled","Appointment cancelled successfully."); self.patient_dashboard()
            except Exception as e: messagebox.showerror("Cannot cancel",str(e))
        self.button(controls,"CANCEL SELECTED APPOINTMENT",cancel,bg=RED,width=28).pack(side="left")
    def book_appointment(self):
        p=db.get_patient_by_user(self.current_user["id"]); win=tk.Toplevel(self); win.title("Book Appointment"); win.geometry("720x760"); win.configure(bg=BG); win.grab_set()
        self.header(win,"BOOK APPOINTMENT","Doctors shown here come directly from approved doctor registrations.")
        f=tk.Frame(win,bg=BG); f.pack(fill="both",expand=True,padx=65,pady=18)
        self.combo(f,"Disease / Condition",DISEASES,{},"disease")
        disease_combo=f.winfo_children()[-1]
        tk.Label(f,text="Department (optional)",bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(12,2)); dept=ttk.Combobox(f,values=DEPARTMENTS,state="readonly"); dept.pack(fill="x",ipady=6); dept.current(0)
        tk.Label(f,text="Registered Doctor",bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(12,2)); doctor=ttk.Combobox(f,state="readonly"); doctor.pack(fill="x",ipady=6)
        doctors=[]
        def refresh_doctors(*_):
            nonlocal doctors
            # Show all approved registered doctors. The patient can see the professional
            # specialty/department beside each doctor's name and select the doctor directly.
            doctors=db.list_doctors(dept.get())
            doctor["values"]=[f"Dr. {x['first_name']} {x['last_name']} — {x['specialty']} ({x['department']})" for x in doctors]
            if doctors: doctor.current(0)
            else: doctor.set("")
        disease_combo.bind("<<ComboboxSelected>>",refresh_doctors); dept.bind("<<ComboboxSelected>>",refresh_doctors); refresh_doctors()
        tk.Label(f,text="Appointment Date (YYYY-MM-DD)",bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(12,2)); dentry=ttk.Entry(f); dentry.pack(fill="x",ipady=6); dentry.insert(0,date.today().isoformat())
        tk.Label(f,text="Appointment Time (e.g. 09:00 AM)",bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(12,2)); tentry=ttk.Entry(f); tentry.pack(fill="x",ipady=6); tentry.insert(0,"09:00 AM")
        tk.Label(f,text="Reason / Notes",bg=BG,fg=NAVY,font=("Segoe UI",10,"bold")).pack(anchor="w",pady=(12,2)); reason=tk.Text(f,height=4); reason.pack(fill="x")
        def book():
            if not doctors:
                messagebox.showwarning("Doctor","No approved registered doctor is available. Ask the administrator to approve/register a doctor.",parent=win); return
            try:
                if date.fromisoformat(dentry.get().strip())<date.today(): raise ValueError("Appointment date cannot be in the past.")
                db.create_appointment(p["id"],doctors[doctor.current()]["id"],disease_combo.get(),reason.get("1.0","end").strip(),dentry.get().strip(),tentry.get().strip())
                messagebox.showinfo("Booked","Appointment booked successfully. The doctor will see it in sequence.",parent=win); win.destroy(); self.patient_dashboard()
            except Exception as e: messagebox.showerror("Booking failed",str(e),parent=win)
        button_frame=tk.Frame(win,bg=BG)
        button_frame.pack(fill="x",padx=65,pady=(0,24))
        self.button(button_frame,"MAKE APPOINTMENT",book,bg=GREEN,width=25).pack(side="left",padx=(0,10))
        self.button(button_frame,"CANCEL",win.destroy,bg=RED,width=18).pack(side="left")
    def doctor_dashboard(self):
        self.clear(); d=db.get_doctor_by_user(self.current_user["id"]); self.header(self,f"DOCTOR DASHBOARD — Dr. {d['first_name']} {d['last_name']}",f"{d['specialty']} | {d['department']} | License: {d['license_no']}")
        nav=tk.Frame(self,bg=WHITE); nav.pack(fill="x"); self.button(nav,"REFRESH QUEUE",self.doctor_dashboard,bg=NAVY,width=18).pack(side="left",padx=8,pady=8); self.button(nav,"LOGOUT",self.logout,bg=RED,width=12).pack(side="right",padx=8,pady=8)
        body=tk.Frame(self,bg=BG); body.pack(fill="both",expand=True,padx=20,pady=18)
        next_a=db.next_doctor_appointment(d["id"])
        banner=tk.Frame(body,bg=WHITE,bd=1,relief="solid"); banner.pack(fill="x",pady=(0,14))
        if next_a:
            tk.Label(banner,text=f"NEXT PATIENT  •  Appointment #{next_a['id']}",bg=WHITE,fg=BLUE,font=("Segoe UI",12,"bold")).pack(anchor="w",padx=18,pady=(12,2)); tk.Label(banner,text=f"{next_a['first_name']} {next_a['last_name']}  |  {next_a['patient_no']}  |  {next_a['appointment_date']} {next_a['appointment_time']}",bg=WHITE,fg=NAVY,font=("Segoe UI",16,"bold")).pack(anchor="w",padx=18); tk.Label(banner,text=f"Reason: {next_a['reason'] or '-'}",bg=WHITE,fg="#64748b").pack(anchor="w",padx=18,pady=(2,12))
        else: tk.Label(banner,text="No waiting appointments",bg=WHITE,fg=GREEN,font=("Segoe UI",14,"bold")).pack(padx=18,pady=20)
        tk.Label(body,text="APPOINTMENT QUEUE — ATTEND IN ORDER",bg=BG,fg=NAVY,font=("Segoe UI",15,"bold")).pack(anchor="w")
        tree=self.make_tree(body,("id","queue","patient","date","time","disease","status"),["ID","Queue","Patient","Date","Time","Condition","Status"],[55,70,190,100,100,230,120],10)
        rows=db.doctor_appointments(d["id"],["waiting","approved","serving"])
        for i,a in enumerate(rows,1): tree.insert("","end",values=(a["id"],i,f"{a['first_name']} {a['last_name']}",a["appointment_date"],a["appointment_time"],a["disease"],a["status"].upper()))
        controls=tk.Frame(body,bg=BG); controls.pack(fill="x",pady=10)
        def selected():
            s=tree.selection()
            if not s: messagebox.showwarning("Select","Select the next appointment in the queue."); return None
            return tree.item(s[0])["values"][0]
        def start():
            aid=selected()
            if aid:
                try: db.update_appointment_status(aid,"serving"); self.doctor_dashboard()
                except Exception as e: messagebox.showerror("Cannot attend",str(e))
        def finish():
            aid=selected()
            if aid:
                try: db.update_appointment_status(aid,"completed"); messagebox.showinfo("Completed","Patient attended successfully. The next patient is now ready."); self.doctor_dashboard()
                except Exception as e: messagebox.showerror("Cannot complete",str(e))
        self.button(controls,"START / ATTEND PATIENT",start,bg=BLUE,width=24).pack(side="left",padx=4); self.button(controls,"FINISH & NEXT PATIENT",finish,bg=GREEN,width=24).pack(side="left",padx=4)
        tk.Label(body,text="The system permits only one SERVING patient per doctor and orders the queue by appointment date, time and booking ID.",bg=BG,fg="#64748b").pack(anchor="w")
        tk.Label(body,text="COMPLETED APPOINTMENTS",bg=BG,fg=NAVY,font=("Segoe UI",13,"bold")).pack(anchor="w",pady=(16,5)); past=self.make_tree(body,("id","patient","condition","completed"),["ID","Patient","Condition","Completed At"],[55,240,260,220],5)
        for a in db.doctor_appointments(d["id"],["completed"]): past.insert("","end",values=(a["id"],f"{a['first_name']} {a['last_name']}",a["disease"],a["completed_at"] or ""))
    def admin_dashboard(self):
        self.clear(); self.header(self,"ADMINISTRATOR DASHBOARD","Manage registrations, doctors, patients and appointments.")
        nav=tk.Frame(self,bg=WHITE); nav.pack(fill="x")
        self.button(nav,"REFRESH",self.admin_dashboard,bg=NAVY,width=12).pack(side="left",padx=6,pady=8)
        self.button(nav,"REGISTER DOCTOR",lambda:self.registration_form("doctor",admin_created=True),bg=GREEN,width=18).pack(side="left",padx=6,pady=8)
        self.button(nav,"REGISTER PATIENT",lambda:self.registration_form("patient",admin_created=True),bg=GREEN,width=18).pack(side="left",padx=6,pady=8)
        self.button(nav,"REGISTER ADMIN",lambda:self.registration_form("admin",admin_created=True),bg=PURPLE,width=17).pack(side="left",padx=6,pady=8)
        self.button(nav,"LOGOUT",self.logout,bg=RED,width=12).pack(side="right",padx=8,pady=8)
        body=tk.Frame(self,bg=BG); body.pack(fill="both",expand=True,padx=20,pady=18)
        with db.get_db() as c:
            stats=[("PATIENTS",c.execute("SELECT count(*) c FROM users WHERE role='patient' AND status='approved'").fetchone()["c"],GREEN),("DOCTORS",c.execute("SELECT count(*) c FROM users WHERE role='doctor' AND status='approved'").fetchone()["c"],PURPLE),("PENDING",c.execute("SELECT count(*) c FROM users WHERE status='pending'").fetchone()["c"],"#d97706"),("ACTIVE APPOINTMENTS",c.execute("SELECT count(*) c FROM appointments WHERE status IN ('waiting','approved','serving')").fetchone()["c"],BLUE)]
        cards=tk.Frame(body,bg=BG); cards.pack(fill="x",pady=(0,12))
        for title,val,color in stats:
            c=tk.Frame(cards,bg=WHITE,bd=1,relief="solid"); c.pack(side="left",fill="both",expand=True,padx=5); tk.Label(c,text=title,bg=WHITE,fg="#64748b",font=("Segoe UI",9,"bold")).pack(pady=(10,1)); tk.Label(c,text=str(val),bg=WHITE,fg=color,font=("Segoe UI",23,"bold")).pack(pady=(0,8))
        # Registration is deliberately limited to the three actual system roles.
        # Administrators can create Doctor, Patient, or Administrator accounts directly.
        tabs=ttk.Notebook(body); tabs.pack(fill="both",expand=True)
        pending=tk.Frame(tabs,bg=BG); docs=tk.Frame(tabs,bg=BG); pats=tk.Frame(tabs,bg=BG); apps=tk.Frame(tabs,bg=BG)
        tabs.add(pending,text="PENDING REGISTRATIONS"); tabs.add(docs,text="DOCTORS"); tabs.add(pats,text="PATIENTS"); tabs.add(apps,text="APPOINTMENTS")
        self.populate_pending(pending); self.populate_doctors(docs); self.populate_patients(pats); self.populate_appointments(apps)
    def populate_pending(self,parent):
        t=self.make_tree(parent,("id","name","role","username","detail","status"),["ID","Name","Role","Username","Specialty / Patient No.","Status"],[55,190,100,140,260,100],10)
        for u in db.pending_users(): t.insert("","end",values=(u["id"],f"{u['first_name']} {u['last_name']}",u["role"].title(),u["username"],u["specialty"] or u["patient_no"] or "",u["status"].upper()))
        b=tk.Frame(parent,bg=BG); b.pack(fill="x",padx=10)
        def change(status):
            s=t.selection()
            if not s: messagebox.showwarning("Select","Select a registration first."); return
            db.set_user_status(t.item(s[0])["values"][0],status); self.admin_dashboard()
        self.button(b,"APPROVE",lambda:change("approved"),bg=GREEN,width=15).pack(side="left",padx=4,pady=8); self.button(b,"REJECT",lambda:change("rejected"),bg=RED,width=15).pack(side="left",padx=4,pady=8)
    def populate_doctors(self,parent):
        t=self.make_tree(parent,("id","name","license","specialty","department","phone","status"),["ID","Doctor","License","Specialty","Department","Phone","Status"],[55,190,130,180,180,130,100])
        for u in db.admin_users():
            if u["role"]=="doctor": t.insert("","end",values=(u["id"],f"Dr. {u['first_name']} {u['last_name']}",u["license_no"] or "",u["specialty"] or "",u["department"] or "",u["phone"] or "",u["status"].upper()))
    def populate_patients(self,parent):
        t=self.make_tree(parent,("id","name","patient","age","gender","phone","status"),["ID","Patient","Patient No.","Age","Gender","Phone","Status"],[55,200,130,70,90,140,100])
        for u in db.admin_users():
            if u["role"]=="patient": t.insert("","end",values=(u["id"],f"{u['first_name']} {u['last_name']}",u["patient_no"] or "",u["age"] or "",u["gender"] or "",u["phone"] or "",u["status"].upper()))
    def populate_appointments(self,parent):
        t=self.make_tree(parent,("id","patient","doctor","specialty","date","time","status"),["ID","Patient","Doctor","Specialty","Date","Time","Status"],[55,190,190,180,100,100,110])
        for a in db.all_appointments(): t.insert("","end",values=(a["id"],f"{a['patient_first']} {a['patient_last']}",f"Dr. {a['doctor_first']} {a['doctor_last']}",a["specialty"],a["appointment_date"],a["appointment_time"],a["status"].upper()))
    def make_tree(self,parent,columns,heads,widths=None,height=12):
        wrap=tk.Frame(parent,bg=BG); wrap.pack(fill="both",expand=True,padx=8,pady=8); t=ttk.Treeview(wrap,columns=columns,show="headings",height=height)
        for i,c in enumerate(columns): t.heading(c,text=heads[i]); t.column(c,width=widths[i] if widths else 130,anchor="w")
        sy=ttk.Scrollbar(wrap,orient="vertical",command=t.yview); t.configure(yscrollcommand=sy.set); t.pack(side="left",fill="both",expand=True); sy.pack(side="right",fill="y"); return t

if __name__=="__main__":
    db.init_db(); db.seed_admin(); HospitalApp().mainloop()

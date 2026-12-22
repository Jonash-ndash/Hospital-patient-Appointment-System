# Hospital Patient Appointment & Queue Management System

A desktop hospital appointment system built with **Python + Tkinter + SQLite**.

## Updated workflow

1. Welcome screen: choose **Login** or **Registration**.
2. Both screens use a **Role dropdown**: Administrator, Doctor, Patient.
3. Doctor registration stores the doctor's **name, license, specialty and department**.
4. Doctor and patient self-registration creates a PENDING account. The account cannot log in until an administrator approves it. Patient booking reads approved doctors directly from the database and filters them by the selected condition/department.
5. Doctors see all their appointments in chronological **queue order** and attend patients sequentially.
6. Only one patient can be **SERVING** for a doctor at a time.
7. After **FINISH & NEXT PATIENT**, the next patient becomes the first queue item.
8. Patients can view appointments and **cancel eligible appointments**.
9. Administrator can approve/reject pending doctor and patient registrations and review doctor, patient and appointment records. Accounts created directly by the administrator are approved immediately.
10. A hospital medical logo is included as `hospital_logo.png` and shown on the welcome/login/dashboard headers.

## Run

On Windows with Python installed:

```text
python main.py
```

No third-party package is required to run the application. Tkinter and SQLite are part of standard Python installations.

## Default administrator

- Username: `admin`
- Password: `Admin@123`

Change the default password before using the system outside a classroom/demo environment.

## Database

The SQLite database is `hospital.db`. The application automatically creates/updates the required tables on startup.

import tkinter as tk
from tkinter import messagebox
from database import init_db, seed_admin
from ui import HospitalApp

if __name__ == "__main__":
    init_db()
    seed_admin()
    app = HospitalApp()
    app.mainloop()

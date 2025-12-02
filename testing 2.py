# merged_barangay_app.py
# Merged from: Tes res.py (functionality) + Testing 1.py (UI helpers/colors)
# References: Tes res.py and Testing 1.py. :contentReference[oaicite:2]{index=2} :contentReference[oaicite:3]{index=3}

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import sqlite3
import os
from datetime import datetime, date
import qrcode
from PIL import Image, ImageTk
import json
import hashlib
import cv2
from tkcalendar import DateEntry
import time
import shutil

# -----------------------
# Helper UI utilities (from Testing 1.py)
# -----------------------
def safe_resample():
    try:
        return Image.Resampling.LANCZOS
    except AttributeError:
        return Image.ANTIALIAS

RESAMPLE = safe_resample()


class BarangayApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Resident Records - Merged BRIS")
        self.root.geometry("1300x800")
        self.scanning = False
        self.profile_photo_path = None
        self.profile_label = None
        self.resident_ids = {}
        self.tree = None
        self.list_tree = None
        self.qr_label = None
        self.current_user = None
        self.user_ids = {}
        self.active_menu = None

        # Colors - taken from Testing 1.py (to keep consistent UI)
        self.colors = {
            'primary': '#1e40af',      # Indigo
            'secondary': '#f59e0b',    # Amber
            'success': '#10b981',      # Emerald
            'danger': '#ef4444',
            'warning': '#f97316',
            'info': '#0ea5e9',
            'light': '#f8fafc',
            'dark': '#1e293b',
            'card': '#ffffff',
            'bg': '#f4f6f9',
            'sidebar': '#1e293b',
            'hover': '#334155',
            'accent': '#8b5cf6'
        }

        # ttk style defaults (kept from Tes res)
        self.style = ttk.Style()
        try:
            self.style.theme_use('clam')
        except Exception:
            pass
        self.style.configure("TButton", padding=6, font=("Arial", 11))
        self.root.resizable(True, True)
        self.root.configure(bg="#F5ECE0")
        self.root.minsize(900, 600)

        # Initialize DB and start
        self.init_db()
        self.show_login_screen()

    # ---------- DB ----------
    def init_db(self):
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fname TEXT NOT NULL,
                        mname TEXT,
                        lname TEXT NOT NULL,
                        username TEXT NOT NULL UNIQUE,
                        password TEXT NOT NULL,
                        role TEXT NOT NULL,
                        occupation TEXT
                    )
                ''')
                c.execute('''
                    CREATE TABLE IF NOT EXISTS residents (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fname TEXT,
                        mname TEXT,
                        lname TEXT,
                        suffix TEXT,
                        sex TEXT,
                        bday TEXT,
                        pob TEXT,
                        religion TEXT,
                        citizenship TEXT,
                        street TEXT,
                        zone TEXT,
                        brgy TEXT,
                        mun TEXT,
                        province TEXT,
                        zipcode TEXT,
                        contact TEXT,
                        educational TEXT,
                        occupation TEXT,
                        civil_status TEXT,
                        labor_status TEXT,
                        voter_status TEXT,
                        pwd_status TEXT,
                        four_p TEXT,
                        status TEXT,
                        id_card_no TEXT,
                        profile TEXT,
                        qr_code TEXT
                    )
                ''')
                c.execute('CREATE INDEX IF NOT EXISTS idx_residents_zone ON residents(zone)')
                c.execute("SELECT COUNT(*) FROM users")
                if c.fetchone()[0] == 0:
                    hashed_password = hashlib.sha256("staff123".encode()).hexdigest()
                    roles = [
                        ('Admin', 'One', 'User', 'admin1', hashed_password, 'Admin', 'Admin'),
                        ('Juan', 'Santos', 'Dela Cruz', 'captain1', hashed_password, 'Barangay Captain', 'Barangay Captain'),
                        ('Maria', 'Clara', 'Reyes', 'secretary1', hashed_password, 'Barangay Secretary', 'Barangay Secretary'),
                        ('Pedro', 'Jose', 'Garcia', 'kagawad1', hashed_password, 'Barangay Kagawad', 'Barangay Kagawad'),
                    ]
                    # adapt to table columns
                    for fname, mname, lname, username, pwd, role, occupation in roles:
                        c.execute('INSERT INTO users (fname, mname, lname, username, password, role, occupation) VALUES (?, ?, ?, ?, ?, ?, ?)',
                                  (fname, mname, lname, username, pwd, role, occupation))
                    conn.commit()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to initialize database: {e}")

    # ---------- UI helper functions (from Testing 1.py) ----------
    def lighten_color(self, color, amount=30):
        try:
            c = color.lstrip('#')
            rgb = tuple(int(c[i:i+2], 16) for i in (0, 2, 4))
            rgb = tuple(min(255, x + amount) for x in rgb)
            return f"#{rgb[0]:02x}{rgb[1]:02x}{rgb[2]:02x}"
        except:
            return color

    def create_rounded_button(self, parent, text, command, bg=None, fg="white"):
        bg = bg or self.colors['success']
        btn = tk.Button(parent, text=text, command=command,
                        font=("Segoe UI", 11, "bold"), bg=bg, fg=fg,
                        bd=0, relief="flat", cursor="hand2", padx=14, pady=8)
        def enter(e): btn.config(bg=self.lighten_color(bg, 18))
        def leave(e): btn.config(bg=bg)
        btn.bind("<Enter>", enter)
        btn.bind("<Leave>", leave)
        return btn

    def set_active_menu(self, frame):
        # Set active background for menu
        try:
            if self.active_menu:
                self.active_menu.config(bg=self.colors['sidebar'])
            frame.config(bg=self.colors['secondary'])
            self.active_menu = frame
        except Exception:
            pass

    # ---------- Window clearing ----------
    def clear_window(self, window=None):
        target = window if window else self.root
        for widget in target.winfo_children():
            widget.destroy()

    # ---------- Login screen (Tes res) ----------
    def show_login_screen(self):
        self.clear_window()
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        main_frame = tk.Frame(self.root, bg="#F5ECE0")
        main_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        main_frame.grid_rowconfigure(0, weight=1)
        main_frame.grid_columnconfigure((0, 1), weight=1)

        left_frame = tk.Frame(main_frame, bg="#1A3C34")
        left_frame.grid(row=0, column=0, sticky="nsew")
        left_frame.grid_propagate(False)
        left_frame.grid_rowconfigure(0, weight=1)
        left_frame.grid_columnconfigure(0, weight=1)

        try:
            bg_image = Image.open("images/hyacine1.png")
            self.bg_photo = ImageTk.PhotoImage(bg_image)
            bg_label = tk.Label(left_frame, image=self.bg_photo)
            bg_label.place(relx=0, rely=0, relwidth=1, relheight=1)
        except Exception:
            left_frame.configure(bg="#1A3C34")

        try:
            logo_image = Image.open("images/hyacine2.png")
            logo_image = logo_image.resize((150, 150), RESAMPLE)
            self.logo_photo = ImageTk.PhotoImage(logo_image)
            tk.Label(left_frame, image=self.logo_photo, bg="#1A3C34").place(relx=0.5, rely=0.18, anchor="center")
        except Exception:
            tk.Label(left_frame, text="[Logo Missing]", font=("Arial", 12), fg="white", bg="#1A3C34").place(relx=0.5, rely=0.18, anchor="center")

        tk.Label(left_frame, text="Resident Records", font=("Arial", 24, "bold"), fg="white", bg="#1A3C34").place(relx=0.5, rely=0.36, anchor="center")
        tk.Label(left_frame, text="Staff Portal", font=("Arial", 18), fg="white", bg="#1A3C34").place(relx=0.5, rely=0.44, anchor="center")

        login_frame = tk.Frame(main_frame, bg="white", bd=1, relief="flat")
        login_frame.grid(row=0, column=1, padx=(0, 10), pady=10, sticky="nsew")
        login_frame.grid_propagate(False)
        login_frame.grid_rowconfigure((0, 1, 2, 3, 4), weight=1)
        login_frame.grid_columnconfigure(0, weight=1)

        tk.Label(login_frame, text="Staff Login", font=("Arial", 18, "bold"), bg="white").grid(row=0, column=0, pady=(10, 5), sticky="n")

        login_inner = tk.Frame(login_frame, bg="white")
        login_inner.grid(row=1, column=0, pady=5, padx=20, sticky="nsew")
        login_inner.grid_columnconfigure(0, weight=1)

        tk.Label(login_inner, text="Username", font=("Arial", 11), bg="white").pack(anchor="w")
        self.username_entry = tk.Entry(login_inner, font=("Arial", 11), bd=1, relief="solid")
        self.username_entry.pack(pady=(0, 10), fill="x")
        self.username_entry.bind("<Return>", lambda event: self.login())

        tk.Label(login_inner, text="Password", font=("Arial", 11), bg="white").pack(anchor="w")
        self.password_entry = tk.Entry(login_inner, font=("Arial", 11), bd=1, relief="solid", show="*")
        self.password_entry.pack(pady=(0, 10), fill="x")
        self.password_entry.bind("<Return>", lambda event: self.login())

        self.show_password_var = tk.BooleanVar()
        tk.Checkbutton(login_inner, text="Show Password", variable=self.show_password_var,
                      command=self.toggle_password, bg="white", font=("Arial", 10)).pack(anchor="w", pady=5)

        options_frame = tk.Frame(login_inner, bg="white")
        options_frame.pack(fill="x")
        tk.Checkbutton(options_frame, text="Remember Me", bg="white", font=("Arial", 10)).pack(side="left")
        tk.Label(options_frame, text="Forget Password?", fg="#00A8E8", bg="white", cursor="hand2",
                font=("Arial", 10, "underline")).pack(side="right")

        tk.Button(login_inner, text="Login", font=("Arial", 11), bg=self.colors['primary'], fg="white",
                 command=self.login).pack(pady=20, fill="x")

        tk.Label(login_frame, text="Default credentials: admin1 / staff123", font=("Arial", 9), bg="white").grid(row=4, column=0, pady=(0,10))

    def toggle_password(self):
        self.password_entry.config(show="" if self.show_password_var.get() else "*")

    def login(self):
        username = self.username_entry.get().strip()
        password = hashlib.sha256(self.password_entry.get().encode()).hexdigest()

        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT id, username, role, occupation, fname, mname, lname FROM users WHERE username = ? AND password = ?',
                         (username, password))
                user = c.fetchone()

            if user:
                self.current_user = {
                    'id': user[0],
                    'username': user[1],
                    'role': user[2],
                    'occupation': user[3],
                    'fname': user[4] or '',
                    'mname': user[5] or '',
                    'lname': user[6] or ''
                }
                self.show_main_screen()
            else:
                messagebox.showerror("Error", "Invalid username or password")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Login failed: {str(e)}")

    # ---------- Main screen ----------
    def show_main_screen(self):
        self.clear_window()
        self.root.configure(bg="#F5ECE0")

        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)

        sidebar = tk.Frame(self.root, width=240, bg=self.colors['sidebar'])
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsw")
        sidebar.grid_propagate(False)
        sidebar.grid_rowconfigure(0, weight=0)
        sidebar.grid_columnconfigure(0, weight=1)

        tk.Label(sidebar, text="BRIS", font=("Segoe UI", 22, "bold"), fg=self.colors['secondary'], bg=self.colors['sidebar']).pack(pady=20)
        tk.Label(sidebar, text="Resident Information System", font=("Segoe UI", 9), fg="#94a3b8", bg=self.colors['sidebar']).pack()

        # Menu items (icons as text)
        if self.current_user.get('role') == 'Admin':
            menu_items = [
                ("Account Management", "👷", self.show_account_management),
                ("Settings", "⚙️", self.show_user_settings),
                ("Profile", "👤", self.show_profile),
                ("Log Out", "🚪", self.show_login_screen)
            ]
        else:
            menu_items = [
                ("Dashboard", "📊", self.show_dashboard),
                ("Residents", "👥", self.show_residents),
                ("Resident List", "📋", self.show_resident_list),
                ("Scan QR", "🔍", self.scan_qr_code),
                ("Settings", "⚙️", self.show_user_settings),
                ("Profile", "👤", self.show_profile),
                ("Log Out", "🚪", self.show_login_screen)
            ]

        for icon, text, cmd in menu_items:
            frame = tk.Frame(sidebar, bg=self.colors['sidebar'], cursor="hand2")
            frame.pack(fill="x", pady=4, padx=10)
            label = tk.Label(frame, text=f"{icon}  {text}", font=("Segoe UI", 11, "bold"), fg="white", bg=self.colors['sidebar'], anchor="w", padx=12, pady=10)
            label.pack(fill="x")
            def handler(f=frame, c=cmd): 
                self.set_active_menu(f)
                c()
            frame.bind("<Button-1>", lambda e, h=handler: h())
            label.bind("<Button-1>", lambda e, h=handler: h())
            def enter(e, f=frame): 
                if f != self.active_menu:
                    f.config(bg=self.colors['hover'])
            def leave(e, f=frame): 
                if f != self.active_menu:
                    f.config(bg=self.colors['sidebar'])
            frame.bind("<Enter>", enter)
            frame.bind("<Leave>", leave)
            label.bind("<Enter>", enter)
            label.bind("<Leave>", leave)

        # Header
        header = tk.Frame(self.root, bg=self.colors['primary'], height=68)
        header.grid(row=0, column=1, sticky="ew")
        header.grid_propagate(False)
        tk.Label(header, text="Resident Records", font=("Segoe UI", 16, "bold"), fg="white", bg=self.colors['primary']).pack(side="left", padx=16)
        tk.Label(header, text=f"{self.current_user.get('fname','')} {self.current_user.get('lname','')} | {self.current_user.get('occupation','')}", font=("Segoe UI", 10), fg="white", bg=self.colors['primary']).pack(side="right", padx=16)

        # Content frame
        self.content_frame = tk.Frame(self.root, bg="#F5ECE0")
        self.content_frame.grid(row=1, column=1, sticky="nsew", padx=12, pady=12)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        # Default view
        if self.current_user.get('role') == 'Admin':
            self.show_account_management()
        else:
            self.show_residents()

    # ---------- Users management (Tes res) ----------
    def show_account_management(self):
        self.clear_window(self.content_frame)

        management_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        management_frame.pack(fill="both", expand=True, padx=12, pady=8)

        tk.Label(management_frame, text="Account Management", font=("Arial", 16, "bold"), bg="#F5ECE0").pack(pady=6)

        table_frame = tk.Frame(management_frame, bg="#F5ECE0")
        table_frame.pack(fill="both", expand=True)
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.user_tree = ttk.Treeview(table_frame,
                                     columns=("ID", "Name", "Username", "Role", "Occupation"),
                                     show="headings")
        for col in ("ID","Name","Username","Role","Occupation"):
            self.user_tree.heading(col, text=col)
        self.user_tree.column("ID", width=50, anchor="center")
        self.user_tree.pack(fill="both", expand=True, side="left")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.user_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.user_tree.configure(yscrollcommand=scrollbar.set)

        action_frame = tk.Frame(management_frame, bg="#F5ECE0")
        action_frame.pack(fill="x", pady=8)
        tk.Button(action_frame, text="Add User", bg=self.colors['success'], fg="white", command=self.show_add_user).pack(side="left", padx=6)
        tk.Button(action_frame, text="Edit User", bg="#f59e0b", fg="white", command=self.show_edit_user).pack(side="left", padx=6)
        tk.Button(action_frame, text="Delete User", bg=self.colors['danger'], fg="white", command=self.delete_user).pack(side="left", padx=6)
        tk.Button(action_frame, text="Back", bg="#00A8E8", fg="white", command=self.show_main_screen).pack(side="right", padx=6)

        self.load_users()

    def load_users(self):
        if not hasattr(self, 'user_tree') or not self.user_tree:
            return
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT id, fname, mname, lname, username, role, occupation FROM users ORDER BY id')
                self.user_ids = {}
                for row in c.fetchall():
                    name = f"{row[1]} {row[2] or ''} {row[3]}".strip()
                    tree_id = self.user_tree.insert("", tk.END, values=(row[0], name, row[4], row[5], row[6]))
                    self.user_ids[tree_id] = row[0]
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")

    def show_add_user(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add User")
        add_window.geometry("420x420")
        add_window.configure(bg="#F5ECE0")

        form = tk.Frame(add_window, bg="#F5ECE0")
        form.pack(padx=12, pady=12, fill="both", expand=True)

        labels = ["First Name","Middle Name","Last Name","Username","Password","Role"]
        entries = {}
        for i, lbl in enumerate(labels):
            tk.Label(form, text=lbl+":", bg="#F5ECE0").grid(row=i, column=0, sticky="w", pady=6)
            ent = tk.Entry(form)
            ent.grid(row=i, column=1, sticky="ew", padx=6)
            entries[lbl] = ent
        form.grid_columnconfigure(1, weight=1)

        entries["Role"].destroy()
        role_var = tk.StringVar(value="Barangay Kagawad")
        role_menu = ttk.Combobox(form, textvariable=role_var,
                                values=["Admin", "Barangay Captain", "Barangay Kagawad", "SK Chairperson",
                                        "Barangay Secretary", "Barangay Treasurer", "Barangay Tanod"],
                                state="readonly")
        role_menu.grid(row=5, column=1, sticky="ew", padx=6)

        def submit_user():
            fname = entries["First Name"].get().strip()
            mname = entries["Middle Name"].get().strip()
            lname = entries["Last Name"].get().strip()
            username = entries["Username"].get().strip()
            password = entries["Password"].get().strip()
            role = role_var.get()
            if not all([fname, lname, username, password]):
                messagebox.showerror("Error", "Fill required fields")
                return
            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    hashed = hashlib.sha256(password.encode()).hexdigest()
                    c.execute('INSERT INTO users (fname, mname, lname, username, password, role, occupation) VALUES (?, ?, ?, ?, ?, ?, ?)',
                              (fname, mname, lname, username, hashed, role, role))
                    conn.commit()
                messagebox.showinfo("Success", "User added")
                add_window.destroy()
                self.load_users()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to add user: {str(e)}")

        tk.Button(form, text="Submit", bg=self.colors['success'], fg="white", command=submit_user).grid(row=6, column=0, columnspan=2, pady=12, sticky="ew")

    def show_edit_user(self):
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a user to edit")
            return
        user_id = self.user_ids.get(selected[0])
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT fname, mname, lname, username, role, occupation FROM users WHERE id = ?', (user_id,))
                user = c.fetchone()
                if not user:
                    messagebox.showerror("Error", "User not found")
                    return
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load user: {str(e)}")
            return

        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit User")
        edit_window.geometry("420x420")
        edit_window.configure(bg="#F5ECE0")
        form = tk.Frame(edit_window, bg="#F5ECE0")
        form.pack(padx=12, pady=12, fill="both", expand=True)
        form.grid_columnconfigure(1, weight=1)

        tk.Label(form, text="First Name:", bg="#F5ECE0").grid(row=0, column=0, sticky="w")
        fname_entry = tk.Entry(form); fname_entry.insert(0, user[0]); fname_entry.grid(row=0, column=1, sticky="ew")
        tk.Label(form, text="Middle Name:", bg="#F5ECE0").grid(row=1, column=0, sticky="w")
        mname_entry = tk.Entry(form); mname_entry.insert(0, user[1]); mname_entry.grid(row=1, column=1, sticky="ew")
        tk.Label(form, text="Last Name:", bg="#F5ECE0").grid(row=2, column=0, sticky="w")
        lname_entry = tk.Entry(form); lname_entry.insert(0, user[2]); lname_entry.grid(row=2, column=1, sticky="ew")
        tk.Label(form, text="Username:", bg="#F5ECE0").grid(row=3, column=0, sticky="w")
        username_entry = tk.Entry(form); username_entry.insert(0, user[3]); username_entry.grid(row=3, column=1, sticky="ew")
        tk.Label(form, text="Password (leave blank to keep):", bg="#F5ECE0").grid(row=4, column=0, sticky="w")
        password_entry = tk.Entry(form, show="*"); password_entry.grid(row=4, column=1, sticky="ew")

        tk.Label(form, text="Role:", bg="#F5ECE0").grid(row=5, column=0, sticky="w")
        role_var = tk.StringVar(value=user[4])
        role_menu = ttk.Combobox(form, textvariable=role_var,
                                values=["Admin", "Barangay Captain", "Barangay Kagawad", "SK Chairperson",
                                        "Barangay Secretary", "Barangay Treasurer"],
                                state="readonly")
        role_menu.grid(row=5, column=1, sticky="ew")

        def update_user():
            fname = fname_entry.get().strip()
            mname = mname_entry.get().strip()
            lname = lname_entry.get().strip()
            username = username_entry.get().strip()
            pwd = password_entry.get().strip()
            role = role_var.get()
            if not all([fname, lname, username]):
                messagebox.showerror("Error", "Required fields missing")
                return
            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    if pwd:
                        hashed = hashlib.sha256(pwd.encode()).hexdigest()
                        c.execute('UPDATE users SET fname=?, mname=?, lname=?, username=?, password=?, role=?, occupation=? WHERE id=?',
                                  (fname, mname, lname, username, hashed, role, role, user_id))
                    else:
                        c.execute('UPDATE users SET fname=?, mname=?, lname=?, username=?, role=?, occupation=? WHERE id=?',
                                  (fname, mname, lname, username, role, role, user_id))
                    conn.commit()
                messagebox.showinfo("Success", "User updated")
                edit_window.destroy()
                self.load_users()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to update user: {str(e)}")

        tk.Button(form, text="Update", bg=self.colors['success'], fg="white", command=update_user).grid(row=6, column=0, columnspan=2, pady=10, sticky="ew")

    def delete_user(self):
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Select a user to delete")
            return
        if not messagebox.askyesno("Confirm", "Delete selected user(s)?"):
            return
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                for item in selected:
                    user_id = self.user_ids.get(item)
                    c.execute('DELETE FROM users WHERE id = ?', (user_id,))
                conn.commit()
            messagebox.showinfo("Success", "User(s) deleted")
            self.load_users()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to delete user: {str(e)}")

    # ---------- Dashboard & Residents list ----------
    def show_dashboard(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        dashboard_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        dashboard_frame.pack(fill="both", expand=True, padx=10, pady=10)

        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT COUNT(*) FROM residents')
                total_population = c.fetchone()[0]
                c.execute('SELECT COUNT(*) FROM residents WHERE sex = ?', ('Male',))
                total_males = c.fetchone()[0]
                c.execute('SELECT COUNT(*) FROM residents WHERE sex = ?', ('Female',))
                total_females = c.fetchone()[0]
                c.execute('SELECT bday FROM residents')
                ages = [self.calculate_age(row[0]) for row in c.fetchall() if row[0]]
                total_children = sum(1 for age in ages if age < 18)
                total_elders = sum(1 for age in ages if age >= 60)
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load dashboard: {str(e)}")
            return

        # Simple card layout
        cards = [
            ("Total Population", f"{total_population}"),
            ("Children (<18)", f"{total_children}"),
            ("Male/Female", f"{total_males}/{total_females}"),
            ("Elders (60+)", f"{total_elders}"),
        ]
        for i, (title, value) in enumerate(cards):
            card = tk.Frame(dashboard_frame, bg="#ffffff", bd=1, relief="solid")
            card.grid(row=0, column=i, padx=6, pady=6, sticky="nsew")
            tk.Label(card, text=title, font=("Arial", 12, "bold"), bg="#ffffff").pack(padx=12, pady=(8,4))
            tk.Label(card, text=value, font=("Arial", 18, "bold"), bg="#ffffff").pack(padx=12, pady=(0,12))
        dashboard_frame.grid_columnconfigure(tuple(range(len(cards))), weight=1)

    def get_unique_zones(self):
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT DISTINCT zone FROM residents WHERE zone IS NOT NULL ORDER BY zone')
                return [row[0] for row in c.fetchall()]
        except sqlite3.Error:
            return []

    def show_resident_list(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        list_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        list_frame.pack(fill="both", expand=True, padx=10, pady=10)

        filter_frame = tk.Frame(list_frame, bg="#F5ECE0")
        filter_frame.pack(fill="x", pady=6)

        tk.Label(filter_frame, text="Filter by Zone:", bg="#F5ECE0").pack(side="left", padx=6)
        self.zone_filter_var = tk.StringVar(value="All")
        zones = ["All"] + sorted(self.get_unique_zones())
        zone_menu = ttk.Combobox(filter_frame, textvariable=self.zone_filter_var, values=zones, state="readonly")
        zone_menu.pack(side="left", padx=6)
        zone_menu.bind("<<ComboboxSelected>>", lambda e: self.load_residents_list())

        table_frame = tk.Frame(list_frame, bg="#F5ECE0")
        table_frame.pack(fill="both", expand=True)
        self.list_tree = ttk.Treeview(table_frame, columns=("ID","Name","Zone","Sex","Age"), show="headings")
        for col in ("ID","Name","Zone","Sex","Age"):
            self.list_tree.heading(col, text=col)
        self.list_tree.pack(fill="both", expand=True, side="left")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.list_tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.list_tree.configure(yscrollcommand=scrollbar.set)
        self.load_residents_list()

    def load_residents_list(self):
        if not self.list_tree:
            return
        for item in self.list_tree.get_children():
            self.list_tree.delete(item)

        zone = getattr(self, 'zone_filter_var', tk.StringVar(value="All")).get()
        query = 'SELECT id, fname, mname, lname, suffix, zone, sex, bday FROM residents'
        params = []
        if zone != "All":
            query += ' WHERE zone = ?'
            params.append(zone)
        query += ' ORDER BY id'
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute(query, params)
                self.resident_ids.clear()
                for row in c.fetchall():
                    name = f"{row[1]} {row[2] or ''} {row[3]} {row[4] or ''}".strip()
                    age = self.calculate_age(row[7]) if row[7] else "N/A"
                    tree_id = self.list_tree.insert("", tk.END, values=(row[0], name, row[5], row[6], age))
                    self.resident_ids[tree_id] = row[0]
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load residents: {str(e)}")

    # ---------- Residents overview (Tes res) ----------
    def show_residents(self):
        self.clear_window(self.content_frame)

        frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        frame.pack(fill="both", expand=True, padx=10, pady=10)

        header = tk.Frame(frame, bg="#F5ECE0")
        header.pack(fill="x")
        tk.Label(header, text="Residents Overview", font=("Arial", 14, "bold"), bg="#F5ECE0").pack(side="left")
        tk.Button(header, text="+ Add Resident", bg=self.colors['success'], fg="white", command=self.show_add_resident).pack(side="right")

        table_frame = tk.Frame(frame, bg="#F5ECE0")
        table_frame.pack(fill="both", expand=True, pady=8)
        self.tree = ttk.Treeview(table_frame, columns=("Name","Sex","Birthdate","Zone"), show="headings")
        for col in ("Name","Sex","Birthdate","Zone"):
            self.tree.heading(col, text=col)
        self.tree.pack(fill="both", expand=True, side="left")
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.pack(side="right", fill="y")
        self.tree.configure(yscrollcommand=scrollbar.set)

        btns = tk.Frame(frame, bg="#F5ECE0")
        btns.pack(fill="x", pady=6)
        tk.Button(btns, text="Delete Selected", bg=self.colors['danger'], fg="white", command=self.delete_resident).pack(side="left", padx=6)
        tk.Button(btns, text="View QR Code", bg="#00A8E8", fg="white", command=self.view_qr_code).pack(side="left", padx=6)
        tk.Button(btns, text="View Resident", bg="#f59e0b", fg="black", command=self.show_view_resident).pack(side="left", padx=6)

        # qr display area
        qr_frame = tk.Frame(frame, bg="#F5ECE0")
        qr_frame.pack(fill="x", pady=6)
        self.qr_label = tk.Label(qr_frame, bg="#F5ECE0")
        self.qr_label.pack()

        # load residents
        try:
            self.load_residents()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load residents: {str(e)}")
            self.show_main_screen()

    def load_residents(self):
        if not self.tree:
            raise Exception("Resident list not initialized")

        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT id, fname, mname, lname, suffix, sex, bday, zone FROM residents ORDER BY id')
                self.resident_ids.clear()
                for row in c.fetchall():
                    name = f"{row[1]} {row[2] or ''} {row[3]} {row[4] or ''}".strip()
                    try:
                        birthdate = datetime.strptime(row[6], '%Y-%m-%d').strftime('%B %d, %Y')
                    except Exception:
                        birthdate = row[6] or ""
                    tree_id = self.tree.insert("", tk.END, values=(name, row[5], birthdate, row[7]))
                    self.resident_ids[tree_id] = row[0]
        except sqlite3.Error as e:
            raise Exception(f"Database error: {str(e)}")

    def delete_resident(self):
        selected = self.tree.selection() if self.tree else []
        if not selected:
            messagebox.showerror("Error", "Please select a resident to delete")
            return
        if not messagebox.askyesno("Confirm", "Delete selected resident(s)?"):
            return
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                for item in selected:
                    resident_id = self.resident_ids.get(item)
                    if not resident_id:
                        continue
                    c.execute('SELECT qr_code, profile FROM residents WHERE id = ?', (resident_id,))
                    result = c.fetchone()
                    if result:
                        qr_path, profile_path = result
                        if qr_path and os.path.exists(qr_path):
                            try: os.remove(qr_path)
                            except OSError: pass
                        if profile_path and os.path.exists(profile_path):
                            try: os.remove(profile_path)
                            except OSError: pass
                    c.execute('DELETE FROM residents WHERE id = ?', (resident_id,))
                conn.commit()
            self.load_residents()
            if self.qr_label:
                self.qr_label.config(image='')
                self.qr_label.image = None
            messagebox.showinfo("Success", "Resident(s) deleted")
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to delete resident: {str(e)}")

    def view_qr_code(self):
        selected = self.tree.selection() if self.tree else []
        if not selected:
            messagebox.showerror("Error", "Please select a resident to view QR code")
            return
        resident_id = self.resident_ids.get(selected[0])
        if not resident_id:
            messagebox.showerror("Error", "Resident ID not found")
            return
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT qr_code, id_card_no FROM residents WHERE id = ?', (resident_id,))
                result = c.fetchone()
                if not result or not result[0]:
                    messagebox.showerror("Error", "QR code not found")
                    return
                qr_path, id_card_no = result
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load QR code: {str(e)}")
            return

        if qr_path and os.path.exists(qr_path):
            try:
                img = Image.open(qr_path)
                img = img.resize((150, 150), RESAMPLE)
                photo = ImageTk.PhotoImage(img)
                if self.qr_label:
                    self.qr_label.config(image=photo)
                    self.qr_label.image = photo
                # add a download button next to it
                qr_frame = self.qr_label.master
                try:
                    # remove existing download button if present
                    if hasattr(self, '_qr_download_button') and self._qr_download_button:
                        self._qr_download_button.destroy()
                except Exception:
                    pass
                self._qr_download_button = tk.Button(qr_frame, text="Download QR Code", bg=self.colors['success'], fg="white",
                                                     command=lambda: self.download_qr_code(qr_path, id_card_no))
                self._qr_download_button.pack(pady=6)
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load QR image: {str(e)}")
        else:
            messagebox.showerror("Error", "QR code file not found")

    def download_qr_code(self, qr_path, id_card_no):
        try:
            save_path = filedialog.asksaveasfilename(defaultextension=".png", initialfile=f"qr_{id_card_no}.png",
                                                     filetypes=[("PNG files","*.png"),("All files","*.*")])
            if not save_path:
                return
            shutil.copyfile(qr_path, save_path)
            messagebox.showinfo("Success", f"QR code saved to {save_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to download QR code: {str(e)}")

    # ---------- QR scanning (webcam/upload) ----------
    def scan_qr_code(self):
        self.clear_window(self.content_frame)
        scan_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        scan_frame.pack(fill="both", expand=True, padx=12, pady=12)

        scanner_frame = tk.Frame(scan_frame, bg="white", bd=1, relief="solid")
        scanner_frame.pack(padx=12, pady=12)
        canvas = tk.Canvas(scanner_frame, bg="white", width=300, height=300)
        canvas.pack()
        canvas.create_rectangle(10, 10, 290, 290, outline="#28A745", width=5)
        tk.Label(scan_frame, text="Scan QR Code", font=("Arial", 14, "bold"), bg="#F5ECE0").pack()

        button_frame = tk.Frame(scan_frame, bg="#F5ECE0")
        button_frame.pack(pady=8)
        tk.Button(button_frame, text="Start Scanning", bg=self.colors['success'], fg="white", command=self.start_webcam_scan).pack(side="left", padx=6)
        tk.Button(button_frame, text="Upload QR Code", bg="#00A8E8", fg="white", command=self.upload_qr_code).pack(side="left", padx=6)
        tk.Button(button_frame, text="Back", bg=self.colors['danger'], fg="white", command=self.show_main_screen).pack(side="left", padx=6)

    def start_webcam_scan(self):
        if self.scanning:
            messagebox.showinfo("Info", "QR scanner already running")
            return
        self.scanning = True
        cap = None
        try:
            qr_detector = cv2.QRCodeDetector()
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                self.scanning = False
                messagebox.showerror("Error", "Cannot open webcam.")
                return
            while self.scanning:
                ret, frame = cap.read()
                if not ret:
                    messagebox.showerror("Error", "Failed to read from webcam")
                    break
                height, width = frame.shape[:2]
                # box scaled to frame size
                x1 = int((10/300)*width); y1 = int((10/300)*height)
                x2 = int((290/300)*width); y2 = int((290/300)*height)
                cropped = frame[y1:y2, x1:x2]
                gray = cv2.cvtColor(cropped, cv2.COLOR_BGR2GRAY)
                data, points, _ = qr_detector.detectAndDecode(gray)
                if data:
                    try:
                        qr_data = json.loads(data)
                        id_card_no = qr_data.get('id_card_no')
                        if not id_card_no:
                            messagebox.showerror("Error", "QR missing id_card_no")
                            break
                        with sqlite3.connect('barangay.db') as conn:
                            c = conn.cursor()
                            c.execute('SELECT * FROM residents WHERE id_card_no = ?', (id_card_no,))
                            resident = c.fetchone()
                            if not resident:
                                messagebox.showerror("Error", f"No resident found with ID {id_card_no}")
                                break
                            resident_data = {
                                'id_card_no': resident[25] or '',
                                'name': f"{resident[1] or ''} {resident[2] or ''} {resident[3] or ''} {resident[4] or ''}".strip(),
                                'sex': resident[5] or '',
                                'bday': resident[6] or '',
                                'pob': resident[7] or '',
                                'religion': resident[8] or '',
                                'citizenship': resident[9] or '',
                                'street': resident[10] or '',
                                'zone': resident[11] or '',
                                'brgy': resident[12] or '',
                                'mun': resident[13] or '',
                                'province': resident[14] or '',
                                'zipcode': resident[15] or '',
                                'contact': resident[16] or '',
                                'educational': resident[17] or '',
                                'occupation': resident[18] or '',
                                'civil_status': resident[19] or '',
                                'labor_status': resident[20] or '',
                                'voter_status': resident[21] or '',
                                'pwd_status': resident[22] or '',
                                'four_p': resident[23] or '',
                                'status': resident[24] or '',
                                'profile': resident[26] or ''
                            }
                            self.scanning = False
                            self.show_view_resident(resident_data=resident_data)
                            break
                    except json.JSONDecodeError:
                        messagebox.showerror("Error", "Invalid QR data")
                        break
                    except sqlite3.Error as e:
                        messagebox.showerror("Error", f"Database error: {str(e)}")
                        break
                cv2.rectangle(frame, (x1,y1), (x2,y2), (0,255,0), 2)
                cv2.imshow("QR Code Scanner - Press 'q' to quit", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break
        except Exception as e:
            messagebox.showerror("Error", f"Scanning failed: {str(e)}")
        finally:
            if cap:
                cap.release()
            cv2.destroyAllWindows()
            self.scanning = False

    def upload_qr_code(self):
        file_path = filedialog.askopenfilename(filetypes=[("PNG files","*.png"),("JPEG files","*.jpg;*.jpeg")])
        if not file_path:
            messagebox.showinfo("Info", "No file selected")
            return
        try:
            img = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)
            if img is None:
                messagebox.showerror("Error", "Unable to read image")
                return
            if img.ndim == 3 and img.shape[2] == 4:
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)
            attempts = [
                lambda im: cv2.cvtColor(cv2.resize(im, (400,400)), cv2.COLOR_BGR2GRAY),
                lambda im: cv2.adaptiveThreshold(cv2.cvtColor(cv2.resize(im, (600,600)), cv2.COLOR_BGR2GRAY),255,cv2.ADAPTIVE_THRESH_GAUSSIAN_C,cv2.THRESH_BINARY,11,2),
                lambda im: cv2.convertScaleAbs(cv2.cvtColor(cv2.resize(im, (400,400)), cv2.COLOR_BGR2GRAY), alpha=1.5, beta=0),
                lambda im: cv2.threshold(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)[1]
            ]
            qr_detector = cv2.QRCodeDetector()
            for attempt in attempts:
                proc = attempt(img)
                data, pts, _ = qr_detector.detectAndDecode(proc)
                if data:
                    try:
                        qr_json = json.loads(data)
                        id_card_no = qr_json.get('id_card_no')
                        if not id_card_no:
                            messagebox.showerror("Error", "QR missing id_card_no")
                            return
                        with sqlite3.connect('barangay.db') as conn:
                            c = conn.cursor()
                            c.execute('SELECT * FROM residents WHERE id_card_no = ?', (id_card_no,))
                            resident = c.fetchone()
                            if not resident:
                                messagebox.showerror("Error", f"No resident with id {id_card_no}")
                                return
                            resident_data = {
                                'id_card_no': resident[25] or '',
                                'name': f"{resident[1] or ''} {resident[2] or ''} {resident[3] or ''} {resident[4] or ''}".strip(),
                                'sex': resident[5] or '',
                                'bday': resident[6] or '',
                                'pob': resident[7] or '',
                                'religion': resident[8] or '',
                                'citizenship': resident[9] or '',
                                'street': resident[10] or '',
                                'zone': resident[11] or '',
                                'brgy': resident[12] or '',
                                'mun': resident[13] or '',
                                'province': resident[14] or '',
                                'zipcode': resident[15] or '',
                                'contact': resident[16] or '',
                                'educational': resident[17] or '',
                                'occupation': resident[18] or '',
                                'civil_status': resident[19] or '',
                                'labor_status': resident[20] or '',
                                'voter_status': resident[21] or '',
                                'pwd_status': resident[22] or '',
                                'four_p': resident[23] or '',
                                'status': resident[24] or '',
                                'profile': resident[26] or ''
                            }
                            self.show_view_resident(resident_data=resident_data)
                            return
                    except json.JSONDecodeError:
                        continue
            messagebox.showerror("Error", "No QR data detected in image")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process file: {str(e)}")

    # ---------- Photo utilities ----------
    def select_photo(self, resident_id=None):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png;*.jpg;*.jpeg")])
        if not file_path:
            return
        try:
            os.makedirs("profiles", exist_ok=True)
            target = f"profiles/photo_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
            img = Image.open(file_path)
            img.save(target)
            self.profile_photo_path = target
            if resident_id:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    c.execute('UPDATE residents SET profile = ? WHERE id = ?', (target, resident_id))
                    conn.commit()
            messagebox.showinfo("Success", "Photo uploaded")
            self.update_profile_image()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to upload photo: {str(e)}")

    def update_profile_image(self):
        # placeholder - used when viewing a resident; kept for compatibility
        pass

    # ---------- Add resident form (simplified from Tes res) ----------
    def show_add_resident(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add Resident")
        add_window.geometry("700x700")
        add_window.configure(bg="#F5ECE0")

        canvas = tk.Frame(add_window, bg="#F5ECE0")
        canvas.pack(fill="both", expand=True, padx=12, pady=12)

        # minimal set of fields for demonstration
        labels = [
            ("first_name","First Name"), ("middle_name","Middle Name"), ("last_name","Last Name"),
            ("suffix","Suffix"), ("sex","Sex"), ("birthday","Birthday"), ("place_of_birth","Place of Birth"),
            ("citizenship","Citizenship"), ("religion","Religion"), ("contact_number","Contact Number"),
            ("province","Province"), ("municipality_city","Municipality/City"), ("zipcode","Zipcode"),
            ("barangay","Barangay"), ("zone","Zone"), ("street","Street"),
            ("educational_attainment","Educational Attainment"), ("occupation","Occupation"),
            ("civil_status","Civil Status"), ("voter_status","Voter Status"), ("labor_status","Labor Status"),
            ("pwd_status","PWD Status"), ("4ps_member","4Ps Member"), ("life_status","Life Status")
        ]
        self.entries = {}
        frm = tk.Frame(canvas, bg="#F5ECE0")
        frm.pack(fill="both", expand=True)
        for i, (key, label) in enumerate(labels):
            r = i//2
            c = (i%2)
            tk.Label(frm, text=label+":", bg="#F5ECE0").grid(row=r, column=c*2, sticky="w", padx=6, pady=4)
            ent = tk.Entry(frm)
            ent.grid(row=r, column=c*2+1, sticky="ew", padx=6, pady=4)
            self.entries[key] = ent
            frm.grid_columnconfigure(c*2+1, weight=1)

        btn_frame = tk.Frame(canvas, bg="#F5ECE0")
        btn_frame.pack(pady=10, fill="x")
        tk.Button(btn_frame, text="Upload Photo", bg=self.colors['info'], fg="white", command=lambda: self.select_photo()).pack(side="left", padx=6)
        tk.Button(btn_frame, text="Submit", bg=self.colors['success'], fg="white", command=lambda: self.add_resident_window_submit(add_window)).pack(side="right", padx=6)
        tk.Button(btn_frame, text="Cancel", bg=self.colors['danger'], fg="white", command=add_window.destroy).pack(side="right", padx=6)

    def add_resident_window_submit(self, window):
        # delegate to add_resident
        try:
            self.add_resident()
            window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to add resident: {str(e)}")

    def add_resident(self):
        data = {k: v.get().strip() for k, v in self.entries.items()}
        required = ["first_name","last_name","sex","birthday","place_of_birth","barangay","zone","street","contact_number"]
        for r in required:
            if not data.get(r):
                raise Exception(f"{r} is required")
        id_card_no = f"BRGY-{datetime.now().strftime('%Y%m%d%H%M%S')}"
        qr_payload = {
            'id_card_no': id_card_no,
            'name': f"{data.get('first_name','')} {data.get('middle_name','')} {data.get('last_name','')} {data.get('suffix','')}".strip()
        }
        # generate qr image file
        qr_img = qrcode.make(json.dumps(qr_payload))
        os.makedirs("qrcodes", exist_ok=True)
        qr_path = f"qrcodes/qr_{id_card_no}.png"
        qr_img.save(qr_path)
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('INSERT INTO residents (fname, mname, lname, suffix, sex, bday, pob, religion, citizenship, street, zone, brgy, mun, province, zipcode, contact, educational, occupation, civil_status, labor_status, voter_status, pwd_status, four_p, status, id_card_no, profile, qr_code) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',
                          (
                              data.get('first_name'), data.get('middle_name'), data.get('last_name'), data.get('suffix'),
                              data.get('sex'), data.get('birthday'), data.get('place_of_birth'), data.get('religion'),
                              data.get('citizenship'), data.get('street'), data.get('zone'), data.get('barangay'),
                              data.get('municipality_city'), data.get('province'), data.get('zipcode'), data.get('contact_number'),
                              data.get('educational_attainment'), data.get('occupation'), data.get('civil_status'), data.get('labor_status'),
                              data.get('voter_status'), data.get('pwd_status'), data.get('4ps_member'), data.get('life_status'),
                              id_card_no, self.profile_photo_path, qr_path
                          ))
                conn.commit()
            messagebox.showinfo("Success", "Resident added successfully")
            self.profile_photo_path = None
            self.show_residents()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to add resident: {str(e)}")
            if os.path.exists(qr_path):
                try: os.remove(qr_path)
                except OSError: pass

    # ---------- View Resident (either from QR or selection) ----------
    def show_view_resident(self, resident_data=None):
        # If resident_data passed (from QR), show details. Otherwise, show selection.
        if resident_data is None:
            selected = self.tree.selection() if self.tree else []
            if not selected:
                messagebox.showerror("Error", "Please select a resident")
                return
            resident_id = self.resident_ids.get(selected[0])
            if not resident_id:
                messagebox.showerror("Error", "Resident ID missing")
                return
            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    c.execute('SELECT * FROM residents WHERE id = ?', (resident_id,))
                    row = c.fetchone()
                    if not row:
                        messagebox.showerror("Error", "Resident not found")
                        return
                    resident_data = {
                        'id_card_no': row[25] or '',
                        'name': f"{row[1] or ''} {row[2] or ''} {row[3] or ''} {row[4] or ''}".strip(),
                        'sex': row[5] or '',
                        'bday': row[6] or '',
                        'pob': row[7] or '',
                        'religion': row[8] or '',
                        'citizenship': row[9] or '',
                        'street': row[10] or '',
                        'zone': row[11] or '',
                        'brgy': row[12] or '',
                        'mun': row[13] or '',
                        'province': row[14] or '',
                        'zipcode': row[15] or '',
                        'contact': row[16] or '',
                        'educational': row[17] or '',
                        'occupation': row[18] or '',
                        'civil_status': row[19] or '',
                        'labor_status': row[20] or '',
                        'voter_status': row[21] or '',
                        'pwd_status': row[22] or '',
                        'four_p': row[23] or '',
                        'status': row[24] or '',
                        'profile': row[26] or ''
                    }
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to load resident: {str(e)}")
                return

        # now display resident_data
        view_win = tk.Toplevel(self.root)
        view_win.title(f"Resident - {resident_data.get('name','')}")
        view_win.geometry("600x600")
        frm = tk.Frame(view_win)
        frm.pack(fill="both", expand=True, padx=10, pady=10)
        # profile image
        profile_path = resident_data.get('profile')
        if profile_path and os.path.exists(profile_path):
            try:
                img = Image.open(profile_path)
                img = img.resize((120,120), RESAMPLE)
                ph = ImageTk.PhotoImage(img)
                lbl = tk.Label(frm, image=ph)
                lbl.image = ph
                lbl.grid(row=0, column=0, rowspan=4, padx=8, pady=8)
            except Exception:
                pass
        # fields
        labels = [
            ("Name", resident_data.get('name','')),
            ("ID Card No", resident_data.get('id_card_no','')),
            ("Sex", resident_data.get('sex','')),
            ("Birthdate", resident_data.get('bday','')),
            ("Contact", resident_data.get('contact','')),
            ("Address", f"{resident_data.get('street','')}, Zone {resident_data.get('zone','')}, {resident_data.get('brgy','')}"),
            ("Occupation", resident_data.get('occupation','')),
            ("Status", resident_data.get('status','')),
        ]
        for i, (lbl_txt, val) in enumerate(labels):
            tk.Label(frm, text=f"{lbl_txt}:", font=("Arial",10,"bold")).grid(row=i, column=1, sticky="w", padx=6, pady=4)
            tk.Label(frm, text=val, font=("Arial",10)).grid(row=i, column=2, sticky="w", padx=6, pady=4)
        tk.Button(frm, text="Close", bg=self.colors['info'], fg="white", command=view_win.destroy).grid(row=len(labels)+1, column=2, sticky="e", pady=10, padx=6)

    # ---------- Settings & Profile ----------
    def show_user_settings(self):
        self.clear_window(self.content_frame)
        settings_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        settings_frame.pack(fill="both", expand=True, padx=12, pady=12)
        tk.Label(settings_frame, text="User Settings", font=("Arial", 16, "bold"), bg="#F5ECE0").pack()
        tk.Label(settings_frame, text=f"{self.current_user.get('fname','')} {self.current_user.get('mname','')} {self.current_user.get('lname','')}", bg="#F5ECE0").pack(pady=6)
        # reuse the tes res update logic simplified
        def back():
            self.show_main_screen()
        tk.Button(settings_frame, text="Back", bg=self.colors['info'], fg="white", command=back).pack(pady=8)

    def show_profile(self):
        messagebox.showinfo("Profile", f"Logged in as {self.current_user.get('fname','')} {self.current_user.get('lname','')}\nRole: {self.current_user.get('role','')}")

    # ---------- Utilities ----------
    def calculate_age(self, bday):
        try:
            birth_date = datetime.strptime(bday, '%Y-%m-%d').date()
            today = date.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            return max(age, 0)
        except Exception:
            return 0

# -----------------------
# Run
# -----------------------
if __name__ == "__main__":
    root = tk.Tk()
    app = BarangayApp(root)
    root.mainloop()

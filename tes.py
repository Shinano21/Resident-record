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

class BarangayApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Resident Records - Staff Only")
        self.root.geometry("1200x700")
        self.scanning = False
        self.profile_photo_path = None
        self.profile_label = None
        self.resident_ids = {}
        self.tree = None
        self.list_tree = None
        self.qr_label = None
        self.current_user = None
        self.user_ids = {}

        # Style configuration
        self.style = ttk.Style()
        self.style.theme_use('clam')
        self.style.configure("TButton", padding=10, font=("Arial", 11), background="#28A745", foreground="white")
        self.style.configure("TLabel", font=("Arial", 11), background="#F5ECE0")
        self.style.configure("Treeview", font=("Arial", 10), rowheight=30)
        self.style.configure("Treeview.Heading", font=("Arial", 11, "bold"), background="#1A3C34", foreground="white")
        self.style.map("TButton", background=[("active", "#218838")], foreground=[("active", "white")])
        self.style.map("Treeview", background=[("selected", "#FF9800")])

        self.root.resizable(True, True)
        self.root.configure(bg="#F5ECE0")

        self.init_db()
        self.show_login_screen()

    def init_db(self):
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT NOT NULL UNIQUE,
                        password TEXT NOT NULL,
                        role TEXT NOT NULL,
                        occupation TEXT NOT NULL
                    )
                ''')
                c.execute('''
                    CREATE TABLE IF NOT EXISTS residents (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fname TEXT NOT NULL,
                        mname TEXT NOT NULL,
                        lname TEXT NOT NULL,
                        suffix TEXT NOT NULL,
                        sex TEXT NOT NULL,
                        bday TEXT NOT NULL,
                        pob TEXT NOT NULL,
                        religion TEXT NOT NULL,
                        citizenship TEXT NOT NULL,
                        street TEXT NOT NULL,
                        zone TEXT NOT NULL,
                        brgy TEXT NOT NULL,
                        mun TEXT NOT NULL,
                        province TEXT NOT NULL,
                        zipcode TEXT NOT NULL,
                        contact TEXT NOT NULL,
                        educational TEXT NOT NULL,
                        occupation TEXT NOT NULL,
                        civil_status TEXT NOT NULL,
                        labor_status TEXT NOT NULL,
                        voter_status TEXT NOT NULL,
                        pwd_status TEXT NOT NULL,
                        four_p TEXT NOT NULL,
                        status TEXT NOT NULL,
                        id_card_no TEXT,
                        profile TEXT,
                        qr_code TEXT
                    )
                ''')
                c.execute('CREATE INDEX IF NOT EXISTS idx_residents_zone ON residents(zone)')
                c.execute('SELECT COUNT(*) FROM users')
                if c.fetchone()[0] == 0:
                    hashed_password = hashlib.sha256("staff123".encode()).hexdigest()
                    god01_password = hashlib.sha256("ycb-001".encode()).hexdigest()
                    roles = [
                        ('shinano', god01_password, 'Admin', 'God'),
                        ('god', hashed_password, 'God', 'God'),
                        ('goddess', hashed_password, 'Goddess', 'Goddess'),
                        ('hero1', hashed_password, 'Hero', 'Hero'),
                        ('mage1', hashed_password, 'Mage', 'Mage'),
                        ('spearman1', hashed_password, 'Spearman', 'Spearman'),
                        ('swordsaint1', hashed_password, 'Sword Saint', 'Sword Saint'),
                        ('healer1', hashed_password, 'Healer', 'Healer'),
                        ('knight1', hashed_password, 'Knight', 'Knight'),
                        ('archer1', hashed_password, 'Archer', 'Archer'),
                        ('summoner1', hashed_password, 'Summoner', 'Summoner'),
                        ('berserker1', hashed_password, 'Berserker', 'Berserker'),
                        ('tactician1', hashed_password, 'Tactician', 'Tactician'),
                        ('alchemist1', hashed_password, 'Alchemist', 'Alchemist'),
                        ('engineer1', hashed_password, 'Engineer', 'Engineer'),
                        ('bard1', hashed_password, 'Bard', 'Bard'),
                        ('dragonrider1', hashed_password, 'Dragon Rider', 'Dragon Rider')
                    ]
                    for username, password, role, occupation in roles:
                        c.execute('INSERT INTO users (username, password, role, occupation) VALUES (?, ?, ?, ?)',
                                 (username, password, role, occupation))
                    conn.commit()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to initialize database: {str(e)}")

    def show_login_screen(self):
        self.clear_window()
        self.root.grid_rowconfigure(0, weight=1)
        self.root.grid_columnconfigure(0, weight=1)

        main_frame = tk.Frame(self.root, bg="#F5ECE0")
        main_frame.grid(row=0, column=0, sticky="nsew")

        left_frame = tk.Frame(main_frame, width=600, bg="#1A3C34")
        left_frame.grid(row=0, column=0, sticky="nsew")
        left_frame.grid_propagate(False)

        try:
            bg_image = Image.open("images/hyacine1.png")
            bg_image = bg_image.resize((600, 700), Image.Resampling.LANCZOS)
            self.bg_photo = ImageTk.PhotoImage(bg_image)
            bg_label = tk.Label(left_frame, image=self.bg_photo)
            bg_label.place(x=0, y=0, relwidth=1, relheight=1)
        except (FileNotFoundError, Exception):
            left_frame.configure(bg="#1A3C34")

        try:
            logo_image = Image.open("images/hyacine2.png")
            logo_image = logo_image.resize((150, 150), Image.Resampling.LANCZOS)
            self.logo_photo = ImageTk.PhotoImage(logo_image)
            tk.Label(left_frame, image=self.logo_photo, bg="#1A3C34").place(relx=0.5, rely=0.2, anchor="center")
        except (FileNotFoundError, Exception):
            tk.Label(left_frame, text="[Logo Missing]", font=("Arial", 12), fg="white", bg="#1A3C34").place(relx=0.5, rely=0.2, anchor="center")

        tk.Label(left_frame, text="Resident Records", font=("Arial", 24, "bold"), fg="white", bg="#1A3C34").place(relx=0.5, rely=0.4, anchor="center")
        tk.Label(left_frame, text="Staff Portal", font=("Arial", 18), fg="white", bg="#1A3C34").place(relx=0.5, rely=0.5, anchor="center")

        login_frame = tk.Frame(main_frame, bg="white", bd=1, relief="flat")
        login_frame.grid(row=0, column=1, padx=50, pady=50, sticky="nsew")
        login_frame.grid_propagate(False)

        tk.Label(login_frame, text="Staff Login", font=("Arial", 18, "bold"), bg="white").pack(pady=(20, 10))

        login_inner = tk.Frame(login_frame, bg="white")
        login_inner.pack(pady=10, padx=20)

        tk.Label(login_inner, text="Username", font=("Arial", 11), bg="white").pack(anchor="w")
        self.username_entry = tk.Entry(login_inner, font=("Arial", 11), width=25, bd=1, relief="solid")
        self.username_entry.pack(pady=(0, 10), fill="x")
        self.username_entry.bind("<Return>", lambda event: self.login())

        tk.Label(login_inner, text="Password", font=("Arial", 11), bg="white").pack(anchor="w")
        self.password_entry = tk.Entry(login_inner, font=("Arial", 11), width=25, bd=1, relief="solid", show="*")
        self.password_entry.pack(pady=(0, 10), fill="x")
        self.password_entry.bind("<Return>", lambda event: self.login())

        self.show_password_var = tk.BooleanVar()
        tk.Checkbutton(login_inner, text="Show Password", variable=self.show_password_var,
                       command=self.toggle_password, bg="white", font=("Arial", 10)).pack(anchor="w", pady=5)

        options_frame = tk.Frame(login_inner, bg="white")
        options_frame.pack(fill="x")
        forgot_label = tk.Label(options_frame, text="Forget Password?", fg="#00A8E8", bg="white", cursor="hand2",
                                font=("Arial", 10, "underline"))
        forgot_label.pack(side="right")
        forgot_label.bind("<Button-1>", lambda e: messagebox.showinfo("Forget Password",
            "Contact the administrator at email: admin@barangay.com or phone: +63 912 345 56789"))

        tk.Button(login_inner, text="Login", font=("Arial", 11), bg="#28A745", fg="white",
                  command=self.login, width=20).pack(pady=20)

    def toggle_password(self):
        self.password_entry.config(show="" if self.show_password_var.get() else "*")

    def login(self):
        username = self.username_entry.get().strip()
        password = hashlib.sha256(self.password_entry.get().encode()).hexdigest()
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT username, role, occupation FROM users WHERE username = ? AND password = ?',
                         (username, password))
                user = c.fetchone()

            if user:
                self.current_user = {'username': user[0], 'role': user[1], 'occupation': user[2]}
                if self.current_user['role'] in ['God', 'Goddess']:
                    self.show_admin_dashboard()
                else:
                    self.show_main_screen()
            else:
                messagebox.showerror("Error", "Invalid username or password")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Login failed: {str(e)}")

    def clear_window(self):
        for widget in self.root.winfo_children():
            widget.destroy()

    def calculate_age(self, bday):
        try:
            birth_date = datetime.strptime(bday, '%Y-%m-%d').date()
            today = date.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            return max(age, 0)
        except ValueError:
            return 0

    def show_admin_dashboard(self):
        self.clear_window()
        self.root.configure(bg="#F5ECE0")

        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)

        sidebar = tk.Frame(self.root, width=220, bg="#1A3C34")
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsw")
        sidebar.grid_propagate(False)

        tk.Label(sidebar, text="Admin Menu", font=("Arial", 16, "bold"), fg="white", bg="#1A3C34").pack(pady=(20, 10))

        menu_items = [
            ("Account Management", "👨‍💼", self.show_account_management),
            ("Profile", "👤", self.show_profile),
            ("Log Out", "🚪", self.show_login_screen)
        ]

        for btn_text, icon, cmd in menu_items:
            bg_color = "#1A3C34"
            btn = tk.Button(sidebar, text=f"{icon} {btn_text}", font=("Arial", 11), bg=bg_color, fg="white",
                           bd=0, anchor="w", padx=20, pady=10, command=cmd)
            btn.pack(fill=tk.X, padx=5, pady=2)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#2A5A50"))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=bg_color))

        header = tk.Frame(self.root, bg="#1A3C34", height=60)
        header.grid(row=0, column=1, sticky="ew")
        header.grid_propagate(False)

        tk.Label(header, text="Admin Dashboard", font=("Arial", 18, "bold"), fg="white", bg="#1A3C34").pack(side=tk.LEFT, padx=15)

        user_frame = tk.Frame(header, bg="#1A3C34")
        user_frame.pack(side=tk.RIGHT, padx=10)

        try:
            user_img = Image.open("images/user_icon.png").resize((30, 30), Image.Resampling.LANCZOS)
            user_photo = ImageTk.PhotoImage(user_img)
            tk.Label(user_frame, image=user_photo, bg="#1A3C34").pack(side=tk.RIGHT, padx=5)
            user_frame.image = user_photo
        except (FileNotFoundError, Exception):
            tk.Label(user_frame, text="👤", font=("Arial", 20), bg="#1A3C34").pack(side=tk.RIGHT, padx=5)

        tk.Label(user_frame, text=f"{self.current_user['username']} | {self.current_user['occupation']}",
                 font=("Arial", 10), fg="white", bg="#1A3C34").pack(side=tk.RIGHT)

        action_frame = tk.Frame(header, bg="#1A3C34")
        action_frame.pack(side=tk.RIGHT, padx=5)
        tk.Button(action_frame, text="🔔", font=("Arial", 12), bg="#1A3C34", fg="white", bd=0,
                 command=lambda: messagebox.showinfo("Notification", "No notifications")).pack(side=tk.RIGHT, padx=5)
        tk.Button(action_frame, text="🔍", font=("Arial", 12), bg="#1A3C34", fg="white", bd=0,
                 command=lambda: messagebox.showinfo("Search", "Search not implemented")).pack(side=tk.RIGHT, padx=5)

        self.content_frame = tk.Frame(self.root, bg="#F5ECE0")
        self.content_frame.grid(row=1, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self.show_account_management()

    def show_main_screen(self):
        self.clear_window()
        self.root.configure(bg="#F5ECE0")

        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)

        sidebar = tk.Frame(self.root, width=220, bg="#1A3C34")
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsw")
        sidebar.grid_propagate(False)

        tk.Label(sidebar, text="Menu", font=("Arial", 16, "bold"), fg="white", bg="#1A3C34").pack(pady=(20, 10))

        menu_items = [
            ("Dashboard", "📊", self.show_dashboard),
            ("Residents", "👥", self.show_residents),
            ("Resident List", "📋", self.show_resident_list),
            ("Scan QR", "🔍", self.scan_qr_code),
            ("Profile", "👤", self.show_profile),
            ("Log Out", "🚪", self.show_login_screen)
        ]

        for btn_text, icon, cmd in menu_items:
            bg_color = "#1A3C34"
            btn = tk.Button(sidebar, text=f"{icon} {btn_text}", font=("Arial", 11), bg=bg_color, fg="white",
                           bd=0, anchor="w", padx=20, pady=10, command=cmd)
            btn.pack(fill=tk.X, padx=5, pady=2)
            btn.bind("<Enter>", lambda e, b=btn: b.configure(bg="#2A5A50"))
            btn.bind("<Leave>", lambda e, b=btn: b.configure(bg=bg_color))

        header = tk.Frame(self.root, bg="#1A3C34", height=60)
        header.grid(row=0, column=1, sticky="ew")
        header.grid_propagate(False)

        tk.Label(header, text="Resident Records", font=("Arial", 18, "bold"), fg="white", bg="#1A3C34").pack(side=tk.LEFT, padx=15)

        user_frame = tk.Frame(header, bg="#1A3C34")
        user_frame.pack(side=tk.RIGHT, padx=10)

        try:
            user_img = Image.open("images/user_icon.png").resize((30, 30), Image.Resampling.LANCZOS)
            user_photo = ImageTk.PhotoImage(user_img)
            tk.Label(user_frame, image=user_photo, bg="#1A3C34").pack(side=tk.RIGHT, padx=5)
            user_frame.image = user_photo
        except (FileNotFoundError, Exception):
            tk.Label(user_frame, text="👤", font=("Arial", 20), bg="#1A3C34").pack(side=tk.RIGHT, padx=5)

        tk.Label(user_frame, text=f"{self.current_user['username']} | {self.current_user['occupation']}",
                 font=("Arial", 10), fg="white", bg="#1A3C34").pack(side=tk.RIGHT)

        action_frame = tk.Frame(header, bg="#1A3C34")
        action_frame.pack(side=tk.RIGHT, padx=5)
        tk.Button(action_frame, text="🔔", font=("Arial", 12), bg="#1A3C34", fg="white", bd=0,
                 command=lambda: messagebox.showinfo("Notification", "No notifications")).pack(side=tk.RIGHT, padx=5)
        tk.Button(action_frame, text="🔍", font=("Arial", 12), bg="#1A3C34", fg="white", bd=0,
                 command=lambda: messagebox.showinfo("Search", "Search not implemented")).pack(side=tk.RIGHT, padx=5)

        self.content_frame = tk.Frame(self.root, bg="#F5ECE0")
        self.content_frame.grid(row=1, column=1, sticky="nsew")
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        self.show_residents()

    def show_profile(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        profile_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        profile_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        profile_frame.grid_rowconfigure(0, weight=1)
        profile_frame.grid_columnconfigure(0, weight=1)

        tk.Label(profile_frame, text="Profile Settings", font=("Arial", 16, "bold"), bg="#F5ECE0").pack(anchor="center", pady=10)
        tk.Label(profile_frame, text=f"{self.current_user['username']} | {self.current_user['occupation']}",
                 font=("Arial", 14), bg="#F5ECE0").pack(anchor="w", pady=5)
        tk.Button(profile_frame, text="Back", font=("Arial", 11), bg="#00A8E8", fg="white",
                 command=self.show_admin_dashboard if self.current_user['role'] in ['God', 'Goddess'] else self.show_main_screen).pack(pady=10)

    def show_account_management(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        management_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        management_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        management_frame.grid_rowconfigure(1, weight=1)
        management_frame.grid_columnconfigure(0, weight=1)

        tk.Label(management_frame, text="Account Management", font=("Arial", 16, "bold"), bg="#F5ECE0").grid(row=0, column=0, pady=10)

        table_frame = tk.Frame(management_frame, bg="#F5ECE0")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.user_tree = ttk.Treeview(table_frame,
                                     columns=("ID", "Username", "Role", "Occupation"),
                                     show="headings",
                                     height=15)
        self.user_tree.heading("ID", text="ID")
        self.user_tree.heading("Username", text="Username")
        self.user_tree.heading("Role", text="Role")
        self.user_tree.heading("Occupation", text="Occupation")
        self.user_tree.column("ID", width=50, anchor="center")
        self.user_tree.column("Username", width=150)
        self.user_tree.column("Role", width=100, anchor="center")
        self.user_tree.column("Occupation", width=150, anchor="center")
        self.user_tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.user_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.user_tree.configure(yscrollcommand=scrollbar.set)

        action_frame = tk.Frame(management_frame, bg="#F5ECE0")
        action_frame.grid(row=2, column=0, pady=10, sticky="ew")

        tk.Button(action_frame, text="Add User", font=("Arial", 11), bg="#28A745", fg="white",
                 command=self.show_add_user).pack(side=tk.LEFT, padx=5)
        tk.Button(action_frame, text="Edit User", font=("Arial", 11), bg="#FFC107", fg="black",
                 command=self.show_edit_user).pack(side=tk.LEFT, padx=5)
        tk.Button(action_frame, text="Delete User", font=("Arial", 11), bg="#DC3545", fg="white",
                 command=self.delete_user).pack(side=tk.LEFT, padx=5)

        self.load_users()

    def load_users(self):
        if not self.user_tree:
            return
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT id, username, role, occupation FROM users ORDER BY id')
                self.user_ids = {}
                for row in c.fetchall():
                    tree_id = self.user_tree.insert("", tk.END, values=(row[0], row[1], row[2], row[3]))
                    self.user_ids[tree_id] = row[0]
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")

    def show_add_user(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add User")
        add_window.geometry("400x300")
        add_window.configure(bg="#F5ECE0")

        tk.Label(add_window, text="Add New User", font=("Arial", 14, "bold"), bg="#F5ECE0").pack(pady=10)

        form_frame = tk.Frame(add_window, bg="#F5ECE0")
        form_frame.pack(padx=20, pady=10)

        tk.Label(form_frame, text="Username:", font=("Arial", 11), bg="#F5ECE0").pack(anchor="w")
        username_entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
        username_entry.pack(pady=5)

        tk.Label(form_frame, text="Password:", font=("Arial", 11), bg="#F5ECE0").pack(anchor="w")
        password_entry = tk.Entry(form_frame, font=("Arial", 10), width=30, show="*")
        password_entry.pack(pady=5)

        tk.Label(form_frame, text="Role:", font=("Arial", 11), bg="#F5ECE0").pack(anchor="w")
        role_var = tk.StringVar(value="Hero")
        role_menu = ttk.Combobox(form_frame, textvariable=role_var,
                                values=["God", "Goddess", "Hero", "Mage", "Spearman", "Sword Saint",
                                        "Healer", "Knight", "Archer", "Summoner", "Berserker",
                                        "Tactician", "Alchemist", "Engineer", "Bard", "Dragon Rider"],
                                state="readonly")
        role_menu.pack(pady=5)

        def submit_user():
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            role = role_var.get()

            if not username or not password:
                messagebox.showerror("Error", "Username and password are required")
                return

            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    hashed_password = hashlib.sha256(password.encode()).hexdigest()
                    c.execute('INSERT INTO users (username, password, role, occupation) VALUES (?, ?, ?, ?)',
                             (username, hashed_password, role, role))
                    conn.commit()
                messagebox.showinfo("Success", "User added successfully")
                self.load_users()
                add_window.destroy()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to add user: {str(e)}")

        tk.Button(form_frame, text="Submit", font=("Arial", 11), bg="#28A745", fg="white",
                 command=submit_user).pack(pady=20)

    def show_edit_user(self):
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a user to edit")
            return

        user_id = self.user_ids.get(selected[0])
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT username, role, occupation FROM users WHERE id = ?', (user_id,))
                user = c.fetchone()
                if not user:
                    messagebox.showerror("Error", "User not found")
                    return
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load user: {str(e)}")
            return

        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit User")
        edit_window.geometry("400x300")
        edit_window.configure(bg="#F5ECE0")

        tk.Label(edit_window, text="Edit User", font=("Arial", 14, "bold"), bg="#F5ECE0").pack(pady=10)

        form_frame = tk.Frame(edit_window, bg="#F5ECE0")
        form_frame.pack(padx=20, pady=10)

        tk.Label(form_frame, text="Username:", font=("Arial", 11), bg="#F5ECE0").pack(anchor="w")
        username_entry = tk.Entry(form_frame, font=("Arial", 10), width=30)
        username_entry.insert(0, user[0])
        username_entry.pack(pady=5)

        tk.Label(form_frame, text="Password (leave blank to keep unchanged):", font=("Arial", 11), bg="#F5ECE0").pack(anchor="w")
        password_entry = tk.Entry(form_frame, font=("Arial", 10), width=30, show="*")
        password_entry.pack(pady=5)

        tk.Label(form_frame, text="Role:", font=("Arial", 11), bg="#F5ECE0").pack(anchor="w")
        role_var = tk.StringVar(value=user[1])
        role_menu = ttk.Combobox(form_frame, textvariable=role_var,
                                values=["God", "Goddess", "Hero", "Mage", "Spearman", "Sword Saint",
                                        "Healer", "Knight", "Archer", "Summoner", "Berserker",
                                        "Tactician", "Alchemist", "Engineer", "Bard", "Dragon Rider"],
                                state="readonly")
        role_menu.pack(pady=5)

        def update_user():
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            role = role_var.get()

            if not username:
                messagebox.showerror("Error", "Username is required")
                return

            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    if password:
                        hashed_password = hashlib.sha256(password.encode()).hexdigest()
                        c.execute('UPDATE users SET username = ?, password = ?, role = ?, occupation = ? WHERE id = ?',
                                 (username, hashed_password, role, role, user_id))
                    else:
                        c.execute('UPDATE users SET username = ?, role = ?, occupation = ? WHERE id = ?',
                                 (username, role, role, user_id))
                    conn.commit()
                messagebox.showinfo("Success", "User updated successfully")
                self.load_users()
                edit_window.destroy()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to update user: {str(e)}")

        tk.Button(form_frame, text="Update", font=("Arial", 11), bg="#28A745", fg="white",
                 command=update_user).pack(pady=20)

    def delete_user(self):
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a user to delete")
            return

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this user?"):
            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    for item in selected:
                        user_id = self.user_ids.get(item)
                        c.execute('DELETE FROM users WHERE id = ?', (user_id,))
                    conn.commit()
                messagebox.showinfo("Success", "User deleted successfully")
                self.load_users()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to delete user: {str(e)}")

    def show_dashboard(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        dashboard_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        dashboard_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        dashboard_frame.grid_rowconfigure((0, 1), weight=1)
        dashboard_frame.grid_columnconfigure((0, 1, 2), weight=1)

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
                ages = [self.calculate_age(row[0]) for row in c.fetchall()]
                total_children = sum(1 for age in ages if age < 18)
                total_elders = sum(1 for age in ages if age >= 60)
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load dashboard: {str(e)}")
            return

        cards = [
            ("Total Population", "👥", total_population, "#28A745", 0, 0),
            ("Children", "👶", total_children, "#1A3C34", 0, 1),
            ("Male/Female", "♂♀", f"{total_males}/{total_females}", "#F28C38", 0, 2),
            ("Elders", "👴", total_elders, "#00A8E8", 1, 0)
        ]

        for title, icon, value, bg_color, row, col in cards:
            card = tk.Frame(dashboard_frame, bg=bg_color, bd=1, relief="flat")
            card.grid(row=row, column=col, padx=5, pady=5, sticky="nsew")
            tk.Label(card, text=title, font=("Arial", 14, "bold"), fg="white", bg=bg_color).pack(pady=5)
            tk.Label(card, text=icon, font=("Arial", 24), fg="white", bg=bg_color).pack()
            tk.Label(card, text=str(value), font=("Arial", 20, "bold"), fg="white", bg=bg_color).pack(pady=5)

    def show_resident_list(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        list_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        list_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        list_frame.grid_rowconfigure(1, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        filter_frame = tk.Frame(list_frame, bg="#F5ECE0")
        filter_frame.grid(row=0, column=0, sticky="w", pady=10)

        tk.Label(filter_frame, text="Filter by Zone:", font=("Arial", 11, "bold"), bg="#F5ECE0").pack(side=tk.LEFT, padx=5)

        self.zone_filter_var = tk.StringVar(value="All")
        zones = ["All"] + sorted(self.get_unique_zones())
        zone_menu = ttk.Combobox(filter_frame, textvariable=self.zone_filter_var, values=zones,
                                state="readonly", width=15, font=("Arial", 10))
        zone_menu.pack(side=tk.LEFT, padx=5)
        zone_menu.bind("<<ComboboxSelected>>", lambda e: self.load_residents_list())

        table_frame = tk.Frame(list_frame, bg="#F5ECE0")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.list_tree = ttk.Treeview(table_frame,
                                     columns=("ID", "Name", "Zone", "Sex", "Age"),
                                     show="headings",
                                     height=15)
        self.list_tree.heading("ID", text="ID")
        self.list_tree.heading("Name", text="Name")
        self.list_tree.heading("Zone", text="Zone")
        self.list_tree.heading("Sex", text="Sex")
        self.list_tree.heading("Age", text="Age")
        self.list_tree.column("ID", width=50, anchor="center")
        self.list_tree.column("Name", width=250)
        self.list_tree.column("Zone", width=100, anchor="center")
        self.list_tree.column("Sex", width=100, anchor="center")
        self.list_tree.column("Age", width=80, anchor="center")
        self.list_tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.list_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.list_tree.configure(yscrollcommand=scrollbar.set)

        self.load_residents_list()

    def get_unique_zones(self):
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT DISTINCT zone FROM residents WHERE zone IS NOT NULL ORDER BY zone')
                return [row[0] for row in c.fetchall()]
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load zones: {str(e)}")
            return []

    def load_residents_list(self):
        if not self.list_tree:
            return
        for item in self.list_tree.get_children():
            self.list_tree.delete(item)

        zone = self.zone_filter_var.get()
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
                    name = f"{row[1]} {row[2]} {row[3]} {row[4]}".strip()
                    age = self.calculate_age(row[7])
                    tree_id = self.list_tree.insert("", tk.END,
                                                  values=(row[0], name, row[5], row[6], age))
                    self.resident_ids[tree_id] = row
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load residents: {str(e)}")

    def show_residents(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        residents_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        residents_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        residents_frame.grid_rowconfigure(1, weight=1)
        residents_frame.grid_columnconfigure(0, weight=1)

        header_frame = tk.Frame(residents_frame, bg="#F5ECE0")
        header_frame.grid(row=0, column=0, sticky="ew", pady=10)

        tk.Label(header_frame, text="Residents Overview", font=("Arial", 16, "bold"), bg="#F5ECE0").pack(side=tk.LEFT)
        tk.Button(header_frame, text="+ Add Resident", font=("Arial", 11), bg="#28A745", fg="white",
                 command=self.show_add_resident).pack(side=tk.RIGHT, padx=10)

        table_frame = tk.Frame(residents_frame, bg="#F5ECE0")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(table_frame,
                                columns=("Name", "Sex", "Birthdate", "Zone"),
                                show="headings",
                                height=15)
        self.tree.heading("Name", text="Name")
        self.tree.heading("Sex", text="Sex")
        self.tree.heading("Birthdate", text="Birthdate")
        self.tree.heading("Zone", text="Zone")
        self.tree.column("Name", width=250)
        self.tree.column("Sex", width=100, anchor="center")
        self.tree.column("Birthdate", width=150, anchor="center")
        self.tree.column("Zone", width=100, anchor="center")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        self.load_residents()

        action_frame = tk.Frame(residents_frame, bg="#F5ECE0")
        action_frame.grid(row=2, column=0, pady=10, sticky="ew")

        tk.Button(action_frame, text="Delete Selected", font=("Arial", 11), bg="#DC3545", fg="white",
                 command=self.delete_resident).pack(side=tk.LEFT, padx=5)
        tk.Button(action_frame, text="View QR Code", font=("Arial", 11), bg="#00A8E8", fg="white",
                 command=self.view_qr_code).pack(side=tk.LEFT, padx=5)
        tk.Button(action_frame, text="View Resident", font=("Arial", 11), bg="#FFC107", fg="black",
                 command=self.show_view_resident).pack(side=tk.LEFT, padx=5)

        qr_frame = tk.Frame(residents_frame, bg="#F5ECE0")
        qr_frame.grid(row=3, column=0, pady=10)
        self.qr_label = tk.Label(qr_frame, bg="#F5ECE0")
        self.qr_label.pack()

    def load_residents(self):
        if not self.tree:
            return
        for item in self.tree.get_children():
            self.tree.delete(item)
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT id, fname, mname, lname, suffix, sex, bday, zone FROM residents ORDER BY id')
                self.resident_ids.clear()
                for row in c.fetchall():
                    name = f"{row[1]} {row[2]} {row[3]} {row[4]}".strip()
                    try:
                        birthdate = datetime.strptime(row[6], '%Y-%m-%d').strftime('%B %d, %Y')
                    except ValueError:
                        messagebox.showerror("Error", "Invalid birth date")
                        birthdate = row[6]
                    tree_id = self.tree.insert('', tk.END, values=(name, row[5], birthdate, row[7]))
                    self.resident_ids[tree_id] = row
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load residents: {str(e)}")

    def delete_resident(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a resident to delete")
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to delete this resident?"):
            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    for item in selected:
                        resident_data = self.resident_ids.get(item)
                        if not resident_data:
                            continue
                        resident_id = resident_data[0]
                        c.execute('SELECT qr_code, profile FROM residents WHERE id = ?', (resident_id,))
                        result = c.fetchone()
                        if result:
                            qr_path, profile_path = result
                            if qr_path and os.path.exists(qr_path):
                                try:
                                    os.remove(qr_path)
                                except OSError:
                                    pass
                            if profile_path and os.path.exists(profile_path):
                                try:
                                    os.remove(profile_path)
                                except OSError:
                                    pass
                        c.execute('DELETE FROM residents WHERE id = ?', (resident_id,))
                    conn.commit()
                self.load_residents()
                if self.qr_label:
                    self.qr_label.configure(image='')
                    self.qr_label.image = None
                messagebox.showinfo("Success", "Resident deleted successfully")
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to delete resident: {str(e)}")

    def view_qr_code(self):
        selected = self.tree.selection() if self.tree else []
        if not selected:
            messagebox.showerror("Error", "Please select a resident to view QR code")
            return

        resident_id = self.resident_ids.get(selected[0])[0]
        if not resident_id:
            messagebox.showerror("Error", "Resident ID not found")
            return

        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT qr_code FROM residents WHERE id = ?', (resident_id,))
                result = c.fetchone()
                if not result or not result[0]:
                    messagebox.showerror("Error", "QR code not found")
                    return
                qr_path = result[0]
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load QR code: {str(e)}")
            return

        if qr_path and os.path.exists(qr_path):
            try:
                img = Image.open(qr_path)
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                if self.qr_label:
                    self.qr_label.config(image=photo)
                    self.qr_label.image = photo
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load QR code: {str(e)}")
        else:
            messagebox.showerror("Error", "QR code file not found")

    def scan_qr_code(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        scan_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        scan_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        scan_frame.grid_rowconfigure(0, weight=1)
        scan_frame.grid_columnconfigure(0, weight=1)

        scanner_frame = tk.Frame(scan_frame, bg="white", bd=1, relief="solid")
        scanner_frame.grid(row=0, column=0, pady=50)

        canvas = tk.Canvas(scanner_frame, bg="white", width=300, height=300)
        canvas.grid(row=0, column=0)
        canvas.create_rectangle(10, 10, 290, 300, outline="#28A745", width=5)
        canvas.create_line(50, 150, 10, 150, fill="#28A745", width=5)
        canvas.create_line(250, 150, 290, 150, fill="#28A745", width=5)
        canvas.create_line(150, 50, 150, 10, fill="#28A745", width=5)
        canvas.create_line(150, 250, 150, 290, fill="#28A745", width=5)

        tk.Label(scan_frame, text="Scan QR Code", font=("Arial", 14, "bold"), bg="#F5ECE0").grid(row=1, column=0, pady=10)
        tk.Button(scan_frame, text="Stop Scanning", font=("Arial", 11), bg="#DC3545", fg="white",
                 command=lambda: setattr(self, 'scanning', False)).grid(row=2, column=0, pady=10)

        if self.scanning:
            messagebox.showinfo("Info", "QR code scanner is already running")
            return

        self.scanning = True
        cap = None
        try:
            cap = cv2.VideoCapture(0)
            if not cap or not cap.isOpened():
                messagebox.showerror("Error", "Failed to access webcam")
                self.scanning = False
                return

            qr_detector = cv2.QRCodeDetector()
            while self.scanning:
                ret, frame = cap.read()
                if not ret:
                    messagebox.showerror("Error", "Failed to read from webcam")
                    break

                data, points, _ = qr_detector.detectAndDecode(frame)
                if data:
                    try:
                        resident_data = json.loads(data)
                        if isinstance(resident_data, dict):
                            self.show_view_resident(resident_data=resident_data)
                            break
                        else:
                            messagebox.showerror("Error", "Invalid QR code data format")
                            break
                    except json.JSONDecodeError as e:
                        messagebox.showerror("Error", f"Invalid QR code data: {str(e)}")
                        break

                cv2.imshow("QR Code Scanner - Press 'q' to quit", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    break

        except Exception as e:
            messagebox.showerror("Error", f"An error occurred during QR scanning: {str(e)}")
        finally:
            if cap and cap.isOpened():
                cap.release()
            cv2.destroyAllWindows()
            self.scanning = False

    def show_view_resident(self, resident_data=None):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        view_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        view_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        view_frame.grid_rowconfigure(0, weight=1)
        view_frame.grid_columnconfigure(1, weight=1)

        if resident_data is None:
            selected = self.tree.selection() if self.tree else []
            if not selected:
                messagebox.showerror("Error", "Please select a resident to view")
                return
            try:
                resident_id = self.resident_ids.get(selected[0])[0]
                if not resident_id:
                    messagebox.showerror("Error", "Resident ID not found")
                    return
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    c.execute('SELECT * FROM residents WHERE id = ?', (resident_id,))
                    resident = c.fetchone()
                    if not resident:
                        messagebox.showerror("Error", "Resident not found")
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
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to load resident: {str(e)}")
                return

        profile_frame = tk.Frame(view_frame, bg="#F5ECE0", bd=1, relief="solid")
        profile_frame.grid(row=0, column=0, padx=10, pady=10, sticky="n")

        profile_path = resident_data.get('profile', '')
        if profile_path and os.path.exists(profile_path):
            try:
                profile_img = Image.open(profile_path).resize((150, 150), Image.Resampling.LANCZOS)
                profile_photo = ImageTk.PhotoImage(profile_img)
                tk.Label(profile_frame, image=profile_photo, bg="#F5ECE0").pack(pady=10)
                profile_frame.image = profile_photo
            except Exception:
                tk.Label(profile_frame, text="👤", font=("Arial", 50), bg="#F5ECE0").pack(pady=10)
        else:
            try:
                profile_img = Image.open("images/profile_silhouette.png").resize((150, 150), Image.Resampling.LANCZOS)
                profile_photo = ImageTk.PhotoImage(profile_img)
                tk.Label(profile_frame, image=profile_photo, bg="#F5ECE0").pack(pady=10)
                profile_frame.image = profile_photo
            except (FileNotFoundError, Exception):
                tk.Label(profile_frame, text="👤", font=("Arial", 50), bg="#F5ECE0").pack(pady=10)

        tk.Button(profile_frame, text="📷 Capture Photo", font=("Arial", 11), bg="#00A8E8", fg="white",
                 command=self.capture_photo).pack(pady=5)
        tk.Button(profile_frame, text="📎 Upload Photo", font=("Arial", 11), bg="#00A8E8", fg="white",
                 command=self.select_photo).pack(pady=5)

        form_right = tk.Frame(view_frame, bg="#F5ECE0")
        form_right.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        form_right.grid_columnconfigure((0, 1, 2), weight=1)

        tk.Label(form_right, text="Resident Details", font=("Arial", 16, "bold"), bg="#F5ECE0").grid(row=0, column=0, columnspan=3, pady=10)

        basic_fields = [
            ("Full Name", resident_data.get('name', '')),
            ("Sex", resident_data.get('sex', '')),
            ("Birthdate", resident_data.get('bday', '')),
            ("Place of Birth", resident_data.get('pob', '')),
            ("Citizenship", resident_data.get('citizenship', '')),
            ("Religion", resident_data.get('religion', '')),
            ("Contact Number", resident_data.get('contact', ''))
        ]
        for i, (label, value) in enumerate(basic_fields):
            row = (i // 3) + 1
            col = (i % 3)
            tk.Label(form_right, text=label + ":", font=("Arial", 11, "bold"), bg="#F5ECE0").grid(row=row, column=col*2, padx=5, pady=5, sticky="w")
            tk.Label(form_right, text=value, font=("Arial", 11), bg="#F5ECE0", wraplength=200).grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")

        tk.Label(form_right, text="Address", font=("Arial", 14, "bold"), bg="#F5ECE0").grid(row=4, column=0, columnspan=3, pady=10)
        address_fields = [
            ("Province", resident_data.get('province', '')),
            ("Municipality/City", resident_data.get('mun', '')),
            ("Zipcode", resident_data.get('zipcode', '')),
            ("Barangay", resident_data.get('brgy', '')),
            ("Zone", resident_data.get('zone', '')),
            ("Street", resident_data.get('street', ''))
        ]
        for i, (label, value) in enumerate(address_fields):
            row = (i // 3) + 5
            col = (i % 3)
            tk.Label(form_right, text=label + ":", font=("Arial", 11, "bold"), bg="#F5ECE0").grid(row=row, column=col*2, padx=5, pady=5, sticky="w")
            tk.Label(form_right, text=value, font=("Arial", 11), bg="#F5ECE0", wraplength=200).grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")

        tk.Label(form_right, text="Personal Status", font=("Arial", 14, "bold"), bg="#F5ECE0").grid(row=7, column=0, columnspan=3, pady=10)
        status_fields = [
            ("Educational Attainment", resident_data.get('educational', '')),
            ("Occupation", resident_data.get('occupation', '')),
            ("Civil Status", resident_data.get('civil_status', '')),
            ("Voter Status", resident_data.get('voter_status', '')),
            ("Labor Status", resident_data.get('labor_status', '')),
            ("PWD Status", resident_data.get('pwd_status', '')),
            ("4Ps Member", resident_data.get('four_p', '')),
            ("Life Status", resident_data.get('status', ''))
        ]
        for i, (label, value) in enumerate(status_fields):
            row = (i // 3) + 8
            col = (i % 3)
            tk.Label(form_right, text=label + ":", font=("Arial", 11, "bold"), bg="#F5ECE0").grid(row=row, column=col*2, padx=5, pady=5, sticky="w")
            tk.Label(form_right, text=value, font=("Arial", 11), bg="#F5ECE0", wraplength=200).grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")

        button_frame = tk.Frame(form_right, bg="#F5ECE0")
        button_frame.grid(row=10, column=0, columnspan=3, pady=20)
        tk.Button(button_frame, text="Update", font=("Arial", 11), bg="#28A745", fg="white",
                 command=lambda: messagebox.showinfo("Update", "Update not implemented")).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Done", font=("Arial", 11), bg="#00A8E8", fg="white",
                 command=self.show_residents).pack(side=tk.LEFT, padx=5)

    def capture_photo(self):
        cap = cv2.VideoCapture(0)
        if not cap.isOpened():
            messagebox.showerror("Error", "Failed to access webcam")
            return

        try:
            ret, frame = cap.read()
            if ret:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                photo_path = f"photos/photo_{timestamp}.jpg"
                os.makedirs("photos", exist_ok=True)
                cv2.imwrite(photo_path, frame)
                self.profile_photo_path = photo_path
                self.update_profile_image()
            else:
                messagebox.showerror("Error", "Failed to capture photo")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to capture photo: {str(e)}")
        finally:
            cap.release()
            cv2.destroyAllWindows()

    def select_photo(self):
        file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png *.jpeg *.jpg")])
        if file_path:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            photo_path = f"photos/photo_{timestamp}.jpg"
            os.makedirs("photos", exist_ok=True)
            try:
                img = Image.open(file_path).convert("RGB")
                img.save(photo_path, "JPEG")
                self.profile_photo_path = photo_path
                self.update_profile_image()
            except Exception as e:
                messagebox.showerror("Error", f"Failed to upload photo: {str(e)}")

    def update_profile_image(self):
        if self.profile_photo_path and os.path.exists(self.profile_photo_path) and self.profile_label:
            try:
                img = Image.open(self.profile_photo_path).resize((150, 150), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.profile_label.configure(image=photo)
                self.profile_label.image = photo
            except Exception as e:
                self.profile_label.configure(text="👤", font=("Arial", 50))
                messagebox.showerror("Error", f"Failed to load profile image: {str(e)}")
        elif self.profile_label:
            try:
                img = Image.open("images/profile_silhouette.png").resize((150, 150), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.profile_label.configure(image=photo)
                self.profile_label.image = photo
            except (FileNotFoundError, Exception):
                self.profile_label.configure(text="👤", font=("Arial", 50))

    def generate_id_card_no(self):
        timestamp = datetime.now().strftime("%Y%m%d%H%M%S")
        return f"BRGY-{timestamp}"

    def generate_qr_code(self, resident_data):
        qr_data = json.dumps(resident_data)
        qr = qrcode.QRCode(version=2, box_size=10, border=5)
        qr.add_data(qr_data)
        qr.make(fit=True)
        qr_img = qr.make_image(fill_color="black", back_color="white")
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        qr_path = f"qrcodes/qr_{timestamp}.png"
        os.makedirs("qrcodes", exist_ok=True)
        qr_img.save(qr_path)
        return qr_path

    def show_add_resident(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        form_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        form_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        form_frame.grid_rowconfigure(0, weight=1)
        form_frame.grid_columnconfigure(1, weight=1)

        profile_frame = tk.Frame(form_frame, bg="#F5ECE0", bd=1, relief="solid")
        profile_frame.grid(row=0, column=0, padx=10, pady=10, sticky="n")

        self.profile_label = tk.Label(profile_frame, bg="#F5ECE0")
        self.profile_label.pack(pady=10)

        self.update_profile_image()

        photo_buttons = tk.Frame(profile_frame, bg="#F5ECE0")
        photo_buttons.pack(pady=5)
        tk.Button(photo_buttons, text="📷 Capture", font=("Arial", 11), bg="#00A8E8", fg="white",
                  command=self.capture_photo).pack(side=tk.LEFT, padx=5)
        tk.Button(photo_buttons, text="📎 Upload", font=("Arial", 11), bg="#00A8E8", fg="white",
                  command=self.select_photo).pack(side=tk.LEFT, padx=5)

        form_right = tk.Frame(form_frame, bg="#F5ECE0")
        form_right.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        form_right.grid_columnconfigure((0, 1, 2), weight=1)

        tk.Label(form_right, text="Add New Resident", font=("Arial", 16, "bold"), bg="#F5ECE0").pack(anchor="center", pady=10)

        fields_basic = [
            ("First Name", tk.Entry, None),
            ("Last Name", tk.Entry, None),
            ("Middle Name", tk.Entry, None),
            ("Suffix", tk.Entry, None),
            ("Sex", ttk.Combobox, ["Male", "Female"]),
            ("Birthday", DateEntry, None),
            ("Place of Birth", tk.Entry, None),
            ("Citizenship", ttk.Combobox, ["Filipino", "American", "Chinese", "Other"]),
            ("Religion", tk.Entry, None),
            ("Contact Number", tk.Entry, None)
        ]

        self.entries = {}
        for i, (label, widget_type, values) in enumerate(fields_basic):
            row = (i // 3) + 1
            col = (i % 3)
            tk.Label(form_right, text=label + ":", font=("Arial", 11, "bold"), bg="#F5ECE0").grid(row=row, column=col*2, padx=5, pady=5, sticky="w")
            if widget_type == ttk.Combobox:
                entry = ttk.Combobox(form_right, font=("Arial", 10), values=values, width=20, state="readonly")
                entry.grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")
                if values:
                    entry.set(values[0] if label == "Citizenship" else "")
            elif widget_type == DateEntry:
                entry = DateEntry(form_right, font=("Arial", 10), width=20, date_pattern="yyyy-mm-dd")
                entry.grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")
            else:
                entry = tk.Entry(form_right, font=("Arial", 10), width=20, bd=1, relief="solid")
                entry.grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")
            self.entries[label.lower().replace(" ", "_")] = entry

        tk.Label(form_right, text="Address", font=("Arial", 14, "bold"), bg="#F5ECE0").grid(row=4, column=0, columnspan=3, pady=10)
        fields_address = [
            ("Province", tk.Entry, None),
            ("Municipality", tk.Entry, None),
            ("Zipcode", tk.Entry, None),
            ("Barangay", tk.Entry, None),
            ("Zone", tk.Entry, None),
            ("Street", tk.Entry, None)
        ]

        for i, (label, widget_type, value) in enumerate(fields_address):
            row = (i // 3) + 5
            col = (i % 3)
            tk.Label(form_right, text=label + ":", font=("Arial", 11, "bold"), bg="#F5ECE0").grid(row=row, column=col*2, padx=5, pady=5, sticky="w")
            entry = tk.Entry(form_right, font=("Arial", 10), width=20, bd=1, relief="solid")
            entry.grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")
            self.entries[label.lower()] = entry

        tk.Label(form_right, text="Personal Status", font=("Arial", 14, "bold"), bg="#F5ECE0").grid(row=7, column=0, columnspan=3, pady=10)
        fields_status = [
            ("Educational Attainment", tk.Entry, None),
            ("Occupation", tk.Entry, None),
            ("Civil Status", ttk.Combobox, ["Single", "Married", "Widowed", "Divorced", "Separated"]),
            ("Voter Status", ttk.Combobox, ["Yes", "No"]),
            ("Labor Status", ttk.Combobox, ["Employed", "Unemployed", "Self-Employed", "Retired", "Student"]),
            ("PWD", ttk.Combobox, ["Yes", "No"]),
            ("4Ps Member", ttk.Combobox, ["Yes", "No"]),
            ("Status", ttk.Combobox, ["Alive", "Deceased"])
        ]

        for i, (label, widget_type, *args) in enumerate(fields_status):
            row = (i // 3) + 8
            col = (i % 3)
            tk.Label(form_right, text=label + ":", font=("Arial", 11, "bold"), bg="#F5ECE0").grid(row=row, column=col*2, padx=5, pady=5, sticky="w")
            if widget_type == ttk.Combobox:
                entry = ttk.Combobox(form_right, font=("Arial", 10), values=args[0], width=20, state="readonly")
                entry.grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")
                if args[0]:
                    entry.set(args[0][0])
            else:
                entry = tk.Entry(form_right, font=("Arial", 10), width=20, bd=1, relief="solid")
                entry.grid(row=row, column=col*2+1, padx=5, pady=5, sticky="w")
            self.entries[label.lower().replace(" ", "_")] = entry

        button_frame = tk.Frame(form_right, bg="#F5ECE0")
        button_frame.grid(row=10, column=0, columnspan=3, pady=20)
        tk.Button(button_frame, text="Submit", font=("Arial", 11), bg="#28A745", fg="white",
                 command=self.submit_resident).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", font=("Arial", 11), bg="#DC3545", fg="white",
                 command=self.show_residents).pack(side=tk.LEFT, padx=5)

    def submit_resident(self):
        required_fields = [
            'first_name', 'last_name', 'sex', 'bday', 'place_of_birth', 'pob', 'citizenship', 'religion',
            'contact_number', 'street', 'zone', 'barangay', 'municipality', 'mun', 'province', 'zipcode',
            'educational_attainment', 'occupation', 'civil_status', 'voter_status',
            'labor_status', 'pwd', 'four_p', 'status'
        ]
        resident_data = {}
        for field in required_fields:
            if field == 'bday':
                try:
                    value = self.entries[field].get_date().strftime('%Y-%m-%d')
                except AttributeError:
                    value = self.entries[field].get()
            else:
                value = self.entries[field].get().strip()
            if not value and field not in ['middle_name', 'suffix', 'pob', 'mun']:
                messagebox.showerror("Error", f"Missing required field: {field.replace('_', ' ').title()}")
                return
            resident_data[field] = value

        resident_data['middle_name'] = self.entries['middle_name'].get().strip() or ''
        resident_data['suffix'] = self.entries['suffix'].get().strip() or ''
        resident_data['id_card_no'] = self.generate_id_card_no()
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('''
                    INSERT INTO residents (
                        fname, mname, lname, suffix, sex, bday, pob,
                        religion, citizenship, street, zone, brgy, mun,
                        province, zipcode, contact, educational, occupation,
                        civil_status, labor_status, voter_status, pwd_status,
                        four_p, status, id_card_no, profile, qr_code
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    resident_data['first_name'],
                    resident_data['middle_name'],
                    resident_data['last_name'],
                    resident_data['suffix'],
                    resident_data['sex'],
                    resident_data['bday'],
                    resident_data['place_of_birth'],
                    resident_data['religion'],
                    resident_data['citizenship'],
                    resident_data['street'],
                    resident_data['zone'],
                    resident_data['barangay'],
                    resident_data['municipality'],
                    resident_data['province'],
                    resident_data['zipcode'],
                    resident_data['contact_number'],
                    resident_data['educational_attainment'],
                    resident_data['occupation'],
                    resident_data['civil_status'],
                    resident_data['labor_status'],
                    resident_data['voter_status'],
                    resident_data['pwd'],
                    resident_data['four_p'],
                    resident_data['status'],
                    resident_data['id_card_no'],
                    self.profile_photo_path or '',
                    ''
                ))
                resident_id = c.lastrowid
                conn.commit()

            qr_data = {
                'id': resident_id,
                'name': f"{resident_data['first_name']} {resident_data['middle_name']} {resident_data['last_name']} {resident_data.get('suffix', '')}".strip(),
                'id_card_no': resident_data['id_card_no']
            }
            qr_path = self.generate_qr_code(qr_data)

            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('UPDATE residents SET qr_code = ? WHERE id = ?', (qr_path, resident_id))
                conn.commit()

            self.profile_photo_path = None
            messagebox.showinfo("Success", "Resident added successfully")
            self.show_residents()

        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to add resident: {str(e)}")

if __name__ == "__main__":
    root = tk.Tk()
    app = BarangayApp(root)
    root.mainloop()
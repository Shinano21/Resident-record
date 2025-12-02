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
        self.active_page = None
        self.sidebar_buttons = {}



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
        self.root.minsize(800, 600)  # Minimum window size for responsiveness

        self.init_db()
        self.show_login_screen()

    def init_db(self):
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fname TEXT NOT NULL,
                        mname TEXT NOT NULL,
                        lname TEXT NOT NULL,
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
                    roles = [
                        ('Admin', 'One', 'User', 'admin1', 'Admin', 'Admin'),
                        ('Barangay', 'Cap', 'Tan', 'captain1', 'Barangay Captain', 'Barangay Captain'),
                        ('Kagawad', 'One', 'Member', 'kagawad1', 'Barangay Kagawad', 'Barangay Kagawad'),
                        ('SK', 'Youth', 'Chair', 'skchair1', 'SK Chairperson', 'SK Chairperson'),
                        ('Secretary', 'Doc', 'Clerk', 'secretary1', 'Barangay Secretary', 'Barangay Secretary'),
                        ('Treasurer', 'Fund', 'Keeper', 'treasurer1', 'Barangay Treasurer', 'Barangay Treasurer'),
                        ('Tanod', 'Patrol', 'Guard', 'tanod1', 'Barangay Tanod', 'Barangay Tanod'),
                        ('BPSO', 'Safety', 'Officer', 'bpso1', 'Barangay Public Safety Officer', 'Barangay Public Safety Officer'),
                        ('Health', 'Care', 'Worker', 'bhw1', 'Barangay Health Worker', 'Barangay Health Worker'),
                        ('Nutrition', 'Health', 'Scholar', 'bns1', 'Barangay Nutrition Scholar', 'Barangay Nutrition Scholar'),
                        ('Daycare', 'Child', 'Worker', 'daycare1', 'Day Care Worker', 'Day Care Worker'),
                        ('Utility', 'Service', 'Worker', 'utility1', 'Barangay Utility Worker', 'Barangay Utility Worker'),
                        ('Clerk', 'Office', 'Staff', 'clerk1', 'Barangay Clerk', 'Barangay Clerk'),
                        ('Watcher', 'Vigil', 'Guard', 'watcher1', 'Barangay Watcher', 'Barangay Watcher')
                    ]
                    for fname, mname, lname, username, role, occupation in roles:
                        c.execute('INSERT INTO users (fname, mname, lname, username, password, role, occupation) VALUES (?, ?, ?, ?, ?, ?, ?)',
                                 (fname, mname, lname, username, hashed_password, role, occupation))
                    conn.commit()
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Failed to initialize database: {str(e)}")
    
    def update_sidebar_highlight(self, sidebar_buttons):
        for name, btn in sidebar_buttons.items():
            if name == self.active_page:
                btn.config(bg="#F28C38")  # active = orange
            else:
                btn.config(bg="#1A3C34")  # inactive = dark green


    def show_login_screen(self):
        self.clear_window()
        self.root.configure(bg="#F5ECE0")

        # Center layout
        container = tk.Frame(self.root, bg="#F5ECE0")
        container.pack(expand=True)

        # Login Card
        card = tk.Frame(container, bg="white", bd=0, relief="flat", padx=40, pady=40)
        card.pack()

        # Logo (optional)
        try:
            logo_img = Image.open("images/hyacine2.png").resize((120, 120), Image.Resampling.LANCZOS)
            self.login_logo = ImageTk.PhotoImage(logo_img)
            tk.Label(card, image=self.login_logo, bg="white").pack(pady=(0, 10))
        except:
            tk.Label(card, text="LOGO", bg="white", fg="#1A3C34", font=("Arial", 18, "bold")).pack(pady=10)

        # Title
        tk.Label(card, text="Staff Login", font=("Arial", 20, "bold"), bg="white", fg="#1A3C34").pack(pady=(0, 20))

        # Username
        tk.Label(card, text="Username", font=("Arial", 11), bg="white", anchor="w").pack(fill="x")
        self.username_entry = tk.Entry(card, font=("Arial", 12), bd=1, relief="solid")
        self.username_entry.pack(fill="x", pady=(0, 15))

        # Password
        tk.Label(card, text="Password", font=("Arial", 11), bg="white", anchor="w").pack(fill="x")
        self.password_entry = tk.Entry(card, font=("Arial", 12), bd=1, relief="solid", show="*")
        self.password_entry.pack(fill="x", pady=(0, 15))

        # Show password
        self.show_password_var = tk.BooleanVar()
        tk.Checkbutton(card, text="Show Password", variable=self.show_password_var,
                    bg="white", font=("Arial", 10),
                    command=self.toggle_password).pack(anchor="w", pady=(0, 10))

        # Login Button
        login_button = tk.Button(card, text="Login", font=("Arial", 12, "bold"), bg="#28A745", fg="white",
                                 activebackground="#218838", relief="flat", height=2,
                                 command=self.login)
        login_button.pack(fill="x", pady=10)

        # Bind Enter key to login
        self.username_entry.bind("<Return>", self.login)
        self.password_entry.bind("<Return>", self.login)

        # Footer links
        footer = tk.Frame(card, bg="white")
        footer.pack(fill="x", pady=(5, 0))

        tk.Checkbutton(footer, text="Remember Me", bg="white", font=("Arial", 10)).pack(side="left")

        tk.Label(footer, text="Forgot Password?", fg="#00A8E8",
                bg="white", cursor="hand2",
                font=("Arial", 10, "underline")).pack(side="right")


    def toggle_password(self):
        self.password_entry.config(show="" if self.show_password_var.get() else "*")

    def login(self, event=None):
        username = self.username_entry.get().strip()
        password = hashlib.sha256(self.password_entry.get().encode()).hexdigest()

        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT username, role, occupation, fname, mname, lname, id FROM users WHERE username = ? AND password = ?',
                         (username, password))
                user = c.fetchone()

            if user:
                self.current_user = {
                    'username': user[0],
                    'role': user[1],
                    'occupation': user[2],
                    'fname': user[3],
                    'mname': user[4],
                    'lname': user[5],
                    'id': user[6]
                }
                self.show_main_screen()
            else:
                messagebox.showerror("Error", "Invalid username or password")
        except sqlite3.Error as e:
            messagebox.showerror("Database Error", f"Login failed: {str(e)}")

    def clear_window(self, window=None):
        target = window if window else self.root
        for widget in target.winfo_children():
            widget.destroy()

    def calculate_age(self, bday):
        try:
            birth_date = datetime.strptime(bday, '%Y-%m-%d').date()
            today = date.today()
            age = today.year - birth_date.year - ((today.month, today.day) < (birth_date.month, birth_date.day))
            return max(age, 0)
        except ValueError:
            return 0
        
    def set_active_page(self, page_name):
        self.active_page = page_name
        self.update_sidebar_colors()

    def update_sidebar_colors(self):
        for name, btn in self.sidebar_buttons.items():
            if name == self.active_page:
                btn.config(bg="#F28C38")   # ACTIVE PAGE = ORANGE
            else:
                btn.config(bg="#1A3C34")   # INACTIVE = DARK GREEN


    def show_main_screen(self):
        self.clear_window()
        self.root.configure(bg="#F5ECE0")

        self.root.grid_rowconfigure(0, weight=0)
        self.root.grid_rowconfigure(1, weight=1)
        self.root.grid_columnconfigure(0, weight=0)
        self.root.grid_columnconfigure(1, weight=1)

        # === SIDEBAR ===
        sidebar = tk.Frame(self.root, width=220, bg="#1A3C34")
        sidebar.grid(row=0, column=0, rowspan=2, sticky="nsw")
        sidebar.grid_propagate(False)

        for i in range(20):
            sidebar.grid_rowconfigure(i, weight=0)
        sidebar.grid_columnconfigure(0, weight=1)

        tk.Label(
            sidebar, text="Menu",
            font=("Arial", 16, "bold"),
            fg="white", bg="#1A3C34"
        ).grid(row=0, column=0, sticky="ew", padx=5, pady=(10, 5))

        # === MENU ITEMS BASED ON ROLE ===
        if self.current_user["role"] == "Admin":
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

        # store button references
        self.sidebar_buttons = {}

        # === BUILD SIDEBAR BUTTONS ===
        for i, (btn_text, icon, cmd) in enumerate(menu_items, start=1):

            def wrapped_command(name=btn_text, callback=cmd):
                self.set_active_page(name)
                callback()

            btn = tk.Button(
                sidebar,
                text=f"{icon} {btn_text}",
                font=("Arial", 11),
                bg="#1A3C34",
                fg="white",
                bd=0,
                anchor="w",
                padx=20,
                pady=8,
                command=wrapped_command
            )

            btn.grid(row=i, column=0, sticky="ew", padx=5)

            # Hover effect that respects active color
            btn.bind("<Enter>", lambda e, b=btn: b.config(bg="#2A5A50"))
            btn.bind(
                "<Leave>",
                lambda e, b=btn, name=btn_text: b.config(
                    bg="#F28C38" if name == self.active_page else "#1A3C34"
                )
            )

            self.sidebar_buttons[btn_text] = btn

        # === HEADER ===
        header = tk.Frame(self.root, bg="#1A3C34", height=60)
        header.grid(row=0, column=1, sticky="ew")
        header.grid_columnconfigure(0, weight=1)
        header.grid_columnconfigure(1, weight=0)

        tk.Label(
            header,
            text="Resident Records",
            font=("Arial", 18, "bold"),
            fg="white",
            bg="#1A3C34"
        ).grid(row=0, column=0, padx=15, sticky="w")

        # USER DETAILS
        user_frame = tk.Frame(header, bg="#1A3C34")
        user_frame.grid(row=0, column=1, padx=10, sticky="e")

        try:
            user_img = Image.open("images/user_icon.png").resize((30, 30), Image.Resampling.LANCZOS)
            user_photo = ImageTk.PhotoImage(user_img)
            tk.Label(user_frame, image=user_photo, bg="#1A3C34").grid(row=0, column=1, padx=5)
            user_frame.image = user_photo
        except:
            tk.Label(user_frame, text="👤", font=("Arial", 20), bg="#1A3C34").grid(row=0, column=1, padx=5)

        tk.Label(
            user_frame,
            text=f"{self.current_user['fname']} {self.current_user['lname']} | {self.current_user['occupation']}",
            font=("Arial", 10),
            fg="white",
            bg="#1A3C34"
        ).grid(row=0, column=0)

        # ACTION BUTTONS
        action_frame = tk.Frame(header, bg="#1A3C34")
        action_frame.grid(row=0, column=2, padx=5, sticky="e")

        tk.Button(
            action_frame, text="🔔", font=("Arial", 12),
            bg="#1A3C34", fg="white", bd=0,
            command=lambda: messagebox.showinfo("Notification", "No notifications")
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            action_frame, text="🔍", font=("Arial", 12),
            bg="#1A3C34", fg="white", bd=0,
            command=lambda: messagebox.showinfo("Search", "Search not implemented")
        ).grid(row=0, column=1, padx=5)

        # === MAIN CONTENT FRAME ===
        self.content_frame = tk.Frame(self.root, bg="#F5ECE0")
        self.content_frame.grid(row=1, column=1, sticky="nsew", padx=10, pady=10)
        self.content_frame.grid_rowconfigure(0, weight=1)
        self.content_frame.grid_columnconfigure(0, weight=1)

        # === DEFAULT PAGE ===
        default_page = "Dashboard" if self.current_user["role"] != "Admin" else "Account Management"
        self.set_active_page(default_page)

        if default_page == "Dashboard":
            self.show_dashboard()
        else:
            self.show_account_management()

    
    def show_user_settings(self):
        self.clear_window(self.content_frame)

        settings_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        settings_frame.pack(padx=20, pady=20, fill="both", expand=True)
        settings_frame.grid_rowconfigure((0, 1, 2, 3, 4, 5, 6, 7), weight=1)
        settings_frame.grid_columnconfigure(0, weight=1)

        tk.Label(settings_frame, text="User Settings", font=("Arial", 16, "bold"), bg="#F5ECE0").pack(anchor="center", pady=10)
        tk.Label(settings_frame, text=f"{self.current_user['fname']} {self.current_user['mname']} {self.current_user['lname']} | {self.current_user['occupation']}",
                font=("Arial", 14), bg="#F5ECE0").pack(anchor="w", pady=5)

        form_frame = tk.Frame(settings_frame, bg="#F5ECE0")
        form_frame.pack(padx=20, pady=10, fill="x")
        form_frame.grid_columnconfigure(1, weight=1)

        # First Name
        tk.Label(form_frame, text="First Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        fname_entry = tk.Entry(form_frame, font=("Arial", 10))
        fname_entry.insert(0, self.current_user['fname'])
        fname_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        # Middle Name
        tk.Label(form_frame, text="Middle Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        mname_entry = tk.Entry(form_frame, font=("Arial", 10))
        mname_entry.insert(0, self.current_user['mname'])
        mname_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        # Last Name
        tk.Label(form_frame, text="Last Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        lname_entry = tk.Entry(form_frame, font=("Arial", 10))
        lname_entry.insert(0, self.current_user['lname'])
        lname_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=5)

        # Username
        tk.Label(form_frame, text="Username:", font=("Arial", 11), bg="#F5ECE0").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        username_entry = tk.Entry(form_frame, font=("Arial", 10))
        username_entry.insert(0, self.current_user['username'])
        username_entry.grid(row=3, column=1, sticky="ew", padx=5, pady=5)

        # New Password
        tk.Label(form_frame, text="New Password:", font=("Arial", 11), bg="#F5ECE0").grid(row=4, column=0, sticky="w", padx=5, pady=5)
        password_entry = tk.Entry(form_frame, font=("Arial", 10), show="*")
        password_entry.grid(row=4, column=1, sticky="ew", padx=5, pady=5)

        # Confirm New Password
        tk.Label(form_frame, text="Confirm New Password:", font=("Arial", 11), bg="#F5ECE0").grid(row=5, column=0, sticky="w", padx=5, pady=5)
        confirm_password_entry = tk.Entry(form_frame, font=("Arial", 10), show="*")
        confirm_password_entry.grid(row=5, column=1, sticky="ew", padx=5, pady=5)

        # Show Password Checkbox
        show_password_var = tk.BooleanVar()
        tk.Checkbutton(form_frame, text="Show Password", variable=show_password_var,
                    command=lambda: [password_entry.config(show="" if show_password_var.get() else "*"),
                                    confirm_password_entry.config(show="" if show_password_var.get() else "*")],
                    bg="#F5ECE0", font=("Arial", 10)).grid(row=6, column=0, columnspan=2, pady=5, sticky="w")

        def update_user_settings():
            fname = fname_entry.get().strip()
            mname = mname_entry.get().strip()
            lname = lname_entry.get().strip()
            new_username = username_entry.get().strip()
            new_password = password_entry.get().strip()
            confirm_password = confirm_password_entry.get().strip()

            # Validation
            if not all([fname, mname, lname, new_username]):
                messagebox.showerror("Error", "All name fields and username are required")
                return

            if new_password != confirm_password:
                messagebox.showerror("Error", "Passwords do not match")
                return

            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    if new_password:
                        hashed_password = hashlib.sha256(new_password.encode()).hexdigest()
                        c.execute('UPDATE users SET fname = ?, mname = ?, lname = ?, username = ?, password = ? WHERE id = ?',
                                (fname, mname, lname, new_username, hashed_password, self.current_user['id']))
                    else:
                        c.execute('UPDATE users SET fname = ?, mname = ?, lname = ?, username = ? WHERE id = ?',
                                (fname, mname, lname, new_username, self.current_user['id']))
                    conn.commit()
                # Update current_user dictionary
                self.current_user['fname'] = fname
                self.current_user['mname'] = mname
                self.current_user['lname'] = lname
                self.current_user['username'] = new_username
                messagebox.showinfo("Success", "Settings updated successfully")
                self.show_main_screen()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to update settings: {str(e)}")

        tk.Button(form_frame, text="Update", font=("Arial", 11), bg="#28A745", fg="white",
                command=update_user_settings).grid(row=7, column=0, columnspan=2, pady=10, sticky="ew")
        tk.Button(form_frame, text="Back", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=self.show_main_screen).grid(row=8, column=0, columnspan=2, pady=5, sticky="ew")

    def show_account_management(self):
        self.clear_window(self.content_frame)

        # Use grid for management_frame to avoid mixing with pack
        management_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        management_frame.grid(row=0, column=0, padx=20, pady=20, sticky="nsew")
        management_frame.grid_rowconfigure(1, weight=1)
        management_frame.grid_columnconfigure(0, weight=1)

        tk.Label(management_frame, text="Account Management", font=("Arial", 16, "bold"), bg="#F5ECE0").grid(row=0, column=0, pady=10, sticky="n")

        table_frame = tk.Frame(management_frame, bg="#F5ECE0")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.user_tree = ttk.Treeview(table_frame,
                                     columns=("ID", "Name", "Username", "Role", "Occupation"),
                                     show="headings")
        self.user_tree.heading("ID", text="ID")
        self.user_tree.heading("Name", text="Name")
        self.user_tree.heading("Username", text="Username")
        self.user_tree.heading("Role", text="Role")
        self.user_tree.heading("Occupation", text="Occupation")
        self.user_tree.column("ID", width=50, anchor="center")
        self.user_tree.column("Name", width=200, stretch=True)
        self.user_tree.column("Username", width=150, stretch=True)
        self.user_tree.column("Role", width=100, anchor="center")
        self.user_tree.column("Occupation", width=150, anchor="center")
        self.user_tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.user_tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.user_tree.configure(yscrollcommand=scrollbar.set)

        action_frame = tk.Frame(management_frame, bg="#F5ECE0")
        action_frame.grid(row=2, column=0, pady=10, sticky="ew")
        action_frame.grid_columnconfigure((0, 1, 2, 3), weight=1)

        tk.Button(action_frame, text="Add User", font=("Arial", 11), bg="#28A745", fg="white",
                 command=self.show_add_user).grid(row=0, column=0, padx=5, sticky="ew")
        tk.Button(action_frame, text="Edit User", font=("Arial", 11), bg="#FFC107", fg="black",
                 command=self.show_edit_user).grid(row=0, column=1, padx=5, sticky="ew")
        tk.Button(action_frame, text="Delete User", font=("Arial", 11), bg="#DC3545", fg="white",
                 command=self.delete_user).grid(row=0, column=2, padx=5, sticky="ew")
        tk.Button(action_frame, text="Back", font=("Arial", 11), bg="#00A8E8", fg="white",
                 command=self.show_main_screen).grid(row=0, column=3, padx=5, sticky="ew")

        self.load_users()

    def load_users(self):
        if not self.user_tree:
            return
        for item in self.user_tree.get_children():
            self.user_tree.delete(item)
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT id, fname, mname, lname, username, role, occupation FROM users ORDER BY id')
                self.user_ids = {}
                for row in c.fetchall():
                    name = f"{row[1]} {row[2]} {row[3]}".strip()
                    tree_id = self.user_tree.insert("", tk.END, values=(row[0], name, row[4], row[5], row[6]))
                    self.user_ids[tree_id] = row[0]
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load users: {str(e)}")

    def show_add_user(self):
        add_window = tk.Toplevel(self.root)
        add_window.title("Add User")
        add_window.geometry("400x400")
        add_window.configure(bg="#F5ECE0")
        add_window.minsize(300, 300)
        add_window.grid_rowconfigure(0, weight=1)
        add_window.grid_columnconfigure(0, weight=1)

        tk.Label(add_window, text="Add New User", font=("Arial", 14, "bold"), bg="#F5ECE0").pack(pady=10)

        form_frame = tk.Frame(add_window, bg="#F5ECE0")
        form_frame.pack(padx=20, pady=10, fill="both", expand=True)
        form_frame.grid_columnconfigure(1, weight=1)

        tk.Label(form_frame, text="First Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        fname_entry = tk.Entry(form_frame, font=("Arial", 10))
        fname_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Middle Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        mname_entry = tk.Entry(form_frame, font=("Arial", 10))
        mname_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Last Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        lname_entry = tk.Entry(form_frame, font=("Arial", 10))
        lname_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Username:", font=("Arial", 11), bg="#F5ECE0").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        username_entry = tk.Entry(form_frame, font=("Arial", 10))
        username_entry.grid(row=3, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Password:", font=("Arial", 11), bg="#F5ECE0").grid(row=4, column=0, sticky="w", padx=5, pady=5)
        password_entry = tk.Entry(form_frame, font=("Arial", 10), show="*")
        password_entry.grid(row=4, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Role:", font=("Arial", 11), bg="#F5ECE0").grid(row=5, column=0, sticky="w", padx=5, pady=5)
        role_var = tk.StringVar(value="Barangay Kagawad")
        role_menu = ttk.Combobox(form_frame, textvariable=role_var,
                                values=["Admin", "Barangay Captain", "Barangay Kagawad", "SK Chairperson",
                                        "Barangay Secretary", "Barangay Treasurer", "Barangay Tanod",
                                        "Barangay Public Safety Officer", "Barangay Health Worker",
                                        "Barangay Nutrition Scholar", "Day Care Worker",
                                        "Barangay Utility Worker", "Barangay Clerk", "Barangay Watcher"],
                                state="readonly")
        role_menu.grid(row=5, column=1, sticky="ew", padx=5, pady=5)

        def submit_user():
            fname = fname_entry.get().strip()
            mname = mname_entry.get().strip()
            lname = lname_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            role = role_var.get()

            if not all([fname, mname, lname, username, password]):
                messagebox.showerror("Error", "All fields are required")
                return

            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    hashed_password = hashlib.sha256(password.encode()).hexdigest()
                    c.execute('INSERT INTO users (fname, mname, lname, username, password, role, occupation) VALUES (?, ?, ?, ?, ?, ?, ?)',
                             (fname, mname, lname, username, hashed_password, role, role))
                    conn.commit()
                messagebox.showinfo("Success", "User added successfully")
                self.load_users()
                add_window.destroy()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to add user: {str(e)}")

        tk.Button(form_frame, text="Submit", font=("Arial", 11), bg="#28A745", fg="white",
                 command=submit_user).grid(row=6, column=0, columnspan=2, pady=10, sticky="ew")

    def show_edit_user(self):
        selected = self.user_tree.selection()
        if not selected:
            messagebox.showerror("Error", "Please select a user to edit")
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
        edit_window.geometry("400x400")
        edit_window.configure(bg="#F5ECE0")
        edit_window.minsize(300, 300)
        edit_window.grid_rowconfigure(0, weight=1)
        edit_window.grid_columnconfigure(0, weight=1)

        tk.Label(edit_window, text="Edit User", font=("Arial", 14, "bold"), bg="#F5ECE0").pack(pady=10)

        form_frame = tk.Frame(edit_window, bg="#F5ECE0")
        form_frame.pack(padx=20, pady=10, fill="both", expand=True)
        form_frame.grid_columnconfigure(1, weight=1)

        tk.Label(form_frame, text="First Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=0, column=0, sticky="w", padx=5, pady=5)
        fname_entry = tk.Entry(form_frame, font=("Arial", 10))
        fname_entry.insert(0, user[0])
        fname_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Middle Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=1, column=0, sticky="w", padx=5, pady=5)
        mname_entry = tk.Entry(form_frame, font=("Arial", 10))
        mname_entry.insert(0, user[1])
        mname_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Last Name:", font=("Arial", 11), bg="#F5ECE0").grid(row=2, column=0, sticky="w", padx=5, pady=5)
        lname_entry = tk.Entry(form_frame, font=("Arial", 10))
        lname_entry.insert(0, user[2])
        lname_entry.grid(row=2, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Username:", font=("Arial", 11), bg="#F5ECE0").grid(row=3, column=0, sticky="w", padx=5, pady=5)
        username_entry = tk.Entry(form_frame, font=("Arial", 10))
        username_entry.insert(0, user[3])
        username_entry.grid(row=3, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Password (leave blank to keep unchanged):", font=("Arial", 11), bg="#F5ECE0").grid(row=4, column=0, sticky="w", padx=5, pady=5)
        password_entry = tk.Entry(form_frame, font=("Arial", 10), show="*")
        password_entry.grid(row=4, column=1, sticky="ew", padx=5, pady=5)

        tk.Label(form_frame, text="Role:", font=("Arial", 11), bg="#F5ECE0").grid(row=5, column=0, sticky="w", padx=5, pady=5)
        role_var = tk.StringVar(value=user[4])
        role_menu = ttk.Combobox(form_frame, textvariable=role_var,
                                values=["Admin", "Barangay Captain", "Barangay Kagawad", "SK Chairperson",
                                        "Barangay Secretary", "Barangay Treasurer", "Barangay Tanod",
                                        "Barangay Public Safety Officer", "Barangay Health Worker",
                                        "Barangay Nutrition Scholar", "Day Care Worker",
                                        "Barangay Utility Worker", "Barangay Clerk", "Barangay Watcher"],
                                state="readonly")
        role_menu.grid(row=5, column=1, sticky="ew", padx=5, pady=5)

        def update_user():
            fname = fname_entry.get().strip()
            mname = mname_entry.get().strip()
            lname = lname_entry.get().strip()
            username = username_entry.get().strip()
            password = password_entry.get().strip()
            role = role_var.get()

            if not all([fname, mname, lname, username]):
                messagebox.showerror("Error", "Name and username are required")
                return

            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    if password:
                        hashed_password = hashlib.sha256(password.encode()).hexdigest()
                        c.execute('UPDATE users SET fname = ?, mname = ?, lname = ?, username = ?, password = ?, role = ?, occupation = ? WHERE id = ?',
                                 (fname, mname, lname, username, hashed_password, role, role, user_id))
                    else:
                        c.execute('UPDATE users SET fname = ?, mname = ?, lname = ?, username = ?, role = ?, occupation = ? WHERE id = ?',
                                 (fname, mname, lname, username, role, role, user_id))
                    conn.commit()
                messagebox.showinfo("Success", "User updated successfully")
                self.load_users()
                edit_window.destroy()
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Failed to update user: {str(e)}")

        tk.Button(form_frame, text="Update", font=("Arial", 11), bg="#28A745", fg="white",
                 command=update_user).grid(row=6, column=0, columnspan=2, pady=10, sticky="ew")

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
        dashboard_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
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
            card.grid_rowconfigure((0, 1, 2), weight=1)
            card.grid_columnconfigure(0, weight=1)
            tk.Label(card, text=title, font=("Arial", 14, "bold"), fg="white", bg=bg_color).pack(pady=5, fill="x")
            tk.Label(card, text=icon, font=("Arial", 24), fg="white", bg=bg_color).pack()
            tk.Label(card, text=str(value), font=("Arial", 20, "bold"), fg="white", bg=bg_color).pack(pady=5)

    def show_resident_list(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()

        list_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        list_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        list_frame.grid_rowconfigure(1, weight=1)
        list_frame.grid_columnconfigure(0, weight=1)

        filter_frame = tk.Frame(list_frame, bg="#F5ECE0")
        filter_frame.grid(row=0, column=0, sticky="w", pady=10)

        tk.Label(filter_frame, text="Filter by Zone:", font=("Arial", 11, "bold"), bg="#F5ECE0").pack(side=tk.LEFT, padx=5)

        self.zone_filter_var = tk.StringVar(value="All")
        zones = ["All"] + sorted(self.get_unique_zones())
        zone_menu = ttk.Combobox(filter_frame, textvariable=self.zone_filter_var, values=zones,
                                state="readonly", font=("Arial", 10))
        zone_menu.pack(side=tk.LEFT, padx=5)
        zone_menu.bind("<<ComboboxSelected>>", lambda e: self.load_residents_list())

        table_frame = tk.Frame(list_frame, bg="#F5ECE0")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        self.list_tree = ttk.Treeview(table_frame,
                                     columns=("ID", "Name", "Zone", "Sex", "Age"),
                                     show="headings")
        self.list_tree.heading("ID", text="ID")
        self.list_tree.heading("Name", text="Name")
        self.list_tree.heading("Zone", text="Zone")
        self.list_tree.heading("Sex", text="Sex")
        self.list_tree.heading("Age", text="Age")
        self.list_tree.column("ID", width=50, anchor="center")
        self.list_tree.column("Name", width=250, stretch=True)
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
                    self.resident_ids[tree_id] = row[0]
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load residents: {str(e)}")

    def show_residents(self):
        self.clear_window(self.content_frame)

        residents_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        residents_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        residents_frame.grid_rowconfigure(1, weight=1)
        residents_frame.grid_columnconfigure(0, weight=1)

        header_frame = tk.Frame(residents_frame, bg="#F5ECE0")
        header_frame.grid(row=0, column=0, sticky="ew", pady=10)
        header_frame.grid_columnconfigure(0, weight=1)

        tk.Label(header_frame, text="Residents Overview", font=("Arial", 16, "bold"), bg="#F5ECE0").grid(row=0, column=0, sticky="w")
        tk.Button(header_frame, text="+ Add Resident", font=("Arial", 11), bg="#28A745", fg="white",
                command=self.show_add_resident).grid(row=0, column=1, sticky="e", padx=10)

        table_frame = tk.Frame(residents_frame, bg="#F5ECE0")
        table_frame.grid(row=1, column=0, sticky="nsew")
        table_frame.grid_rowconfigure(0, weight=1)
        table_frame.grid_columnconfigure(0, weight=1)

        # Initialize Treeview
        self.tree = ttk.Treeview(table_frame,
                                columns=("Name", "Sex", "Birthdate", "Zone"),
                                show="headings")
        self.tree.heading("Name", text="Name")
        self.tree.heading("Sex", text="Sex")
        self.tree.heading("Birthdate", text="Birthdate")
        self.tree.heading("Zone", text="Zone")
        self.tree.column("Name", width=250, stretch=True)
        self.tree.column("Sex", width=100, anchor="center")
        self.tree.column("Birthdate", width=150, anchor="center")
        self.tree.column("Zone", width=100, anchor="center")
        self.tree.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.tree.configure(yscrollcommand=scrollbar.set)

        # Load residents
        try:
            self.load_residents()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to load residents: {str(e)}")
            self.show_main_screen()
            return

        action_frame = tk.Frame(residents_frame, bg="#F5ECE0")
        action_frame.grid(row=2, column=0, pady=10, sticky="ew")
        action_frame.grid_columnconfigure((0, 1, 2), weight=1)

        tk.Button(action_frame, text="Delete Selected", font=("Arial", 11), bg="#DC3545", fg="white",
                command=self.delete_resident).grid(row=0, column=0, padx=5, sticky="ew")
        tk.Button(action_frame, text="View QR Code", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=self.view_qr_code).grid(row=0, column=1, padx=5, sticky="ew")
        tk.Button(action_frame, text="View Resident", font=("Arial", 11), bg="#FFC107", fg="black",
                command=self.show_view_resident).grid(row=0, column=2, padx=5, sticky="ew")

        qr_frame = tk.Frame(residents_frame, bg="#F5ECE0")
        qr_frame.grid(row=3, column=0, pady=10, sticky="ew")
        self.qr_label = tk.Label(qr_frame, bg="#F5ECE0")
        self.qr_label.grid(row=0, column=0)

    def load_residents(self):
        if not hasattr(self, 'tree') or not self.tree.winfo_exists():
            self.tree = None
            raise Exception("Resident list not initialized")
        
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
                        birthdate = row[6]
                    tree_id = self.tree.insert("", tk.END, values=(name, row[5], birthdate, row[7]))
                    self.resident_ids[tree_id] = row[0]
        except sqlite3.Error as e:
            raise Exception(f"Database error: {str(e)}")

    def delete_resident(self):
        selected = self.tree.selection() if self.tree else []
        if not selected:
            messagebox.showerror("Error", "Please select a resident to delete")
            return

        if messagebox.askyesno("Confirm", "Are you sure you want to delete this resident?"):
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
                    self.qr_label.config(image='')
                    self.qr_label.image = None
                messagebox.showinfo("Success", "Resident deleted successfully")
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
                img = img.resize((150, 150), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                if self.qr_label:
                    self.qr_label.config(image=photo)
                    self.qr_label.image = photo

                # Add download button
                qr_frame = self.qr_label.master
                download_button = tk.Button(
                    qr_frame,
                    text="Download QR Code",
                    font=("Arial", 11),
                    bg="#28A745",
                    fg="white",
                    command=lambda: self.download_qr_code(qr_path, id_card_no)
                )
                download_button.grid(row=1, column=0, pady=5, sticky="ew")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to load QR code: {str(e)}")
        else:
            messagebox.showerror("Error", "QR code file not found")

    def download_qr_code(self, qr_path, id_card_no):
        try:
            # Prompt user to choose save location
            save_path = filedialog.asksaveasfilename(
                defaultextension=".png",
                initialfile=f"qr_{id_card_no}.png",
                filetypes=[("PNG files", "*.png"), ("All files", "*.*")],
                title="Save QR Code"
            )
            if not save_path:
                return  # User canceled the save dialog

            # Copy the QR code image to the selected location
            shutil.copyfile(qr_path, save_path)
            messagebox.showinfo("Success", f"QR code saved to {save_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to download QR code: {str(e)}")

    def scan_qr_code(self):
        self.clear_window(self.content_frame)

        scan_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        scan_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        scan_frame.grid_rowconfigure(0, weight=1)
        scan_frame.grid_columnconfigure(0, weight=1)

        scanner_frame = tk.Frame(scan_frame, bg="white", bd=1, relief="solid")
        scanner_frame.grid(row=0, column=0, pady=20, sticky="n")
        scanner_frame.grid_rowconfigure(0, weight=1)
        scanner_frame.grid_columnconfigure(0, weight=1)

        canvas = tk.Canvas(scanner_frame, bg="white", width=300, height=300)
        canvas.grid(row=0, column=0)
        canvas.create_rectangle(10, 10, 290, 290, outline="#28A745", width=5)
        canvas.create_line(50, 150, 10, 150, fill="#28A745", width=5)
        canvas.create_line(250, 150, 290, 150, fill="#28A745", width=5)
        canvas.create_line(150, 50, 150, 10, fill="#28A745", width=5)
        canvas.create_line(150, 250, 150, 290, fill="#28A745", width=5)

        tk.Label(scan_frame, text="Scan QR Code", font=("Arial", 14, "bold"), bg="#F5ECE0").grid(row=1, column=0, pady=10)

        button_frame = tk.Frame(scan_frame, bg="#F5ECE0")
        button_frame.grid(row=2, column=0, pady=10, sticky="ew")
        button_frame.grid_columnconfigure((0, 1, 2), weight=1)

        tk.Button(button_frame, text="Start Scanning", font=("Arial", 11), bg="#28A745", fg="white",
                command=self.start_webcam_scan).grid(row=0, column=0, padx=5, sticky="ew")
        tk.Button(button_frame, text="Upload QR Code", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=self.upload_qr_code).grid(row=0, column=1, padx=5, sticky="ew")
        tk.Button(button_frame, text="Back", font=("Arial", 11), bg="#DC3545", fg="white",
                command=self.show_main_screen).grid(row=0, column=2, padx=5, sticky="ew")

    def start_webcam_scan(self):
        if self.scanning:
            messagebox.showinfo("Info", "QR code scanner is already running")
            return

        self.scanning = True
        cap = None
        try:
            qr_detector = cv2.QRCodeDetector()
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                messagebox.showerror("Error", "Failed to access webcam. Try uploading a QR code image instead.")
                self.scanning = False
                return

            while self.scanning:
                ret, frame = cap.read()
                if not ret:
                    messagebox.showerror("Error", "Failed to read from webcam")
                    break

                # Crop frame to the green box region (10, 10, 290, 290)
                height, width = frame.shape[:2]
                x1 = int((10 / 300) * width)
                y1 = int((10 / 300) * height)
                x2 = int((290 / 300) * width)
                y2 = int((290 / 300) * height)
                cropped_frame = frame[y1:y2, x1:x2]

                # Preprocess for better detection
                gray_frame = cv2.cvtColor(cropped_frame, cv2.COLOR_BGR2GRAY)
                data, points, _ = qr_detector.detectAndDecode(gray_frame)

                if data:
                    print(f"Webcam QR data: {data}")  # Debugging
                    try:
                        qr_data = json.loads(data)
                        id_card_no = qr_data.get('id_card_no')
                        if not id_card_no:
                            messagebox.showerror("Error", "QR code does not contain a valid ID card number")
                            break

                        # Match QR code with resident in database
                        with sqlite3.connect('barangay.db') as conn:
                            c = conn.cursor()
                            c.execute('SELECT * FROM residents WHERE id_card_no = ?', (id_card_no,))
                            resident = c.fetchone()
                            if not resident:
                                messagebox.showerror("Error", f"No resident found with ID card number: {id_card_no}")
                                break

                            # Construct resident data dictionary
                            resident_data = {
                                'id': resident[0],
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
                        messagebox.showerror("Error", "Invalid QR code data")
                        break
                    except sqlite3.Error as e:
                        messagebox.showerror("Error", f"Database error: {str(e)}")
                        break

                # Display the full frame with the green box
                cv2.rectangle(frame, (x1, y1), (x2, y2), (0, 255, 0), 2)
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
        file_path = filedialog.askopenfilename(filetypes=[("PNG files", "*.png"), ("JPEG files", "*.jpg *.jpeg")])
        if not file_path:
            messagebox.showinfo("Info", "No file selected")
            return

        print(f"Uploading file: {file_path}")  # Debugging
        try:
            # Load image with explicit flag for PNG
            img = cv2.imread(file_path, cv2.IMREAD_UNCHANGED)
            if img is None:
                messagebox.showerror("Error", "Failed to load image. Ensure the file is a valid PNG or JPEG.")
                print(f"Image load failed: {file_path}")  # Debugging
                return

            # Ensure image is in BGR format if it has an alpha channel
            if len(img.shape) == 3 and img.shape[2] == 4:
                img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

            # Try multiple preprocessing approaches
            attempts = [
                lambda img: cv2.resize(
                    img if len(img.shape) == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY),
                    (400, 400)
                ),

                lambda img: cv2.adaptiveThreshold(
                    cv2.resize(
                        img if len(img.shape) == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY),
                        (600, 600)
                    ),
                    255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, cv2.THRESH_BINARY, 11, 2
                ),

                lambda img: cv2.convertScaleAbs(
                    cv2.resize(
                        img if len(img.shape) == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY),
                        (400, 400)
                    ),
                    alpha=1.5, beta=0
                ),

                lambda img: cv2.threshold(
                    img if len(img.shape) == 2 else cv2.cvtColor(img, cv2.COLOR_BGR2GRAY),
                    0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU
                )[1]
            ]


            qr_data = None
            qr_detector = cv2.QRCodeDetector()
            for i, preprocess in enumerate(attempts, 1):
                try:
                    processed_img = preprocess(img)
                    print(f"Preprocessing attempt {i}: Shape={processed_img.shape}")  # Debugging
                    data, points, _ = qr_detector.detectAndDecode(processed_img)
                    print(f"QR data (attempt {i}): {data}")  # Debugging
                    if data:
                        qr_data = data
                        break
                except Exception as e:
                    print(f"Preprocessing attempt {i} failed: {str(e)}")  # Debugging
                    continue

            # Fallback to pyzbar if OpenCV fails (optional, uncomment if installed)
            """
            if not qr_data:
                try:
                    from pyzbar.pyzbar import decode
                    from PIL import Image
                    pil_img = Image.open(file_path).convert('L')  # Convert to grayscale
                    decoded_objects = decode(pil_img)
                    if decoded_objects:
                        qr_data = decoded_objects[0].data.decode('utf-8')
                        print(f"pyzbar QR data: {qr_data}")  # Debugging
                except ImportError:
                    print("pyzbar not installed, skipping fallback")
                except Exception as e:
                    print(f"pyzbar decoding failed: {str(e)}")
            """

            if not qr_data:
                messagebox.showerror("Error", "No QR code found in the image. Ensure the PNG contains a clear QR code.")
                return

            try:
                qr_data = json.loads(qr_data)
                id_card_no = qr_data.get('id_card_no')
                print(f"ID card number: {id_card_no}")  # Debugging
                if not id_card_no:
                    messagebox.showerror("Error", "QR code does not contain a valid ID card number")
                    return

                # Match QR code with resident in database
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    c.execute('SELECT * FROM residents WHERE id_card_no = ?', (id_card_no,))
                    resident = c.fetchone()
                    if not resident:
                        messagebox.showerror("Error", f"No resident found with ID card number: {id_card_no}")
                        return

                    # Construct resident data dictionary
                    resident_data = {
                        'id': resident[0],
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
            except json.JSONDecodeError:
                messagebox.showerror("Error", "Invalid QR code data. The QR code may be corrupted or not in the expected format.")
                print(f"JSON decode error: {qr_data}")  # Debugging
            except sqlite3.Error as e:
                messagebox.showerror("Error", f"Database error: {str(e)}")
                print(f"Database error: {str(e)}")  # Debugging
        except Exception as e:
            messagebox.showerror("Error", f"Failed to process QR code: {str(e)}")
            print(f"Upload error: {str(e)}")  # Debugging

    def show_view_resident(self, resident_data=None):
        # Create a new Toplevel window
        view_window = tk.Toplevel(self.root)
        view_window.title("Resident Details")
        view_window.geometry("800x600")
        view_window.configure(bg="#F5ECE0")
        view_window.minsize(600, 400)
        view_window.grid_rowconfigure(0, weight=1)
        view_window.grid_columnconfigure(0, weight=1)

        # Bind 'q' key to close the window
        view_window.bind('<q>', lambda event: view_window.destroy())

        # Ensure the window can be closed with the 'x' button
        view_window.protocol("WM_DELETE_WINDOW", view_window.destroy)

        view_frame = tk.Frame(view_window, bg="#F5ECE0")
        view_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        view_frame.grid_rowconfigure(0, weight=1)
        view_frame.grid_columnconfigure(1, weight=1)

        if resident_data is None:
            # Check if Treeview is valid
            if not hasattr(self, 'tree') or not self.tree or not self.tree.winfo_exists():
                # Reinitialize residents screen to ensure Treeview is available
                self.show_residents()
                messagebox.showwarning("Warning", "Resident list was reinitialized. Please select a resident again.")
                view_window.destroy()
                return

            selected = self.tree.selection()
            if not selected:
                messagebox.showwarning("Warning", "Please select a resident to view")
                view_window.destroy()
                return

            resident_id = self.resident_ids.get(selected[0])
            if not resident_id:
                messagebox.showwarning("Warning", "Resident ID not found")
                view_window.destroy()
                return

            try:
                with sqlite3.connect('barangay.db') as conn:
                    c = conn.cursor()
                    c.execute('SELECT * FROM residents WHERE id = ?', (resident_id,))
                    resident = c.fetchone()
                    if not resident:
                        messagebox.showwarning("Warning", "Resident not found in database")
                        view_window.destroy()
                        return

                    # Map resident data to dictionary, handling None values
                    resident_data = {
                        'id': resident[0],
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
                view_window.destroy()
                return

        profile_frame = tk.Frame(view_frame, bg="#F5ECE0", bd=1, relief="solid")
        profile_frame.grid(row=0, column=0, padx=10, pady=10, sticky="n")
        profile_frame.grid_rowconfigure((0, 1, 2), weight=1)
        profile_frame.grid_columnconfigure(0, weight=1)

        # Display profile image
        if resident_data.get('profile') and os.path.exists(resident_data['profile']):
            try:
                profile_img = Image.open(resident_data['profile']).resize((150, 150), Image.Resampling.LANCZOS)
                profile_photo = ImageTk.PhotoImage(profile_img)
                tk.Label(profile_frame, image=profile_photo, bg="#F5ECE0").grid(row=0, column=0, pady=10)
                profile_frame.image = profile_photo  # Keep reference to avoid garbage collection
            except Exception as e:
                tk.Label(profile_frame, text="👤", font=("Arial", 50), bg="#F5ECE0").grid(row=0, column=0, pady=10)
                messagebox.showwarning("Warning", f"Failed to load profile image: {str(e)}")
        else:
            try:
                profile_img = Image.open("images/profile_silhouette.png").resize((150, 150), Image.Resampling.LANCZOS)
                profile_photo = ImageTk.PhotoImage(profile_img)
                tk.Label(profile_frame, image=profile_photo, bg="#F5ECE0").grid(row=0, column=0, pady=10)
                profile_frame.image = profile_photo
            except (FileNotFoundError, Exception):
                tk.Label(profile_frame, text="👤", font=("Arial", 50), bg="#F5ECE0").grid(row=0, column=0, pady=10)

        resident_id = resident_data.get('id')

        tk.Button(profile_frame, text="📷 Capture Photo", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=lambda: self.capture_photo(resident_id=resident_id)).grid(row=1, column=0, pady=5, padx=10, sticky="ew")
        tk.Button(profile_frame, text="📎 Upload Photo", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=lambda: self.select_photo(resident_id=resident_id)).grid(row=2, column=0, pady=5, padx=10, sticky="ew")

        form_right = tk.Frame(view_frame, bg="#F5ECE0")
        form_right.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        form_right.grid_columnconfigure(0, weight=1)

        tk.Label(form_right, text="Resident Details", font=("Arial", 16, "bold"), bg="#F5ECE0").grid(row=0, column=0, columnspan=2, pady=10)

        # Helper function to create field labels
        def _create_view_field(parent, row, col, label, value):
            tk.Label(parent, text=label + ":", font=("Arial", 11, "bold"), bg="#F5ECE0").grid(row=row, column=col * 2, padx=5, pady=2, sticky="w")
            tk.Label(parent, text=value or "N/A", font=("Arial", 11), bg="#F5ECE0", wraplength=200).grid(row=row, column=col * 2 + 1, padx=5, pady=2, sticky="w")

        # Personal Information Section
        personal_info_frame = ttk.LabelFrame(form_right, text="Personal Information", padding=(10, 5))
        personal_info_frame.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        personal_info_frame.columnconfigure((1, 3), weight=1)

        personal_fields = [
            ("Full Name", resident_data.get('name', '')), ("Sex", resident_data.get('sex', '')),
            ("Birthdate", resident_data.get('bday', '')), ("Place of Birth", resident_data.get('pob', '')),
            ("Citizenship", resident_data.get('citizenship', '')), ("Religion", resident_data.get('religion', '')),
            ("Contact Number", resident_data.get('contact', ''))
        ]
        for i, (label, value) in enumerate(personal_fields):
            _create_view_field(personal_info_frame, i // 2, i % 2, label, value)

        # Address Information Section
        address_frame = ttk.LabelFrame(form_right, text="Address Information", padding=(10, 5))
        address_frame.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        address_frame.columnconfigure((1, 3), weight=1)

        address_fields = [
            ("Province", resident_data.get('province', '')), ("Municipality/City", resident_data.get('mun', '')),
            ("Zipcode", resident_data.get('zipcode', '')), ("Barangay", resident_data.get('brgy', '')),
            ("Zone", resident_data.get('zone', '')), ("Street", resident_data.get('street', ''))
        ]
        for i, (label, value) in enumerate(address_fields):
            _create_view_field(address_frame, i // 2, i % 2, label, value)

        # Other Information Section
        status_frame = ttk.LabelFrame(form_right, text="Personal Status", padding=(10, 5))
        status_frame.grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        status_frame.columnconfigure((1, 3), weight=1)

        status_fields = [
            ("Educational Attainment", resident_data.get('educational', '')), ("Occupation", resident_data.get('occupation', '')),
            ("Civil Status", resident_data.get('civil_status', '')), ("Voter Status", resident_data.get('voter_status', '')),
            ("Labor Status", resident_data.get('labor_status', '')), ("PWD Status", resident_data.get('pwd_status', '')),
            ("4Ps Member", resident_data.get('four_p', '')), ("Life Status", resident_data.get('status', ''))
        ]
        for i, (label, value) in enumerate(status_fields):
            _create_view_field(status_frame, i // 2, i % 2, label, value)

        # Action Buttons
        button_frame = tk.Frame(form_right, bg="#F5ECE0")
        button_frame.grid(row=4, column=0, columnspan=2, pady=20, sticky="ew")
        button_frame.grid_columnconfigure(0, weight=1)
        button_frame.grid_columnconfigure(1, weight=1)

        tk.Button(button_frame, text="Update", font=("Arial", 11), bg="#28A745", fg="white",
                command=lambda: self.show_edit_resident(resident_id)).grid(row=0, column=0, padx=5, sticky="ew")
        tk.Button(button_frame, text="Close", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=view_window.destroy).grid(row=0, column=1, padx=5, sticky="ew")

    def show_edit_resident(self, resident_id):
        edit_window = tk.Toplevel(self.root)
        edit_window.title("Edit Resident")
        edit_window.geometry("800x600")
        edit_window.configure(bg="#F5ECE0")

        form_frame = tk.Frame(edit_window, bg="#F5ECE0")
        form_frame.pack(padx=10, pady=10, fill="both", expand=True)
        form_frame.grid_columnconfigure(0, weight=1)

        tk.Label(form_frame, text="Edit Resident", font=("Arial", 16, "bold"), bg="#F5ECE0").grid(row=0, column=0, columnspan=2, pady=10)

        self.entries = {}

        personal_info_frame = ttk.LabelFrame(form_frame, text="Personal Information", padding=(10, 5))
        personal_info_frame.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        personal_info_frame.columnconfigure((1, 3), weight=1)
        personal_fields = [
            ("First Name", "first_name", tk.Entry, True), ("Middle Name", "middle_name", tk.Entry, True),
            ("Last Name", "last_name", tk.Entry, True), ("Suffix", "suffix", tk.Entry, False),
            ("Sex", "sex", ttk.Combobox, True, ["Male", "Female"]), ("Birthday", "birthday", DateEntry, True, {'date_pattern': 'yyyy-mm-dd'}),
            ("Place of Birth", "place_of_birth", tk.Entry, True), ("Citizenship", "citizenship", tk.Entry, True),
            ("Religion", "religion", tk.Entry, True), ("Contact Number", "contact_number", tk.Entry, True),
            ("Civil Status", "civil_status", ttk.Combobox, True, ["Single", "Married", "Widowed", "Divorced"]),
            ("Educational Attainment", "educational_attainment", tk.Entry, True), ("Occupation", "occupation", tk.Entry, True),
        ]
        self.create_form_fields(personal_info_frame, personal_fields)

        address_frame = ttk.LabelFrame(form_frame, text="Address Information", padding=(10, 5))
        address_frame.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        address_frame.columnconfigure((1, 3), weight=1)
        address_fields = [
            ("Province", "province", tk.Entry, True), ("Municipality/City", "municipality_city", tk.Entry, True),
            ("Zipcode", "zipcode", tk.Entry, True), ("Barangay", "barangay", tk.Entry, True),
            ("Zone", "zone", tk.Entry, True), ("Street", "street", tk.Entry, True),
        ]
        self.create_form_fields(address_frame, address_fields)

        other_info_frame = ttk.LabelFrame(form_frame, text="Other Information", padding=(10, 5))
        other_info_frame.grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        other_info_frame.columnconfigure((1, 3), weight=1)
        other_fields = [
            ("Voter Status", "voter_status", ttk.Combobox, True, ["Yes", "No"]),
            ("Labor Status", "labor_status", ttk.Combobox, True, ["Employed", "Unemployed", "Self-Employed"]),
            ("PWD Status", "pwd_status", ttk.Combobox, True, ["Yes", "No"]),
            ("4Ps Member", "4ps_member", ttk.Combobox, True, ["Yes", "No"]),
            ("Life Status", "life_status", ttk.Combobox, True, ["Alive", "Deceased"])
        ]
        self.create_form_fields(other_info_frame, other_fields)

        button_frame = tk.Frame(form_frame, bg="#F5ECE0")
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        button_frame.grid_columnconfigure((0, 1), weight=1)
        tk.Button(button_frame, text="Save", font=("Arial", 11), bg="#28A745", fg="white",
                command=lambda: self.update_resident(resident_id, edit_window)).grid(row=0, column=0, padx=5, sticky="ew")
        tk.Button(button_frame, text="Cancel", font=("Arial", 11), bg="#DC3545", fg="white",
                command=edit_window.destroy).grid(row=0, column=1, padx=5, sticky="ew")

        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('SELECT * FROM residents WHERE id = ?', (resident_id,))
                resident = c.fetchone()
                if not resident:
                    messagebox.showerror("Error", "Resident not found")
                    edit_window.destroy()
                    return
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to load resident: {str(e)}")
            edit_window.destroy()
            return

        # Pre-fill the form
        field_map = {
            "first_name": 1, "middle_name": 2, "last_name": 3, "suffix": 4, "sex": 5, "birthday": 6,
            "place_of_birth": 7, "religion": 8, "citizenship": 9, "street": 10, "zone": 11,
            "barangay": 12, "municipality_city": 13, "province": 14, "zipcode": 15, "contact_number": 16,
            "educational_attainment": 17, "occupation": 18, "civil_status": 19, "labor_status": 20,
            "voter_status": 21, "pwd_status": 22, "4ps_member": 23, "life_status": 24
        }
        for key, index in field_map.items():
            if key in self.entries:
                if isinstance(self.entries[key], ttk.Combobox):
                    self.entries[key].set(resident[index])
                elif isinstance(self.entries[key], DateEntry):
                    self.entries[key].set_date(resident[index])
                else:
                    self.entries[key].delete(0, tk.END)
                    self.entries[key].insert(0, resident[index])

    def update_resident(self, resident_id, edit_window):
        data = {key: entry.get().strip() for key, entry in self.entries.items()}
        required_fields = [
            "first_name", "middle_name", "last_name", "sex", "birthday",
            "place_of_birth", "citizenship", "religion", "contact_number", "province",
            "municipality_city", "zipcode", "barangay", "zone", "street",
            "educational_attainment", "occupation", "civil_status", "voter_status",
            "labor_status", "pwd_status", "4ps_member", "life_status"
        ]

        for field in required_fields:
            if not data.get(field):
                messagebox.showerror("Error", f"{field.replace('_', ' ').title()} is required", parent=edit_window)
                return

        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('''
                    UPDATE residents SET
                        fname=?, mname=?, lname=?, suffix=?, sex=?, bday=?, pob=?, religion=?, citizenship=?,
                        street=?, zone=?, brgy=?, mun=?, province=?, zipcode=?, contact=?, educational=?,
                        occupation=?, civil_status=?, labor_status=?, voter_status=?, pwd_status=?,
                        four_p=?, status=?
                    WHERE id=?
                ''', (
                    data['first_name'], data['middle_name'], data['last_name'], data['suffix'],
                    data['sex'], data['birthday'], data['place_of_birth'], data['religion'],
                    data['citizenship'], data['street'], data['zone'], data['barangay'],
                    data['municipality_city'], data['province'], data['zipcode'],
                    data['contact_number'], data['educational_attainment'], data['occupation'],
                    data['civil_status'], data['labor_status'], data['voter_status'],
                    data['pwd_status'], data['4ps_member'], data['life_status'],
                    resident_id
                ))
                conn.commit()
            messagebox.showinfo("Success", "Resident updated successfully")
            edit_window.destroy()
            self.load_residents()
            self.show_residents()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to update resident: {str(e)}", parent=edit_window)

    def show_add_resident(self):
        self.clear_window(self.content_frame)

        # Force uppercase function for text fields
        def force_uppercase(event):
            widget = event.widget
            text = widget.get().upper()
            widget.delete(0, tk.END)
            widget.insert(0, text)

        # Main container
        form_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        form_frame.grid(row=0, column=0, padx=10, pady=10, sticky="nsew")
        form_frame.grid_rowconfigure(0, weight=1)
        form_frame.grid_columnconfigure(1, weight=1)

        # Profile section
        profile_frame = tk.Frame(form_frame, bg="#F5ECE0", bd=1, relief="solid")
        profile_frame.grid(row=0, column=0, padx=10, pady=10, sticky="n")
        profile_frame.grid_rowconfigure((0, 1, 2), weight=1)
        profile_frame.grid_columnconfigure(0, weight=1)

        self.profile_label = tk.Label(profile_frame, text="No Photo", font=("Arial", 12), bg="#F5ECE0")
        self.profile_label.pack(pady=10)

        tk.Button(profile_frame, text="📷 Capture Photo", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=self.capture_photo).pack(pady=5, fill="x", padx=10)

        tk.Button(profile_frame, text="📎 Upload Photo", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=self.select_photo).pack(pady=5, fill="x", padx=10)

        # Form section
        form_right = tk.Frame(form_frame, bg="#F5ECE0")
        form_right.grid(row=0, column=1, padx=10, pady=10, sticky="nsew")
        form_right.grid_columnconfigure(0, weight=1)

        tk.Label(form_right, text="Add New Resident", font=("Arial", 16, "bold"), bg="#F5ECE0")\
            .grid(row=0, column=0, columnspan=2, pady=10)

        self.entries = {}

        # Personal Information Section
        personal_info_frame = ttk.LabelFrame(form_right, text="Personal Information", padding=(10, 5))
        personal_info_frame.grid(row=1, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        personal_info_frame.columnconfigure((1, 3), weight=1)

        personal_fields = [
            ("First Name", "first_name", tk.Entry, True),
            ("Middle Name", "middle_name", tk.Entry, True),
            ("Last Name", "last_name", tk.Entry, True),
            ("Suffix", "suffix", tk.Entry, False),
            ("Sex", "sex", ttk.Combobox, True, ["Male", "Female"]),
            ("Birthday", "birthday", DateEntry, True, {'date_pattern': 'yyyy-mm-dd'}),
            ("Place of Birth", "place_of_birth", tk.Entry, True),
            ("Citizenship", "citizenship", tk.Entry, True),
            ("Religion", "religion", tk.Entry, True),
            ("Contact Number", "contact_number", tk.Entry, True),
            ("Civil Status", "civil_status", ttk.Combobox, True, ["Single", "Married", "Widowed", "Divorced"]),
            ("Educational Attainment", "educational_attainment", tk.Entry, True),
            ("Occupation", "occupation", tk.Entry, True),
        ]
        self.create_form_fields(personal_info_frame, personal_fields)

        # Address Information Section
        address_frame = ttk.LabelFrame(form_right, text="Address Information", padding=(10, 5))
        address_frame.grid(row=2, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        address_frame.columnconfigure((1, 3), weight=1)

        address_fields = [
            ("Province", "province", tk.Entry, True),
            ("Municipality/City", "municipality_city", tk.Entry, True),
            ("Zipcode", "zipcode", tk.Entry, True),
            ("Barangay", "barangay", tk.Entry, True),
            ("Zone", "zone", tk.Entry, True),
            ("Street", "street", tk.Entry, True),
        ]
        self.create_form_fields(address_frame, address_fields)

        # Other Information Section
        other_info_frame = ttk.LabelFrame(form_right, text="Other Information", padding=(10, 5))
        other_info_frame.grid(row=3, column=0, columnspan=2, padx=5, pady=5, sticky="ew")
        other_info_frame.columnconfigure((1, 3), weight=1)

        other_fields = [
            ("Voter Status", "voter_status", ttk.Combobox, True, ["Yes", "No"]),
            ("Labor Status", "labor_status", ttk.Combobox, True, ["Employed", "Unemployed", "Self-Employed"]),
            ("PWD Status", "pwd_status", ttk.Combobox, True, ["Yes", "No"]),
            ("4Ps Member", "4ps_member", ttk.Combobox, True, ["Yes", "No"]),
            ("Life Status", "life_status", ttk.Combobox, True, ["Alive", "Deceased"])
        ]
        self.create_form_fields(other_info_frame, other_fields)

        # Buttons
        button_frame = tk.Frame(form_right, bg="#F5ECE0")
        button_frame.grid(row=4, column=0, columnspan=2, pady=20)
        button_frame.grid_columnconfigure((0, 1), weight=1)

        tk.Button(button_frame, text="Submit", font=("Arial", 11), bg="#28A745", fg="white",
                command=self.add_resident).grid(row=0, column=0, padx=5, sticky="ew")

        tk.Button(button_frame, text="Back", font=("Arial", 11), bg="#00A8E8", fg="white",
                command=self.show_residents).grid(row=0, column=1, padx=5, sticky="ew")

    def create_form_fields(self, parent_frame, fields):
        # Force uppercase function for text fields
        def force_uppercase(event):
            widget = event.widget
            text = widget.get().upper()
            widget.delete(0, tk.END)
            widget.insert(0, text)

        for i, field in enumerate(fields):
            label, key, widget_type, is_required, *extra = field
            row = i // 2
            col = i % 2

            label_text = label + (" *" if is_required else "")
            label_color = "red" if is_required else "black"

            tk.Label(
                parent_frame,
                text=label_text,
                font=("Arial", 11, "bold"),
                fg=label_color,
                bg="#F5ECE0"
            ).grid(row=row, column=col * 2, padx=(5, 2), pady=5, sticky="w")

            style = {"font": ("Arial", 10)}
            if widget_type == ttk.Combobox:
                entry = widget_type(parent_frame, values=extra[0], state="readonly", **style)
            elif widget_type == DateEntry:
                entry = widget_type(parent_frame, **style, **extra[0])
            else:
                entry = widget_type(parent_frame, **style)
                entry.configure(
                    highlightthickness=1,
                    highlightbackground="#AAA",
                    relief="groove",
                    bd=2
                )
                if key != "suffix":
                    entry.bind("<KeyRelease>", force_uppercase)

            entry.grid(row=row, column=col * 2 + 1, padx=(2, 5), pady=5, sticky="ew")
            self.entries[key] = entry

    def update_profile_image(self):
        if not self.profile_label:
            return
        if self.profile_photo_path and os.path.exists(self.profile_photo_path):
            try:
                img = Image.open(self.profile_photo_path).resize((150, 150), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.profile_label.config(image=photo)
                self.profile_label.image = photo
            except Exception:
                self.profile_label.config(text="👤", font=("Arial", 50))
        else:
            try:
                img = Image.open("images/profile_silhouette.png").resize((150, 150), Image.Resampling.LANCZOS)
                photo = ImageTk.PhotoImage(img)
                self.profile_label.config(image=photo)
                self.profile_label.image = photo
            except (FileNotFoundError, Exception):
                self.profile_label.config(text="👤", font=("Arial", 50))

    def capture_photo(self, resident_id=None):
        cap = None
        try:
            cap = cv2.VideoCapture(0)
            if not cap.isOpened():
                messagebox.showerror("Error", "Cannot access webcam")
                return

            while True:
                ret, frame = cap.read()
                if not ret:
                    messagebox.showerror("Error", "Failed to capture image")
                    break

                cv2.imshow("Capture Photo - Press 'c' to capture, 'q' to quit", frame)
                key = cv2.waitKey(1) & 0xFF
                if key == ord('c'):
                    self.profile_photo_path = f"profiles/photo_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
                    os.makedirs(os.path.dirname(self.profile_photo_path), exist_ok=True)
                    cv2.imwrite(self.profile_photo_path, frame)
                    if resident_id:
                        try:
                            with sqlite3.connect('barangay.db') as conn:
                                c = conn.cursor()
                                c.execute('UPDATE residents SET profile = ? WHERE id = ?', (self.profile_photo_path, resident_id))
                                conn.commit()
                        except sqlite3.Error as e:
                            messagebox.showerror("Error", f"Failed to update profile photo: {str(e)}")
                            return
                    self.update_profile_image()
                    messagebox.showinfo("Success", "Photo captured")
                    if resident_id:
                        self.show_view_resident()  # Refresh view
                    break
                elif key == ord('q'):
                    break
        except Exception as e:
            messagebox.showerror("Error", f"Capture failed: {str(e)}")
        finally:
            if cap:
                cap.release()
            cv2.destroyAllWindow

    def select_photo(self, resident_id=None):
        file_path = filedialog.askopenfilename(filetypes=[("Image files", "*.png *.jpg *.jpeg")])
        if not file_path:
            messagebox.showerror("Error", "No file selected")
            return
        try:
            self.profile_photo_path = f"profiles/photo_{datetime.now().strftime('%Y%m%d%H%M%S')}.png"
            os.makedirs(os.path.dirname(self.profile_photo_path), exist_ok=True)
            img = Image.open(file_path)
            img.save(self.profile_photo_path)
            if resident_id:
                try:
                    with sqlite3.connect('barangay.db') as conn:
                        c = conn.cursor()
                        c.execute('UPDATE residents SET profile = ? WHERE id = ?', (self.profile_photo_path, resident_id))
                        conn.commit()
                except sqlite3.Error as e:
                    messagebox.showerror("Error", f"Failed to update profile photo: {str(e)}")
                    return
            self.update_profile_image()
            messagebox.showinfo("Success", "Photo uploaded")
            if resident_id:
                self.show_view_resident()  # Refresh view
        except Exception as e:
            messagebox.showerror("Error", f"Failed to upload photo: {str(e)}")

    def add_resident(self):
        data = {key: entry.get().strip() for key, entry in self.entries.items()}
        required_fields = [
            "first_name", "middle_name", "last_name", "sex", "birthday",
            "place_of_birth", "citizenship", "religion", "contact_number", "province",
            "municipality_city", "zipcode", "barangay", "zone", "street",
            "educational_attainment", "occupation", "civil_status", "voter_status",
            "labor_status", "pwd_status", "4ps_member", "life_status"
        ]

        for field in required_fields:
            if not data.get(field):
                messagebox.showerror("Error", f"{field.replace('_', ' ').title()} is required")
                return

        # Generate ID card number
        id_card_no = f"BRGY-{datetime.now().strftime('%Y%m%d%H%M%S')}"

        # Prepare QR code data
        qr_data = {
            'id_card_no': id_card_no,
            'name': f"{data['first_name']} {data['middle_name']} {data['last_name']} {data['suffix']}".strip(),
            'sex': data['sex'],
            'bday': data['birthday'],
            'pob': data['place_of_birth'],
            'religion': data['religion'],
            'citizenship': data['citizenship'],
            'street': data['street'],
            'zone': data['zone'],
            'brgy': data['barangay'],
            'mun': data['municipality_city'],
            'province': data['province'],
            'zipcode': data['zipcode'],
            'contact': data['contact_number'],
            'educational': data['educational_attainment'],
            'occupation': data['occupation'],
            'civil_status': data['civil_status'],
            'labor_status': data['labor_status'],
            'voter_status': data['voter_status'],
            'pwd_status': data['pwd_status'],
            'four_p': data['4ps_member'],
            'status': data['life_status']
        }

        # --- FIXED QR CODE GENERATION ---
        qr = qrcode.QRCode(
            version=None,  # auto adjust size for long JSON
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=10,
            border=4
        )

        qr.add_data(json.dumps(qr_data))
        qr.make(fit=True)

        # Make it RGB to avoid OpenCV BGRA issues
        qr_image = qr.make_image(fill_color="black", back_color="white").convert("RGB")

        qr_path = f"qrcodes/qr_{id_card_no}.png"
        os.makedirs(os.path.dirname(qr_path), exist_ok=True)

        # Save optimized, readable PNG
        qr_image.save(qr_path, optimize=True)


        # Insert into database
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('''
                    INSERT INTO residents (
                        fname, mname, lname, suffix, sex, bday, pob, religion, citizenship,
                        street, zone, brgy, mun, province, zipcode, contact, educational,
                        occupation, civil_status, labor_status, voter_status, pwd_status,
                        four_p, status, id_card_no, profile, qr_code
                    ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    data['first_name'], data['middle_name'], data['last_name'], data['suffix'],
                    data['sex'], data['birthday'], data['place_of_birth'], data['religion'],
                    data['citizenship'], data['street'], data['zone'], data['barangay'],
                    data['municipality_city'], data['province'], data['zipcode'],
                    data['contact_number'], data['educational_attainment'], data['occupation'],
                    data['civil_status'], data['labor_status'], data['voter_status'],
                    data['pwd_status'], data['4ps_member'], data['life_status'],
                    id_card_no, self.profile_photo_path, qr_path
                ))
                conn.commit()
            messagebox.showinfo("Success", "Resident added successfully")
            self.profile_photo_path = None
            self.show_residents()
        except sqlite3.Error as e:
            messagebox.showerror("Error", f"Failed to add resident: {str(e)}")
            if os.path.exists(qr_path):
                try:
                    os.remove(qr_path)
                except OSError:
                    pass

    def show_profile(self):
        self.clear_window(self.content_frame)

        profile_frame = tk.Frame(self.content_frame, bg="#F5ECE0")
        profile_frame.pack(padx=20, pady=20, fill="both", expand=True)
        profile_frame.grid_rowconfigure((0, 1, 2, 3), weight=1)
        profile_frame.grid_columnconfigure(0, weight=1)

        tk.Label(profile_frame, text="User Profile", font=("Arial", 16, "bold"), bg="#F5ECE0").pack(anchor="center", pady=10)
        tk.Label(profile_frame, text=f"Name: {self.current_user['fname']} {self.current_user['mname']} {self.current_user['lname']}",
                 font=("Arial", 12), bg="#F5ECE0").pack(anchor="w", pady=5)
        tk.Label(profile_frame, text=f"Username: {self.current_user['username']}",
                 font=("Arial", 12), bg="#F5ECE0").pack(anchor="w", pady=5)
        tk.Label(profile_frame, text=f"Role: {self.current_user['role']}",
                 font=("Arial", 12), bg="#F5ECE0").pack(anchor="w", pady=5)
        tk.Label(profile_frame, text=f"Occupation: {self.current_user['occupation']}",
                 font=("Arial", 12), bg="#F5ECE0").pack(anchor="w", pady=5)

        tk.Button(profile_frame, text="Edit Settings", font=("Arial", 11), bg="#28A745", fg="white",
                 command=self.show_user_settings).pack(pady=10, fill="x", padx=20)
        tk.Button(profile_frame, text="Back", font=("Arial", 11), bg="#00A8E8", fg="white",
                 command=self.show_main_screen).pack(pady=5, fill="x", padx=20)

if __name__ == "__main__":
    root = tk.Tk()
    app = BarangayApp(root)
    root.mainloop()
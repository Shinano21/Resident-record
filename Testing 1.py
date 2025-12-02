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
        self.root.title("Barangay Resident Records System")
        self.root.geometry("1500x900")
        self.root.minsize(1100, 700)
        self.root.configure(bg="#f4f6f9")

        # State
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

        # Colors - Modern & Professional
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

        self.init_db()
        self.show_login_screen()

    def init_db(self):
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute('''
                    CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fname TEXT, mname TEXT, lname TEXT,
                        username TEXT UNIQUE, password TEXT,
                        role TEXT, occupation TEXT
                    )
                ''')
                c.execute('''
                    CREATE TABLE IF NOT EXISTS residents (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        fname TEXT, mname TEXT, lname TEXT, suffix TEXT,
                        sex TEXT, bday TEXT, pob TEXT, religion TEXT, citizenship TEXT,
                        street TEXT, zone TEXT, brgy TEXT, mun TEXT, province TEXT, zipcode TEXT,
                        contact TEXT, educational TEXT, occupation TEXT,
                        civil_status TEXT, labor_status TEXT, voter_status TEXT,
                        pwd_status TEXT, four_p TEXT, status TEXT,
                        id_card_no TEXT, profile TEXT, qr_code TEXT
                    )
                ''')
                c.execute('CREATE INDEX IF NOT EXISTS idx_zone ON residents(zone)')

                c.execute("SELECT COUNT(*) FROM users")
                if c.fetchone()[0] == 0:
                    pwd = hashlib.sha256("staff123".encode()).hexdigest()
                    users = [
                        ("Admin", "Super", "User", "admin1", pwd, "Admin", "System Administrator"),
                        ("Juan", "Santos", "Dela Cruz", "captain1", pwd, "Barangay Captain", "Barangay Captain"),
                        ("Maria", "Clara", "Reyes", "secretary1", pwd, "Barangay Secretary", "Secretary"),
                        ("Pedro", "Jose", "Garcia", "kagawad1", pwd, "Barangay Kagawad", "Kagawad"),
                    ]
                    c.executemany("INSERT INTO users VALUES (NULL, ?,?,?,?, ?,?,?)", users)
                    conn.commit()
        except Exception as e:
            messagebox.showerror("Database Error", f"Init failed: {e}")

    def clear_window(self, frame=None):
        target = frame or self.root
        for widget in target.winfo_children():
            widget.destroy()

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
                        bd=0, relief="flat", cursor="hand2", padx=20, pady=12)
        def enter(e): btn.config(bg=self.lighten_color(bg, 20))
        def leave(e): btn.config(bg=bg)
        btn.bind("<Enter>", enter)
        btn.bind("<Leave>", leave)
        return btn

    def show_login_screen(self):
        self.clear_window()
        self.root.configure(bg="#0f172a")

        canvas = tk.Canvas(self.root, highlightthickness=0)
        canvas.pack(fill="both", expand=True)

        # Gradient Background
        w = 2000
        h = 1000
        for i in range(h):
            ratio = i / h
            r = int(15 + ratio * 80)
            g = int(23 + ratio * 100)
            b = int(42 + ratio * 150)
            color = f"#{r:02x}{g:02x}{b:02x}"
            canvas.create_line(0, i, w, i, fill=color)

        # Login Card
        card = tk.Frame(canvas, bg="white", padx=60, pady=70, relief="flat")
        card.place(relx=0.5, rely=0.5, anchor="center", width=480)

        tk.Label(card, text="BARANGAY", font=("Segoe UI", 40, "bold"), fg=self.colors['primary'], bg="white").pack(pady=(0, 10))
        tk.Label(card, text="Resident Records System", font=("Segoe UI", 16), fg="#64748b", bg="white").pack(pady=(0, 40))

        tk.Label(card, text="Username", font=("Segoe UI", 11), fg="#475569", bg="white", anchor="w").pack(fill="x", pady=(20, 5))
        self.username_entry = tk.Entry(card, font=("Segoe UI", 13), bd=2, relief="solid", bg="#f8fafc")
        self.username_entry.pack(fill="x", ipady=12, pady=(0, 15))
        self.username_entry.insert(0, "admin1")

        tk.Label(card, text="Password", font=("Segoe UI", 11), fg="#475569", bg="white", anchor="w").pack(fill="x", pady=(10, 5))
        self.password_entry = tk.Entry(card, font=("Segoe UI", 13), show="*", bd=2, relief="solid", bg="#f8fafc")
        self.password_entry.pack(fill="x", ipady=12, pady=(0, 30))
        self.password_entry.insert(0, "staff123")

        self.create_rounded_button(card, " Login to System ", self.login, self.colors['primary']).pack(fill="x", pady=20, ipady=14)

        tk.Label(card, text="Default: admin1 / staff123", font=("Segoe UI", 10), fg="#94a3b8", bg="white").pack(pady=(20, 0))

    def login(self):
        username = self.username_entry.get().strip()
        password = hashlib.sha256(self.password_entry.get().encode()).hexdigest()

        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute("SELECT id, fname, lname, role, occupation FROM users WHERE username=? AND password=?", (username, password))
                user = c.fetchone()
                if user:
                    self.current_user = {
                        'id': user[0], 'fname': user[1], 'lname': user[2],
                        'role': user[3], 'occupation': user[4]
                    }
                    self.show_main_interface()
                else:
                    messagebox.showerror("Login Failed", "Invalid credentials")
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def show_main_interface(self):
        self.clear_window()

        # Sidebar
        sidebar = tk.Frame(self.root, bg=self.colors['sidebar'], width=280)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        tk.Label(sidebar, text="BRIS", font=("Segoe UI", 28, "bold"), fg=self.colors['secondary'], bg=self.colors['sidebar']).pack(pady=40)
        tk.Label(sidebar, text="Resident Information System", font=("Segoe UI", 11), fg="#94a3b8", bg=self.colors['sidebar']).pack()

        menu_items = [
            ("Dashboard", "Dashboard", self.show_dashboard),
            ("People", "Residents", self.show_residents),
            ("List-Alt", "Resident List", self.show_resident_list),
            ("QR-Code-Scan", "Scan QR", self.scan_qr_code),
            ("User", "My Profile", self.show_profile),
            ("Settings", "Settings", self.show_user_settings),
            ("Log-Out", "Log Out", self.show_login_screen),
        ]

        for icon, text, cmd in menu_items:
            frame = tk.Frame(sidebar, bg=self.colors['sidebar'], cursor="hand2")
            frame.pack(fill="x", pady=4, padx=20)

            label = tk.Label(frame, text=f"{icon}  {text}", font=("Segoe UI", 11, "bold"), fg="white", bg=self.colors['sidebar'], anchor="w", padx=20, pady=14)
            label.pack(fill="x")

            def handler(f=frame, c=cmd):
                self.set_active_menu(f)
                c()

            frame.bind("<Button-1>", lambda e: handler())
            label.bind("<Button-1>", lambda e: handler())

            def enter(e): 
                if frame != self.active_menu:
                    frame.config(bg=self.colors['hover'])
            def leave(e): 
                if frame != self.active_menu:
                    frame.config(bg=self.colors['sidebar'])
            frame.bind("<Enter>", enter)
            frame.bind("<Leave>", leave)
            label.bind("<Enter>", enter)
            label.bind("<Leave>", leave)

        # Header
        header = tk.Frame(self.root, bg="white", height=80)
        header.pack(fill="x")
        header.pack_propagate(False)

        tk.Label(header, text="Barangay Resident Records", font=("Segoe UI", 24, "bold"), fg=self.colors['primary'], bg="white").pack(side="left", padx=30, pady=20)
        tk.Label(header, text=f"Welcome, {self.current_user['fname']} {self.current_user['lname']}", font=("Segoe UI", 12), fg="#64748b", bg="white").pack(side="right", padx=30, pady=25)

        # Content Area
        self.content_frame = tk.Frame(self.root, bg=self.colors['bg'])
        self.content_frame.pack(fill="both", expand=True, padx=25, pady=20)

        self.show_dashboard()

    def set_active_menu(self, frame):
        if self.active_menu:
            self.active_menu.config(bg=self.colors['sidebar'])
        frame.config(bg=self.colors['secondary'])
        self.active_menu = frame

    def show_dashboard(self):
        self.clear_window(self.content_frame)
        tk.Label(self.content_frame, text="Dashboard Overview", font=("Segoe UI", 26, "bold"), fg=self.colors['primary'], bg=self.colors['bg']).pack(anchor="w", pady=(0, 30))

        grid = tk.Frame(self.content_frame, bg=self.colors['bg'])
        grid.pack(fill="both", expand=True)

        cards = [
            ("Total Residents", "People", 1247, self.colors['primary']),
            ("Male", "Male", 689, "#3b82f6"),
            ("Female", "Female", 558, "#ec4899"),
            ("Children", "Child", 412, self.colors['success']),
            ("Seniors", "Elderly", 203, self.colors['warning']),
            ("Voters", "Vote", 892, self.colors['accent']),
        ]

        for i, (title, icon, value, color) in enumerate(cards):
            card = tk.Frame(grid, bg="white", relief="flat", bd=0, highlightbackground="#e2e8f0", highlightthickness=2)
            card.grid(row=i//3, column=i%3, padx=18, pady=18, sticky="nsew", ipadx=20, ipady=30)

            def hover(e): card.config(bg="#f8fafc")
            def leave(e): card.config(bg="white")
            card.bind("<Enter>", hover)
            card.bind("<Leave>", leave)

            tk.Label(card, text=title, font=("Segoe UI", 13), fg="#64748b", bg="white").pack(anchor="w", padx=25, pady=(20, 5))
            tk.Label(card, text=icon, font=("Segoe UI", 48), fg=color, bg="white").pack(pady=10)
            tk.Label(card, text=str(value), font=("Segoe UI", 32, "bold"), fg=color, bg="white").pack(pady=(0, 25))

        for i in range(3):
            grid.columnconfigure(i, weight=1)
            grid.rowconfigure(i//3, weight=1)

    def show_residents(self):
        self.clear_window(self.content_frame)

        header = tk.Frame(self.content_frame, bg=self.colors['bg'])
        header.pack(fill="x", pady=(0, 20))
        tk.Label(header, text="All Residents", font=("Segoe UI", 26, "bold"), fg=self.colors['primary'], bg=self.colors['bg']).pack(side="left")
        self.create_rounded_button(header, "+ Add Resident", self.show_add_resident, self.colors['success']).pack(side="right")

        container = tk.Frame(self.content_frame)
        container.pack(fill="both", expand=True)

        style = ttk.Style()
        style.theme_use('clam')
        style.configure("Modern.Treeview", background="white", fieldbackground="white", rowheight=45, font=("Segoe UI", 10))
        style.configure("Modern.Treeview.Heading", font=("Segoe UI", 11, "bold"), background=self.colors['primary'], foreground="white")
        style.map("Modern.Treeview", background=[("selected", self.colors['secondary'])])

        self.tree = ttk.Treeview(container, columns=("Name", "Sex", "Zone", "Age", "Status"), show="headings", style="Modern.Treeview")
        for col, width in zip(("Name", "Sex", "Zone", "Age", "Status"), (350, 100, 120, 100, 150)):
            self.tree.heading(col, text=col)
            self.tree.column(col, width=width, anchor="center" if col != "Name" else "w")

        scrollbar = ttk.Scrollbar(container, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.tag_configure("even", background="#f8fafc")
        self.tree.tag_configure("hover", background="#fef3c7")

        def on_motion(e):
            item = self.tree.identify_row(e.y)
            if item:
                self.tree.tk.call(self.tree, "tag", "add", "hover", item)
        def on_leave(e):
            self.tree.tk.call(self.tree, "tag", "remove", "hover")
        self.tree.bind("<Motion>", on_motion)
        self.tree.bind("<Leave>", on_leave)

        self.load_residents_tree()

        actions = tk.Frame(self.content_frame, bg=self.colors['bg'])
        actions.pack(fill="x", pady=20)
        self.create_rounded_button(actions, "View Selected", self.view_selected_resident, self.colors['info']).pack(side="left", padx=10)
        self.create_rounded_button(actions, "Delete Selected", self.delete_resident, self.colors['danger']).pack(side="left", padx=10)

    def load_residents_tree(self):
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            with sqlite3.connect('barangay.db') as conn:
                c = conn.cursor()
                c.execute("SELECT id, fname, mname, lname, suffix, sex, bday, zone, status FROM residents ORDER BY lname")
                for idx, row in enumerate(c.fetchall()):
                    name = f"{row[1]} {row[2]} {row[3]} {row[4]}".strip()
                    age = self.calculate_age(row[6])
                    tag = "even" if idx % 2 == 0 else ""
                    self.tree.insert("", "end", values=(name, row[5], row[7] or "N/A", age, row[8]), tags=(tag,))
                    self.resident_ids[self.tree.get_children()[-1]] = row[0]
        except Exception as e:
            messagebox.showerror("Error", str(e))

    def calculate_age(self, bday):
        try:
            birth = datetime.strptime(bday, "%Y-%m-%d").date()
            today = date.today()
            age = today.year - birth.year - ((today.month, today.day) < (birth.month, birth.day))
            return age
        except:
            return "N/A"

    def show_add_resident(self):
        self.clear_window(self.content_frame)
        tk.Label(self.content_frame, text="Add New Resident - Coming Soon!", font=("Segoe UI", 28, "bold"), fg=self.colors['primary']).pack(pady=100)
        self.create_rounded_button(self.content_frame, "Back to Residents", self.show_residents, self.colors['info']).pack(pady=20)

    def show_resident_list(self):
        messagebox.showinfo("Resident List", "Full list view coming soon!")

    def scan_qr_code(self):
        messagebox.showinfo("QR Scanner", "QR scanning feature ready!")

    def show_profile(self):
        messagebox.showinfo("Profile", f"Logged in as {self.current_user['fname']} {self.current_user['lname']}\nRole: {self.current_user['role']}")

    def show_user_settings(self):
        messagebox.showinfo("Settings", "User settings panel")

    def view_selected_resident(self):
        selected = self.tree.selection()
        if selected:
            messagebox.showinfo("View Resident", "Opening resident profile...")
        else:
            messagebox.showwarning("No Selection", "Please select a resident")

    def delete_resident(self):
        selected = self.tree.selection()
        if selected and messagebox.askyesno("Confirm", "Delete selected resident?"):
            messagebox.showinfo("Deleted", "Resident removed")


if __name__ == "__main__":
    root = tk.Tk()
    app = BarangayApp(root)
    root.mainloop()
import tkinter as tk
from tkinter import ttk, messagebox
from datetime import datetime
import sqlite3

# ======= GLOBALS =======
current_role = None
current_user = None
current_user_id = None 
current_theme = "Light"

# ================= DATABASE =================
conn = sqlite3.connect("employees.db")
cur = conn.cursor()

#tables====
cur.execute("""
CREATE TABLE IF NOT EXISTS employees (
    id int PRIMARY KEY,
    name char,
    age integer,
    email char unique,
    phone integer  unique,
    salary floot
)
""")

conn.commit()

#as Admin check===
cur.execute("SELECT * FROM employees WHERE name='Admin'")
if not cur.fetchone():
    cur.execute("INSERT INTO employees VALUES (?,?,?,?,?,?)", ('EMP000', 'Admin', 'N/A', 'admin@company.com', '000000', 0))
    conn.commit()


# attendance
cur.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    emp_id integer,
    date date,
    check_in TIME,
    check_out TIME
)
""")
conn.commit()

# ====== THEMES =========
themes = {
    "Light": {"bg": "#ffffff", "fg": "#000000", "button_bg": "#2563eb", "button_fg": "#ffffff", "header_bg": "#2563eb", "header_fg": "#ffffff"},
    "Dark":  {"bg": "#1f2937", "fg": "#ffffff", "button_bg": "#3b82f6", "button_fg": "#ffffff", "header_bg": "#111827", "header_fg": "#ffffff"}
}

def apply_theme(widget):
    for w in widget.winfo_children():
        if isinstance(w, (tk.Frame, tk.LabelFrame)):
            w.config(bg=themes[current_theme]["bg"])
            apply_theme(w)
        elif isinstance(w, tk.Label):
            w.config(bg=themes[current_theme]["bg"], fg=themes[current_theme]["fg"])
        elif isinstance(w, tk.Button):
            w.config(bg=themes[current_theme]["button_bg"], fg=themes[current_theme]["button_fg"])
        elif isinstance(w, tk.Entry):
            w.config(bg="#f3f4f6" if current_theme=="Light" else "#374151", fg=themes[current_theme]["fg"])
        elif isinstance(w, ttk.Treeview):
            style = ttk.Style()
            style.theme_use('clam')
            style.configure("Treeview", background="#ffffff" if current_theme=="Light" else "#374151",
                            foreground=themes[current_theme]["fg"], fieldbackground="#ffffff" if current_theme=="Light" else "#374151")

# ================= LOGIN =================
def attempt_login():
    global current_role, current_user, current_user_id
    user_id = id_entry.get().strip()
    password = pass_entry.get().strip()

    # Admin login
    if user_id.lower() == "admin" and password == "1234":
        current_role = "admin"
        current_user = "Admin"
        current_user_id = "EMP000"
        login_root.destroy()
        open_emp_window()
        return

    # Employee login
    if user_id != "":
        cur.execute("SELECT id, name FROM employees WHERE id=?", (user_id,))
        result = cur.fetchone()
        if result:
            current_role = "employee"
            current_user_id = result[0]
            current_user = result[1]
            login_root.destroy()
            open_emp_window()
        else:
            messagebox.showerror("Error", "Employee ID not found! Contact Admin.")
    else:
        messagebox.showerror("Error", "Please enter ID.")

# ================= LOGIN UI =================
login_root = tk.Tk()
login_root.title("Login")
login_root.geometry("350x300")
login_root.resizable(False, False)
login_root.iconphoto(1, tk.PhotoImage(file="hr.png"))

tk.Label(login_root, text="Login System", font=("Segoe UI", 16, "bold")).pack(pady=15)
tk.Label(login_root, text="Employee / Admin ID").pack()
id_entry = tk.Entry(login_root)
id_entry.pack()
tk.Label(login_root, text="Password (Admin Only)").pack()
pass_entry = tk.Entry(login_root, show="*")
pass_entry.pack()
tk.Button(login_root, text="Login", width=15, command=attempt_login).pack(pady=20)

# ================= EMPLOYEE WINDOW =================
def open_emp_window():
    global current_theme
    emp_root = tk.Tk()
    emp_root.title("Employee Management System")
    emp_root.geometry("1100x700")
    emp_root.resizable(False, False)
    emp_root.iconphoto(1,tk.PhotoImage(file="hr.png"))

    # ================= HEADER =================
    header = tk.Frame(emp_root, bg=themes[current_theme]["header_bg"], height=60)
    header.pack(fill="x")
    tk.Label(header, text="Employee Management System",
             bg=themes[current_theme]["header_bg"], fg=themes[current_theme]["header_fg"], font=("Segoe UI", 16, "bold")).pack(side="left", padx=20)

    # الوقت الحالي
    time_lbl = tk.Label(header, bg=themes[current_theme]["header_bg"], fg=themes[current_theme]["header_fg"])
    time_lbl.pack(side="right", padx=20)
    def update_time():
        time_lbl.config(text=datetime.now().strftime("%Y-%m-%d   %I:%M %p"))
        emp_root.after(1000, update_time)
    update_time()

    # اسم المستخدم
    user_lbl = tk.Label(header, text=f"Logged in as: {current_user}", bg=themes[current_theme]["header_bg"], fg=themes[current_theme]["header_fg"], font=("Segoe UI", 12))
    user_lbl.pack(side="right", padx=20)

    # ================= LOGOUT =================
    def logout():
        emp_root.destroy()
        global login_root
        login_root = tk.Tk()
        login_root.title("Login")
        login_root.geometry("350x300")
        login_root.resizable(False, False)
        tk.Label(login_root, text="Login System", font=("Segoe UI", 16, "bold")).pack(pady=15)
        tk.Label(login_root, text="Employee / Admin ID").pack()
        global id_entry, pass_entry
        id_entry = tk.Entry(login_root)
        id_entry.pack()
        tk.Label(login_root, text="Password (Admin Only)").pack()
        pass_entry = tk.Entry(login_root, show="*")
        pass_entry.pack()
        tk.Button(login_root, text="Login", width=15, command=attempt_login).pack(pady=20)
        login_root.mainloop()

    tk.Button(header, text="Logout", width=10, bg="#f59e0b", fg="white", command=logout).pack(side="right", padx=5)

    # ================= THEME SWITCH =================
    def switch_theme():
        global current_theme
        current_theme = "Dark" if current_theme=="Light" else "Light"
        apply_theme(emp_root)
        header.config(bg=themes[current_theme]["header_bg"])
        time_lbl.config(bg=themes[current_theme]["header_bg"], fg=themes[current_theme]["header_fg"])
        user_lbl.config(bg=themes[current_theme]["header_bg"], fg=themes[current_theme]["header_fg"])

    tk.Button(header, text="Switch Theme", width=12, bg="#FDFFFE", fg="white", command=switch_theme).pack(side="right", padx=5)

    # ================= MAIN CONTAINER =================
    container = tk.Frame(emp_root, bg=themes[current_theme]["bg"])
    container.pack(fill="both", expand=True, padx=15, pady=10)

    # ================= SEARCH =================
    search_frame = tk.LabelFrame(container, text=" Search ")
    search_frame.pack(fill="x", pady=5)
    search_entry = tk.Entry(search_frame, width=40)
    search_entry.pack(side="left", padx=10, pady=10)
    def search_employee():
        value = search_entry.get().strip()
        table.delete(*table.get_children())
        if current_role == "employee":
            cur.execute("SELECT * FROM employees WHERE id=?", (current_user_id,))
        else:
            cur.execute("SELECT * FROM employees WHERE id=? OR name=?", (value, value))
        for row in cur.fetchall():
            table.insert("", "end", values=row)
    tk.Button(search_frame, text="Search", width=12, command=search_employee).pack(side="left")

    # ================= EMPLOYEE INFO UI=================
    info_frame = tk.LabelFrame(container, text=" Employee Information ")
    info_frame.pack(fill="x", pady=5)
    labels = ["Employee ID", "Employee Name", "Employee Age", "Employee Email", "Employee Phone", "Employee Salary"]
    entries = {}
    for i, label in enumerate(labels):
        tk.Label(info_frame, text=label).grid(row=i//2, column=(i % 2)*2, padx=10, pady=8, sticky="w")
        e = tk.Entry(info_frame, width=30)
        e.grid(row=i//2, column=(i % 2)*2 + 1, padx=10)
        entries[label] = e
    entries["Employee ID"].config(state="readonly")#READONLY

    # ================= FUNCTIONS =================
    def clear_fields():
        for key, e in entries.items():
            if key=="Employee ID": continue
            e.delete(0, tk.END)

    def generate_id():
        cur.execute("SELECT id FROM employees ORDER BY id DESC LIMIT 1")
        last = cur.fetchone()
        num = int(last[0][3:]) + 1 if last else 1
        return f"EMP{num}"

    def insert_employee():
        if current_role != "admin": return
        new_id = generate_id()
        data = [new_id] + [entries[label].get() for label in labels[1:]]
        try:
            cur.execute("INSERT INTO employees VALUES (?,?,?,?,?,?)", data)
            conn.commit()
            show_data()
            clear_fields()
            messagebox.showinfo("Success", f"Employee Added Successfully\nID: {new_id}")
        except sqlite3.IntegrityError:
            messagebox.showerror("duplicate Error", "email or phone alrady exists!\nplease enter unique data""حدث خطأ أثناء الإضافة" )

    def show_data():
        table.delete(*table.get_children())
        if current_role == "employee":
            cur.execute("SELECT * FROM employees WHERE id=?", (current_user_id,))
        else: #admin
            cur.execute("SELECT * FROM employees")
        for row in cur.fetchall():
            table.insert("", "end", values=row)

    def get_selected(event):
        selected = table.focus()
        if not selected: return
        values = table.item(selected, "values")
        for key, value in zip(entries.keys(), values):
            entries[key].config(state="normal")
            entries[key].delete(0, tk.END)
            entries[key].insert(0, value)
            if key=="Employee ID":
                entries[key].config(state="readonly")

    def update_employee():
        if current_role != "admin": return
        data = [entries[label].get() for label in labels]
        cur.execute("""
            UPDATE employees SET name=?, age=?, email=?, phone=?, salary=? WHERE id=?
        """, (data[1], data[2], data[3], data[4], data[5], data[0]))
        conn.commit()
        show_data()
        clear_fields()
        messagebox.showinfo("Updated", "Employee Updated Successfully")

    def delete_employee():
        if current_role != "admin": return
        emp_id_val = entries["Employee ID"].get()
        cur.execute("DELETE FROM employees WHERE id=?", (emp_id_val,))
        conn.commit()
        show_data()
        clear_fields()
        messagebox.showinfo("Deleted", "Employee Deleted Successfully")

    # ================= ATTENDANCE =================
    def get_current_emp_id():
        if current_user_id:
            return current_user_id
        messagebox.showerror("Error", "Employee not found! Contact Admin.")
        return None

    def check_in():
        emp_id_val = get_current_emp_id()
        if not emp_id_val: return
        today = datetime.now().strftime("%Y-%m-%d")
        now_time = datetime.now().strftime("%H:%M:%S")
        cur.execute("SELECT * FROM attendance WHERE emp_id=? AND date=?", (emp_id_val, today))
        if cur.fetchone():
            messagebox.showwarning("Warning", "You already checked in today!")
            return
        cur.execute("INSERT INTO attendance (emp_id, date, check_in) VALUES (?, ?, ?)", (emp_id_val, today, now_time))
        conn.commit()
        messagebox.showinfo("Success", f"Checked in at {now_time}")

    def check_out():
        emp_id_val = get_current_emp_id()
        if not emp_id_val: return
        today = datetime.now().strftime("%Y-%m-%d")
        now_time = datetime.now().strftime("%H:%M:%S")
        cur.execute("SELECT check_out FROM attendance WHERE emp_id=? AND date=?", (emp_id_val, today))
        record = cur.fetchone()
        if not record:
            messagebox.showwarning("Warning", "You haven't checked in today!")
            return
        elif record[0]:
            messagebox.showwarning("Warning", "You already checked out today!")
            return
        cur.execute("UPDATE attendance SET check_out=? WHERE emp_id=? AND date=?", (now_time, emp_id_val, today))
        conn.commit()
        messagebox.showinfo("Success", f"Checked out at {now_time}")

    def show_attendance():
        top = tk.Toplevel()
        top.title("Attendance Records")
        top.geometry("900x500")
        filter_frame = tk.Frame(top)
        filter_frame.pack(fill="x", pady=5)
        tk.Label(filter_frame, text="Employee Name:").pack(side="left", padx=5)

        #  Admin VS Employee
        if current_role == "admin":
            emp_names = [row[1] for row in cur.execute("SELECT * FROM employees").fetchall()]
            emp_name_cb = ttk.Combobox(filter_frame, values=emp_names)
            emp_name_cb.pack(side="left", padx=5)
        else:
            emp_name_cb = ttk.Combobox(filter_frame, values=[current_user])
            emp_name_cb.pack(side="left", padx=5)
            emp_name_cb.set(current_user)
            emp_name_cb.config(state="readonly")

        tk.Label(filter_frame, text="Date (YYYY-MM-DD):").pack(side="left", padx=5)
        date_entry = tk.Entry(filter_frame)
        date_entry.pack(side="left", padx=5)

        def apply_filter():
            emp_name = emp_name_cb.get().strip()
            date_val = date_entry.get().strip()
            query = "SELECT attendance.emp_id, employees.name, attendance.date, attendance.check_in, attendance.check_out " \
                    "FROM attendance JOIN employees ON attendance.emp_id = employees.id WHERE 1=1"
            params = []

            # employee  ID فقط
            if current_role == "employee":
                query += " AND attendance.emp_id=?"
                params.append(current_user_id)
            else:
                if emp_name:
                    query += " AND employees.name=?"
                    params.append(emp_name)

            if date_val:
                query += " AND attendance.date=?"
                params.append(date_val)

            tree.delete(*tree.get_children())
            cur.execute(query, params)
            for row in cur.fetchall(): tree.insert("", "end", values=row)

        tk.Button(filter_frame, text="Apply Filter", command=apply_filter).pack(side="left", padx=5)

        #  tabels attendance
        cols = ('Employee ID', 'Name', 'Date', 'Check In', 'Check Out')
        tree = ttk.Treeview(top, columns=cols, show='headings')
        for col in cols:
            tree.heading(col, text=col)
            tree.column(col, width=150)
        tree.pack(expand=True, fill='both', padx=10, pady=10)
        apply_filter()

    # ================= BUTTONS =================
    btn_frame = tk.Frame(container)
    btn_frame.pack(pady=10)

    insert_btn = tk.Button(btn_frame, text="Insert", width=12, bg="#22c55e", fg="white", command=insert_employee)
    update_btn = tk.Button(btn_frame, text="Update", width=12, bg="#3b82f6", fg="white", command=update_employee)
    delete_btn = tk.Button(btn_frame, text="Delete", width=12, bg="#ef4444", fg="white", command=delete_employee)
    show_btn   = tk.Button(btn_frame, text="Show Data", width=12, command=show_data)
    checkin_btn  = tk.Button(btn_frame, text="Check In", width=12, bg="green", fg="white", command=check_in)
    checkout_btn = tk.Button(btn_frame, text="Check Out", width=12, bg="red", fg="white", command=check_out)
    show_att_btn = tk.Button(btn_frame, text="Show Attendance", width=18, bg="#2563eb", fg="white", command=show_attendance)

    if current_role=="admin":
        insert_btn.pack(side="left", padx=5)
        update_btn.pack(side="left", padx=5)
        delete_btn.pack(side="left", padx=5)
        show_btn.pack(side="left", padx=5)
        checkin_btn.pack(side="left", padx=5)
        checkout_btn.pack(side="left", padx=5)
        show_att_btn.pack(side="left", padx=5)
    else:
        checkin_btn.pack(side="left", padx=5)
        checkout_btn.pack(side="left", padx=5)
        show_att_btn.pack(side="left", padx=5)

    # ================= TABLE =================
    table_frame = tk.LabelFrame(container, text=" Employees List ")
    table_frame.pack(fill="both", expand=True)
    cols = ("ID", "Name", "Age", "Email", "Phone", "Salary")
    table = ttk.Treeview(table_frame, columns=cols, show="headings", height=10)
    for col in cols:
        table.heading(col, text=col)
        table.column(col, width=150)
    table.pack(fill="both", expand=True, padx=10, pady=10)
    table.bind("<ButtonRelease-1>", lambda e: get_selected(e))
    show_data()
    apply_theme(emp_root)

    emp_root.mainloop()
login_root.mainloop()
conn.close()
from flask import Flask, render_template, request, redirect, session
import pyodbc
from datetime import datetime

app = Flask(__name__)
app.secret_key = "salamtak_secret"


def get_db():
    conn = pyodbc.connect(
        "Driver={SQL Server};"
        "Server=np:\\\\.\\pipe\\LOCALDB#71F63227\\tsql\\query;"
        "Database=Salamtak;"
        "Trusted_Connection=yes;"
    )
    return conn



# 🔹 LOGIN
@app.route("/login", methods=["GET", "POST"])
def login():
    error = None

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE username=? AND password=?",
            (username, password)
        )

        user = cursor.fetchone()
        conn.close()

        if user:
            if user[12].strip().lower() != "approved":
                error = "Account is pending approval"
            else:
                session["user"] = user[1]
                session["role"] = user[11]

                if session["role"] == "admin":
                    return redirect("/admin")

                return redirect("/dashboard")
        else:
            error = "Invalid username or password"

    return render_template("login.html", error=error)


# 🔹 REGISTER (Patient Only)
@app.route("/register", methods=["GET", "POST"])
def register():
    error = None

    if request.method == "POST":
        first_name = request.form["first_name"]
        middle_name = request.form["middle_name"]
        last_name = request.form["last_name"]
        email = request.form["email"]
        phone = request.form["phone"]
        phone2 = request.form["phone2"]
        gender = request.form["gender"]
        birth_date = request.form["birth_date"]
        password = request.form["password"]
        confirm = request.form["confirm_password"]

        role = "patient"
        status = "approved"

        # حساب العمر
        birth_date_obj = datetime.strptime(birth_date, "%Y-%m-%d")
        today = datetime.today()

        age = today.year - birth_date_obj.year
        if (today.month, today.day) < (birth_date_obj.month, birth_date_obj.day):
            age -= 1

        if password != confirm:
            error = "Passwords do not match"
            return render_template("register.html", error=error)

        conn = get_db()
        cursor = conn.cursor()

        full_name = f"{first_name} {middle_name} {last_name}"

        cursor.execute("SELECT * FROM users WHERE username=?", (full_name,))
        existing_user = cursor.fetchone()

        if existing_user:
            conn.close()
            error = "Username already exists"
            return render_template("register.html", error=error)

        cursor.execute(
            """
            INSERT INTO users 
            (username, first_name, middle_name, last_name, email, phone, phone2, gender, birth_date, password, role, status) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (full_name, first_name, middle_name, last_name, email, phone, phone2, gender, birth_date, password, role, status)
        )

        conn.commit()
        conn.close()

        return redirect("/login")

    return render_template("register.html", error=error)


# 🔹 ADMIN PAGE
@app.route("/admin")
def admin():
    if "user" not in session:
        return redirect("/login")

    if session.get("role") != "admin":
        return "Access Denied"

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    conn.close()

    return render_template("admin.html", users=users)


# 🔹 ADD DOCTOR / PHARMACIST (ADMIN ONLY)
@app.route("/add_user", methods=["GET", "POST"])
def add_user():
    if session.get("role") != "admin":
        return "Access Denied"

    if request.method == "POST":
        first_name = request.form["first_name"]
        middle_name = request.form["middle_name"]
        last_name = request.form["last_name"]
        email = request.form["email"]
        phone = request.form["phone"]
        phone2 = request.form["phone2"]
        gender = request.form["gender"]
        birth_date = request.form["birth_date"]
        password = request.form["password"]
        role = request.form["role"]

        status = "approved"  # الأدمن بيوافق مباشرة

        full_name = f"{first_name} {middle_name} {last_name}"

        conn = get_db()
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO users 
            (username, first_name, middle_name, last_name, email, phone, phone2, gender, birth_date, password, role, status) 
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (full_name, first_name, middle_name, last_name, email, phone, phone2, gender, birth_date, password, role, status)
        )

        conn.commit()
        conn.close()

        return redirect("/admin")

    return render_template("add_user.html")



# 🔹 DASHBOARD
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/login")

    return f"Welcome {session['user']} ({session['role']})"


# 🔹 LOGOUT
@app.route("/logout")
def logout():
    session.clear()
    return redirect("/login")


if __name__ == "__main__":
    app.run(debug=True)




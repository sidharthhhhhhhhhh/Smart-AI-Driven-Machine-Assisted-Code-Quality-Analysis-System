from flask import Flask, render_template, request, redirect, session
import subprocess

app = Flask(__name__)
app.secret_key = "secret123"

users = {}

# ---------- ERROR CHECK ----------
def check_errors(code):
    try:
        with open("temp.py", "w") as f:
            f.write(code)

        result = subprocess.run(
            ["python", "-m", "pylint", "temp.py"],
            capture_output=True,
            text=True
        )

        output = result.stdout.strip()

        if not output or "rated at 10.00/10" in output:
            return "✅ No errors found"

        return output

    except Exception as e:
        return f"Error checking code: {str(e)}"


# ---------- FIX CODE (PROPER VERSION) ----------
def fix_code(code, errors):
    try:
        lines = code.split("\n")
        fixed_lines = []

        for line in lines:
            stripped = line.strip()

            # Fix missing colon correctly
            if (
                stripped.startswith(("for ", "if ", "while ", "def "))
                and not stripped.endswith(":")
            ):
                line = line.rstrip() + ":"   # attach colon properly

            fixed_lines.append(line)

        fixed = "\n".join(fixed_lines)

        # Fix missing closing bracket
        if fixed.count("(") > fixed.count(")"):
            fixed += ")"

        return fixed

    except Exception as e:
        return f"Fix error: {str(e)}"


# ---------- DASHBOARD ----------
@app.route("/", methods=["GET", "POST"])
def dashboard():
    if "user" not in session:
        return redirect("/login")

    errors = ""
    fixed_code = ""
    code_input = ""

    if request.method == "POST":
        code_input = request.form.get("code", "")

        errors = check_errors(code_input)

        if "No errors" in errors:
            fixed_code = "✅ Code is already correct."
        else:
            fixed_code = fix_code(code_input, errors)

    return render_template(
        "dashboard.html",
        errors=errors,
        fixed_code=fixed_code,
        code_input=code_input
    )


# ---------- LOGIN ----------
@app.route("/login", methods=["GET", "POST"])
def login():
    message = ""

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username in users and users[username] == password:
            session["user"] = username
            return redirect("/")
        else:
            message = "❌ Invalid credentials"

    return render_template("login.html", message=message)


# ---------- REGISTER ----------
@app.route("/register", methods=["GET", "POST"])
def register():
    message = ""

    if request.method == "POST":
        username = request.form.get("username")
        password = request.form.get("password")

        if username in users:
            message = "⚠️ User already exists"
        else:
            users[username] = password
            return redirect("/login")

    return render_template("register.html", message=message)


# ---------- LOGOUT ----------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


# ---------- RUN ----------
if __name__ == "__main__":
    app.run(debug=True)
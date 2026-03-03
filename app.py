from flask import Flask, render_template, request, redirect, session
import pandas as pd

app = Flask(__name__)
app.secret_key = "secretkey123"

EXCEL_FILE = "Updated_Student_Performance_Data.xlsx"


# ---------------- LOGIN PAGE ----------------
@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        name = request.form.get("name")

        data = pd.read_excel(EXCEL_FILE, engine="openpyxl")

        student = data[
            data["Student_Name"].astype(str).str.lower() == name.lower()
        ]

        if not student.empty:
            session["user"] = name
            return redirect("/dashboard")
        else:
            return render_template("login.html", error="Student not found!")

    return render_template("login.html")


# ---------------- DASHBOARD ----------------
@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect("/")

    data = pd.read_excel(EXCEL_FILE, engine="openpyxl")

    total_students = len(data)
    avg_percentage = round(data["Percentage"].mean(), 2)

    class_counts = data["Class"].value_counts().to_dict()
    performance_counts = data["Performance_Category"].value_counts().to_dict()

    return render_template(
        "home.html",
        total=total_students,
        average=avg_percentage,
        classes=class_counts,
        performance=performance_counts
    )


# ---------------- STUDENTS PAGE ----------------
@app.route("/students", methods=["GET", "POST"])
def students():
    if "user" not in session:
        return redirect("/")

    data = pd.read_excel(EXCEL_FILE, engine="openpyxl")

    search_query = ""

    if request.method == "POST":
        search_query = request.form.get("search")
        if search_query:
            data = data[
                data["Student_Name"].str.contains(
                    search_query, case=False, na=False
                )
            ]

    table = data.to_html(
        classes="table table-striped table-bordered",
        index=False
    )

    return render_template(
        "students.html",
        table=table,
        search=search_query
    )


# ---------------- PERFORMANCE SUMMARY ----------------
@app.route("/performance")
def performance():
    if "user" not in session:
        return redirect("/")

    data = pd.read_excel(EXCEL_FILE, engine="openpyxl")
    perf_counts = data["Performance_Category"].value_counts().to_dict()

    return render_template(
        "performance.html",
        performance=perf_counts
    )


# ---------------- PERFORMANCE DETAIL (WITH SEARCH FIX) ----------------
@app.route("/performance/<category>", methods=["GET", "POST"])
def performance_detail(category):
    if "user" not in session:
        return redirect("/")

    data = pd.read_excel(EXCEL_FILE, engine="openpyxl")

    filtered = data[data["Performance_Category"] == category]

    search_query = ""

    if request.method == "POST":
        search_query = request.form.get("search")
        if search_query:
            filtered = filtered[
                filtered["Student_Name"].str.contains(
                    search_query, case=False, na=False
                )
            ]

    table = filtered.to_html(
        classes="table table-striped table-bordered",
        index=False
    )

    return render_template(
        "students.html",
        table=table,
        search=search_query
    )


# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
from flask import Flask, render_template, request, redirect, url_for, session
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.tree import DecisionTreeClassifier

app = Flask(__name__)
app.secret_key = "studentanalytics"

# Load dataset
data = pd.read_excel("Updated_Student_Performance_Data1.xlsx", engine="openpyxl")

# Calculate total marks
data["Total"] = data["Math"] + data["Programming"] + data["Communication"]

# Performance category
def performance(total):
    if total >= 240:
        return "High Performer"
    elif total >= 180:
        return "Average Performer"
    else:
        return "Low Performer"

data["Performance"] = data["Total"].apply(performance)

# ---------------- MACHINE LEARNING MODEL ----------------

X = data[["Math", "Programming", "Communication"]]
y = data["Performance"]

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

model = DecisionTreeClassifier()
model.fit(X_train, y_train)

# ---------------- HOME ----------------
@app.route("/")
def home():
    return render_template("index.html")

# ---------------- LOGIN ----------------
@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        if username == "admin" and password == "1234":
            session["admin"] = True
            return redirect(url_for("admin"))

    return render_template("login.html")

# ---------------- ADMIN ----------------
@app.route("/admin")
def admin():

    if "admin" not in session:
        return redirect(url_for("login"))

    return render_template("admin.html")

# ---------------- VIEW STUDENTS ----------------
@app.route("/students")
def students():

    students = data.to_dict(orient="records")

    return render_template("students.html", students=students)

# ---------------- TOP STUDENTS ----------------
@app.route("/topstudents")
def topstudents():

    top = data.sort_values(by="Total", ascending=False).head(5)

    students = top.to_dict(orient="records")

    return render_template("topstudents.html", students=students)

# ---------------- WEAK STUDENTS ----------------
@app.route("/weakstudents")
def weakstudents():

    weak = data.sort_values(by="Total").head(5)

    students = weak.to_dict(orient="records")

    return render_template("weakstudents.html", students=students)

# ---------------- PREDICTION ----------------
@app.route("/prediction", methods=["GET", "POST"])
def prediction():

    career = None
    suggestions = []
    skill = None
    performance_result = None

    if request.method == "POST":

        math = int(request.form["math"])
        prog = int(request.form["programming"])
        comm = int(request.form["communication"])
        interest = request.form["interest"]

        # ML prediction
        prediction = model.predict([[math, prog, comm]])
        performance_result = prediction[0]

        # Skill level
        avg = (math + prog + comm) / 3

        if avg >= 80:
            skill = "Excellent Skill Level"
        elif avg >= 60:
            skill = "Moderate Skill Level"
        else:
            skill = "Needs Skill Improvement"

        # Career recommendation
        if interest == "Not Sure":

            career = "Interest Not Clear Yet"

            suggestions.append("Explore different fields like AI, Software, Electronics and Management.")
            suggestions.append("Participate in workshops and technical events.")
            suggestions.append("Try small projects in different domains.")
            suggestions.append("Discuss with teachers or mentors for career guidance.")

        elif interest == "AI" and prog >= 75 and math >= 75:

            career = "Recommended Career: Data Science / Artificial Intelligence"

        elif interest == "Software" and prog >= 70:

            career = "Recommended Career: Software Development"

        elif interest == "Electronics" and math >= 70:

            career = "Recommended Career: Electronics / Embedded Systems"

        elif interest == "Management" and comm >= 70:

            career = "Recommended Career: Management / Business"

        else:

            career = "Career path not clear yet. Improve skills and explore more."

        # Subject improvement suggestions
        if math < 60:
            suggestions.append("Improve mathematical problem solving and logical thinking.")

        if prog < 60:
            suggestions.append("Practice programming through coding exercises and projects.")

        if comm < 60:
            suggestions.append("Improve communication skills through presentations and discussions.")

        if math >= 60 and prog >= 60 and comm >= 60:
            suggestions.append("Good performance. Continue developing advanced skills.")

    return render_template(
        "prediction.html",
        career=career,
        suggestions=suggestions,
        skill=skill,
        performance_result=performance_result
    )

# ---------------- LOGOUT ----------------
@app.route("/logout")
def logout():

    session.pop("admin", None)

    return redirect(url_for("home"))

# ---------------- RUN APP ----------------
if __name__ == "__main__":
    app.run(debug=True)
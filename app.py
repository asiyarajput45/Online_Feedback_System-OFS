from flask import Flask, render_template, request, redirect, url_for, flash, session
import csv
import os

app = Flask(__name__)
app.secret_key = "feedback_secret_key"

# Mock user database (in a real system, this would be a DB)
users = {
    "student1": {"password": "1234", "role": "student", "name": "Ali Ahmed"},
    "teacher1": {"password": "1234", "role": "teacher", "name": "Dr. Ayesha"},
    "admin1": {"password": "1234", "role": "admin", "name": "System Admin"}
}

# File path for feedback storage
DATA_FILE = os.path.join("data", "feedback.csv")

@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = users.get(username)
        if user and user["password"] == password:
            session["username"] = username
            session["role"] = user["role"]
            flash(f"Welcome, {user['name']}!", "success")

            if user["role"] == "student":
                return redirect(url_for("student_feedback"))
            elif user["role"] == "teacher":
                return redirect(url_for("teacher_dashboard"))
            else:
                return redirect(url_for("admin_dashboard"))
        else:
            flash("Invalid credentials. Please try again.", "error")

    return render_template("login.html")


@app.route("/feedback", methods=["GET", "POST"])
def student_feedback():
    if "role" not in session or session["role"] != "student":
        return redirect(url_for("login"))

    courses = ["Software Engineering", "Data Structures", "Database Systems", "Web Technologies"]

    if request.method == "POST":
        student_name = users[session["username"]]["name"]
        course = request.form["course"]
        rating = request.form["rating"]
        comment = request.form["comment"]

        with open(DATA_FILE, "a", newline="") as file:
            writer = csv.writer(file)
            writer.writerow([student_name, course, rating, comment])

        flash("Thank you for your feedback!", "success")
        return redirect(url_for("student_feedback"))

    return render_template("student_feedback.html", courses=courses)


@app.route("/teacher")
def teacher_dashboard():
    if "role" not in session or session["role"] != "teacher":
        return redirect(url_for("login"))

    feedbacks = []
    try:
        with open(DATA_FILE, "r") as file:
            reader = csv.reader(file)
            for row in reader:
                feedbacks.append(row)
    except FileNotFoundError:
        flash("No feedback available yet.", "info")

    return render_template("teacher_dashboard.html", feedbacks=feedbacks)


@app.route("/admin")
def admin_dashboard():
    if "role" not in session or session["role"] != "admin":
        return redirect(url_for("login"))

    feedbacks = []
    try:
        with open(DATA_FILE, "r") as file:
            reader = csv.reader(file)
            for row in reader:
                feedbacks.append(row)
    except FileNotFoundError:
        pass

    total_feedbacks = len(feedbacks)
    avg_rating = round(sum([int(f[2]) for f in feedbacks]) / total_feedbacks, 2) if total_feedbacks > 0 else 0

    return render_template("admin_dashboard.html", feedbacks=feedbacks, total=total_feedbacks, avg=avg_rating)


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("login"))


if __name__ == "__main__":
    if not os.path.exists("data"):
        os.mkdir("data")
    app.run(debug=True)

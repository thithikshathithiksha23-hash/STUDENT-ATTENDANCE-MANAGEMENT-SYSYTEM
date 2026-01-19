from flask import Flask, render_template, request, redirect, url_for, session
from pymongo import MongoClient
from bson.objectid import ObjectId

app = Flask(__name__)
app.secret_key = "student_secret_key"

#MongoDB connection (LOCAL)#
client = MongoClient("mongodb://localhost:27017/")
db = client.student_db
users = db.users
students = db.students

@app.route("/")
def home():
    if "user" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form["username"]
        password = request.form["password"]

        user = users.find_one({
            "username": username,
            "password": password
        })

        if user:
            session["user"] = username
            return redirect(url_for("dashboard"))
        else:
            return "Invalid username or password"

    return render_template("login.html")

@app.route("/dashboard")
def dashboard():
    if "user" not in session:
        return redirect(url_for("login"))
    return render_template("dashboard.html")

@app.route("/add-student", methods=["GET", "POST"])
def add_student():
    if "user" not in session:
        return redirect(url_for("login"))

    if request.method == "POST":
        student = {
            "name": request.form["name"],
            "roll": request.form["roll"],
            "department": request.form["department"],
            "year": request.form["year"],
            
        }
        students.insert_one(student)
        return redirect(url_for("dashboard"))

    return render_template("add_student.html")



@app.route("/students")
def view_students():
    if "user" not in session:
        return redirect(url_for("login"))

    all_students = list(students.find())
    return render_template("view_students.html", students=all_students)



@app.route("/delete/<id>")
def delete_student(id):
    if "user" not in session:
        return redirect(url_for("login"))

    students.delete_one({"_id": ObjectId(id)})
    return redirect(url_for("view_students"))

@app.route("/edit/<id>", methods=["GET", "POST"])
def edit_student(id):
    if "user" not in session:
        return redirect(url_for("login"))

    student = students.find_one({"_id": ObjectId(id)})

    if request.method == "POST":
        updated_data = {
            "name": request.form["name"],
            "roll": request.form["roll"],
            "department": request.form["department"],
            "year": request.form["year"]
            
        }

        students.update_one(
            {"_id": ObjectId(id)},
            {"$set": updated_data}
        )
        return redirect(url_for("view_students"))

    return render_template("edit_student.html", student=student)
@app.route("/attendance/<id>/<status>")
def update_attendance(id, status):
    if "user" not in session:
        return redirect(url_for("login"))

    students.update_one(
        {"_id": ObjectId(id)},
        {"$set": {"attendance": status}}
    )

    return redirect(url_for("view_students"))






@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

if __name__ == "__main__":
    app.run(debug=True)
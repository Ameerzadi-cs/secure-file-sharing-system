from flask import Flask, render_template, request, redirect, session, send_from_directory
from werkzeug.utils import secure_filename
from models import db, User, File
from config import Config
import os

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = "secretkey123"

UPLOAD_FOLDER = "uploads"
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        user = User(
            username=request.form["username"],
            email=request.form["email"],
            password=request.form["password"]
        )

        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(
            email=email,
            password=password
        ).first()

        if user:
            session["username"] = user.username
            return redirect("/dashboard")

        return "Invalid login"

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():

    if "username" not in session:
        return redirect("/login")

    files = File.query.filter_by(
        username=session["username"]
    ).all()

    return render_template(
        "dashboard.html",
        username=session["username"],
        files=files
    )


@app.route("/upload", methods=["POST"])
def upload():

    if "username" not in session:
        return redirect("/login")

    if "file" not in request.files:
        return redirect("/dashboard")

    file = request.files["file"]

    if file.filename == "":
        return redirect("/dashboard")

    filename = secure_filename(file.filename)

    filepath = os.path.join(
        app.config["UPLOAD_FOLDER"],
        filename
    )

    file.save(filepath)

    new_file = File(
        filename=filename,
        filepath=filepath,
        username=session["username"]
    )

    db.session.add(new_file)
    db.session.commit()

    return redirect("/dashboard")


@app.route("/download/<filename>")
def download(filename):

    if "username" not in session:
        return redirect("/login")

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename,
        as_attachment=True
    )


@app.route("/logout")
def logout():
    session.clear()
    return redirect("/")


@app.route("/users")
def users():

    users = User.query.all()

    output = "<h2>Registered Users</h2><hr>"

    for user in users:
        output += f"""
        Username: {user.username}<br>
        Email: {user.email}<br>
        Password: {user.password}<br><hr>
        """

    return output


if __name__ == "__main__":
    app.run(debug=True)
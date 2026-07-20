from flask import Blueprint, render_template, request, redirect, url_for, flash
from werkzeug.security import generate_password_hash
from flask_login import login_user
from werkzeug.security import check_password_hash
from flask_login import login_user, logout_user, login_required
from database.db import db
from models.user import User


auth = Blueprint("auth", __name__)


@auth.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("Email already exists")
            return redirect(url_for("auth.register"))

        hashed_password = generate_password_hash(password)

        user = User(
            name=name,
            email=email,
            password=hashed_password,
            role="user"
        )

        db.session.add(user)
        db.session.commit()

        flash("Registration Successful")

        return redirect(url_for("auth.login"))

    return render_template("register.html")


@auth.route("/staff/register", methods=["GET", "POST"])
def staff_register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        existing = User.query.filter_by(email=email).first()

        if existing:
            flash("Email already registered.")
            return redirect(url_for("auth.staff_register"))

        staff = User(
            name=name,
            email=email,
            password=password,
            role="staff",
            approved=False
        )

        db.session.add(staff)
        db.session.commit()

        flash("Registration successful. Wait for admin approval.")

        return redirect(url_for("auth.login"))

    return render_template("staff/register.html")


@auth.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user is None:
            flash("Invalid Email")
            return redirect(url_for("auth.login"))

        if not check_password_hash(user.password, password):
            flash("Incorrect Password")
            return redirect(url_for("auth.login"))

        if user.blacklisted:
            flash("Your account has been blocked.")
            return redirect(url_for("auth.login"))

        if user.role == "staff" and not user.approved:
            flash("Waiting for admin approval.")
            return redirect(url_for("auth.login"))

        login_user(user)

        if user.role == "admin":
            return redirect(url_for("admin.admin_dashboard"))

        elif user.role == "staff":
            return redirect(url_for("staff.dashboard"))

        return redirect("/dashboard")

    return render_template("login.html")


@auth.route("/logout")
@login_required
def logout():
    logout_user()
    flash("Logged out successfully.")
    return redirect(url_for("auth.login"))
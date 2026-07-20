import os
from datetime import date

from flask import Flask, render_template, request, redirect, url_for, flash, abort
from flask_login import LoginManager, login_required, current_user
from werkzeug.security import generate_password_hash

from config import Config
from database.db import db
from models import User, Staff, Trek, Booking
from routes.auth import auth
from routes.admin import admin_bp
from routes.staff import staff_bp


app = Flask(__name__)
app.config.from_object(Config)

os.makedirs(os.path.join(os.path.dirname(os.path.abspath(__file__)), "instance"), exist_ok=True)

db.init_app(app)

app.register_blueprint(auth)
app.register_blueprint(admin_bp)
app.register_blueprint(staff_bp)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = "auth.login"
login_manager.login_message = "Please sign in to continue."
login_manager.login_message_category = "info"


@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))


with app.app_context():

    db.create_all()

    admin = User.query.filter_by(email="admin@trekmate.com").first()

    if not admin:

        admin = User(
            name="Administrator",
            email="admin@trekmate.com",
            password=generate_password_hash("admin123"),
            role="admin"
        )

        db.session.add(admin)
        db.session.commit()


@app.route("/")
def home():
    featured_treks = Trek.query.filter_by(status="Open").order_by(Trek.id.desc()).limit(3).all()
    return render_template("home.html", featured_treks=featured_treks)


@app.route("/dashboard")
@login_required
def dashboard():

    if current_user.role != "user":
        abort(403)

    query = Trek.query.filter_by(status="Open")

    keyword = request.args.get("q", "").strip()
    difficulty = request.args.get("difficulty", "").strip()
    max_price = request.args.get("max_price", "").strip()

    if keyword:
        like_pattern = f"%{keyword}%"
        query = query.filter(
            db.or_(
                Trek.trek_name.ilike(like_pattern),
                Trek.location.ilike(like_pattern),
            )
        )

    if difficulty:
        query = query.filter_by(difficulty=difficulty)

    if max_price:
        try:
            query = query.filter(Trek.price <= float(max_price))
        except ValueError:
            pass

    treks = query.order_by(Trek.id.desc()).all()

    booked_trek_ids = {
        b.trek_id for b in Booking.query.filter_by(user_id=current_user.id).all()
    }

    return render_template(
        "user/dashboard.html",
        treks=treks,
        booked_trek_ids=booked_trek_ids,
        keyword=keyword,
        difficulty=difficulty,
        max_price=max_price,
    )


@app.route("/trek/<int:trek_id>")
@login_required
def trek_detail(trek_id):

    if current_user.role != "user":
        abort(403)

    trek = Trek.query.get_or_404(trek_id)

    already_booked = Booking.query.filter_by(
        user_id=current_user.id, trek_id=trek.id
    ).first() is not None

    return render_template(
        "user/trek_detail.html",
        trek=trek,
        already_booked=already_booked,
    )


@app.route("/book/<int:trek_id>")
@login_required
def book_trek(trek_id):

    if current_user.role != "user":
        abort(403)

    trek = Trek.query.get_or_404(trek_id)

    if trek.slots <= 0:
        flash("Sorry, this trek is fully booked. No slots available.", "danger")
        return redirect(url_for("dashboard"))

    existing_booking = Booking.query.filter_by(
        user_id=current_user.id,
        trek_id=trek.id
    ).first()

    if existing_booking:
        flash("You have already booked this trek!", "warning")
        return redirect(url_for("dashboard"))

    booking = Booking(
        user_id=current_user.id,
        trek_id=trek.id
    )

    trek.slots -= 1

    db.session.add(booking)
    db.session.commit()

    flash(f"Trek booked successfully! We can't wait to see you on {trek.trek_name}.", "success")

    return redirect(url_for("my_bookings"))


@app.route("/my-bookings")
@login_required
def my_bookings():

    if current_user.role != "user":
        abort(403)

    bookings = Booking.query.filter_by(
        user_id=current_user.id
    ).order_by(Booking.booking_date.desc()).all()

    return render_template(
        "user/my_bookings.html",
        bookings=bookings,
        today=date.today(),
    )


@app.route("/cancel-booking/<int:booking_id>")
@login_required
def cancel_booking(booking_id):

    booking = Booking.query.get_or_404(booking_id)

    if booking.user_id != current_user.id:
        abort(403)

    booking.trek.slots += 1

    db.session.delete(booking)

    db.session.commit()

    flash("Booking cancelled successfully!", "success")

    return redirect(url_for("my_bookings"))


@app.route("/profile", methods=["GET", "POST"])
@login_required
def profile():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        phone = request.form.get("phone", "").strip()
        new_password = request.form.get("new_password", "").strip()

        if name:
            current_user.name = name

        current_user.phone = phone or None

        if new_password:
            current_user.password = generate_password_hash(new_password)
            flash("Profile and password updated successfully!", "success")
        else:
            flash("Profile updated successfully!", "success")

        db.session.commit()

        return redirect(url_for("profile"))

    booking_count = Booking.query.filter_by(user_id=current_user.id).count()

    return render_template("profile.html", booking_count=booking_count)


@app.errorhandler(404)
def not_found(_error):
    return render_template("errors/404.html"), 404


@app.errorhandler(403)
def forbidden(_error):
    return render_template("errors/403.html"), 403


if __name__ == "__main__":
    app.run(debug=True)
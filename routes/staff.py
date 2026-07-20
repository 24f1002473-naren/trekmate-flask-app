from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from database.db import db
from models import Trek, Booking

staff_bp = Blueprint("staff", __name__)

@staff_bp.route("/staff/dashboard")
@login_required
def dashboard():

    if current_user.role != "staff":
        abort(403)

    assigned_treks = Trek.query.filter_by(
        staff_id=current_user.id
    ).all()

    return render_template(
        "staff/dashboard.html",
        treks=assigned_treks
    )


@staff_bp.route("/staff/update-status/<int:trek_id>", methods=["GET", "POST"])
@login_required
def update_status(trek_id):

    if current_user.role != "staff":
        abort(403)

    trek = Trek.query.get_or_404(trek_id)

    if trek.staff_id != current_user.id:
        abort(403)

    if request.method == "POST":

        trek.status = request.form["status"]

        new_slots = request.form.get("slots", "").strip()
        if new_slots:
            try:
                slots_value = int(new_slots)
                if slots_value >= 0:
                    trek.slots = slots_value
            except ValueError:
                pass

        db.session.commit()

        flash("Trek status updated successfully!", "success")

        return redirect(url_for("staff.dashboard"))

    return render_template(
        "staff/update_status.html",
        trek=trek
    )


@staff_bp.route("/staff/trek/<int:trek_id>/participants")
@login_required
def trek_participants(trek_id):

    if current_user.role != "staff":
        abort(403)

    trek = Trek.query.get_or_404(trek_id)

    if trek.staff_id != current_user.id:
        abort(403)

    bookings = Booking.query.filter_by(
        trek_id=trek.id
    ).order_by(Booking.booking_date.desc()).all()

    return render_template(
        "staff/trek_participants.html",
        trek=trek,
        bookings=bookings,
    )
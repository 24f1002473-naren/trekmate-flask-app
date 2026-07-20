from datetime import datetime

from flask import Blueprint, render_template, request, redirect, url_for, flash, abort
from flask_login import login_required, current_user

from database.db import db
from models import User, Trek, Booking

admin_bp = Blueprint("admin", __name__)


def _admin_only():
    return current_user.role == "admin"


@admin_bp.route("/admin")
@login_required
def admin_dashboard():

    if not _admin_only():
        abort(403)

    stats = {
        "treks": Trek.query.count(),
        "users": User.query.filter_by(role="user").count(),
        "staff": User.query.filter_by(role="staff", approved=True).count(),
        "bookings": Booking.query.count(),
        "pending_staff": User.query.filter_by(role="staff", approved=False).count(),
    }

    difficulty_counts = {
        "Easy": Trek.query.filter_by(difficulty="Easy").count(),
        "Moderate": Trek.query.filter_by(difficulty="Moderate").count(),
        "Hard": Trek.query.filter_by(difficulty="Hard").count(),
    }

    status_counts = {
        "Open": Trek.query.filter_by(status="Open").count(),
        "Closed": Trek.query.filter_by(status="Closed").count(),
        "Ongoing": Trek.query.filter_by(status="Ongoing").count(),
        "Completed": Trek.query.filter_by(status="Completed").count(),
    }

    recent_bookings = Booking.query.order_by(Booking.booking_date.desc()).limit(5).all()

    return render_template(
        "admin/dashboard.html",
        stats=stats,
        admin=current_user,
        difficulty_counts=difficulty_counts,
        status_counts=status_counts,
        recent_bookings=recent_bookings,
    )


@admin_bp.route("/admin/create-trek", methods=["GET", "POST"])
@login_required
def create_trek():

    if not _admin_only():
        abort(403)

    if request.method == "POST":

        slots = int(request.form["slots"])

        trek = Trek(
            trek_name=request.form["trek_name"],
            location=request.form["location"],
            difficulty=request.form["difficulty"],
            duration=int(request.form["duration"]),
            slots=slots,
            total_slots=slots,
            price=float(request.form.get("price") or 0),
            description=request.form.get("description", "").strip() or None,
            start_date=datetime.strptime(
                request.form["start_date"], "%Y-%m-%d"
            ).date() if request.form.get("start_date") else None,
            end_date=datetime.strptime(
                request.form["end_date"], "%Y-%m-%d"
            ).date() if request.form.get("end_date") else None,
        )

        db.session.add(trek)
        db.session.commit()

        flash("Trek created successfully!", "success")

        return redirect(url_for("admin.view_treks"))

    return render_template("admin/create_trek.html")


@admin_bp.route("/admin/treks")
@login_required
def view_treks():

    if not _admin_only():
        abort(403)

    keyword = request.args.get("q", "").strip()

    query = Trek.query

    if keyword:
        like_pattern = f"%{keyword}%"
        if keyword.isdigit():
            query = query.filter(
                db.or_(
                    Trek.id == int(keyword),
                    Trek.trek_name.ilike(like_pattern),
                    Trek.location.ilike(like_pattern),
                )
            )
        else:
            query = query.filter(
                db.or_(
                    Trek.trek_name.ilike(like_pattern),
                    Trek.location.ilike(like_pattern),
                )
            )

    treks = query.order_by(Trek.id.desc()).all()

    return render_template(
        "admin/view_treks.html",
        treks=treks,
        keyword=keyword,
    )


@admin_bp.route("/admin/edit-trek/<int:trek_id>", methods=["GET", "POST"])
@login_required
def edit_trek(trek_id):

    if not _admin_only():
        abort(403)

    trek = Trek.query.get_or_404(trek_id)

    if request.method == "POST":

        trek.trek_name = request.form["trek_name"]
        trek.location = request.form["location"]
        trek.difficulty = request.form["difficulty"]
        trek.duration = int(request.form["duration"])
        trek.slots = int(request.form["slots"])
        trek.status = request.form["status"]
        trek.price = float(request.form.get("price") or 0)
        trek.description = request.form.get("description", "").strip() or None

        db.session.commit()

        flash("Trek updated successfully!", "success")

        return redirect(url_for("admin.view_treks"))

    return render_template(
        "admin/edit_trek.html",
        trek=trek
    )


@admin_bp.route("/admin/delete-trek/<int:trek_id>")
@login_required
def delete_trek(trek_id):

    if not _admin_only():
        abort(403)

    trek = Trek.query.get_or_404(trek_id)

    db.session.delete(trek)
    db.session.commit()

    flash("Trek deleted successfully!", "success")

    return redirect(url_for("admin.view_treks"))


@admin_bp.route("/admin/pending-staff")
@login_required
def pending_staff():

    if not _admin_only():
        abort(403)

    staff_members = User.query.filter_by(
        role="staff",
        approved=False
    ).all()

    return render_template(
        "admin/pending_staff.html",
        staff_members=staff_members
    )


@admin_bp.route("/admin/approve-staff/<int:staff_id>")
@login_required
def approve_staff(staff_id):

    if not _admin_only():
        abort(403)

    staff = User.query.get_or_404(staff_id)

    staff.approved = True

    db.session.commit()

    flash("Staff approved successfully!", "success")

    return redirect(url_for("admin.pending_staff"))


@admin_bp.route("/admin/staff")
@login_required
def manage_staff():

    if not _admin_only():
        abort(403)

    keyword = request.args.get("q", "").strip()

    query = User.query.filter_by(role="staff")

    if keyword:
        like_pattern = f"%{keyword}%"
        if keyword.isdigit():
            query = query.filter(
                db.or_(
                    User.id == int(keyword),
                    User.name.ilike(like_pattern),
                    User.email.ilike(like_pattern),
                )
            )
        else:
            query = query.filter(
                db.or_(
                    User.name.ilike(like_pattern),
                    User.email.ilike(like_pattern),
                )
            )

    staff_members = query.order_by(User.id.desc()).all()

    return render_template(
        "admin/manage_staff.html",
        staff_members=staff_members,
        keyword=keyword,
    )


@admin_bp.route("/admin/staff/<int:staff_id>/toggle-blacklist")
@login_required
def toggle_blacklist_staff(staff_id):

    if not _admin_only():
        abort(403)

    staff = User.query.get_or_404(staff_id)
    staff.blacklisted = not staff.blacklisted

    db.session.commit()

    status = "blacklisted" if staff.blacklisted else "reinstated"
    flash(f"{staff.name} has been {status}.", "success")

    return redirect(url_for("admin.manage_staff"))


@admin_bp.route("/admin/users")
@login_required
def manage_users():

    if not _admin_only():
        abort(403)

    keyword = request.args.get("q", "").strip()

    query = User.query.filter_by(role="user")

    if keyword:
        like_pattern = f"%{keyword}%"
        if keyword.isdigit():
            query = query.filter(
                db.or_(
                    User.id == int(keyword),
                    User.name.ilike(like_pattern),
                    User.email.ilike(like_pattern),
                )
            )
        else:
            query = query.filter(
                db.or_(
                    User.name.ilike(like_pattern),
                    User.email.ilike(like_pattern),
                )
            )

    users = query.order_by(User.id.desc()).all()

    return render_template(
        "admin/manage_users.html",
        users=users,
        keyword=keyword,
    )


@admin_bp.route("/admin/users/<int:user_id>/toggle-blacklist")
@login_required
def toggle_blacklist_user(user_id):

    if not _admin_only():
        abort(403)

    user = User.query.filter_by(id=user_id, role="user").first_or_404()
    user.blacklisted = not user.blacklisted

    db.session.commit()

    status = "blacklisted" if user.blacklisted else "reinstated"
    flash(f"{user.name} has been {status}.", "success")

    return redirect(url_for("admin.manage_users"))


@admin_bp.route("/admin/assign-staff/<int:trek_id>", methods=["GET", "POST"])
@login_required
def assign_staff(trek_id):

    if not _admin_only():
        abort(403)

    trek = Trek.query.get_or_404(trek_id)

    staff_members = User.query.filter_by(
        role="staff",
        approved=True,
        blacklisted=False,
    ).all()

    if request.method == "POST":

        trek.staff_id = int(request.form["staff_id"])

        db.session.commit()

        flash("Staff assigned successfully!", "success")

        return redirect(url_for("admin.view_treks"))

    return render_template(
        "admin/assign_staff.html",
        trek=trek,
        staff_members=staff_members
    )


@admin_bp.route("/admin/bookings")
@login_required
def view_bookings():

    if not _admin_only():
        abort(403)

    bookings = Booking.query.order_by(Booking.booking_date.desc()).all()

    return render_template(
        "admin/view_bookings.html",
        bookings=bookings
    )

from database.db import db
from datetime import datetime


class Booking(db.Model):
    __tablename__ = "bookings"

    id = db.Column(db.Integer, primary_key=True)

    booking_date = db.Column(db.DateTime, default=datetime.utcnow)

    status = db.Column(db.String(20), default="Booked")

    user_id = db.Column(db.Integer, db.ForeignKey("users.id"))

    trek_id = db.Column(db.Integer, db.ForeignKey("treks.id"))

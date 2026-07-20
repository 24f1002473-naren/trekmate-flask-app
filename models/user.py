from database.db import db
from flask_login import UserMixin


class User(UserMixin, db.Model):
    __tablename__ = "users"

    id = db.Column(db.Integer, primary_key=True)

    name = db.Column(db.String(100), nullable=False)

    email = db.Column(db.String(120), unique=True, nullable=False)

    password = db.Column(db.String(255), nullable=False)

    phone = db.Column(db.String(15))

    role = db.Column(
        db.String(20),
        nullable=False,
        default="user"
    )

    approved = db.Column(
        db.Boolean,
        default=True
    )

    blacklisted = db.Column(
        db.Boolean,
        default=False
    )

    bookings = db.relationship("Booking", backref="user", lazy=True)

    def __repr__(self):
        return f"<User {self.name}>"

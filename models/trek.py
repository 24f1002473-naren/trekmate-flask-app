from database.db import db


class Trek(db.Model):
    __tablename__ = "treks"

    id = db.Column(db.Integer, primary_key=True)

    trek_name = db.Column(db.String(100), nullable=False)

    location = db.Column(db.String(100), nullable=False)

    difficulty = db.Column(db.String(20), nullable=False)

    duration = db.Column(db.Integer, nullable=False)

    slots = db.Column(db.Integer, nullable=False)

    total_slots = db.Column(db.Integer, nullable=True)

    price = db.Column(db.Float, nullable=False, default=0)

    description = db.Column(db.Text, nullable=True)

    status = db.Column(db.String(20), default="Open")

    start_date = db.Column(db.Date)

    end_date = db.Column(db.Date)

    staff_id = db.Column(
        db.Integer,
        db.ForeignKey("users.id"),
        nullable=True)

    bookings = db.relationship("Booking", backref="trek", lazy=True)

    def __repr__(self):
        return f"<Trek {self.trek_name}>"

    @property
    def seats_taken(self):
        if self.total_slots:
            return max(self.total_slots - self.slots, 0)
        return None

    @property
    def occupancy_percent(self):
        if self.total_slots and self.total_slots > 0:
            return round((self.seats_taken / self.total_slots) * 100)
        return 0

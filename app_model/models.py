"""The User and Earthquake classes."""
import pandas as pd


class User:
    def __init__(self, user_id, username, password_hash, role="user"):
        self.id = user_id
        self.username = username
        self.password_hash = password_hash
        self.role = role

    @classmethod
    def from_row(cls, row):
        """Build a User from a database row (id, username, password_hash, role)."""
        return cls(*row)

    def is_admin(self):
        return self.role == "admin"

    def __repr__(self):
        return f"User({self.username!r}, role={self.role!r})"   # never shows the hash


class Earthquake:
    """One earthquake, with the rules for describing it."""

    def __init__(self, place, magnitude, depth_km):
        self.place = place
        self.magnitude = magnitude
        self.depth_km = depth_km

    @classmethod
    def from_row(cls, row):
        """Build an Earthquake from one row of the records table."""
        return cls(row["place"], row["magnitude"], row["depth_km"])

    def magnitude_class(self):
        if pd.isna(self.magnitude):
            return "Unknown"
        if self.magnitude >= 8:
            return "Great"
        if self.magnitude >= 7:
            return "Major"
        if self.magnitude >= 6:
            return "Strong"
        if self.magnitude >= 5:
            return "Moderate"
        return "Light or smaller"

    def depth_band(self):
        if pd.isna(self.depth_km):
            return "Unknown"
        if self.depth_km < 70:
            return "Shallow"
        if self.depth_km < 300:
            return "Intermediate"
        return "Deep"

    def describe(self):
        return (f"M{self.magnitude} ({self.magnitude_class()}), "
                f"{self.depth_band().lower()} depth, {self.place}")

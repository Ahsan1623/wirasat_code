# database/models.py

from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

db = SQLAlchemy()

class User(db.Model):
    """
    Stores registered user details and authentication credentials.
    """
    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    plans = db.relationship('InheritancePlan', backref='owner', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<User {self.email}>"


class InheritancePlan(db.Model):
    """
    Stores an individual inheritance calculation session created by a user.
    """
    __tablename__ = 'inheritance_plans'

    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    plan_title = db.Column(db.String(150), default="My Inheritance Plan")
    fiqh = db.Column(db.String(20), nullable=False, default="Hanafi")  # 'Hanafi' or 'Jafari'
    is_mflo_applied = db.Column(db.Boolean, default=True)  # Pakistan MFLO 1961 Toggle State
    
    # Financial Summaries (PKR)
    gross_estate = db.Column(db.Float, nullable=False, default=0.0)
    total_liabilities = db.Column(db.Float, nullable=False, default=0.0)
    net_estate = db.Column(db.Float, nullable=False, default=0.0)
    wasiyyah_applied = db.Column(db.Float, nullable=False, default=0.0)
    final_distributable_estate = db.Column(db.Float, nullable=False, default=0.0)

    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # Relationships
    heirs = db.relationship('Heir', backref='plan', lazy=True, cascade="all, delete-orphan")
    assets = db.relationship('AssetDetail', backref='plan', lazy=True, cascade="all, delete-orphan")

    def __repr__(self):
        return f"<InheritancePlan ID:{self.id} Title:{self.plan_title}>"


class Heir(db.Model):
    """
    Stores heirs/family members associated with a specific inheritance plan.
    """
    __tablename__ = 'heirs'

    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('inheritance_plans.id'), nullable=False)
    
    name = db.Column(db.String(100), nullable=False)
    relation = db.Column(db.String(50), nullable=False)  # e.g., 'Son', 'Daughter', 'Wife', 'Mother'
    gender = db.Column(db.String(10), nullable=False)    # 'Male' or 'Female'
    is_alive = db.Column(db.Boolean, default=True)
    
    # Calculated Outcomes
    fractional_share = db.Column(db.String(20), nullable=True)  # e.g., '1/8', '2/3'
    percentage_share = db.Column(db.Float, nullable=True)      # e.g., 12.5
    pkr_amount = db.Column(db.Float, nullable=True)            # e.g., 1250000.0

    def __repr__(self):
        return f"<Heir {self.name} ({self.relation})>"


class AssetDetail(db.Model):
    """
    Stores individual cataloged assets for an estate.
    """
    __tablename__ = 'asset_details'

    id = db.Column(db.Integer, primary_key=True)
    plan_id = db.Column(db.Integer, db.ForeignKey('inheritance_plans.id'), nullable=False)
    
    asset_type = db.Column(db.String(50), nullable=False)  # 'Gold', 'Land', 'Cash'
    description = db.Column(db.String(200), nullable=True)
    quantity = db.Column(db.Float, nullable=False, default=1.0)
    unit = db.Column(db.String(20), nullable=True)          # 'Grams', 'Tola', 'Kanal', 'Marla', 'PKR'
    pkr_value = db.Column(db.Float, nullable=False)

    def __repr__(self):
        return f"<AssetDetail {self.asset_type}: PKR {self.pkr_value}>"
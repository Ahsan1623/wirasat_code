# database/init_db.py

import os
from flask import Flask
from models import db, User, InheritancePlan, Heir, AssetDetail

app = Flask(__name__)

# SQLite Database path set karein (Root directory me 'wirasat.db' banayega)
db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', 'wirasat.db'))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

def create_database():
    with app.app_context():
        db.create_all()
        print("✅ Database and all tables created successfully at:", db_path)

if __name__ == "__main__":
    create_database()
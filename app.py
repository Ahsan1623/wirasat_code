import os
from flask import Flask, request, jsonify, session, render_template
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from database.models import db, User, InheritancePlan, Heir, AssetDetail
from core.deductions import DeductionsEngine
from core.valuation import (
    convert_currency,
    calculate_land_value,
    calculate_gold_value,
    calculate_crypto_value,
    calculate_stock_value
)
from core.distribution import execute_distribution

app = Flask(__name__)

app.config['SECRET_KEY'] = 'wirasat_super_secret_key_2026'
db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'wirasat.db'))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)
bcrypt = Bcrypt(app)
CORS(app)


def process_total_asset_valuation(assets_list):
    total_pkr = 0.0
    for item in assets_list:
        asset_type = item.get("type", "").lower()
        amount = float(item.get("amount", 0))
        code_or_name = item.get("code", "")
        if asset_type == "cash_pkr":
            total_pkr += amount
        elif asset_type == "currency":
            total_pkr += convert_currency(amount, code_or_name)
        elif asset_type == "land":
            total_pkr += calculate_land_value(amount)
        elif asset_type == "gold":
            total_pkr += calculate_gold_value(amount)
        elif asset_type == "crypto":
            total_pkr += calculate_crypto_value(amount, code_or_name)
        elif asset_type == "stock":
            total_pkr += calculate_stock_value(amount, code_or_name)
    return total_pkr


# ==================== DEV B WORK ====================


@app.route('/')
def home():
    return render_template('index.html')


@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json()
    if not data or not data.get('full_name') or not data.get('email') or not data.get('password'):
        return jsonify({"success": False, "message": "Missing required fields"}), 400
    email = data['email'].strip().lower()
    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email already registered"}), 409
    hashed_password = bcrypt.generate_password_hash(data['password']).decode('utf-8')
    new_user = User(full_name=data['full_name'].strip(), email=email, password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()
    return jsonify({"success": True, "message": "User registered successfully!"}), 201


@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json()
    if not data or not data.get('email') or not data.get('password'):
        return jsonify({"success": False, "message": "Email and password are required"}), 400
    email = data['email'].strip().lower()
    user = User.query.filter_by(email=email).first()
    if user and bcrypt.check_password_hash(user.password_hash, data['password']):
        session['user_id'] = user.id
        session['user_name'] = user.full_name
        return jsonify({
            "success": True,
            "message": "Login successful",
            "user": {"id": user.id, "name": user.full_name, "email": user.email}
        }), 200
    return jsonify({"success": False, "message": "Invalid email or password"}), 401


# ==================== DEV A WORK ====================


@app.route('/api/calculate', methods=['POST'])
def calculate_inheritance():
    data = request.get_json()
    if not data:
        return jsonify({"success": False, "message": "No input payload provided"}), 400
    try:
        assets_input = data.get('assets', [])
        total_gross_pkr = process_total_asset_valuation(assets_input)
        deduction_summary = DeductionsEngine.calculate_net_estate(
            total_assets_pkr=total_gross_pkr,
            funeral_costs=float(data.get('funeral_costs', 0)),
            debts=float(data.get('debts', 0)),
            unpaid_zakat=float(data.get('unpaid_zakat', 0))
        )
        if not deduction_summary['success']:
            return jsonify(deduction_summary), 400
        wasiyyah_summary = DeductionsEngine.process_wasiyyah(
            net_estate=deduction_summary['net_estate'],
            requested_wasiyyah_amount=float(data.get('wasiyyah_amount', 0))
        )
        distributable_net_estate = wasiyyah_summary['final_estate_for_distribution']
        heirs_layout = data.get('heirs', {})
        fiqh_choice = data.get('fiqh', 'Hanafi')
        mflo_state = data.get('is_mflo_applied', True)
        distribution_result = execute_distribution(
            net_estate_pkr=distributable_net_estate,
            heirs_input=heirs_layout,
            fiqh_type=fiqh_choice,
            mflo_active=mflo_state
        )
        return jsonify({
            "success": True,
            "valuation_summary": {
                "gross_estate_pkr": total_gross_pkr,
            },
            "financial_deductions": deduction_summary,
            "wasiyyah_deductions": wasiyyah_summary,
            "final_shares_distribution": distribution_result
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route("/api/convert_currency", methods=["POST"])
def convert_currency_route():
    data = request.get_json()
    currency_code = data.get("currency_code")
    amount = data.get("amount")
    result_pkr = convert_currency(amount, currency_code)
    return jsonify({
        "currency": currency_code,
        "input_amount": amount,
        "pkr_value": result_pkr
    })


@app.route("/api/calculate_gold_value", methods=["POST"])
def calculate_gold_price():
    data = request.get_json()
    total_weight = data.get("total_weight")
    gold_result = calculate_gold_value(total_weight)
    return jsonify({
        "gold_weight_tola": total_weight,
        "pkr_value": gold_result
    })


@app.route("/api/calculate_land_value", methods=["POST"])
def calculate_land_price():
    data = request.get_json()
    marla_count = data.get("marla_count")
    land_result = calculate_land_value(marla_count)
    return jsonify({
        "marla_input": marla_count,
        "pkr_result": land_result
    })


@app.route("/api/calculate_crypto_value", methods=["POST"])
def calculate_crypto_price():
    data = request.get_json()
    crypto_code = data.get("crypto_code")
    amount = data.get("amount")
    crypto_result = calculate_crypto_value(amount, crypto_code)
    return jsonify({
        "crypto_code": crypto_code,
        "amount": amount,
        "pkr_result": crypto_result
    })


@app.route("/api/calculate_stock_value", methods=["POST"])
def calculate_stock_price():
    data = request.get_json()
    stock_symbol = data.get("stock_symbol")
    shares_count = data.get("shares_count")
    stock_result = calculate_stock_value(shares_count, stock_symbol)
    return jsonify({
        "stock_symbol": stock_symbol,
        "shares_count": shares_count,
        "pkr_result": stock_result
    })


@app.route("/api/calculate_distribution", methods=["POST"])
def calculate_distribution_route():
    data = request.get_json()
    net_estate = data.get("net_estate_pkr")
    heirs = data.get("heirs_input")
    fiqh = data.get("fiqh_type", "Hanafi")
    mflo = data.get("mflo_active", True)
    distribution_result = execute_distribution(net_estate, heirs, fiqh, mflo)
    return jsonify({
        "net_estate": net_estate,
        "fiqh_type": fiqh,
        "shares_distribution": distribution_result
    })


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)

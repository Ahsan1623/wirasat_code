import os
import re
import random
import string
from flask import Flask, request, jsonify, session, render_template
from utils.scraper import fetch_live_rates
from flask_bcrypt import Bcrypt
from flask_cors import CORS
from flask import send_file
from utils.pdf_generator import generate_inheritance_pdf
from flask_mail import Mail, Message
from database.models import db, User, InheritancePlan, Heir, AssetDetail
from core.deductions import DeductionsEngine
import io
from flask import Flask, request, send_file, jsonify
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors
from core.valuation import (
    convert_currency,
    calculate_land_value,
    calculate_gold_value,
    calculate_crypto_value,
    calculate_stock_value,
    EXCHANGE_RATES,
    LAND_RATE_PER_MARLA,
    GOLD_RATE_PER_TOLA,
    CRYPTO_RATES,
    STOCK_PRICES
)
from core.distribution import execute_distribution

app = Flask(__name__)

app.config['SECRET_KEY'] = 'wirasat_super_secret_key_2026'
db_path = os.path.abspath(os.path.join(os.path.dirname(__file__), 'wirasat.db'))
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{db_path}'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# SMTP Mail Setup
app.config['MAIL_SERVER'] = 'smtp.gmail.com'
app.config['MAIL_PORT'] = 587
app.config['MAIL_USE_TLS'] = True
app.config['MAIL_USERNAME'] = os.environ.get('MAIL_USERNAME', 'your_email@gmail.com')
app.config['MAIL_PASSWORD'] = os.environ.get('MAIL_PASSWORD', 'your_gmail_app_password')

# --- EXTENSIONS BINDING ---
db.init_app(app)  # Binds SQLAlchemy instance properly to app config
bcrypt = Bcrypt(app)
cors = CORS(app)
mail = Mail(app)

reset_tokens = {}

EMAIL_REGEX = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
CNIC_REGEX = r'^\d{5}[-\u2013\u2014]?\d{7}[-\u2013\u2014]?\d{1}$'
PASSWORD_REGEX = r'^(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*?&])[A-Za-z\d@$!%*?&]{8,}$'


def process_total_asset_valuation(assets_list):
    total_pkr = 0.0
    breakdown = []
    
    for item in assets_list:
        asset_type = item.get("type", "").lower()
        amount = float(item.get("amount", 0))
        code_or_name = item.get("code", "")
        
        if amount <= 0:
            continue
            
        pkr_val = 0.0
        details = ""

        if asset_type == "cash_pkr":
            pkr_val = amount
            details = f"Direct Cash: PKR {amount:,.2f}"
        elif asset_type == "currency":
            pkr_val = convert_currency(amount, code_or_name)
            rate = EXCHANGE_RATES.get(code_or_name.upper(), 0)
            details = f"{amount} {code_or_name.upper()} @ PKR {rate}/unit = PKR {pkr_val:,.2f}"
        elif asset_type == "land":
            pkr_val = calculate_land_value(amount)
            details = f"{amount} Marla(s) @ PKR {LAND_RATE_PER_MARLA:,.2f}/Marla = PKR {pkr_val:,.2f}"
        elif asset_type == "gold":
            pkr_val = calculate_gold_value(amount)
            details = f"{amount} Tola(s) @ PKR {GOLD_RATE_PER_TOLA:,.2f}/Tola = PKR {pkr_val:,.2f}"
        elif asset_type == "crypto":
            pkr_val = calculate_crypto_value(amount, code_or_name)
            rate = CRYPTO_RATES.get(code_or_name.upper(), 0)
            details = f"{amount} {code_or_name.upper()} @ PKR {rate:,.2f}/coin = PKR {pkr_val:,.2f}"
        elif asset_type == "stock":
            pkr_val = calculate_stock_value(amount, code_or_name)
            rate = STOCK_PRICES.get(code_or_name.upper(), 0)
            details = f"{amount} share(s) of {code_or_name.upper()} @ PKR {rate}/share = PKR {pkr_val:,.2f}"

        total_pkr += pkr_val
        breakdown.append({
            "asset_type": asset_type,
            "details": details,
            "pkr_value": pkr_val
        })

    return total_pkr, breakdown


# --- HTML PAGE ROUTES ---
@app.route('/api/live-rates', methods=['GET'])
def get_rates():
    live_rates = fetch_live_rates()
    return jsonify({"success": True, "rates": live_rates})
@app.route('/')
def home():
    return render_template('index.html')

@app.route('/login')
def login_page():
    return render_template('login.html')

@app.route('/register')
def register_page():
    return render_template('register.html')

@app.route('/forgot-password')
def forgot_password_page():
    return render_template('forgot_password.html')


# --- AUTHENTICATION APIS ---
@app.route('/api/auth/register', methods=['POST'])
def register():
    data = request.get_json() or {}
    full_name = data.get('full_name', '').strip()
    email = data.get('email', '').strip().lower()
    cnic = data.get('cnic', '').strip()
    password = data.get('password', '')

    if not full_name or not email or not password or not cnic:
        return jsonify({"success": False, "message": "All fields are required!"}), 400

    if not re.match(EMAIL_REGEX, email):
        return jsonify({"success": False, "message": "Invalid email address format."}), 400

    if not re.match(CNIC_REGEX, cnic):
        return jsonify({"success": False, "message": "CNIC must be 13 digits (e.g. 34101-3711484-0)."}), 400

    # Clean Password Validation Check
    if len(password) < 8 or not re.search(r'[A-Z]', password) or not re.search(r'\d', password) or not re.search(r'[^a-zA-Z0-9]', password):
        return jsonify({
            "success": False, 
            "message": "Password must be at least 8 characters, contain 1 uppercase letter, 1 number, and 1 special character."
        }), 400

    if User.query.filter_by(email=email).first():
        return jsonify({"success": False, "message": "Email is already registered."}), 409

    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    new_user = User(full_name=full_name, email=email, password_hash=hashed_password)
    db.session.add(new_user)
    db.session.commit()

    return jsonify({"success": True, "message": "User registered successfully!"}), 201


@app.route('/api/auth/login', methods=['POST'])
def login():
    data = request.get_json() or {}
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


@app.route('/api/auth/forgot-password', methods=['POST'])
def forgot_password():
    data = request.get_json() or {}
    email = data.get('email', '').strip().lower()

    if not email:
        return jsonify({"success": False, "message": "Email is required."}), 400

    user = User.query.filter_by(email=email).first()
    if not user:
        return jsonify({"success": False, "message": "No account found with this email."}), 404

    reset_code = ''.join(random.choices(string.digits, k=6))
    reset_tokens[email] = reset_code

    try:
        msg = Message(
            subject="Wirasat Account - Password Reset Code",
            sender=app.config['MAIL_USERNAME'],
            recipients=[email]
        )
        msg.body = f"Hello {user.full_name},\n\nYour security code to reset your Wirasat password is: {reset_code}\n\nIf you did not request this, please ignore this email."
        mail.send(msg)
        return jsonify({"success": True, "message": f"A reset code has been sent to {email}."}), 200
    except Exception as e:
        return jsonify({
            "success": True, 
            "message": f"Reset code generated! (Dev Code: {reset_code})",
            "dev_code": reset_code
        }), 200
@app.route('/api/download-pdf', methods=['POST'])
def download_pdf():
    try:
        data = request.get_json()
        if not data:
            return jsonify({"error": "No data provided"}), 400

        # Memory buffer create kar rahe hain (PDF store karne ke liye)
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, rightMargin=36, leftMargin=36, topMargin=36, bottomMargin=36)
        elements = []

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'TitleStyle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=18,
            textColor=colors.HexColor("#065f46"),
            alignment=1, # Center align
            spaceAfter=12
        )
        heading_style = ParagraphStyle(
            'HeadingStyle',
            parent=styles['Heading2'],
            fontName='Helvetica-Bold',
            fontSize=12,
            textColor=colors.HexColor("#0f172a"),
            spaceBefore=10,
            spaceAfter=6
        )

        # 1. Certificate Title
        elements.append(Paragraph("WIRASAT - ISLAMIC INHERITANCE CERTIFICATE", title_style))
        elements.append(Spacer(1, 10))

        # 2. Financial Summary Table
        elements.append(Paragraph("Estate Financial Summary", heading_style))
        
        gross = data.get('valuation_summary', {}).get('gross_estate_pkr', 0)
        liabilities = data.get('financial_deductions', {}).get('total_liabilities', 0)
        zakat = data.get('financial_deductions', {}).get('unpaid_zakat', 0)
        wasiyyah = data.get('wasiyyah_deductions', {}).get('actual_wasiyyah_applied', 0)
        net_estate = data.get('wasiyyah_deductions', {}).get('final_estate_for_distribution', 0)

        summary_data = [
            ["Description", "Amount (PKR)"],
            ["Gross Estate Value", f"PKR {gross:,.2f}"],
            ["Total Deducted Liabilities (incl. Zakat)", f"- PKR {liabilities:,.2f}"],
            ["Unpaid Zakat (2.5%)", f"PKR {zakat:,.2f}"],
            ["Applied Wasiyyah (Cap 1/3)", f"- PKR {wasiyyah:,.2f}"],
            ["Net Distributable Estate", f"PKR {net_estate:,.2f}"]
        ]

        t_summary = Table(summary_data, colWidths=[300, 200])
        t_summary.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#047857")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor("#d1fae5")),
            ('TEXTCOLOR', (0, -1), (-1, -1), colors.HexColor("#065f46")),
            ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
        ]))
        elements.append(t_summary)
        elements.append(Spacer(1, 15))

        # 3. Heir Distribution Table
        elements.append(Paragraph("Legal Heir Share Distribution", heading_style))

        heirs_data = [["Heir Category", "Sharer Fraction", "Value (PKR)"]]
        shares = data.get('final_shares_distribution', {})

        for heir, details in shares.items():
            fraction = details.get('fraction', 'N/A')
            pkr = details.get('pkr_value', 0)
            heirs_data.append([heir, fraction, f"PKR {pkr:,.2f}"])

        t_heirs = Table(heirs_data, colWidths=[200, 150, 150])
        t_heirs.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor("#1e293b")),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        elements.append(t_heirs)

        # PDF Build
        doc.build(elements)
        buffer.seek(0)

        return send_file(
            buffer,
            mimetype='application/pdf',
            as_attachment=True,
            download_name='Shariah_Inheritance_Certificate.pdf'
        )

    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


# --- CALCULATION ENGINE API ---
@app.route('/api/calculate', methods=['POST'])
def calculate_inheritance():
    data = request.get_json() or {}
    if not data:
        return jsonify({"success": False, "message": "No input payload provided"}), 400
    try:
        assets_input = data.get('assets', [])
        total_gross_pkr, asset_breakdown = process_total_asset_valuation(assets_input)

        deduction_summary = DeductionsEngine.calculate_net_estate(
            total_assets_pkr=total_gross_pkr,
            funeral_costs=float(data.get('funeral_costs', 0)),
            debts=float(data.get('debts', 0))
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
                "asset_breakdown": asset_breakdown
            },
            "financial_deductions": deduction_summary,
            "wasiyyah_deductions": wasiyyah_summary,
            "final_shares_distribution": distribution_result
        }), 200
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
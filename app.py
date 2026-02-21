from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from flask_bcrypt import Bcrypt
from datetime import datetime
import pickle
import numpy as np
import pandas as pd  # Added for Bulk Upload
from fpdf import FPDF
import io

app = Flask(__name__)
app.config['SECRET_KEY'] = 'major_project_final_key'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///academic_ai.db'

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'

# Load AI Model
try:
    model = pickle.load(open('model.pkl', 'rb'))
except Exception as e:
    print(f"Model Load Error: {e}")

class User(db.Model, UserMixin):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(150), unique=True, nullable=False)
    password = db.Column(db.String(150), nullable=False)
    history = db.relationship('PredictionHistory', backref='student', lazy=True)

class PredictionHistory(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    overall_avg = db.Column(db.Float)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

with app.app_context():
    db.create_all()

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# --- AUTH ROUTES ---
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        hashed_pw = bcrypt.generate_password_hash(request.form.get('password')).decode('utf-8')
        user = User(username=request.form.get('username'), password=hashed_pw)
        db.session.add(user)
        db.session.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form.get('username')).first()
        if user and bcrypt.check_password_hash(user.password, request.form.get('password')):
            login_user(user)
            return redirect(url_for('home'))
    return render_template('login.html')

@app.route('/logout')
def logout():
    logout_user()
    return redirect(url_for('login'))

# --- CORE LOGIC ---
@app.route('/')
@login_required
def home():
    user_history = PredictionHistory.query.filter_by(user_id=current_user.id).all()
    return render_template('index.html', user_history=user_history)

@app.route('/predict', methods=['POST'])
@login_required
def predict():
    try:
        subj_names = request.form.getlist('subj_name[]')
        subj_hours = request.form.getlist('subj_hours[]')
        subj_attend = request.form.getlist('subj_attend[]')
        subj_obt = request.form.getlist('subj_obt[]')
        subj_max = request.form.getlist('subj_max[]')
        subj_credits = request.form.getlist('subj_credits[]')

        results = []
        weighted_sum = 0
        total_credits = 0

        for i in range(len(subj_names)):
            h, a, c = float(subj_hours[i]), float(subj_attend[i]), float(subj_credits[i])
            m = (float(subj_obt[i]) / float(subj_max[i])) * 100
            
            # AI Prediction
            pred = max(0, min(100, model.predict([[h, a, m, m, m]])[0]))
            weighted_sum += (pred * c)
            total_credits += c
            
            # Attendance Safe Zone Logic
            target_threshold = 75.0
            total_lectures_est = 40 
            current_attended = (a / 100) * total_lectures_est

            if a < target_threshold:
                needed = int(np.ceil((target_threshold * total_lectures_est - 100 * current_attended) / (100 - target_threshold)))
                attn_message = f"Attend next {needed} classes to reach {target_threshold}%"
                attn_color = "text-danger"
            else:
                can_miss = int((current_attended / (target_threshold / 100)) - total_lectures_est)
                attn_message = f"Safe! You can miss {max(0, can_miss)} more classes"
                attn_color = "text-success"

            # Status logic
            if pred < 50:
                status, badge_class = "Critical", "bg-danger"
            elif pred < 75:
                status, badge_class = "Warning", "bg-warning text-dark"
            else:
                status, badge_class = "Stable", "bg-success"

            results.append({
                'name': subj_names[i], 
                'credits': c, 
                'prediction': round(pred, 2), 
                'status': status, 
                'badge_class': badge_class,
                'attn_msg': attn_message,
                'attn_color': attn_color
            })

        final_avg = round(weighted_sum / total_credits, 2) if total_credits > 0 else 0
        critical_sub = min(results, key=lambda x: x['prediction'])

        new_record = PredictionHistory(overall_avg=final_avg, user_id=current_user.id)
        db.session.add(new_record)
        db.session.commit()

        user_history = PredictionHistory.query.filter_by(user_id=current_user.id).all()
        return render_template('index.html', final_avg=final_avg, results=results, critical=critical_sub, user_history=user_history)
    except Exception as e:
        return f"Prediction Error: {e}"

# --- BULK UPLOAD ROUTE ---
@app.route('/upload_csv', methods=['POST'])
@login_required
def upload_csv():
    try:
        file = request.files.get('file')
        if not file:
            return "No file uploaded", 400
        
        if file.filename.endswith('.csv'):
            df = pd.read_csv(file)
        else:
            df = pd.read_excel(file)

        results = []
        weighted_sum = 0
        total_credits = 0

        for _, row in df.iterrows():
            name = row['name']
            h, a, c = float(row['hours']), float(row['attendance']), float(row['credits'])
            m = (float(row['marks_obt']) / float(row['marks_max'])) * 100
            
            pred = max(0, min(100, model.predict([[h, a, m, m, m]])[0]))
            weighted_sum += (pred * c)
            total_credits += c
            
            status = "Stable" if pred >= 75 else ("Warning" if pred >= 50 else "Critical")
            badge = "bg-success" if pred >= 75 else ("bg-warning text-dark" if pred >= 50 else "bg-danger")

            results.append({
                'name': name, 'prediction': round(pred, 2), 
                'status': status, 'badge_class': badge,
                'attn_msg': "Bulk processed", 'attn_color': "text-muted"
            })

        final_avg = round(weighted_sum / total_credits, 2) if total_credits > 0 else 0
        critical_sub = min(results, key=lambda x: x['prediction']) if results else None
        
        new_record = PredictionHistory(overall_avg=final_avg, user_id=current_user.id)
        db.session.add(new_record)
        db.session.commit()

        user_history = PredictionHistory.query.filter_by(user_id=current_user.id).all()
        return render_template('index.html', final_avg=final_avg, results=results, critical=critical_sub, user_history=user_history)
    except Exception as e:
        return f"File Processing Error: {e}"

@app.route('/download_report', methods=['POST'])
@login_required
def download_report():
    try:
        final_avg = request.form.get('final_avg')
        subjs = request.form.getlist('pdf_subj[]')
        preds = request.form.getlist('pdf_pred[]')

        pdf = FPDF()
        pdf.add_page()
        pdf.set_fill_color(44, 62, 80)
        pdf.rect(0, 0, 210, 40, 'F')
        pdf.set_text_color(255, 255, 255)
        pdf.set_font("Arial", 'B', 22)
        pdf.cell(0, 20, "Academic Performance Report", ln=True, align='C')
        
        pdf.set_text_color(0, 0, 0)
        pdf.ln(25)
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(0, 10, f"Student: {current_user.username} | Date: {datetime.now().strftime('%d-%m-%Y')}", ln=True)
        pdf.line(10, 55, 200, 55)

        pdf.ln(10)
        pdf.set_font("Arial", 'B', 14)
        pdf.cell(0, 10, f"Overall Predicted Average: {final_avg}%", ln=True)

        pdf.ln(5)
        pdf.set_font("Arial", 'B', 11)
        pdf.cell(100, 10, "Subject", 1)
        pdf.cell(90, 10, "AI Prediction", 1, 1)
        
        pdf.set_font("Arial", '', 11)
        for i in range(len(subjs)):
            pdf.cell(100, 10, subjs[i], 1)
            pdf.cell(90, 10, f"{preds[i]}%", 1, 1)

        pdf_output = pdf.output(dest='S')
        if isinstance(pdf_output, str):
            pdf_output = pdf_output.encode('latin-1')
            
        return send_file(
            io.BytesIO(pdf_output),
            as_attachment=True,
            download_name=f"Report_{current_user.username}.pdf",
            mimetype='application/pdf'
        )
    except Exception as e:
        return f"PDF Error: {str(e)}"

@app.route('/analytics')
@login_required
def analytics():
    user_history = PredictionHistory.query.filter_by(user_id=current_user.id).order_by(PredictionHistory.timestamp.asc()).all()
    labels = [h.timestamp.strftime('%d %b') for h in user_history]
    scores = [h.overall_avg for h in user_history]
    return render_template('analytics.html', labels=labels, scores=scores)

if __name__ == "__main__":
    app.run(debug=True)
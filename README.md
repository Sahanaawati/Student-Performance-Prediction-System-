🎓 AI-Powered Academic Optimizer
Transforming Academic Data into Actionable Success Strategies
An intelligent performance dashboard that uses Machine Learning to forecast grades, track attendance eligibility, and process batch data for comprehensive student counseling.

🌟 Key Features
Dual-Input Engine:

Manual Analysis: Real-time "What-If" simulator for individual subject forecasting.

Bulk Import: Support for .csv and .xlsx uploads via Pandas for instant batch processing.

Attendance "Safe Zone" Logic: Automatically calculates exactly how many classes a student needs to attend (or can safely miss) to maintain a 75% threshold.

Theme Engine: Integrated Dark/Light mode toggle with professional CSS variables.

Predictive Insights: AI-driven status badges (Stable, Warning, Critical) based on forecast scores.

Automated Reporting: Generates professional PDF strategy reports via FPDF.

Data Visualization: Interactive temporal trend analysis using Chart.js on the Analytics page.

🚀 Core Functionality
AI Grade Forecasting: Powered by a Linear Regression model trained on core performance metrics (Study Hours, Attendance, Internal Marks).

Strategic Logic: Prescriptive advice engine that flags "Critical" subjects requiring immediate attention.

Session Persistence: Tracks performance history across multiple logins using Flask-Login and SQLAlchemy.

🛠️ Tech Stack
Backend: Python (Flask)

ML Model: Scikit-Learn (Linear Regression / Pickle)

Database: SQLite (SQLAlchemy ORM)

Data Handling: Pandas, NumPy, Openpyxl

Frontend: HTML5, CSS3, JavaScript (ES6), Bootstrap 5

⚙️ Setup & Installation
Clone & Navigate:

Bash
git clone https://github.com/Sahanaawati/Student-Performance-Prediction-System-.git
cd Student-Performance-Prediction-System-
Environment Setup:

Bash
python -m venv venv
source venv/bin/activate  # On Windows use `venv\Scripts\activate`
pip install -r requirements.txt
Initialize & Run:

Bash
python app.py
The app will be live at http://127.0.0.1:5000

📊 Bulk Upload Format
For the bulk upload feature to work correctly, ensure your CSV/Excel file contains the following exact headers:
name, credits, attendance, hours, marks_obt, marks_max

Why this is a "Major Project":
Machine Learning Integration: Moving beyond static math to predictive modeling.

Data Science Workflow: Demonstrating ETL (Extract, Transform, Load) through CSV processing.

Full-Stack Development: Combining Auth, Database, ML, and dynamic UI in one ecosystem.

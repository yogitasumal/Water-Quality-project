import streamlit as st
import sqlite3
import numpy as np
import hashlib
import joblib
from datetime import datetime

# ================= PAGE CONFIG =================

st.set_page_config(
    page_title="Water Quality Classification",
    page_icon="💧",
    layout="wide"
)

# ================= CUSTOM CSS =================

st.markdown("""
<style>

.main {
    background: linear-gradient(to right, #e0f7fa, #f4fbff);
}

.stApp {
    background-color: #f4fbff;
}

h1, h2, h3 {
    color: #023e8a;
    font-family: 'Trebuchet MS', sans-serif;
}

[data-testid="stSidebar"] {
    background: linear-gradient(to bottom, #023e8a, #0077b6);
}

[data-testid="stSidebar"] * {
    color: white;
}

.stButton>button {
    background: linear-gradient(90deg, #0077b6, #00b4d8);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 0.6rem 1.3rem;
    font-size: 16px;
    font-weight: bold;
    transition: 0.3s;
}

.stButton>button:hover {
    transform: scale(1.05);
    background: linear-gradient(90deg, #023e8a, #0096c7);
}

.metric-card {
    background: white;
    padding: 20px;
    border-radius: 18px;
    text-align: center;
    box-shadow: 0 4px 12px rgba(0,0,0,0.1);
    margin-bottom: 20px;
}

.result-safe {
    background-color: #d8f3dc;
    padding: 25px;
    border-radius: 15px;
    color: #1b4332;
    font-size: 22px;
    font-weight: bold;
    text-align: center;
}

.result-danger {
    background-color: #ffccd5;
    padding: 25px;
    border-radius: 15px;
    color: #9d0208;
    font-size: 22px;
    font-weight: bold;
    text-align: center;
}

.history-card {
    background: white;
    padding: 15px;
    border-radius: 12px;
    margin-bottom: 10px;
    box-shadow: 0 2px 8px rgba(0,0,0,0.08);
}

</style>
""", unsafe_allow_html=True)

# ================= DATABASE =================

conn = sqlite3.connect('water_quality.db', check_same_thread=False)
c = conn.cursor()

c.execute('''
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT,
    role TEXT
)
''')

c.execute('''
CREATE TABLE IF NOT EXISTS history (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT,
    ph REAL,
    hardness REAL,
    solids REAL,
    chloramines REAL,
    sulfate REAL,
    conductivity REAL,
    organic_carbon REAL,
    trihalomethanes REAL,
    turbidity REAL,
    model_used TEXT,
    prediction TEXT,
    probability REAL,
    date TEXT
)
''')

conn.commit()

# ================= SESSION STATE =================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "username" not in st.session_state:
    st.session_state.username = ""

if "role" not in st.session_state:
    st.session_state.role = ""

# ================= PASSWORD HASH =================

def make_hash(password):
    return hashlib.sha256(str.encode(password)).hexdigest()

# ================= LOAD MODELS =================

svm_model = joblib.load("svm_model.pkl")
xgb_model = joblib.load("xgb_model.pkl")
scaler = joblib.load("scaler.pkl")

# ================= SIDEBAR =================

st.sidebar.title("💧 Water Quality AI")

menu = ["Login", "Signup"]
choice = st.sidebar.selectbox("Navigation", menu)

# ================= SIGNUP =================

if choice == "Signup":

    st.markdown("""
    <div style='text-align:center;'>
        <h1>📝 Create New Account</h1>
        <p style='font-size:18px;color:gray;'>
            Join the AI Powered Water Quality System
        </p>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])

    with col2:

        new_user = st.text_input("Username")
        new_password = st.text_input("Password", type="password")

        if st.button("Create Account"):

            hashed_password = make_hash(new_password)

            try:

                c.execute(
                    "INSERT INTO users(username, password, role) VALUES (?, ?, ?)",
                    (new_user, hashed_password, "user")
                )

                conn.commit()

                st.success("✅ Account Created Successfully")
                st.info("Go to Login Page")

            except:
                st.error("⚠ Username already exists")

# ================= LOGIN =================

elif choice == "Login":

    st.markdown("""
    <div style='text-align:center;padding:20px;'>
        <h1>💧 Water Quality Classification System</h1>
        <p style='font-size:20px;color:gray;'>
            AI Based Drinking Water Safety Prediction
        </p>
    </div>
    """, unsafe_allow_html=True)

    if not st.session_state.logged_in:

        col1, col2, col3 = st.columns([1,2,1])

        with col2:

            username_input = st.text_input("Username")
            password_input = st.text_input("Password", type="password")

            if st.button("Login"):

                hashed_password = make_hash(password_input)

                c.execute(
                    "SELECT * FROM users WHERE username=? AND password=?",
                    (username_input, hashed_password)
                )

                data = c.fetchone()

                if data:

                    st.session_state.logged_in = True
                    st.session_state.username = username_input
                    st.session_state.role = data[3]

                    st.rerun()

                else:
                    st.error("❌ Invalid Username or Password")

    # ================= USER LOGGED IN =================

    if st.session_state.logged_in:

        username = st.session_state.username
        role = st.session_state.role

        st.sidebar.success(f"Logged in as {username}")

        if st.sidebar.button("Logout"):

            st.session_state.logged_in = False
            st.session_state.username = ""
            st.session_state.role = ""

            st.rerun()

        # ================= ADMIN =================

        if role == "admin":

            st.header("👨‍💼 Admin Dashboard")

            c.execute("SELECT id, username, role FROM users")
            users = c.fetchall()

            for user in users:
                st.write(user)

            st.subheader("Prediction History")

            c.execute(
                "SELECT username, prediction, model_used, date FROM history"
            )

            for item in c.fetchall():
                st.write(item)

        # ================= USER DASHBOARD =================

        else:

            st.markdown("""
            <div style='background: linear-gradient(90deg,#0077b6,#00b4d8);
                        padding:25px;
                        border-radius:20px;
                        color:white;
                        text-align:center;
                        margin-bottom:20px;'>

                <h2>💧 Water Potability Prediction</h2>
                <p>Enter water parameters for AI-powered analysis</p>

            </div>
            """, unsafe_allow_html=True)

            st.markdown("## 🔍 Enter Water Parameters")

            col1, col2, col3 = st.columns(3)

            with col1:
                ph = st.number_input("pH", 0.0, 14.0, 7.0)
                hardness = st.number_input("Hardness", 0.0, 500.0, 200.0)
                solids = st.number_input("Solids", 0.0, 70000.0, 10000.0)

            with col2:
                chloramines = st.number_input("Chloramines", 0.0, 15.0, 7.0)
                sulfate = st.number_input("Sulfate", 0.0, 500.0, 300.0)
                conductivity = st.number_input("Conductivity", 0.0, 1000.0, 400.0)

            with col3:
                organic_carbon = st.number_input("Organic Carbon", 0.0, 30.0, 10.0)
                trihalomethanes = st.number_input("Trihalomethanes", 0.0, 150.0, 70.0)
                turbidity = st.number_input("Turbidity", 0.0, 10.0, 4.0)

            model_choice = st.selectbox("🤖 Choose Prediction Model", ["SVM", "XGBoost"])

            # ================= PREDICT =================

            if st.button("🔍 Predict Water Quality"):

                input_data = np.array([[
                    ph,
                    hardness,
                    solids,
                    chloramines,
                    sulfate,
                    conductivity,
                    organic_carbon,
                    trihalomethanes,
                    turbidity
                ]])

                scaled_data = scaler.transform(input_data)

                model = svm_model if model_choice == "SVM" else xgb_model

                prediction = model.predict(scaled_data)[0]
                probability = model.predict_proba(scaled_data)[0][1]

                st.markdown("## 📋 Prediction Result")

                # ================= REASONING =================
                reasons = []

                if ph < 6.5 or ph > 8.5:
                    reasons.append("pH is outside safe range (6.5–8.5)")
                if hardness > 300:
                    reasons.append("Hardness is high")
                if solids > 30000:
                    reasons.append("TDS is high")
                if chloramines > 10:
                    reasons.append("Chloramines is high")
                if sulfate > 400:
                    reasons.append("Sulfate is high")
                if conductivity > 800:
                    reasons.append("Conductivity is high")
                if organic_carbon > 20:
                    reasons.append("Organic carbon is high")
                if trihalomethanes > 100:
                    reasons.append("Trihalomethanes is unsafe")
                if turbidity > 5:
                    reasons.append("Turbidity is high")

                # ================= RESULT =================

                if prediction == 1:

                    result = "Good Water"

                    st.markdown(f"""
                    <div class='result-safe'>
                        ✅ Water is SAFE for Drinking
                        <br><br>
                        Confidence Score: {round(float(probability) * 100, 2)}%
                    </div>
                    """, unsafe_allow_html=True)

                    if len(reasons) == 0:
                        st.success("✔ All parameters are within safe limits")
                    else:
                        st.info("✔ Model says SAFE, but:")
                        for r in reasons:
                            st.write("•", r)

                else:

                    result = "Bad Water"

                    st.markdown(f"""
                    <div class='result-danger'>
                        ❌ Water is NOT SAFE for Drinking
                        <br><br>
                        Confidence Score: {round(float(probability) * 100, 2)}%
                    </div>
                    """, unsafe_allow_html=True)

                    if len(reasons) > 0:
                        st.warning("⚠ Reasons:")
                        for r in reasons:
                            st.write("•", r)
                    else:
                        st.warning("⚠ Model predicted unsafe based on learned patterns")

                # ================= SAVE HISTORY =================

                c.execute(
                    '''
                    INSERT INTO history(
                        username,
                        ph,
                        hardness,
                        solids,
                        chloramines,
                        sulfate,
                        conductivity,
                        organic_carbon,
                        trihalomethanes,
                        turbidity,
                        model_used,
                        prediction,
                        probability,
                        date
                    )
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    ''',
                    (
                        username,
                        ph,
                        hardness,
                        solids,
                        chloramines,
                        sulfate,
                        conductivity,
                        organic_carbon,
                        trihalomethanes,
                        turbidity,
                        model_choice,
                        result,
                        str(float(probability)),
                        str(datetime.now())
                    )
                )

                conn.commit()

            # ================= HISTORY =================

            st.markdown("## 📜 Your Prediction History")

            c.execute(
                '''
                SELECT prediction, model_used, probability, date
                FROM history
                WHERE username=?
                ''',
                (username,)
            )

            for item in c.fetchall():

                try:
                    confidence = round(float(item[2]) * 100, 2)
                except:
                    confidence = 0

                st.markdown(f"""
                <div class='history-card'>
                    <b>Prediction:</b> {item[0]}<br>
                    <b>Model:</b> {item[1]}<br>
                    <b>Confidence:</b> {confidence}%<br>
                    <b>Date:</b> {item[3]}
                </div>
                """, unsafe_allow_html=True)
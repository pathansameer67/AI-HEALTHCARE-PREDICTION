from flask import Flask, render_template, request, redirect, session
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import joblib
import numpy as np
import pandas as pd
from flask import send_file

app = Flask(__name__)
app.secret_key = "healthcare_secret_key"

diabetes_model = joblib.load(
    "models/diabetes_model.pkl"
)

diabetes_scaler = joblib.load(
    "models/diabetes_scaler.pkl"
)

heart_model = joblib.load(
    "models/heart_model.pkl"
)

heart_encoders = joblib.load(
    "models/heart_encoders.pkl"
)

kidney_model = joblib.load(
    "models/kidney_model.pkl"
)

kidney_feature_encoders = joblib.load(
    "models/kidney_feature_encoders.pkl"
)

kidney_target_encoder = joblib.load(
    "models/kidney_target_encoder.pkl"
)

@app.route('/')
def home():

    if 'user_id' in session:
        return redirect('/dashboard')

    return redirect('/login')


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = sqlite3.connect('healthcare.db')
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM users WHERE email=?",
            (email,)
        )

        user = cursor.fetchone()

        conn.close()

        if user:
            

            result = check_password_hash(user[3], password)

            

            if result:

                session['user_id'] = user[0]
                session['name'] = user[1]
                session['role'] = user[4]

                return redirect('/dashboard')

        return "Invalid Email or Password"

    return render_template('login.html')


@app.route('/dashboard')
def dashboard():

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT COUNT(*) FROM patients"
    )

    patient_count = cursor.fetchone()[0]
    cursor.execute("SELECT COUNT(*) FROM prediction_history")

    prediction_count = cursor.fetchone()[0]
    

    conn.close()

    return render_template(
        'dashboard.html',
        name=session['name'],
        role=session['role'],
        patient_count=patient_count,
        prediction_count=prediction_count
    )

@app.route('/patients', methods=['GET', 'POST'])
def patients():

    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':

        conn = sqlite3.connect('healthcare.db')
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO patients
        (
            name,
            age,
            gender,
            weight,
            height,
            blood_group,
            blood_pressure,
            sugar_level,
            cholesterol
        )
        VALUES(?,?,?,?,?,?,?,?,?)
        """,
        (
            request.form['name'],
            request.form['age'],
            request.form['gender'],
            request.form['weight'],
            request.form['height'],
            request.form['blood_group'],
            request.form['blood_pressure'],
            request.form['sugar_level'],
            request.form['cholesterol']
        ))

        conn.commit()
        conn.close()

        return redirect('/patients')

    return render_template('patients.html')


@app.route('/register', methods=['GET', 'POST'])
def register():

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        password = request.form['password']
        role = request.form['role']

        hashed_password = generate_password_hash(password)

        conn = sqlite3.connect('healthcare.db')
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO users(name,email,password,role)
            VALUES(?,?,?,?)
        """, (name, email, hashed_password, role))

        conn.commit()
        conn.close()

        return redirect('/login')

    return render_template('register.html')

@app.route('/view_patients')
def view_patients():

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM patients")

    patients = cursor.fetchall()

    conn.close()

    return render_template(
        'view_patients.html',
        patients=patients
    )

@app.route('/delete_patient/<int:id>')
def delete_patient(id):

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM patients WHERE patient_id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_patients')

@app.route('/prediction')
def prediction():

    if 'user_id' not in session:
        return redirect('/login')

    return render_template('prediction.html')

@app.route('/diabetes_prediction', methods=['GET', 'POST'])
def diabetes_prediction():

    if 'user_id' not in session:
        return redirect('/login')

    result = None
    recommendation = None

    if request.method == 'POST':

        data = np.array([[
            float(request.form['pregnancies']),
            float(request.form['glucose']),
            float(request.form['blood_pressure']),
            float(request.form['skin_thickness']),
            float(request.form['insulin']),
            float(request.form['bmi']),
            float(request.form['dpf']),
            float(request.form['age'])
        ]])

        data = diabetes_scaler.transform(data)

        prediction = diabetes_model.predict(data)

        if prediction[0] == 1:

            result = "High Risk of Diabetes"

            recommendation = """
            • Consult Endocrinologist
            • HbA1c Test
            • Reduce Sugar Intake
            • Daily Exercise
            • Regular Blood Sugar Monitoring
            """

        else:

             result = "Low Risk of Diabetes"

             recommendation = """
             • Maintain Healthy Diet
             • Regular Exercise
             • Annual Health Checkup
             """
        # SAVE TO HISTORY

        conn = sqlite3.connect('healthcare.db')
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO prediction_history
        (
            patient_name,
            disease_type,
            prediction_result,
            prediction_date
        )
        VALUES (?, ?, ?, datetime('now'))
        """,
        (
            session['name'],
            "Diabetes",
            result
        ))

        conn.commit()
        conn.close()

    return render_template(
      'diabetes_prediction.html',
       result=result,
       recommendation=recommendation
)
@app.route('/heart_prediction', methods=['GET', 'POST'])
def heart_prediction():

    if 'user_id' not in session:
        return redirect('/login')

    result = None
    recommendation = None

    if request.method == 'POST':

        sex = heart_encoders['sex'].transform(
            [request.form['sex']]
        )[0]

        dataset = heart_encoders['dataset'].transform(
            [request.form['dataset']]
        )[0]

        cp = heart_encoders['cp'].transform(
            [request.form['cp']]
        )[0]

        fbs = 1 if request.form['fbs'] == "True" else 0

        restecg = heart_encoders['restecg'].transform(
            [request.form['restecg']]
        )[0]

        exang = 1 if request.form['exang'] == "True" else 0

        slope = heart_encoders['slope'].transform(
            [request.form['slope']]
        )[0]

        thal = heart_encoders['thal'].transform(
            [request.form['thal']]
        )[0]

        data = np.array([[
            float(request.form['age']),
            sex,
            dataset,
            cp,
            float(request.form['trestbps']),
            float(request.form['chol']),
            fbs,
            restecg,
            float(request.form['thalch']),
            exang,
            float(request.form['oldpeak']),
            slope,
            float(request.form['ca']),
            thal
        ]])

        prediction = heart_model.predict(data)

        if prediction[0] == 1:

            result = "High Risk of Heart Disease"

            recommendation = """
            • Consult Cardiologist
            • ECG Test
            • Reduce Cholesterol
            • Avoid Smoking
            • Regular Exercise
            """

        else:

          result = "Low Risk of Heart Disease"

          recommendation = """
          • Maintain Healthy Lifestyle
          • Balanced Diet
          • Regular Fitness Activities
          """

        conn = sqlite3.connect('healthcare.db')
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO prediction_history
            (
                patient_name,
                disease_type,
                prediction_result,
                prediction_date
            )
            VALUES (?, ?, ?, datetime('now'))
            """,
            (
                session['name'],
                "Heart Disease",
                result
            )
        )

        conn.commit()
        conn.close()

    return render_template(
       'heart_prediction.html',
        result=result,
        recommendation=recommendation
)
@app.route('/kidney_prediction', methods=['GET', 'POST'])
def kidney_prediction():

    if 'user_id' not in session:
        return redirect('/login')

    result = None
    recommendation = None

    if request.method == 'POST':

        rbc = kidney_feature_encoders['rbc'].transform(
            [request.form['rbc']]
        )[0]

        pc = kidney_feature_encoders['pc'].transform(
            [request.form['pc']]
        )[0]

        pcc = kidney_feature_encoders['pcc'].transform(
            [request.form['pcc']]
        )[0]

        ba = kidney_feature_encoders['ba'].transform(
            [request.form['ba']]
        )[0]

        pcv = kidney_feature_encoders['pcv'].transform(
            [request.form['pcv']]
        )[0]

        wc = kidney_feature_encoders['wc'].transform(
            [request.form['wc']]
        )[0]

        rc = kidney_feature_encoders['rc'].transform(
            [request.form['rc']]
        )[0]

        htn = kidney_feature_encoders['htn'].transform(
            [request.form['htn']]
        )[0]

        dm = kidney_feature_encoders['dm'].transform(
            [request.form['dm']]
        )[0]

        cad = kidney_feature_encoders['cad'].transform(
            [request.form['cad']]
        )[0]

        appet = kidney_feature_encoders['appet'].transform(
            [request.form['appet']]
        )[0]

        pe = kidney_feature_encoders['pe'].transform(
            [request.form['pe']]
        )[0]

        ane = kidney_feature_encoders['ane'].transform(
            [request.form['ane']]
        )[0]

        data = np.array([[

            float(request.form['age']),
            float(request.form['bp']),
            float(request.form['sg']),
            float(request.form['al']),
            float(request.form['su']),
            rbc,
            pc,
            pcc,
            ba,
            float(request.form['bgr']),
            float(request.form['bu']),
            float(request.form['sc']),
            float(request.form['sod']),
            float(request.form['pot']),
            float(request.form['hemo']),
            pcv,
            wc,
            rc,
            htn,
            dm,
            cad,
            appet,
            pe,
            ane

        ]])

        prediction = kidney_model.predict(data)

        predicted_class = kidney_target_encoder.inverse_transform(
            prediction
        )[0]

        if "notckd" in predicted_class.lower():

           result = "Low Risk of Kidney Disease"

           recommendation = """
           • Drink Adequate Water
           • Annual Kidney Checkup
           • Maintain Healthy Diet
            """

        else:

            result = "High Risk of Kidney Disease"

            recommendation = """
            • Consult Nephrologist
            • Kidney Function Test
            • Monitor Blood Pressure
            • Reduce Salt Intake
            """

        conn = sqlite3.connect('healthcare.db')
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO prediction_history
            (
                patient_name,
                disease_type,
                prediction_result,
                prediction_date
            )
            VALUES (?, ?, ?, datetime('now'))
            """,
            (
                session['name'],
                "Kidney Disease",
                result
            )
        )

        conn.commit()
        conn.close()

    return render_template(
       'kidney_prediction.html',
        result=result,
        recommendation=recommendation
)

@app.route('/prediction_history')
def prediction_history():

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    cursor.execute("""
        SELECT *
        FROM prediction_history
        ORDER BY id DESC
    """)

    history = cursor.fetchall()

    conn.close()

    return render_template(
        'prediction_history.html',
        history=history
    )

@app.route('/reports')
def reports():

    if 'user_id' not in session:
        return redirect('/login')

    return render_template(
        'reports.html'
    )
@app.route('/export_history')
def export_history():

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')

    df = pd.read_sql_query(
        "SELECT * FROM prediction_history",
        conn
    )

    conn.close()

    file_name = "prediction_history.csv"

    df.to_csv(
        file_name,
        index=False
    )

    return send_file(
        file_name,
        as_attachment=True
    )

@app.route('/doctors', methods=['GET', 'POST'])
def doctors():

    if 'user_id' not in session:
        return redirect('/login')

    if request.method == 'POST':

        conn = sqlite3.connect('healthcare.db')
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO doctors
            (
                name,
                specialization,
                experience,
                available_slots
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                request.form['name'],
                request.form['specialization'],
                request.form['experience'],
                request.form['available_slots']
            )
        )

        conn.commit()
        conn.close()

        return redirect('/doctors')

    return render_template('doctors.html')

@app.route('/view_doctors')
def view_doctors():

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    cursor.execute(
        "SELECT * FROM doctors"
    )

    doctors = cursor.fetchall()

    conn.close()

    return render_template(
        'view_doctors.html',
        doctors=doctors
    )

@app.route('/delete_doctor/<int:id>')
def delete_doctor(id):

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM doctors WHERE doctor_id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_doctors')

@app.route('/appointments', methods=['GET', 'POST'])
def appointments():

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    if request.method == 'POST':

        cursor.execute(
            """
            INSERT INTO appointments
            (
                patient_id,
                doctor_id,
                appointment_date,
                status
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                request.form['patient_id'],
                request.form['doctor_id'],
                request.form['appointment_date'],
                "Scheduled"
            )
        )

        conn.commit()

        return redirect('/appointments')

    cursor.execute(
        "SELECT * FROM patients"
    )
    patients = cursor.fetchall()

    cursor.execute(
        "SELECT * FROM doctors"
    )
    doctors = cursor.fetchall()

    conn.close()

    return render_template(
        'appointments.html',
        patients=patients,
        doctors=doctors
    )

@app.route('/view_appointments')
def view_appointments():

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    cursor.execute("""
    SELECT
        a.appointment_id,
        p.name,
        d.name,
        a.appointment_date,
        a.status
    FROM appointments a
    JOIN patients p
        ON a.patient_id = p.patient_id
    JOIN doctors d
        ON a.doctor_id = d.doctor_id
    """)

    appointments = cursor.fetchall()

    conn.close()

    return render_template(
        'view_appointments.html',
        appointments=appointments
    )

@app.route('/delete_appointment/<int:id>')
def delete_appointment(id):

    if 'user_id' not in session:
        return redirect('/login')

    conn = sqlite3.connect('healthcare.db')
    cursor = conn.cursor()

    cursor.execute(
        "DELETE FROM appointments WHERE appointment_id=?",
        (id,)
    )

    conn.commit()
    conn.close()

    return redirect('/view_appointments')

@app.route('/logout')
def logout():

    session.clear()

    return redirect('/login')

if __name__ == "__main__":
    app.run(debug=True)


   
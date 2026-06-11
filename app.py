from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///health.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)


class Patient(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    full_name = db.Column(db.String(100))
    dob = db.Column(db.String(20))
    email = db.Column(db.String(100))
    glucose = db.Column(db.Float)
    haemoglobin = db.Column(db.Float)
    cholesterol = db.Column(db.Float)
    remarks = db.Column(db.String(300))


def predict_health(glucose, haemoglobin, cholesterol):
    remarks = []

    if glucose > 140:
        remarks.append("Diabetes Risk")

    if haemoglobin < 12:
        remarks.append("Anemia Risk")

    if cholesterol > 200:
        remarks.append("Heart Disease Risk")

    if not remarks:
        remarks.append("Healthy")

    return ", ".join(remarks)


@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":

        full_name = request.form["full_name"]
        dob = request.form["dob"]
        email = request.form["email"]

        glucose = float(request.form["glucose"])
        haemoglobin = float(request.form["haemoglobin"])
        cholesterol = float(request.form["cholesterol"])

        remarks = predict_health(
            glucose,
            haemoglobin,
            cholesterol
        )

        patient = Patient(
            full_name=full_name,
            dob=dob,
            email=email,
            glucose=glucose,
            haemoglobin=haemoglobin,
            cholesterol=cholesterol,
            remarks=remarks
        )

        db.session.add(patient)
        db.session.commit()

        return redirect(url_for("home"))

    patients = Patient.query.all()

    return render_template(
        "index.html",
        patients=patients
    )


@app.route("/delete/<int:id>")
def delete_patient(id):

    patient = Patient.query.get_or_404(id)

    db.session.delete(patient)
    db.session.commit()

    return redirect(url_for("home"))


@app.route("/edit/<int:id>", methods=["GET", "POST"])
def edit_patient(id):

    patient = Patient.query.get_or_404(id)

    if request.method == "POST":

        patient.full_name = request.form["full_name"]
        patient.dob = request.form["dob"]
        patient.email = request.form["email"]

        patient.glucose = float(request.form["glucose"])
        patient.haemoglobin = float(request.form["haemoglobin"])
        patient.cholesterol = float(request.form["cholesterol"])

        patient.remarks = predict_health(
            patient.glucose,
            patient.haemoglobin,
            patient.cholesterol
        )

        db.session.commit()

        return redirect(url_for("home"))

    return render_template(
        "edit_patient.html",
        patient=patient
    )


with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
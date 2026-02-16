from flask_sqlalchemy import SQLAlchemy
db = SQLAlchemy()


class PathologyTest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    test_name = db.Column(db.String(100))
    test_code = db.Column(db.String(50), unique=True)
    sample_type = db.Column(db.String(50))
    normal_range = db.Column(db.String(50))
    price = db.Column(db.Float)
    is_active = db.Column(db.Boolean, default=True)


class LabTestOrder(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.String(20), unique=True)
    patient_name = db.Column(db.String(100))
    patient_phone = db.Column(db.String(15))
    test_id = db.Column(db.Integer, db.ForeignKey("pathology_test.id"))
    order_date = db.Column(db.Date)
    status = db.Column(db.String(20), default="Draft")

    test = db.relationship("PathologyTest")


class LabTestResult(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    order_id = db.Column(db.Integer, db.ForeignKey("lab_test_order.id"))
    result_value = db.Column(db.String(50))
    technician_notes = db.Column(db.Text)
    status = db.Column(db.String(20), default="Draft")

    order = db.relationship("LabTestOrder")
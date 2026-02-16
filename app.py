from flask import Flask, render_template, request, redirect
from config import Config
from models import db, PathologyTest, LabTestOrder, LabTestResult
from datetime import datetime, date
import uuid

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return redirect("/tests")


# ---------------- TESTS ----------------
@app.route("/tests")
def show_tests():
    all_tests = PathologyTest.query.all()
    return render_template("tests.html", tests=all_tests)


@app.route("/create-test", methods=["GET", "POST"])
def create_test():
    if request.method == "POST":
        t = PathologyTest(
            test_name=request.form["name"],
            test_code=request.form["code"],
            sample_type=request.form["sample"],
            normal_range=request.form["range"],
            price=request.form["price"],
        )
        db.session.add(t)
        db.session.commit()
        return redirect("/tests")
    return render_template("create_test.html")


# ---------------- ORDERS ----------------
@app.route("/orders")
def orders():
    return render_template("orders.html", orders=LabTestOrder.query.all())


@app.route("/create-order", methods=["GET", "POST"])
def create_order():
    tests = PathologyTest.query.filter_by(is_active=True).all()

    if request.method == "POST":
        order_date = datetime.strptime(request.form["date"], "%Y-%m-%d").date()

        if order_date < date.today():
            return "Date cannot be past"

        order = LabTestOrder(
            order_id=str(uuid.uuid4())[:8],
            patient_name=request.form["name"],
            patient_phone=request.form["phone"],
            test_id=request.form["test"],
            order_date=order_date
        )

        db.session.add(order)
        db.session.commit()
        return redirect("/orders")

    return render_template("create_order.html", tests=tests)


@app.route("/mark-ordered/<id>")
def mark_ordered(id):
    order = LabTestOrder.query.filter_by(order_id=id).first()

    if order.status != "Draft":
        return "Invalid transition"

    order.status = "Ordered"
    db.session.commit()
    return redirect("/orders")


# ---------------- RESULTS ----------------
@app.route("/results/<id>")
def results(id):
    order = LabTestOrder.query.filter_by(order_id=id).first()
    result = LabTestResult.query.filter_by(order_id=order.id).first()
    return render_template("results.html", order=order, result=result)


@app.route("/create-result/<id>", methods=["GET","POST"])
def create_result(id):
    order = LabTestOrder.query.filter_by(order_id=id).first()

    if order.status != "Ordered":
        return "Result allowed only if order is Ordered"

    if request.method == "POST":
        result = LabTestResult(
            order_id=order.id,
            result_value=request.form["value"],
            technician_notes=request.form["notes"]
        )
        db.session.add(result)
        db.session.commit()
        return redirect(f"/results/{id}")

    return render_template("create_result.html", order=order)


@app.route("/complete-result/<int:id>")
def complete_result(id):
    result = LabTestResult.query.get(id)

    if result.status == "Completed":
        return "Already completed"

    result.status = "Completed"
    result.order.status = "Completed"
    db.session.commit()
    return redirect("/orders")


# ---------------- TODAY ORDERS ----------------
@app.route("/today")
def today():
    today = date.today()
    orders = LabTestOrder.query.filter_by(order_date=today).all()
    return {"today_orders":[o.order_id for o in orders]}


if __name__ == "__main__":
    app.run(debug=True)
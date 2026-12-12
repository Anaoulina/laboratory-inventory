import os
from flask import Flask, render_template, request, redirect, url_for, abort
from flask_sqlalchemy import SQLAlchemy
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)

app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL')
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)

#DATABASE MODEL:

class Equipment(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    category = db.Column(db.String(50), nullable=False)
    location = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text)
    status = db.Column(db.String(50), nullable=False)

# Available equipment statuses
ALLOWED_STATUSES = [
    "Disponible",
    "En maintenance",
    "Hors service",
    "Non utilisé"
]

# Available categories
ALLOWED_CATEGORIES = [
    "Computer",
    "Monitor",
    "Printer",
    "Network",
    "Laboratory",
    "Other"
]

# Available locations
ALLOWED_LOCATIONS = [
    "Laboratory A",
    "Laboratory B",
    "Computer Room",
    "Storage Room",
    "Administration"
]

with app.app_context():
    db.create_all()

# ==========================================
# 1. HOME PAGE - DISPLAY EQUIPMENT
# ==========================================

@app.route("/")
def home():
    
    equipments = Equipment.query.all()

    total = len(equipments)

    available = sum(
        1 for e in equipments
        if e.status == "Disponible"
    )

    maintenance = sum(
        1 for e in equipments
        if e.status == "En maintenance"
    )

    out_of_service = sum(
        1 for e in equipments
        if e.status == "Hors service"
    )

    unused = sum(
        1 for e in equipments
        if e.status == "Non utilisé"
    )

    return render_template(
        "index.html",
        equipments=equipments,
        total=total,
        available=available,
        maintenance=maintenance,
        out_of_service=out_of_service,
        unused=unused
    )


# ==========================================
# 2. ADD NEW EQUIPMENT
# ==========================================

@app.route("/add", methods=["GET", "POST"])
def add_equipment():

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "Disponible")

        # Validate required fields
        if not name or not category:
            abort(400, "Name and category are required.")

        # Validate category
        if category not in ALLOWED_CATEGORIES:
            abort(400, "Invalid equipment category.")

        # Validate location
        if location and location not in ALLOWED_LOCATIONS:
            abort(400, "Invalid equipment location.")

        # Validate status
        if status not in ALLOWED_STATUSES:
            abort(400, "Invalid equipment status.")

        # Generate unique ID
        new_id = max(
            (e.id for e in Equipment.query.all()),
            default=0
        ) + 1

        new_equipment = Equipment(
            id=new_id,
            name=name,
            category=category,
            location=location,
            description=description,
            status=status
        )

       # equipments.append(new_equipment)
        db.session.add(new_equipment)
        db.session.commit()

        return redirect(url_for("home"))

    return render_template("add_equipment.html")


# ==========================================
# 3. EDIT ALL EQUIPMENT INFORMATION
# ==========================================

@app.route("/edit/<int:equipment_id>", methods=["GET", "POST"])
def edit_equipment(equipment_id):
    
    equipment = db.session.get(Equipment, equipment_id)

    if equipment is None:
        abort(404, "Equipment not found.")

    if request.method == "POST":

        name = request.form.get("name", "").strip()
        category = request.form.get("category", "").strip()
        location = request.form.get("location", "").strip()
        description = request.form.get("description", "").strip()
        status = request.form.get("status", "")

        if not name or not category:
            abort(400, "Name and category are required.")

        if category not in ALLOWED_CATEGORIES:
            abort(400, "Invalid equipment category.")

        if location and location not in ALLOWED_LOCATIONS:
            abort(400, "Invalid equipment location.")

        if status not in ALLOWED_STATUSES:
            abort(400, "Invalid equipment status.")

        # Update equipment information
        equipment.name = name
        equipment.category = category
        equipment.location = location
        equipment.description = description
        equipment.status = status

        db.session.commit()

        return redirect(url_for("home"))

    return render_template(
        "edit_equipment.html",
        equipment=equipment,
        categories=ALLOWED_CATEGORIES,
        locations=ALLOWED_LOCATIONS,
        statuses=ALLOWED_STATUSES
    )


# ==========================================
# 4. UPDATE EQUIPMENT STATUS ONLY
# ==========================================

@app.route("/update/<int:equipment_id>", methods=["POST"])
def update_status(equipment_id):
    equipment = db.session.get(Equipment, equipment_id)

    if equipment is None:
        abort(404, "Equipment not found.")

    new_status = request.form.get("status")

    if new_status not in ALLOWED_STATUSES:
        abort(400, "Invalid equipment status.")

    equipment.status = new_status

    db.session.commit()

    return redirect(url_for("home"))


@app.cli.command("init-db")
def init_db():
    with app.app_context():
        db.create_all()
    print("Database tables created successfully.")


# ==========================================
# 5. RUN APPLICATION
# ==========================================

if __name__ == "__main__":
    app.run(debug=True)

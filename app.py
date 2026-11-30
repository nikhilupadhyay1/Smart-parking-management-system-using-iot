
import mysql.connector
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

last_rfid = {
    "rfid_tag": "None",
    "access_status": "Waiting..."
}


# MySQL Database Connection
def connect_to_db():
    return mysql.connector.connect(
        host="localhost",
        port=3306,
        user="root",
        password="nikhil",
        database="park"
    )


# Home Page
@app.route('/')
def index():
    return render_template('index.html')


# RFID Validity Page
@app.route('/validity')
def validity():
    return render_template('validity.html')


# Register New User
@app.route('/register', methods=['POST'])
def register():

    data = request.get_json(silent=True) or {}

    name = data.get('name', '').strip()
    phone = data.get('phone', '').strip()
    rfid = data.get('rfid', '').strip()
    vehicle = data.get('vehicle', '').strip().upper()
    slot = data.get('slot', '').strip()

    if not all([name, phone, rfid, vehicle, slot]):
        return jsonify({
            "message": "Please fill in all fields"
        }), 400

    conn = None
    cursor = None

    try:
        conn = connect_to_db()
        cursor = conn.cursor()

        # Check duplicate RFID
        cursor.execute(
            "SELECT id FROM users WHERE rfid_tag = %s",
            (rfid,)
        )

        if cursor.fetchone():
            return jsonify({
                "message": "This RFID tag is already registered"
            }), 409

        # Check whether parking slot is occupied
        cursor.execute(
            "SELECT id FROM users WHERE parking_slot = %s",
            (slot,)
        )

        if cursor.fetchone():
            return jsonify({
                "message": "This parking slot is already occupied"
            }), 409

        # Save user information
        cursor.execute(
            """INSERT INTO users
            (name, phone, rfid_tag, vehicle_number, parking_slot)
            VALUES (%s, %s, %s, %s, %s)""",
            (name, phone, rfid, vehicle, slot)
        )

        # Register RFID tag
        cursor.execute(
            "INSERT INTO rfid_tags (rfid_tag) VALUES (%s)",
            (rfid,)
        )

        conn.commit()

        return jsonify({
            "message": "User registered successfully!",
            "name": name,
            "rfid": rfid,
            "vehicle": vehicle,
            "slot": slot
        }), 201

    except mysql.connector.Error as err:

        if conn and conn.is_connected():
            conn.rollback()

        return jsonify({
            "message": f"Database error: {err}"
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# Get Parking Slot Availability
@app.route('/slots_status')
def slots_status():

    conn = None
    cursor = None

    try:
        conn = connect_to_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT parking_slot FROM users"
        )

        occupied_slots = [
            row[0] for row in cursor.fetchall()
        ]

        return jsonify({
            "occupied_slots": occupied_slots
        }), 200

    except mysql.connector.Error as err:

        return jsonify({
            "message": str(err)
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# RFID Verification
@app.route('/update_rfid', methods=['POST'])
def update_rfid():

    global last_rfid

    rfid_tag = request.form.get('rfid_tag')

    if not rfid_tag:
        return jsonify({
            "error": "No RFID tag received"
        }), 400

    conn = None
    cursor = None

    try:
        conn = connect_to_db()
        cursor = conn.cursor()

        cursor.execute(
            "SELECT * FROM rfid_tags WHERE rfid_tag = %s",
            (rfid_tag,)
        )

        result = cursor.fetchone()

        if result:

            last_rfid = {
                "rfid_tag": rfid_tag,
                "access_status": "Access Granted"
            }

            return jsonify({
                "message": "Access granted",
                "rfid_tag": rfid_tag
            }), 200

        else:

            last_rfid = {
                "rfid_tag": rfid_tag,
                "access_status": "Access Denied"
            }

            return jsonify({
                "message": "Access denied, RFID tag not registered"
            }), 403

    except mysql.connector.Error as err:

        return jsonify({
            "error": str(err)
        }), 500

    finally:

        if cursor:
            cursor.close()

        if conn and conn.is_connected():
            conn.close()


# Display Latest RFID Data
@app.route('/rfid_data')
def rfid_data():
    return jsonify(last_rfid)


# Run Flask Application
if __name__ == '__main__':
    app.run(
        host='0.0.0.0',
        port=5000,
        debug=True
    )

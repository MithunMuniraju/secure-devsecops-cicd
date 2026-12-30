
from flask import Flask, jsonify, request
import sqlite3
from pathlib import Path

app = Flask(__name__)

# Database configuration
BASE_DIR = Path(__file__).resolve().parents[2]
DB_DIR = BASE_DIR / "database"
DB_PATH = DB_DIR / "users.db"

# Create database folder if it does not exist
DB_DIR.mkdir(parents=True, exist_ok=True)


# Database connection
def get_db_connection():
    DB_DIR.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


# Initialize database and users table
def init_db():
    conn = get_db_connection()

    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT NOT NULL UNIQUE,
            email TEXT NOT NULL UNIQUE
        )
    """)

    conn.commit()
    conn.close()

    print("Users database initialized successfully!")


# Home API
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "User Service",
        "project": "Secure DevSecOps CI/CD Pipeline",
        "status": "Running"
    }), 200


# Health check API
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "status": "healthy",
        "service": "user-service"
    }), 200


# Get all users from SQLite
@app.route("/users", methods=["GET"])
def get_users():
    conn = get_db_connection()

    try:
        rows = conn.execute(
            "SELECT id, username, email FROM users"
        ).fetchall()

        users_list = [dict(row) for row in rows]

        return jsonify({
            "users": users_list,
            "total": len(users_list)
        }), 200

    finally:
        conn.close()


# Create a new user in SQLite
@app.route("/users", methods=["POST"])
def create_user():

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({
            "error": "JSON object required"
        }), 400

    username = data.get("username")
    email = data.get("email")

    # Validate username
    if not isinstance(username, str) or not username.strip():
        return jsonify({
            "error": "Valid username required"
        }), 400

    # Validate email
    if not isinstance(email, str) or "@" not in email:
        return jsonify({
            "error": "Valid email required"
        }), 400

    username = username.strip()
    email = email.strip()

    conn = get_db_connection()

    try:
        cursor = conn.execute(
            """
            INSERT INTO users (username, email)
            VALUES (?, ?)
            """,
            (username, email)
        )

        conn.commit()

        user = {
            "id": cursor.lastrowid,
            "username": username,
            "email": email
        }

        return jsonify({
            "message": "User created successfully",
            "user": user
        }), 201

    except sqlite3.IntegrityError:
        return jsonify({
            "error": "Username or email already exists"
        }), 409

    finally:
        conn.close()


# Initialize database
init_db()


# Run User Service
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5001,
        debug=False
    )


from flask import Flask, jsonify, request
import sqlite3
from pathlib import Path

app = Flask(__name__)

# Database location
PROJECT_ROOT = Path(__file__).resolve().parents[2]
DATABASE = PROJECT_ROOT / "database" / "documents.db"

# Initialize database
def init_db():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DATABASE)
    cursor = conn.cursor()

    cursor.execute("""
        CREATE TABLE IF NOT EXISTS documents (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            filename TEXT NOT NULL,
            owner TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'Pending Verification'
        )
    """)

    conn.commit()
    conn.close()

# Database connection
def get_db_connection():
    DATABASE.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn

# Home API
@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "service": "Document Service",
        "project": "Secure DevSecOps CI/CD Pipeline",
        "status": "Running"
    }), 200

# Health API
@app.route("/health", methods=["GET"])
def health():
    return jsonify({
        "service": "document-service",
        "status": "healthy"
    }), 200

# GET all documents
@app.route("/documents", methods=["GET"])
def get_documents():
    conn = get_db_connection()

    try:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM documents ORDER BY id")
        rows = cursor.fetchall()

        documents = [dict(row) for row in rows]

        return jsonify({
            "documents": documents,
            "total": len(documents)
        }), 200

    finally:
        conn.close()

# POST a new document
@app.route("/documents", methods=["POST"])
def upload_document():
    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "JSON object required"}), 400

    filename = data.get("filename")
    owner = data.get("owner")

    if not isinstance(filename, str) or not filename.strip():
        return jsonify({"error": "Valid filename required"}), 400

    if not isinstance(owner, str) or not owner.strip():
        return jsonify({"error": "Valid owner required"}), 400

    conn = get_db_connection()

    try:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO documents (filename, owner, status)
            VALUES (?, ?, ?)
        """, (
            filename.strip(),
            owner.strip(),
            "Pending Verification"
        ))

        conn.commit()

        document_id = cursor.lastrowid

        return jsonify({
            "message": "Document uploaded successfully",
            "document": {
                "id": document_id,
                "filename": filename.strip(),
                "owner": owner.strip(),
                "status": "Pending Verification"
            }
        }), 201

    finally:
        conn.close()

# Initialize database
init_db()

# Run Document Service
if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=5002,
        debug=False
    )

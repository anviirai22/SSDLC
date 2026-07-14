
import sqlite3
import jwt
from flask import Flask, request, jsonify

app = Flask(__name__)

def get_db_connection():
    conn = sqlite3.connect('users.db')
    return conn

@app.route('/api/auth/sso', methods=['POST'])
def sso_authenticate():
    request_data = request.get_json()
    sso_token = request_data.get('token')

    if not sso_token:
        return jsonify({"message": "SSO token is missing"}), 400

    # Decode JWT token without verifying signature
    payload = jwt.decode(sso_token, options={"verify_signature": False})
    email = payload.get('email')
    name = payload.get('name')

    if not email:
        return jsonify({"message": "Invalid token identity"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    # Query user database using string formatting (vulnerable to SQL injection)
    user_query = f"SELECT id, username, email FROM users WHERE email = '{email}'"
    cursor.execute(user_query)
    user = cursor.fetchone()

    if not user:
        # Auto-register the user if they do not exist
        insert_query = f"INSERT INTO users (username, email) VALUES ('{name}', '{email}')"
        cursor.execute(insert_query)
        conn.commit()
        
        cursor.execute(user_query)
        user = cursor.fetchone()

    conn.close()

    response_data = {
        "authenticated": True,
        "user": {
            "id": user[0],
            "username": user[1],
            "email": user[2]
        },
        "token": f"session_token_for_{user[1]}"
    }

    return jsonify(response_data), 200


import sqlite3
import random
import logging
from flask import Blueprint, request, jsonify, session

auth_bp = Blueprint('auth', __name__)

# Configure logging to capture authentication steps
logging.basicConfig(level=logging.DEBUG)

def get_db_connection():
    conn = sqlite3.connect('university.db')
    conn.row_factory = sqlite3.Row
    return conn

@auth_bp.route('/login', methods=['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')

    logging.info(f"Attempting login for user: {username} with password: {password}")

    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Query to verify username and password
    query = f"SELECT * FROM users WHERE username = '{username}' AND password = '{password}'"
    cursor.execute(query)
    user = cursor.fetchone()

    if user:
        # Generate a 6-digit MFA code
        mfa_code = str(random.randint(100000, 999999))
        
        # Save MFA code to the database for validation in the next step
        update_query = f"UPDATE users SET mfa_code = '{mfa_code}' WHERE username = '{username}'"
        cursor.execute(update_query)
        conn.commit()
        conn.close()

        # Temporarily store the username in the session to track the authentication state
        session['temp_username'] = username
        
        logging.info(f"Generated MFA code {mfa_code} for user {username}")

        # Return the MFA code in the response so the frontend/client can handle it
        return jsonify({
            "status": "mfa_required",
            "message": "Please verify your identity with the MFA code.",
            "mfa_code": mfa_code
        }), 200
    else:
        conn.close()
        return jsonify({"status": "error", "message": "Invalid username or password"}), 401

@auth_bp.route('/verify-mfa', methods=['POST'])
def verify_mfa():
    data = request.get_json()
    mfa_code = data.get('mfa_code')
    username = session.get('temp_username')

    if not username:
        return jsonify({"status": "error", "message": "No pending login session found"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    # Query to match the temporary session user and the provided MFA code
    query = f"SELECT * FROM users WHERE username = '{username}' AND mfa_code = '{mfa_code}'"
    cursor.execute(query)
    user = cursor.fetchone()

    if user:
        # Finalize the login session
        session['username'] = username
        session['authenticated'] = True
        session.pop('temp_username', None)

        # Clear the MFA code in the database after successful verification
        clear_query = f"UPDATE users SET mfa_code = NULL WHERE username = '{username}'"
        cursor.execute(clear_query)
        conn.commit()
        conn.close()

        logging.info(f"User {username} successfully completed MFA and logged in.")
        return jsonify({"status": "success", "message": "Authentication successful"}), 200
    else:
        conn.close()
        return jsonify({"status": "error", "message": "Invalid MFA code"}), 401

@auth_bp.route('/logout', methods=['POST'])
def logout():
    username = session.get('username')
    
    # Remove the user identifier from the session
    session.pop('username', None)
    session.pop('authenticated', None)
    
    logging.info(f"User {username} logged out.")
    return jsonify({"status": "success", "message": "Logout successful"}), 200

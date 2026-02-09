from flask import Flask, request, jsonify
from flask_cors import CORS
import uuid
from datetime import datetime, timedelta
from typing import Optional
import os
import sqlite3
from dataclasses import dataclass
from contextlib import contextmanager
import bcrypt
from jose import jwt
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import random
import string

# Create Flask app
app = Flask(__name__)
CORS(app)  # Enable CORS for all routes

# Configuration
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'your-super-secret-key-change-in-production')
ALGORITHM = "HS256"
ACCESS_TOKEN_EXPIRE_MINUTES = 30


# Simple data classes instead of SQLModel
@dataclass
class User:
    id: str
    email: str
    hashed_password: str
    is_verified: bool
    email_verification_code: Optional[str]
    email_verified_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime

@dataclass
class Task:
    id: int
    user_id: str
    title: str
    description: Optional[str]
    completed: bool
    created_at: datetime
    updated_at: datetime

# Simple database functions using sqlite3
DATABASE_PATH = os.getenv("DATABASE_PATH", "todo.db")

def init_db():
    conn = sqlite3.connect(DATABASE_PATH)
    cursor = conn.cursor()

    # Create users table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id TEXT PRIMARY KEY,
            email TEXT UNIQUE NOT NULL,
            hashed_password TEXT NOT NULL,
            is_verified BOOLEAN DEFAULT 0,
            email_verification_code TEXT,
            email_verified_at TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
    ''')

    # Check if the new columns exist and add them if they don't
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]

    if 'is_verified' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN is_verified BOOLEAN DEFAULT 0")
    if 'email_verification_code' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN email_verification_code TEXT")
    if 'email_verified_at' not in columns:
        cursor.execute("ALTER TABLE users ADD COLUMN email_verified_at TEXT")

    # Create tasks table if it doesn't exist
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id TEXT NOT NULL,
            title TEXT NOT NULL,
            description TEXT,
            completed BOOLEAN DEFAULT 0,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')

    conn.commit()
    conn.close()

@contextmanager
def get_db():
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row  # This allows accessing columns by name
    try:
        yield conn
    finally:
        conn.close()

# Helper functions
def hash_password(password: str) -> str:
    return bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return bcrypt.checkpw(plain_password.encode('utf-8'), hashed_password.encode('utf-8'))

def create_access_token(data: dict):
    to_encode = data.copy()
    # Add expiration
    expire = datetime.utcnow()
    from datetime import timedelta
    expire += timedelta(minutes=ACCESS_TOKEN_EXPIRE_MINUTES)
    to_encode.update({"exp": expire})
    encoded_jwt = jwt.encode(to_encode, app.config['SECRET_KEY'], algorithm=ALGORITHM)
    return encoded_jwt

def decode_token(token: str):
    try:
        payload = jwt.decode(token, app.config['SECRET_KEY'], algorithms=[ALGORITHM])
        user_id: str = payload.get("sub")
        if user_id is None:
            return None
        return payload
    except jwt.JWTError:
        return None

def generate_verification_code(length=6):
    """Generate a random verification code"""
    return ''.join(random.choices(string.digits, k=length))

def send_verification_email(email: str, verification_code: str):
    """Send verification email with the verification code"""
    # For development, we'll print the code to console
    # In production, you would use a real email service
    print(f"Verification code for {email}: {verification_code}")

    # Uncomment and configure the following for production use:
    # try:
    #     msg = MIMEMultipart()
    #     msg['From'] = os.getenv('EMAIL_USER', 'your-email@gmail.com')
    #     msg['To'] = email
    #     msg['Subject'] = "Email Verification Code"

    #     body = f"Your verification code is: {verification_code}"
    #     msg.attach(MIMEText(body, 'plain'))

    #     server = smtplib.SMTP('smtp.gmail.com', 587)
    #     server.starttls()
    #     server.login(os.getenv('EMAIL_USER'), os.getenv('EMAIL_PASSWORD'))
    #     text = msg.as_string()
    #     server.sendmail(os.getenv('EMAIL_USER'), email, text)
    #     server.quit()
    #     return True
    # except Exception as e:
    #     print(f"Error sending email: {str(e)}")
    #     return False

# Routes
@app.route("/")
def read_root():
    return jsonify({"message": "Todo API is running!"})

@app.route("/api/v1/auth/register", methods=["POST"])
def register():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    user_id = str(uuid.uuid4())
    hashed_pwd = hash_password(password)
    created_at = datetime.utcnow()
    verification_code = generate_verification_code()

    with get_db() as conn:
        cursor = conn.cursor()

        # Check if user already exists
        cursor.execute("SELECT id FROM users WHERE email = ?", (email,))
        existing_user = cursor.fetchone()

        if existing_user:
            return jsonify({"error": "User already exists"}), 400

        # Create new user with email verification code
        cursor.execute("""
            INSERT INTO users (id, email, hashed_password, is_verified, email_verification_code, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (user_id, email, hashed_pwd, False, verification_code, created_at.isoformat(), created_at.isoformat()))

        conn.commit()

        # Send verification email
        send_verification_email(email, verification_code)

        return jsonify({
            "id": user_id,
            "email": email,
            "is_verified": False,
            "created_at": created_at.isoformat(),
            "updated_at": created_at.isoformat()
        }), 201

@app.route("/api/v1/auth/login", methods=["POST"])
def login():
    data = request.get_json()
    email = data.get("email")
    password = data.get("password")

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user_row = cursor.fetchone()

        if not user_row or not verify_password(password, user_row['hashed_password']):
            return jsonify({"error": "Invalid credentials"}), 401

        # Removed email verification requirement for login
        # Check if user is verified (optional - just for info)
        # if not user_row['is_verified']:
        #     return jsonify({"error": "Email not verified. Please verify your email address."}), 401

        token = create_access_token(data={"sub": user_row['id']})
        return jsonify({
            "access_token": token,
            "token_type": "bearer",
            "user": {
                "id": user_row['id'],
                "email": user_row['email'],
                "is_verified": bool(user_row['is_verified']),
                "created_at": user_row['created_at'],
                "updated_at": user_row['updated_at']
            }
        })

@app.route("/api/v1/auth/send-verification", methods=["POST"])
def send_verification():
    data = request.get_json()
    email = data.get("email")

    if not email:
        return jsonify({"error": "Email is required"}), 400

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ?", (email,))
        user_row = cursor.fetchone()

        if not user_row:
            return jsonify({"error": "User not found"}), 404

        # Generate new verification code
        verification_code = generate_verification_code()

        # Update the verification code in the database
        cursor.execute("""
            UPDATE users
            SET email_verification_code = ?, updated_at = ?
            WHERE email = ?
        """, (verification_code, datetime.utcnow().isoformat(), email))

        conn.commit()

        # Send verification email
        send_verification_email(email, verification_code)

        return jsonify({"message": "Verification code sent successfully"}), 200

@app.route("/api/v1/auth/verify-email", methods=["POST"])
def verify_email():
    data = request.get_json()
    email = data.get("email")
    code = data.get("code")

    if not email or not code:
        return jsonify({"error": "Email and verification code are required"}), 400

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE email = ? AND email_verification_code = ?", (email, code))
        user_row = cursor.fetchone()

        if not user_row:
            return jsonify({"error": "Invalid verification code"}), 400

        # Update user as verified
        verified_at = datetime.utcnow()
        cursor.execute("""
            UPDATE users
            SET is_verified = 1, email_verified_at = ?, email_verification_code = NULL, updated_at = ?
            WHERE email = ?
        """, (verified_at.isoformat(), verified_at.isoformat(), email))

        conn.commit()

        return jsonify({"message": "Email verified successfully"}), 200

@app.route("/api/v1/tasks/", methods=["GET"])
def get_tasks():
    # Verify JWT token
    token = None
    auth_header = request.headers.get('Authorization')
    if auth_header:
        try:
            token = auth_header.split(" ")[1]  # Extract token after "Bearer "
        except IndexError:
            return jsonify({"error": "Invalid token format"}), 401

    if not token:
        return jsonify({"error": "No token provided"}), 401

    # Decode the token to get user ID
    payload = decode_token(token)
    if not payload:
        return jsonify({"error": "Invalid or expired token"}), 401

    user_id = payload.get("sub")
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM tasks WHERE user_id = ? ORDER BY created_at DESC", (user_id,))
        tasks = cursor.fetchall()

        result = []
        for task in tasks:
            result.append({
                "id": task['id'],
                "user_id": task['user_id'],
                "title": task['title'],
                "description": task['description'],
                "completed": bool(task['completed']),
                "created_at": task['created_at'],
                "updated_at": task['updated_at']
            })

        return jsonify(result)

@app.route("/api/v1/tasks/", methods=["POST"])
def create_task():
    # Verify JWT token
    token = None
    auth_header = request.headers.get('Authorization')
    if auth_header:
        try:
            token = auth_header.split(" ")[1]  # Extract token after "Bearer "
        except IndexError:
            return jsonify({"error": "Invalid token format"}), 401

    if not token:
        return jsonify({"error": "No token provided"}), 401

    # Decode the token to get user ID
    payload = decode_token(token)
    if not payload:
        return jsonify({"error": "Invalid or expired token"}), 401

    user_id = payload.get("sub")
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401

    data = request.get_json()
    title = data.get("title")
    description = data.get("description", "")
    created_at = datetime.utcnow()

    with get_db() as conn:
        cursor = conn.cursor()

        cursor.execute("""
            INSERT INTO tasks (user_id, title, description, completed, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
        """, (user_id, title, description, False, created_at.isoformat(), created_at.isoformat()))

        task_id = cursor.lastrowid
        conn.commit()

        return jsonify({
            "id": task_id,
            "user_id": user_id,
            "title": title,
            "description": description,
            "completed": False,
            "created_at": created_at.isoformat(),
            "updated_at": created_at.isoformat()
        }), 201


@app.route("/api/v1/tasks/<int:task_id>", methods=["PUT"])
def update_task(task_id):
    # Verify JWT token
    token = None
    auth_header = request.headers.get('Authorization')
    if auth_header:
        try:
            token = auth_header.split(" ")[1]  # Extract token after "Bearer "
        except IndexError:
            return jsonify({"error": "Invalid token format"}), 401

    if not token:
        return jsonify({"error": "No token provided"}), 401

    # Decode the token to get user ID
    payload = decode_token(token)
    if not payload:
        return jsonify({"error": "Invalid or expired token"}), 401

    user_id = payload.get("sub")
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401

    data = request.get_json()
    title = data.get("title")
    description = data.get("description")
    completed = data.get("completed")

    with get_db() as conn:
        cursor = conn.cursor()

        # First check if the task belongs to the user
        cursor.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        task = cursor.fetchone()

        if not task:
            return jsonify({"error": "Task not found or access denied"}), 404

        # Build update query dynamically based on provided fields
        update_fields = []
        update_values = []

        if title is not None:
            update_fields.append("title = ?")
            update_values.append(title)
        if description is not None:
            update_fields.append("description = ?")
            update_values.append(description)
        if completed is not None:
            # Convert boolean to integer for SQLite (0 for False, 1 for True)
            completed_value = 1 if completed else 0
            update_fields.append("completed = ?")
            update_values.append(completed_value)

        update_fields.append("updated_at = ?")
        update_values.append(datetime.utcnow().isoformat())

        if update_fields:
            update_query = f"UPDATE tasks SET {', '.join(update_fields)} WHERE id = ? AND user_id = ?"
            update_values.extend([task_id, user_id])

            cursor.execute(update_query, update_values)
            conn.commit()

        # Return the updated task
        cursor.execute("SELECT * FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        updated_task = cursor.fetchone()

        if updated_task:
            return jsonify({
                "id": updated_task['id'],
                "user_id": updated_task['user_id'],
                "title": updated_task['title'],
                "description": updated_task['description'],
                "completed": bool(updated_task['completed']),  # Convert SQLite integer back to boolean
                "created_at": updated_task['created_at'],
                "updated_at": updated_task['updated_at']
            })
        else:
            return jsonify({"error": "Task not found"}), 404


@app.route("/api/v1/tasks/<int:task_id>", methods=["DELETE"])
def delete_task(task_id):
    # Verify JWT token
    token = None
    auth_header = request.headers.get('Authorization')
    if auth_header:
        try:
            token = auth_header.split(" ")[1]  # Extract token after "Bearer "
        except IndexError:
            return jsonify({"error": "Invalid token format"}), 401

    if not token:
        return jsonify({"error": "No token provided"}), 401

    # Decode the token to get user ID
    payload = decode_token(token)
    if not payload:
        return jsonify({"error": "Invalid or expired token"}), 401

    user_id = payload.get("sub")
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401

    with get_db() as conn:
        cursor = conn.cursor()

        # Check if the task exists and belongs to the user
        cursor.execute("SELECT id FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        task = cursor.fetchone()

        if not task:
            return jsonify({"error": "Task not found or access denied"}), 404

        # Delete the task
        cursor.execute("DELETE FROM tasks WHERE id = ? AND user_id = ?", (task_id, user_id))
        conn.commit()

        return jsonify({"message": "Task deleted successfully"}), 200


@app.route("/api/v1/auth/me", methods=["GET"])
def get_current_user():
    # Verify JWT token
    token = None
    auth_header = request.headers.get('Authorization')
    if auth_header:
        try:
            token = auth_header.split(" ")[1]  # Extract token after "Bearer "
        except IndexError:
            return jsonify({"error": "Invalid token format"}), 401

    if not token:
        return jsonify({"error": "No token provided"}), 401

    # Decode the token to get user ID
    payload = decode_token(token)
    if not payload:
        return jsonify({"error": "Invalid or expired token"}), 401

    user_id = payload.get("sub")
    if not user_id:
        return jsonify({"error": "Invalid token"}), 401

    with get_db() as conn:
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        user_row = cursor.fetchone()

        if not user_row:
            return jsonify({"error": "User not found"}), 404

        return jsonify({
            "id": user_row['id'],
            "email": user_row['email'],
            "is_verified": bool(user_row['is_verified']),
            "created_at": user_row['created_at'],
            "updated_at": user_row['updated_at']
        })


if __name__ == "__main__":
    init_db()
    app.run(debug=True, host="0.0.0.0", port=8000)
from flask import Flask, request, jsonify, send_from_directory
from flask_mysqldb import MySQL
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

# MySQL Configuration
app.config['MYSQL_HOST'] = 'localhost'
app.config['MYSQL_USER'] = 'root'
app.config['MYSQL_PASSWORD'] = 'Swayamshree'
app.config['MYSQL_DB'] = 'notesdb'

mysql = MySQL(app)

# Serve frontend
@app.route('/')
def serve_app():
    return send_from_directory('static', 'index.html')


# ===========================
# USER REGISTER
# ===========================
@app.route('/register', methods=['POST'])
def register():
    data = request.json
    username = data['username']
    password = data['password']

    hashed_password = generate_password_hash(password)

    cur = mysql.connection.cursor()
    cur.execute("INSERT INTO users (username, password) VALUES (%s, %s)",
                (username, hashed_password))
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "User registered successfully"})


# ===========================
# USER LOGIN
# ===========================
@app.route('/login', methods=['POST'])
def login():
    data = request.json
    username = data['username']
    password = data['password']

    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM users WHERE username=%s", (username,))
    user = cur.fetchone()
    cur.close()

    if user and check_password_hash(user[2], password):
        return jsonify({"message": "Login successful", "user_id": user[0]})
    else:
        return jsonify({"message": "Invalid credentials"}), 401


# ===========================
# ADD NOTE
# ===========================
@app.route('/notes', methods=['POST'])
def add_note():
    data = request.json
    title = data['title']
    content = data['content']
    user_id = data['user_id']

    cur = mysql.connection.cursor()
    cur.execute(
        "INSERT INTO notes (title, content, user_id) VALUES (%s, %s, %s)",
        (title, content, user_id)
    )
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Note added successfully"})


# ===========================
# GET NOTES (USER SPECIFIC)
# ===========================
@app.route('/notes/<int:user_id>', methods=['GET'])
def get_notes(user_id):
    cur = mysql.connection.cursor()
    cur.execute("SELECT * FROM notes WHERE user_id=%s", (user_id,))
    notes = cur.fetchall()
    cur.close()

    return jsonify(notes)


# ===========================
# UPDATE NOTE
# ===========================
@app.route('/notes/<int:id>', methods=['PUT'])
def update_note(id):
    data = request.json
    title = data['title']
    content = data['content']

    cur = mysql.connection.cursor()
    cur.execute(
        "UPDATE notes SET title=%s, content=%s WHERE id=%s",
        (title, content, id)
    )
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Note updated successfully"})


# ===========================
# DELETE NOTE
# ===========================
@app.route('/notes/<int:id>', methods=['DELETE'])
def delete_note(id):
    cur = mysql.connection.cursor()
    cur.execute("DELETE FROM notes WHERE id=%s", (id,))
    mysql.connection.commit()
    cur.close()

    return jsonify({"message": "Note deleted successfully"})


if __name__ == '__main__':
    app.run(debug=True)
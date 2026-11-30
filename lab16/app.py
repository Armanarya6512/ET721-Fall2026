import os
from flask import Flask, render_template, request, jsonify
import mysql.connector
from werkzeug.utils import secure_filename

app = Flask(__name__)

# -----------------------
# Configuration
# -----------------------
app.config['UPLOAD_FOLDER'] = 'static/uploads'
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif'}

# -----------------------
# MYSQL Connections
# -----------------------
db_config = {
    'host': 'localhost',
    'user': 'flaskuser',
    'password': 'password123',
    'database': 'image_app'
}

def get_db_connection():
    return mysql.connector.connect(**db_config)

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

# -----------------------
# LOADING PAGE
# -----------------------
@app.route('/')
def index():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM images ORDER BY uploaded_at DESC")
    images = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('index.html', images=images)

# ----------------------
# UPLOAD IMAGE ROUTE
# ---------------------
@app.route('/upload', methods=['POST'])
def upload_image():
    if 'image' not in request.files:
        return jsonify({'error': 'No file found'}), 400

    file = request.files['image']

    if file.filename == "":
        return jsonify({'error': 'No selected file'}), 400

    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
        file.save(filepath)

        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute('INSERT INTO images(filename) VALUES (%s)', (filename,))
        conn.commit()
        cursor.close()
        conn.close()

        return jsonify({'message': 'Image uploaded successfully'})

    return jsonify({'error': 'Invalid file type!'}), 400

# -----------------------
# DELETE IMAGE 
# -----------------------
@app.route('/delete/<int:id>', methods=['DELETE'])
def delete_image(id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('SELECT filename FROM images WHERE id = %s', (id,))
    image = cursor.fetchone()

    if not image:
        cursor.close()
        conn.close()
        return jsonify({'error': 'Image not found'}), 404

    cursor.execute('DELETE FROM images WHERE id = %s', (id,))
    conn.commit()
    cursor.close()
    conn.close()

    filepath = os.path.join(app.config['UPLOAD_FOLDER'], image['filename'])
    if os.path.exists(filepath):
        os.remove(filepath)

    return jsonify({'message': 'Image deleted successfully'})

# -----------------------
# RUN APP
# -----------------------
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

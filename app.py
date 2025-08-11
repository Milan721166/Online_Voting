# from flask import Flask, request, jsonify, render_template, redirect, url_for, flash, session, send_from_directory
# from flask_sqlalchemy import SQLAlchemy
# import cv2
# import numpy as np
# import os
# import time
# import base64
# import mysql.connector
# import re
# import uuid
# from werkzeug.security import generate_password_hash, check_password_hash
# from werkzeug.utils import secure_filename
# import logging
# from flask_bcrypt import Bcrypt
# from flask_cors import CORS

# # Initialize Flask app
# app = Flask(__name__, static_folder='static')
# app.secret_key = 'supersecretkey'

# bcrypt = Bcrypt(app)

# UPLOAD_FOLDER = 'static/uploads'
# ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
# app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# # Database connection
# def get_db_connection():
#     conn = mysql.connector.connect(
#         host='localhost',
#         user='root',  # Change if using a different user
#         password='Milan@721166',
#         database='voter_system'
#     )
#     return conn

# @app.route('/')
# def home():
#     return render_template('home.html')

# # Function to generate unique voter ID
# def generate_voter_id():
#     return "VOTER" + str(uuid.uuid4().int)[:6]

# @app.route('/voter_register', methods=['GET', 'POST'])
# def voter_register():
#     if request.method == 'POST':
#         try:
#             data = request.get_json()  # Parse JSON data
#             print("Received data:", data)  # Debug: Log received data

#             # Validate inputs
#             if not data:
#                 return jsonify({'error': 'No data received!'}), 400

#             name = data.get('name')
#             email = data.get('email')
#             password = data.get('password')
#             image_data = data.get('captured_image')

#             if not name or not email or not password or not image_data:
#                 return jsonify({'error': 'All fields are required!'}), 400

#             if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
#                 return jsonify({'error': 'Invalid email format!'}), 400

#             # Decode base64 image
#             if not image_data.startswith('data:image/jpeg;base64,'):
#                 return jsonify({'error': 'Invalid image format!'}), 400

#             image_data = image_data.split(',')[1]  # Remove the data URL prefix
#             image_bytes = base64.b64decode(image_data)
#             image_np = np.frombuffer(image_bytes, dtype=np.uint8)
#             image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)

#             if image is None:
#                 return jsonify({'error': 'Failed to decode image!'}), 400

#             # Save image
#             filename = secure_filename(f"{name.replace(' ', '_')}.jpg")
#             image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
#             cv2.imwrite(image_path, image)

#             # Hash the password
#             hashed_password = generate_password_hash(password)

#             # Generate voter ID
#             voter_id = generate_voter_id()

#             # Insert into the database
#             conn = get_db_connection()
#             cursor = conn.cursor()
#             cursor.execute(
#                 "INSERT INTO voters (voter_id, name, email, password, image_path, status) VALUES (%s, %s, %s, %s, %s, %s)",
#                 (voter_id, name, email, hashed_password, image_path, 'pending')
#             )
#             conn.commit()
#             cursor.close()
#             conn.close()

#             return jsonify({'success': 'Voter registered successfully! Await admin approval.'}), 200

#         except mysql.connector.Error as e:
#             print("Database error:", e)  # Debug: Log database error
#             return jsonify({'error': f"Database error: {e}"}), 500

#         except Exception as e:
#             print("An error occurred:", e)  # Debug: Log general error
#             return jsonify({'error': f"An error occurred: {e}"}), 500

#     return render_template('voter_register.html')

# # Admin Panel
# @app.route('/admin/login', methods=['GET', 'POST'])
# def admin_login():
#     if request.method == 'POST':
#         username = request.form.get('username')
#         password = request.form.get('password')

#         if not username or not password:
#             return jsonify({"success": False, "message": "Username and password are required."})

#         conn = get_db_connection()
#         cursor = conn.cursor(dictionary=True)
#         cursor.execute("SELECT * FROM admin WHERE username = %s AND password = %s", (username, password))
#         user = cursor.fetchone()
#         cursor.close()
#         conn.close()

#         if user:
#             session['admin_logged_in'] = True
#             session['admin_username'] = username
#             return jsonify({"success": True, "message": "Login successful!"})
#         else:
#             return jsonify({"success": False, "message": "Invalid username or password."})

#     return render_template('admin_login.html')

# # Admin Dashboard
# @app.route('/admin/dashboard')
# def admin_dashboard():
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     conn = get_db_connection()
#     cursor = conn.cursor(dictionary=True)

#     # Fetch voters and correct image paths
#     cursor.execute("SELECT * FROM voters")
#     voters = cursor.fetchall()
#     for voter in voters:
#         if voter.get('image_path'):
#             image_filename = os.path.basename(voter['image_path'])
#             voter['image_path'] = url_for('static', filename=f"uploads/{image_filename}")

#     # Fetch candidates
#     cursor.execute("SELECT * FROM candidates")
#     candidates = cursor.fetchall()
#     for candidate in candidates:
#         if candidate.get('face_image'):
#             image_filename = os.path.basename(candidate['face_image'])
#             candidate['face_image'] = url_for('static', filename=f"uploads/{image_filename}")

#     # Fetch voting status
#     cursor.execute("SELECT * FROM voting_status")
#     voting_status = cursor.fetchone()
#     is_voting_active = voting_status['is_active'] if voting_status else 0

#     cursor.close()
#     conn.close()

#     return render_template('admin_dashboard.html', voters=voters, candidates=candidates, is_voting_active=is_voting_active)

# # Approve Voter
# @app.route('/admin/approve_voter/<voter_id>')
# def approve_voter(voter_id):
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("UPDATE voters SET status = 'approved' WHERE voter_id = %s", (voter_id,))
#     conn.commit()
#     cursor.close()
#     conn.close()
#     flash('Voter approved successfully!', 'success')
#     return redirect(url_for('admin_dashboard'))

# # Reject Voter
# @app.route('/admin/reject_voter/<voter_id>')
# def reject_voter(voter_id):
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("UPDATE voters SET status = 'rejected' WHERE voter_id = %s", (voter_id,))
#     conn.commit()
#     cursor.close()
#     conn.close()
#     flash('Voter rejected successfully!', 'success')
#     return redirect(url_for('admin_dashboard'))

# # Approve Candidate
# @app.route('/admin/approve_candidate/<candidate_id>')
# def approve_candidate(candidate_id):
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("UPDATE candidates SET status = 'approved' WHERE id = %s", (candidate_id,))
#     conn.commit()
#     cursor.close()
#     conn.close()
#     flash('Candidate approved successfully!', 'success')
#     return redirect(url_for('admin_dashboard'))

# # Reject Candidate
# @app.route('/admin/reject_candidate/<candidate_id>')
# def reject_candidate(candidate_id):
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("UPDATE candidates SET status = 'rejected' WHERE id = %s", (candidate_id,))
#     conn.commit()
#     cursor.close()
#     conn.close()
#     flash('Candidate rejected successfully!', 'success')
#     return redirect(url_for('admin_dashboard'))

# # Start Vote
# @app.route('/admin/start_vote')
# def start_vote():
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("UPDATE voting_status SET is_active = 1 WHERE id = 1")
#     conn.commit()
#     cursor.close()
#     conn.close()
#     flash('Voting started successfully!', 'success')
#     return redirect(url_for('admin_dashboard'))

# # Stop Vote
# @app.route('/admin/stop_vote')
# def stop_vote():
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     conn = get_db_connection()
#     cursor = conn.cursor()
#     cursor.execute("UPDATE voting_status SET is_active = 0 WHERE id = 1")
#     conn.commit()
#     cursor.close()
#     conn.close()
#     flash('Voting stopped successfully!', 'success')
#     return redirect(url_for('admin_dashboard'))

# # Show Results
# @app.route('/admin/show_results')
# def show_results():
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     conn = get_db_connection()
#     cursor = conn.cursor(dictionary=True)
#     cursor.execute('''
#         SELECT candidates.name, COUNT(votes.id) AS vote_count
#         FROM candidates
#         LEFT JOIN votes ON candidates.id = votes.candidate_id
#         GROUP BY candidates.id
#     ''')
#     results = cursor.fetchall()
#     cursor.close()
#     conn.close()
#     return render_template('results.html', results=results)

# # Public Results
# @app.route('/admin/public_results')
# def public_results():
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     return redirect(url_for('show_results'))

# @app.route('/admin/delete_voter/<voter_id>', methods=['GET'])
# def delete_voter(voter_id):
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()

#         # Fetch the image path before deleting the voter
#         cursor.execute("SELECT image_path FROM voters WHERE voter_id = %s", (voter_id,))
#         voter = cursor.fetchone()

#         if voter and voter[0]:  # If the voter exists and has an image
#             image_path = voter[0]
#             if os.path.exists(image_path):
#                 os.remove(image_path)  # Delete the image file

#         # Delete the voter from the database
#         cursor.execute("DELETE FROM voters WHERE voter_id = %s", (voter_id,))
#         conn.commit()
#         flash('Voter deleted successfully!', 'success')

#     except mysql.connector.Error as e:
#         print(f"Database error: {e}")
#         flash('An error occurred while deleting the voter.', 'error')
#     except Exception as e:
#         print(f"Unexpected error: {e}")
#         flash('An error occurred while deleting the voter.', 'error')
#     finally:
#         if cursor:
#             cursor.close()
#         if conn:
#             conn.close()

#     return redirect(url_for('admin_dashboard'))
# @app.route('/admin/delete_candidate/<candidate_id>', methods=['GET'])
# def delete_candidate(candidate_id):
#     if not session.get('admin_logged_in'):
#         return redirect(url_for('admin_login'))

#     try:
#         conn = get_db_connection()
#         cursor = conn.cursor()

#         # Fetch the face_image path before deleting the candidate
#         cursor.execute("SELECT face_image FROM candidates WHERE id = %s", (candidate_id,))
#         candidate = cursor.fetchone()

#         if candidate and candidate[0]:  # If the candidate exists and has an image
#             face_image = candidate[0]
#             if os.path.exists(face_image):
#                 os.remove(face_image)  # Delete the image file

#         # Delete the candidate from the database
#         cursor.execute("DELETE FROM candidates WHERE id = %s", (candidate_id,))
#         conn.commit()
#         flash('Candidate deleted successfully!', 'success')

#     except mysql.connector.Error as e:
#         print(f"Database error: {e}")
#         flash('An error occurred while deleting the candidate.', 'error')
#     except Exception as e:
#         print(f"Unexpected error: {e}")
#         flash('An error occurred while deleting the candidate.', 'error')
#     finally:
#         if cursor:
#             cursor.close()
#         if conn:
#             conn.close()

#     return redirect(url_for('admin_dashboard'))
# @app.route('/forgot_password', methods=['GET', 'POST'])
# def forgot_password():
#     if request.method == 'POST':
#         email = request.form.get('email')
#         # Add logic to handle password reset here
#         flash('If an account exists with that email, a password reset link has been sent.', 'info')
#         return redirect(url_for('voter_login'))
    
#     return render_template('forgot_password.html')  # You'll need to create this template

# # Admin Logout
# @app.route('/admin/logout')
# def admin_logout():
#     session.pop('admin_logged_in', None)
#     session.pop('admin_username', None)
#     flash('You have been logged out.', 'success')
#     return redirect(url_for('admin_login'))

# # Voter login route
# @app.route('/voter_login', methods=['GET', 'POST'])
# def voter_login():
#     if request.method == 'POST':
#         data = request.get_json()
#         name = data.get('name')
#         email = data.get('email')

#         if not name or not email:
#             return jsonify({"success": False, "message": "Name and email are required."}), 400

#         try:
#             conn = get_db_connection()
#             cursor = conn.cursor(dictionary=True)
#             query = "SELECT * FROM voters WHERE name = %s AND email = %s"
#             cursor.execute(query, (name, email))
#             voter = cursor.fetchone()

#             if voter:
#                 session['voter_logged_in'] = True
#                 session['voter_id'] = voter['id']
#                 return jsonify({
#                     "success": True,
#                     "message": "Login successful!",
#                     "voter_id": voter['id']
#                 }), 200
#             else:
#                 return jsonify({
#                     "success": False,
#                     "message": "Invalid name or email."
#                 }), 401
#         except mysql.connector.Error as err:
#             return jsonify({
#                 "success": False,
#                 "message": f"Database error: {err}"
#             }), 500
#         finally:
#             cursor.close()
#             conn.close()

#     return render_template('voter_login.html')

# # Voter Dashboard
# @app.route('/voter/dashboard')
# def voter_dashboard():
#     if 'voter_logged_in' in session and session['voter_logged_in']:
#         voter_id = session.get('voter_id')

#         conn = get_db_connection()
#         cursor = conn.cursor(dictionary=True)

#         # Fetch voter details
#         cursor.execute("SELECT name, voter_id FROM voters WHERE id = %s", (voter_id,))
#         voter = cursor.fetchone()

#         # Fetch all candidates
#         cursor.execute("SELECT id, name FROM candidates WHERE status = 'approved'")
#         candidates = cursor.fetchall()

#         # Fetch voting status
#         cursor.execute("SELECT is_active FROM voting_status WHERE id = 1")
#         voting_status = cursor.fetchone()
#         is_voting_active = voting_status['is_active'] if voting_status else 0

#         cursor.close()
#         conn.close()

#         return render_template('voter_dashboard.html', voter=voter, candidates=candidates, is_voting_active=is_voting_active)
#     else:
#         return redirect(url_for('voter_login'))

# # Candidate Register
# # @app.route('/candidate_register', methods=['GET', 'POST'])
# # def candidate_register():
# #     if request.method == 'POST':
# #         try:
# #             data = request.get_json()
# #             print("Received data:", data)  # Debugging log

# #             # Validate input fields
# #             if not data:
# #                 return jsonify({'error': 'No data received!'}), 400

# #             election_id = data.get('election_id')
# #             name = data.get('name')
# #             email = data.get('email')
# #             party = data.get('party')
# #             image_data = data.get('captured_image')

# #             if not election_id or not name or not email or not image_data:
# #                 return jsonify({'error': 'All fields are required!'}), 400

# #             if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
# #                 return jsonify({'error': 'Invalid email format!'}), 400

# #             # Decode base64 image
# #             if not image_data.startswith('data:image/jpeg;base64,'):
# #                 return jsonify({'error': 'Invalid image format!'}), 400

# #             image_data = image_data.split(',')[1]  # Remove the data URL prefix
# #             image_bytes = base64.b64decode(image_data)
# #             image_np = np.frombuffer(image_bytes, dtype=np.uint8)
# #             image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)

# #             if image is None:
# #                 return jsonify({'error': 'Failed to decode image!'}), 400

# #             # Save image
# #             filename = secure_filename(f"{name.replace(' ', '_')}.jpg")
# #             face_image = os.path.join(app.config['UPLOAD_FOLDER'], filename)
# #             cv2.imwrite(face_image, image)

# #             # Insert into the database with status = 'pending'
# #             status = 'pending'  # Default status for new candidates
# #             conn = get_db_connection()
# #             cursor = conn.cursor()
# #             cursor.execute(
# #                 "INSERT INTO candidates (election_id, name, email, party, face_image, status) VALUES (%s, %s, %s, %s, %s, %s)",
# #                 (election_id, name, email, party, face_image, status)
# #             )
# #             conn.commit()
# #             cursor.close()
# #             conn.close()

# #             return jsonify({'success': 'Candidate registered successfully! Await admin approval.', 'status': status}), 200

# #         except mysql.connector.Error as e:
# #             print("Database error:", e)
# #             return jsonify({'error': f"Database error: {e}"}), 500

# #         except Exception as e:
# #             print("An error occurred:", e)
# #             return jsonify({'error': f"An error occurred: {e}"}), 500

# #     return render_template('candidate_register.html')
# @app.route('/candidate_register', methods=['GET', 'POST'])
# def candidate_register():
#     if request.method == 'POST':
#         try:
#             data = request.get_json()
#             print("Received data:", data)  # Debugging log

#             # Validate input fields
#             if not data:
#                 return jsonify({'error': 'No data received!'}), 400

#             election_id = data.get('election_id')
#             name = data.get('name')
#             email = data.get('email')
#             party = data.get('party')
            
#             image_data = data.get('captured_image')

#             if not election_id or not name or not email or not image_data:
#                 return jsonify({'error': 'All fields are required!'}), 400

#             if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
#                 return jsonify({'error': 'Invalid email format!'}), 400

#             # Decode base64 image (accept both JPEG and PNG)
#             if not (image_data.startswith('data:image/jpeg;base64,') or
#                     image_data.startswith('data:image/png;base64,')):
#                 return jsonify({'error': 'Invalid image format! Only JPEG or PNG allowed.'}), 400

#             # Extract the base64 data
#             image_data = image_data.split(',')[1]  # Remove the data URL prefix
#             image_bytes = base64.b64decode(image_data)
#             image_np = np.frombuffer(image_bytes, dtype=np.uint8)
#             image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)

#             if image is None:
#                 return jsonify({'error': 'Failed to decode image!'}), 400

#             # Save image as JPEG (convert if it was PNG)
#             filename = secure_filename(f"{name.replace(' ', '_')}_{int(time.time())}.jpg")
#             face_image = os.path.join(app.config['UPLOAD_FOLDER'], filename)
#             cv2.imwrite(face_image, image, [cv2.IMWRITE_JPEG_QUALITY, 90])

#             # Insert into the database with status = 'pending'
#             status = 'pending'  # Default status for new candidates
#             conn = get_db_connection()
#             cursor = conn.cursor()
            
#             # CORRECTED LINE: Removed one '%s' to match the number of columns.
#             cursor.execute(
#                 "INSERT INTO candidates (election_id, name, email, party, face_image, status) VALUES (%s, %s, %s, %s, %s, %s)",
#                 (election_id, name, email, party, face_image, status)
#             )
            
#             conn.commit()
#             cursor.close()
#             conn.close()

#             return jsonify({'success': 'Candidate registered successfully! Await admin approval.', 'status': status}), 200

#         except mysql.connector.Error as e:
#             print("Database error:", e)
#             return jsonify({'error': f"Database error: {e}"}), 500

#         except Exception as e:
#             print("An error occurred:", e)
#             return jsonify({'error': f"An error occurred: {e}"}), 500

#     return render_template('candidate_register.html')
# @app.route('/cast_vote', methods=['POST'])
# def cast_vote():
#     if request.method == 'POST':
#         voter_id = request.form.get('voter_id')  # This should be a string like 'VOTER164008'
#         candidate_id = request.form.get('candidate_id')  # This should be an integer
#         election_id = 1  # Replace with the actual election ID

#         print(f"Debug: Voter ID = {voter_id}, Candidate ID = {candidate_id}, Election ID = {election_id}")  # Debugging

#         try:
#             conn = get_db_connection()
#             cursor = conn.cursor()

#             # Check if the voter has already voted
#             cursor.execute("SELECT has_voted FROM voters WHERE voter_id = %s", (voter_id,))
#             voter = cursor.fetchone()

#             if voter and voter[0]:  # If voter has already voted
#                 flash("You have already voted.", "error")
#             else:
#                 # Record the vote
#                 cursor.execute(
#                     "INSERT INTO votes (voter_id, candidate_id, election_id) VALUES (%s, %s, %s)",
#                     (voter_id, candidate_id, election_id)
#                 )
#                 # Update the voter's status to "has_voted"
#                 cursor.execute("UPDATE voters SET has_voted = TRUE WHERE voter_id = %s", (voter_id,))
#                 conn.commit()  # Commit the transaction
#                 flash("Your vote has been recorded. Thank you!", "success")

#         except mysql.connector.Error as e:
#             print(f"Database error: {e}")  # Debugging
#             flash("An error occurred while processing your vote. Please try again.", "error")
#         except Exception as e:
#             print(f"Unexpected error: {e}")  # Debugging
#             flash("An error occurred while processing your vote. Please try again.", "error")
#         finally:
#             if cursor:
#                 cursor.close()
#             if conn:
#                 conn.close()

#     # Redirect to the voter dashboard
#     return redirect(url_for('voter_dashboard'))

# # Candidate Login Route
# # @app.route('/candidate_login', methods=['GET', 'POST'])
# # def candidate_login():
# #     if request.method == 'POST':
# #         name = request.form['name']
# #         conn = get_db_connection()
# #         cursor = conn.cursor()
# #         cursor.execute("SELECT status FROM candidates WHERE name = %s", (name,))
# #         candidate = cursor.fetchone()
# #         cursor.close()
# #         conn.close()

# #         if candidate and candidate[0] == 'approved':
# #             session['candidate'] = name
# #             return redirect(url_for('home'))
# #         flash('Login failed or application pending.', 'danger')
# #     return render_template('candidate_login.html')

# @app.route('/candidate_login', methods=['GET', 'POST'])
# def candidate_login():
#     if request.method == 'POST':
#         name = request.form.get('name') # Use .get() to avoid key errors

#         if not name:
#             flash('Name is required.', 'danger')
#             return render_template('candidate_login.html')

#         try:
#             conn = get_db_connection()
#             cursor = conn.cursor()
            
#             # The query uses a placeholder (%s) to prevent SQL injection.
#             cursor.execute("SELECT status FROM candidates WHERE name = %s", (name,))
#             candidate = cursor.fetchone()
            
#             cursor.close()
#             conn.close()

#             if candidate and candidate[0] == 'approved':
#                 session['candidate'] = name
#                 flash(f'Welcome, {name}!', 'success')
#                 return redirect(url_for('home'))
#             else:
#                 flash('Login failed or your application is pending approval.', 'danger')
        
#         except Exception as e:
#             # General error handling for database issues
#             flash('An error occurred. Please try again later.', 'danger')
#             print(f"Database error: {e}") # Log the error for debugging
    
#     return render_template('candidate_login.html')

# # Static Files Route
# @app.route('/static/<path:filename>')
# def static_files(filename):
#     return send_from_directory('static', filename)

# if __name__ == '__main__':
#     app.run(debug=True)









from flask import Flask, request, jsonify, render_template, redirect, url_for, flash, session, send_from_directory
from flask_sqlalchemy import SQLAlchemy
import cv2
import numpy as np
import os
import time
import base64
import mysql.connector
import re
import uuid
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import logging
from flask_bcrypt import Bcrypt
from flask_cors import CORS

# Initialize Flask app
app = Flask(__name__, static_folder='static')
app.secret_key = 'supersecretkey'

bcrypt = Bcrypt(app)

UPLOAD_FOLDER = 'static/uploads'
ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Database connection
def get_db_connection():
    """Establishes a connection to the MySQL database."""
    conn = mysql.connector.connect(
        host='localhost',
        user='root',  # Change if using a different user
        password='Milan@721166',
        database='voter_system'
    )
    return conn

@app.route('/')
def home():
    """The main home page route."""
    return render_template('home.html')

# Function to generate unique voter ID
def generate_voter_id():
    """Generates a unique voter ID."""
    return "VOTER" + str(uuid.uuid4().int)[:6]

@app.route('/voter_register', methods=['GET', 'POST'])
def voter_register():
    """Handles new voter registration."""
    if request.method == 'POST':
        try:
            data = request.get_json()  # Parse JSON data
            print("Received data:", data)  # Debug: Log received data

            # Validate inputs
            if not data:
                return jsonify({'error': 'No data received!'}), 400

            name = data.get('name')
            email = data.get('email')
            password = data.get('password')
            image_data = data.get('captured_image')

            if not name or not email or not password or not image_data:
                return jsonify({'error': 'All fields are required!'}), 400

            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                return jsonify({'error': 'Invalid email format!'}), 400

            # Decode base64 image
            if not image_data.startswith('data:image/jpeg;base64,'):
                return jsonify({'error': 'Invalid image format!'}), 400

            image_data = image_data.split(',')[1]  # Remove the data URL prefix
            image_bytes = base64.b64decode(image_data)
            image_np = np.frombuffer(image_bytes, dtype=np.uint8)
            image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)

            if image is None:
                return jsonify({'error': 'Failed to decode image!'}), 400

            # Save image
            filename = secure_filename(f"{name.replace(' ', '_')}.jpg")
            image_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            cv2.imwrite(image_path, image)

            # Hash the password
            hashed_password = generate_password_hash(password)

            # Generate voter ID
            voter_id = generate_voter_id()

            # Insert into the database
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO voters (voter_id, name, email, password, image_path, status) VALUES (%s, %s, %s, %s, %s, %s)",
                (voter_id, name, email, hashed_password, image_path, 'pending')
            )
            conn.commit()
            cursor.close()
            conn.close()

            return jsonify({'success': 'Voter registered successfully! Await admin approval.'}), 200

        except mysql.connector.Error as e:
            print("Database error:", e)  # Debug: Log database error
            return jsonify({'error': f"Database error: {e}"}), 500

        except Exception as e:
            print("An error occurred:", e)  # Debug: Log general error
            return jsonify({'error': f"An error occurred: {e}"}), 500

    return render_template('voter_register.html')

# Admin Panel
@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    """Handles admin login."""
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')

        if not username or not password:
            return jsonify({"success": False, "message": "Username and password are required."})

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("SELECT * FROM admin WHERE username = %s AND password = %s", (username, password))
        user = cursor.fetchone()
        cursor.close()
        conn.close()

        if user:
            session['admin_logged_in'] = True
            session['admin_username'] = username
            return jsonify({"success": True, "message": "Login successful!"})
        else:
            return jsonify({"success": False, "message": "Invalid username or password."})

    return render_template('admin_login.html')

# Admin Dashboard
@app.route('/admin/dashboard')
def admin_dashboard():
    """Displays the admin dashboard with voter and candidate data."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)

    # Fetch voters and correct image paths
    cursor.execute("SELECT * FROM voters")
    voters = cursor.fetchall()
    for voter in voters:
        if voter.get('image_path'):
            image_filename = os.path.basename(voter['image_path'])
            voter['image_path'] = url_for('static', filename=f"uploads/{image_filename}")

    # Fetch candidates
    cursor.execute("SELECT * FROM candidates")
    candidates = cursor.fetchall()
    for candidate in candidates:
        if candidate.get('face_image'):
            image_filename = os.path.basename(candidate['face_image'])
            candidate['face_image'] = url_for('static', filename=f"uploads/{image_filename}")

    # Fetch voting status
    cursor.execute("SELECT * FROM voting_status")
    voting_status = cursor.fetchone()
    is_voting_active = voting_status['is_active'] if voting_status else 0

    cursor.close()
    conn.close()

    return render_template('admin_dashboard.html', voters=voters, candidates=candidates, is_voting_active=is_voting_active)

# Approve Voter
@app.route('/admin/approve_voter/<voter_id>')
def approve_voter(voter_id):
    """Approves a voter."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE voters SET status = 'approved' WHERE voter_id = %s", (voter_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Voter approved successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# Reject Voter
@app.route('/admin/reject_voter/<voter_id>')
def reject_voter(voter_id):
    """Rejects a voter."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE voters SET status = 'rejected' WHERE voter_id = %s", (voter_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Voter rejected successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# Approve Candidate
@app.route('/admin/approve_candidate/<candidate_id>')
def approve_candidate(candidate_id):
    """Approves a candidate."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE candidates SET status = 'approved' WHERE id = %s", (candidate_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Candidate approved successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# Reject Candidate
@app.route('/admin/reject_candidate/<candidate_id>')
def reject_candidate(candidate_id):
    """Rejects a candidate."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE candidates SET status = 'rejected' WHERE id = %s", (candidate_id,))
    conn.commit()
    cursor.close()
    conn.close()
    flash('Candidate rejected successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# Start Vote
@app.route('/admin/start_vote')
def start_vote():
    """Activates voting."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE voting_status SET is_active = 1 WHERE id = 1")
    conn.commit()
    cursor.close()
    conn.close()
    flash('Voting started successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# Stop Vote
@app.route('/admin/stop_vote')
def stop_vote():
    """Deactivates voting."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("UPDATE voting_status SET is_active = 0 WHERE id = 1")
    conn.commit()
    cursor.close()
    conn.close()
    flash('Voting stopped successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

# Show Results
@app.route('/admin/show_results')
def show_results():
    """Displays voting results for the admin."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute('''
        SELECT candidates.name, COUNT(votes.id) AS vote_count
        FROM candidates
        LEFT JOIN votes ON candidates.id = votes.candidate_id
        GROUP BY candidates.id
    ''')
    results = cursor.fetchall()
    cursor.close()
    conn.close()
    return render_template('results.html', results=results)

# Public Results
@app.route('/admin/public_results')
def public_results():
    """Redirects to the admin results page."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    return redirect(url_for('show_results'))

@app.route('/admin/delete_voter/<voter_id>', methods=['GET'])
def delete_voter(voter_id):
    """Deletes a voter and their associated image."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch the image path before deleting the voter
        cursor.execute("SELECT image_path FROM voters WHERE voter_id = %s", (voter_id,))
        voter = cursor.fetchone()

        if voter and voter[0]:  # If the voter exists and has an image
            image_path = voter[0]
            if os.path.exists(image_path):
                os.remove(image_path)  # Delete the image file

        # Delete the voter from the database
        cursor.execute("DELETE FROM voters WHERE voter_id = %s", (voter_id,))
        conn.commit()
        flash('Voter deleted successfully!', 'success')

    except mysql.connector.Error as e:
        print(f"Database error: {e}")
        flash('An error occurred while deleting the voter.', 'error')
    except Exception as e:
        print(f"Unexpected error: {e}")
        flash('An error occurred while deleting the voter.', 'error')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for('admin_dashboard'))
@app.route('/admin/delete_candidate/<candidate_id>', methods=['GET'])
def delete_candidate(candidate_id):
    """Deletes a candidate and their associated image."""
    if not session.get('admin_logged_in'):
        return redirect(url_for('admin_login'))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Fetch the face_image path before deleting the candidate
        cursor.execute("SELECT face_image FROM candidates WHERE id = %s", (candidate_id,))
        candidate = cursor.fetchone()

        if candidate and candidate[0]:  # If the candidate exists and has an image
            face_image = candidate[0]
            if os.path.exists(face_image):
                os.remove(face_image)  # Delete the image file

        # Delete the candidate from the database
        cursor.execute("DELETE FROM candidates WHERE id = %s", (candidate_id,))
        conn.commit()
        flash('Candidate deleted successfully!', 'success')

    except mysql.connector.Error as e:
        print(f"Database error: {e}")
        flash('An error occurred while deleting the candidate.', 'error')
    except Exception as e:
        print(f"Unexpected error: {e}")
        flash('An error occurred while deleting the candidate.', 'error')
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for('admin_dashboard'))
@app.route('/forgot_password', methods=['GET', 'POST'])
def forgot_password():
    """Handles password reset requests."""
    if request.method == 'POST':
        email = request.form.get('email')
        # Add logic to handle password reset here
        flash('If an account exists with that email, a password reset link has been sent.', 'info')
        return redirect(url_for('voter_login'))
    
    return render_template('forgot_password.html')  # You'll need to create this template

# Admin Logout
@app.route('/admin/logout')
def admin_logout():
    """Logs out the admin."""
    session.pop('admin_logged_in', None)
    session.pop('admin_username', None)
    flash('You have been logged out.', 'success')
    return redirect(url_for('admin_login'))

# Voter login route
@app.route('/voter_login', methods=['GET', 'POST'])
def voter_login():
    """Handles voter login."""
    if request.method == 'POST':
        data = request.get_json()
        name = data.get('name')
        email = data.get('email')

        if not name or not email:
            return jsonify({"success": False, "message": "Name and email are required."}), 400

        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            query = "SELECT * FROM voters WHERE name = %s AND email = %s"
            cursor.execute(query, (name, email))
            voter = cursor.fetchone()

            if voter:
                session['voter_logged_in'] = True
                session['voter_id'] = voter['id']
                return jsonify({
                    "success": True,
                    "message": "Login successful!",
                    "voter_id": voter['id']
                }), 200
            else:
                return jsonify({
                    "success": False,
                    "message": "Invalid name or email."
                }), 401
        except mysql.connector.Error as err:
            return jsonify({
                "success": False,
                "message": f"Database error: {err}"
            }), 500
        finally:
            if cursor:
                cursor.close()
            if conn:
                conn.close()

    return render_template('voter_login.html')

# Voter Dashboard
@app.route('/voter/dashboard')
def voter_dashboard():
    """Displays the voter dashboard."""
    if 'voter_logged_in' in session and session['voter_logged_in']:
        voter_id = session.get('voter_id')

        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)

        # Fetch voter details
        cursor.execute("SELECT name, voter_id FROM voters WHERE id = %s", (voter_id,))
        voter = cursor.fetchone()

        # Fetch all candidates
        cursor.execute("SELECT id, name FROM candidates WHERE status = 'approved'")
        candidates = cursor.fetchall()

        # Fetch voting status
        cursor.execute("SELECT is_active FROM voting_status WHERE id = 1")
        voting_status = cursor.fetchone()
        is_voting_active = voting_status['is_active'] if voting_status else 0

        cursor.close()
        conn.close()

        return render_template('voter_dashboard.html', voter=voter, candidates=candidates, is_voting_active=is_voting_active)
    else:
        return redirect(url_for('voter_login'))

# Candidate Register
@app.route('/candidate_register', methods=['GET', 'POST'])
def candidate_register():
    """Handles new candidate registration."""
    if request.method == 'POST':
        try:
            data = request.get_json()
            print("Received data:", data)  # Debugging log

            # Validate input fields
            if not data:
                return jsonify({'error': 'No data received!'}), 400

            election_id = data.get('election_id')
            name = data.get('name')
            email = data.get('email')
            party = data.get('party')
            
            image_data = data.get('captured_image')

            if not election_id or not name or not email or not image_data:
                return jsonify({'error': 'All fields are required!'}), 400

            if not re.match(r"[^@]+@[^@]+\.[^@]+", email):
                return jsonify({'error': 'Invalid email format!'}), 400

            # Decode base64 image (accept both JPEG and PNG)
            if not (image_data.startswith('data:image/jpeg;base64,') or
                    image_data.startswith('data:image/png;base64,')):
                return jsonify({'error': 'Invalid image format! Only JPEG or PNG allowed.'}), 400

            # Extract the base64 data
            image_data = image_data.split(',')[1]  # Remove the data URL prefix
            image_bytes = base64.b64decode(image_data)
            image_np = np.frombuffer(image_bytes, dtype=np.uint8)
            image = cv2.imdecode(image_np, cv2.IMREAD_COLOR)

            if image is None:
                return jsonify({'error': 'Failed to decode image!'}), 400

            # Save image as JPEG (convert if it was PNG)
            filename = secure_filename(f"{name.replace(' ', '_')}_{int(time.time())}.jpg")
            face_image = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            cv2.imwrite(face_image, image, [cv2.IMWRITE_JPEG_QUALITY, 90])

            # Insert into the database with status = 'pending'
            status = 'pending'  # Default status for new candidates
            conn = get_db_connection()
            cursor = conn.cursor()
            
            # CORRECTED LINE: Removed one '%s' to match the number of columns.
            cursor.execute(
                "INSERT INTO candidates (election_id, name, email, party, face_image, status) VALUES (%s, %s, %s, %s, %s, %s)",
                (election_id, name, email, party, face_image, status)
            )
            
            conn.commit()
            cursor.close()
            conn.close()

            return jsonify({'success': 'Candidate registered successfully! Await admin approval.', 'status': status}), 200

        except mysql.connector.Error as e:
            print("Database error:", e)
            return jsonify({'error': f"Database error: {e}"}), 500

        except Exception as e:
            print("An error occurred:", e)
            return jsonify({'error': f"An error occurred: {e}"}), 500

    return render_template('candidate_register.html')

# ... other code ...

@app.route('/candidate_login', methods=['GET', 'POST'])
def candidate_login():
    if request.method == 'POST':
        name = request.form.get('name')
        
        if not name:
            flash('Name is required.', 'danger')
            return render_template('candidate_login.html')

        conn = None
        cursor = None
        try:
            conn = get_db_connection()
            cursor = conn.cursor(dictionary=True)
            
            # Execute the query
            cursor.execute("SELECT * FROM candidates WHERE name = %s", (name,))
            
            # **FIX:** Fetch all results to clear the result set buffer
            candidates = cursor.fetchall()
            candidate = candidates[0] if candidates else None
            
            if candidate and candidate['status'] == 'approved':
                session['candidate_name'] = name
                flash(f'Welcome, {name}!', 'success')
                return redirect(url_for('candidate_dashboard'))
            else:
                flash('Login failed or your application is pending approval.', 'danger')
        
        except mysql.connector.Error as e:
            flash('An error occurred. Please try again later.', 'danger')
            print(f"Database error: {e}")
        finally:
            if cursor:
                # The cursor can now be safely closed
                cursor.close()
            if conn:
                conn.close()
            
    return render_template('candidate_login.html')

# ... other code ...
@app.route('/candidate_dashboard')
def candidate_dashboard():
    """
    Displays the candidate dashboard.
    Requires the candidate to be logged in.
    """
    candidate_name = session.get('candidate_name')
    if not candidate_name:
        # If the candidate is not in the session, redirect to the login page
        flash('Please log in to access the dashboard.', 'info')
        return redirect(url_for('candidate_login'))
    
    conn = None
    cursor = None
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Fetch the full candidate record from the database
        cursor.execute("SELECT * FROM candidates WHERE name = %s", (candidate_name,))
        
        # FIX: Fetch all results to clear the result set buffer
        candidates = cursor.fetchall()
        
        # Get the first candidate from the list, or None if the list is empty
        candidate = candidates[0] if candidates else None
        
        if candidate:
            return render_template('candidate_dashboard.html', candidate=candidate)
        else:
            # This case should ideally not happen if the login was successful
            flash('Candidate data not found.', 'danger')
            return redirect(url_for('candidate_login'))
            
    except mysql.connector.Error as e:
        flash('An error occurred while fetching your data.', 'danger')
        print(f"Database error: {e}")
        return redirect(url_for('candidate_login'))
    finally:
        if cursor:
            # The cursor can now be safely closed
            cursor.close()
        if conn:
            conn.close()
@app.route('/cast_vote', methods=['POST'])
def cast_vote():
    """Handles the submission of a vote."""
    voter_id = session.get('voter_id') # Get voter_id from session
    candidate_id = request.form.get('candidate_id')
    election_id = 1 

    if not voter_id:
        flash("You are not logged in as a voter.", "error")
        return redirect(url_for('voter_login'))

    if not candidate_id:
        flash("Please select a candidate to vote for.", "error")
        return redirect(url_for('voter_dashboard'))

    try:
        conn = get_db_connection()
        cursor = conn.cursor()

        # Check if the voter has already voted
        cursor.execute("SELECT has_voted FROM voters WHERE id = %s", (voter_id,))
        voter = cursor.fetchone()

        if voter and voter[0]:
            flash("You have already voted.", "error")
        else:
            # Record the vote
            cursor.execute(
                "INSERT INTO votes (voter_id, candidate_id, election_id) VALUES (%s, %s, %s)",
                (voter_id, candidate_id, election_id)
            )
            # Update the voter's status
            cursor.execute("UPDATE voters SET has_voted = TRUE WHERE id = %s", (voter_id,))
            conn.commit()
            flash("Your vote has been recorded. Thank you!", "success")

    except mysql.connector.Error as e:
        print(f"Database error: {e}")
        flash("An error occurred while processing your vote. Please try again.", "error")
    except Exception as e:
        print(f"Unexpected error: {e}")
        flash("An error occurred while processing your vote. Please try again.", "error")
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

    return redirect(url_for('voter_dashboard'))


# Static Files Route
@app.route('/static/<path:filename>')
def static_files(filename):
    """Serves static files."""
    return send_from_directory('static', filename)

if __name__ == '__main__':
    app.run(debug=True)

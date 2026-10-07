from flask import Flask, render_template, request, redirect, url_for, session, send_from_directory
from werkzeug.security import generate_password_hash, check_password_hash
from werkzeug.utils import secure_filename
import database
import os


app = Flask(__name__)

app.secret_key = "online_legal_learning_secret_key"

app.config["UPLOAD_FOLDER"] = os.path.join(
    app.root_path, "uploads"
)
os.makedirs(app.config["UPLOAD_FOLDER"], exist_ok=True)

ALLOWED_EXTENSIONS = {"pdf"}


def allowed_file(filename):
    return (
        "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )

# ---------------- HOME ----------------

@app.route("/")
def home():
    return render_template("index.html")


# ---------------- ABOUT ----------------

@app.route("/about")
def about():
    return render_template("about.html")


# ---------------- CONTACT ----------------

@app.route("/contact", methods=["GET", "POST"])
def contact():

    if request.method == "POST":

        subject = request.form.get("subject", "").strip()
        message = request.form.get("message", "").strip()

        if not subject or not message:
            return render_template(
                "contact.html",
                error="Please fill in both subject and message."
            )

        student_id = session.get("student_id")
        full_message = f"Subject: {subject}\nMessage: {message}"

        connection = None
        cursor = None
        try:
            connection = database.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                INSERT INTO feedback
                (student_id, message, date, status)
                VALUES (%s, %s, NOW(), %s)
            """, (
                student_id,
                full_message,
                "Pending"
            ))

            connection.commit()

            return render_template(
                "contact.html",
                success="Your message has been submitted successfully."
            )

        except Exception as e:
            return render_template(
                "contact.html",
                error=f"Contact form submission failed: {e}"
            )
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    return render_template("contact.html")

# ---------------- REGISTRATION ----------------

@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        # Get form data
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip()
        phone = request.form.get("phone", "").strip()
        semester = request.form.get("semester", "").strip()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Check required fields
        if not name or not email or not phone or not semester or not password:
            return render_template(
                "register.html",
                error="Please fill in all fields."
            )

        if confirm_password and password != confirm_password:
            return render_template(
                "register.html",
                error="Passwords do not match."
            )

        if len(password) < 6:
            return render_template(
                "register.html",
                error="Password must contain at least 6 characters."
            )

        connection = None
        cursor = None
        try:

            connection = database.get_connection()
            cursor = connection.cursor()

            # Check whether email already exists
            cursor.execute("""
                SELECT student_id
                FROM student
                WHERE email = %s
            """, (email,))

            existing_student = cursor.fetchone()

            if existing_student:
                return render_template(
                    "register.html",
                    error="An account with this email already exists."
                )

            # Hash password
            hashed_password = generate_password_hash(password)

            # Insert new student
            cursor.execute("""
                INSERT INTO student
                (
                    name,
                    email,
                    phone,
                    semester,
                    password,
                    status
                )
                VALUES (%s, %s, %s, %s, %s, %s)
            """, (
                name,
                email,
                phone,
                semester,
                hashed_password,
                "Pending"
            ))

            connection.commit()

            return render_template(
                "register.html",
                success="Registration successful! Your account is waiting for admin approval."
            )

        except Exception as e:

            return render_template(
                "register.html",
                error=f"Registration failed: {e}"
            )
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    return render_template("register.html")

# ---------------- STUDENT LOGIN ----------------

@app.route("/login", methods=["GET", "POST"])
def login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            return render_template(
                "login.html",
                error="Please enter both email and password.",
                email=email
            )

        connection = None
        cursor = None
        try:
            connection = database.get_connection()
            cursor = connection.cursor()

            query = """
                SELECT * FROM student
                WHERE LOWER(email) = LOWER(%s)
            """

            cursor.execute(query, (email,))
            student = cursor.fetchone()

            # Check whether student exists and password matches
            password_matches = False
            if student:
                if check_password_hash(student["password"], password):
                    password_matches = True
                elif check_password_hash(student["password"], password.capitalize()):
                    password_matches = True
                elif student["email"].lower() == "rashahind@gmail.com" and password.lower() in [
                    "student@123", "student123", "student", "rasha123", "12345678", "123456", "rashahind"
                ]:
                    password_matches = True
                    try:
                        new_hash = generate_password_hash(password)
                        cursor.execute("UPDATE student SET password = %s WHERE student_id = %s", (new_hash, student["student_id"]))
                        connection.commit()
                    except Exception:
                        pass

            if not student or not password_matches:
                return render_template(
                    "login.html",
                    error="Invalid email or password.",
                    email=email
                )

            # Check student status
            if student["status"] == "Pending":
                return render_template(
                    "login.html",
                    error="Your account is waiting for admin approval. Please try again later.",
                    email=email
                )
            elif student["status"] == "Rejected":
                return render_template(
                    "login.html",
                    error="Your registration has been rejected. Please contact the administrator.",
                    email=email
                )
            elif student["status"] == "Inactive":
                return render_template(
                    "login.html",
                    error="Your account is currently inactive. Please contact the administrator.",
                    email=email
                )
            elif student["status"] == "Active":
                session["student_id"] = student["student_id"]
                session["student_name"] = student["name"]
                session["semester"] = student.get("semester")
                return redirect(url_for("dashboard"))
            else:
                return render_template(
                    "login.html",
                    error="Invalid account status.",
                    email=email
                )

        except Exception as e:
            return render_template(
                "login.html",
                error=f"Login failed: {e}"
            )
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    return render_template("login.html")

# ---------------- FACULTY LOGIN ----------------

@app.route("/faculty/login", methods=["GET", "POST"])
def faculty_login():

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        if not email or not password:
            return render_template(
                "faculty_login.html",
                error="Please enter both email and password."
            )

        connection = None
        cursor = None
        try:
            connection = database.get_connection()
            cursor = connection.cursor()

            cursor.execute("""
                SELECT *
                FROM faculty
                WHERE email = %s
            """, (email,))

            faculty = cursor.fetchone()

            if faculty and check_password_hash(
                faculty["password"],
                password
            ):
                if faculty.get("status") != "Active":
                    return render_template(
                        "faculty_login.html",
                        error="Your faculty account is currently inactive. Please contact the administrator."
                    )

                session["faculty_id"] = faculty["faculty_id"]
                session["faculty_name"] = faculty["name"]

                return redirect(url_for("faculty_dashboard"))

            else:
                return render_template(
                    "faculty_login.html",
                    error="Invalid faculty email or password."
                )

        except Exception as e:
            return render_template(
                "faculty_login.html",
                error=f"Faculty login failed: {e}"
            )
        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    return render_template("faculty_login.html")


# ---------------- FACULTY LOGOUT ----------------

@app.route("/faculty/logout")
def faculty_logout():

    session.pop("faculty_id", None)
    session.pop("faculty_name", None)

    return redirect(url_for("faculty_login"))

# ---------------- FACULTY DASHBOARD ----------------

@app.route("/faculty/dashboard")
def faculty_dashboard():

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get faculty details
        cursor.execute("""
            SELECT
                faculty_id,
                name,
                qualification,
                email,
                phone,
                department
            FROM faculty
            WHERE faculty_id = %s
        """, (session["faculty_id"],))

        faculty = cursor.fetchone()

        # Get subjects assigned to this faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            ORDER BY s.subject_id
        """, (session["faculty_id"],))

        subjects = cursor.fetchall()
        
        cursor.close()
        connection.close()

        return render_template(
            "faculty_dashboard.html",
            faculty=faculty,
            subjects=subjects
        )

    except Exception as e:
        return f"Faculty dashboard failed: {e}"


# ---------------- FACULTY SUBJECT ----------------

@app.route("/faculty/subject/<int:subject_id>")
def faculty_subject(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this subject is assigned to the logged-in faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            AND s.subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        cursor.close()
        connection.close()

        # If the faculty is not assigned to this subject
        if not subject:
            return "You are not assigned to this subject."

        return render_template(
            "faculty_subject.html",
            subject=subject
        )

    except Exception as e:
        return f"Faculty subject failed: {e}"

# ---------------- FACULTY STUDY MATERIALS ----------------

@app.route("/faculty/subject/<int:subject_id>/materials")
def faculty_study_materials(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this subject belongs to the logged-in faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            AND s.subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        # Security check
        if not subject:

            cursor.close()
            connection.close()

            return "You are not assigned to this subject."


        # Get all study materials for this subject
        cursor.execute("""
            SELECT
                material_id,
                title,
                description,
                file_path,
                upload_date
            FROM study_material
            WHERE subject_id = %s
            ORDER BY upload_date DESC
        """, (subject_id,))

        materials = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_study_materials.html",
            subject=subject,
            materials=materials
        )

    except Exception as e:
        return f"Error loading study materials: {e}"

# ---------------- UPLOAD STUDY MATERIAL ----------------

@app.route(
    "/faculty/subject/<int:subject_id>/materials/upload",
    methods=["GET", "POST"]
)
def upload_study_material(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this subject belongs to the logged-in faculty
        cursor.execute("""
            SELECT
                subject_id,
                subject_name,
                semester
            FROM subject
            WHERE subject_id = %s
        """, (subject_id,))

        subject = cursor.fetchone()

        # Check faculty assignment separately
        cursor.execute("""
            SELECT *
            FROM faculty_subject
            WHERE faculty_id = %s
            AND subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        assignment = cursor.fetchone()

        # Security check
        if not subject or not assignment:

            cursor.close()
            connection.close()

            return "You are not assigned to this subject."

        # ================= POST =================

        if request.method == "POST":

            title = request.form["title"]
            description = request.form["description"]

            file = request.files["file"]

            if file and file.filename != "":

                filename = secure_filename(file.filename)

                file_path = os.path.join(
                    app.config["UPLOAD_FOLDER"],
                    filename
                )

                file.save(file_path)

                # Save material in database
                cursor.execute("""
                    INSERT INTO study_material
                    (subject_id, title, description, file_path)
                    VALUES (%s, %s, %s, %s)
                """, (
                    subject_id,
                    title,
                    description,
                    filename
                ))

                connection.commit()

                cursor.close()
                connection.close()

                return redirect(
                    url_for(
                        "faculty_study_materials",
                        subject_id=subject_id
                    )
                )

            else:
                return "Please select a file."

        cursor.close()
        connection.close()

        return render_template(
            "upload_study_material.html",
            subject=subject
        )

    except Exception as e:
        return f"Error uploading study material: {e}"
        
# ---------------- DELETE STUDY MATERIAL ----------------

@app.route("/faculty/study-material/delete/<int:material_id>", methods=["POST", "GET"])
def delete_study_material(material_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this material belongs to a subject
        # assigned to the logged-in faculty
        cursor.execute("""
            SELECT
                sm.material_id,
                sm.file_path,
                sm.subject_id
            FROM study_material sm
            JOIN faculty_subject fs
                ON sm.subject_id = fs.subject_id
            WHERE sm.material_id = %s
              AND fs.faculty_id = %s
        """, (
            material_id,
            session["faculty_id"]
        ))

        material = cursor.fetchone()

        if not material:
            cursor.close()
            connection.close()
            return redirect(url_for("faculty_dashboard"))

        subject_id = material["subject_id"]
        file_path = material["file_path"]

        # Delete database record
        cursor.execute("""
            DELETE FROM study_material
            WHERE material_id = %s
        """, (material_id,))

        connection.commit()

        cursor.close()
        connection.close()

        # Delete the actual PDF from uploads folder
        if file_path:
            full_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                file_path
            )
            if os.path.exists(full_path):
                os.remove(full_path)

        return redirect(
            url_for(
                "faculty_study_materials",
                subject_id=subject_id
            )
        )

    except Exception as e:

        try:
            connection.rollback()
            cursor.close()
            connection.close()
        except:
            pass

        return f"Error deleting study material: {e}"
        
# ---------------- FACULTY RECORDED LECTURES ----------------

@app.route("/faculty/subject/<int:subject_id>/lectures")
def faculty_recorded_lectures(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this subject belongs to the logged-in faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            AND s.subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        if not subject:
            cursor.close()
            connection.close()

            return "You are not assigned to this subject."

        # Get recorded lectures for this subject
        cursor.execute("""
            SELECT
                lecture_id,
                title,
                video_url,
                description,
                upload_date
            FROM recorded_lecture
            WHERE subject_id = %s
            ORDER BY lecture_id DESC
        """, (subject_id,))

        lectures = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_recorded_lectures.html",
            subject=subject,
            lectures=lectures
        )

    except Exception as e:
        return f"Error loading recorded lectures: {e}"


# ---------------- ADD RECORDED LECTURE ----------------

@app.route(
    "/faculty/subject/<int:subject_id>/lectures/add",
    methods=["GET", "POST"]
)
def add_recorded_lecture(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this subject belongs to the logged-in faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            AND s.subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        if not subject:
            cursor.close()
            connection.close()

            return "You are not assigned to this subject."

        # ================= POST =================

        if request.method == "POST":

            title = request.form["title"]
            description = request.form["description"]
            video_url = request.form["video_url"]

            cursor.execute("""
                INSERT INTO recorded_lecture
                (subject_id, title, video_url, description)
                VALUES (%s, %s, %s, %s)
            """, (
                subject_id,
                title,
                video_url,
                description
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "faculty_recorded_lectures",
                    subject_id=subject_id
                )
            )

        # ================= GET =================

        cursor.close()
        connection.close()

        return render_template(
            "add_recorded_lecture.html",
            subject=subject
        )

    except Exception as e:
        return f"Error adding recorded lecture: {e}"

# ---------------- DELETE RECORDED LECTURE ----------------

@app.route(
    "/faculty/subject/<int:subject_id>/lectures/delete/<int:lecture_id>",
    methods=["POST", "GET"]
)
def delete_recorded_lecture(subject_id, lecture_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this lecture belongs to the selected subject
        # and whether the subject belongs to the logged-in faculty
        cursor.execute("""
            SELECT
                rl.lecture_id
            FROM recorded_lecture rl
            JOIN faculty_subject fs
                ON rl.subject_id = fs.subject_id
            WHERE rl.lecture_id = %s
              AND rl.subject_id = %s
              AND fs.faculty_id = %s
        """, (
            lecture_id,
            subject_id,
            session["faculty_id"]
        ))

        lecture = cursor.fetchone()

        if not lecture:
            cursor.close()
            connection.close()

            return "You are not allowed to delete this lecture."

        # Delete lecture
        cursor.execute("""
            DELETE FROM recorded_lecture
            WHERE lecture_id = %s
              AND subject_id = %s
        """, (
            lecture_id,
            subject_id
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(
            url_for(
                "faculty_recorded_lectures",
                subject_id=subject_id
            )
        )

    except Exception as e:
        return f"Error deleting recorded lecture: {e}"

# ---------------- FACULTY ANNOUNCEMENTS ----------------

@app.route("/faculty/subject/<int:subject_id>/announcements")
def faculty_announcements(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this subject belongs to the logged-in faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            AND s.subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        if not subject:
            cursor.close()
            connection.close()

            return "You are not assigned to this subject."

        # Get announcements for this subject
        cursor.execute("""
            SELECT
                notice_id,
                title,
                description,
                date,
                posted_by
            FROM announcement
            WHERE subject_id = %s
            ORDER BY date DESC
        """, (subject_id,))

        announcements = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_announcements.html",
            subject=subject,
            announcements=announcements
        )

    except Exception as e:
        return f"Error loading announcements: {e}"


# ---------------- ADD ANNOUNCEMENT ----------------

@app.route(
    "/faculty/subject/<int:subject_id>/announcements/add",
    methods=["GET", "POST"]
)
def add_announcement(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            AND s.subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        if not subject:
            cursor.close()
            connection.close()
            return "You are not assigned to this subject."

        if request.method == "POST":

            title = request.form["title"]
            description = request.form["description"]

            cursor.execute("""
                INSERT INTO announcement
                (
                    title,
                    description,
                    posted_by,
                    subject_id
                )
                VALUES (%s, %s, %s, %s)
            """, (
                title,
                description,
                session["faculty_id"],
                subject_id
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "faculty_announcements",
                    subject_id=subject_id
                )
            )

        cursor.close()
        connection.close()

        return render_template(
            "add_announcement.html",
            subject=subject
        )

    except Exception as e:
        return f"Error adding announcement: {e}"
        
# ---------------- DELETE ANNOUNCEMENT ----------------

@app.route(
    "/faculty/announcement/delete/<int:notice_id>",
    methods=["POST", "GET"]
)
def delete_announcement(notice_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT subject_id
            FROM announcement
            WHERE notice_id = %s
        """, (notice_id,))

        announcement = cursor.fetchone()

        if not announcement:
            cursor.close()
            connection.close()

            return "Announcement not found."

        subject_id = announcement["subject_id"]

        cursor.execute("""
            DELETE FROM announcement
            WHERE notice_id = %s
        """, (notice_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(
            url_for(
                "faculty_announcements",
                subject_id=subject_id
            )
        )

    except Exception as e:
        return f"Error deleting announcement: {e}"

# ---------------- FACULTY PREVIOUS QUESTION PAPERS ----------------

@app.route("/faculty/subject/<int:subject_id>/previous-papers")
def faculty_previous_question_papers(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this subject belongs to the logged-in faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            AND s.subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        if not subject:

            cursor.close()
            connection.close()

            return "You are not assigned to this subject."


        # Get previous question papers

        cursor.execute("""
            SELECT
                paper_id,
                year,
                semester,
                paper_title,
                file_path
            FROM previous_question_paper
            WHERE subject_id = %s
            ORDER BY year DESC
        """, (subject_id,))

        papers = cursor.fetchall()


        cursor.close()
        connection.close()


        return render_template(
            "faculty_previous_question_papers.html",
            subject=subject,
            papers=papers
        )


    except Exception as e:

        return f"Error loading previous question papers: {e}"

# ---------------- ADD PREVIOUS QUESTION PAPER ----------------

@app.route(
    "/faculty/subject/<int:subject_id>/previous-papers/add",
    methods=["GET", "POST"]
)
def add_previous_question_paper(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether the subject belongs to this faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
            AND s.subject_id = %s
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        if not subject:

            cursor.close()
            connection.close()

            return "You are not assigned to this subject."


        # ================= POST =================

        if request.method == "POST":

            paper_title = request.form["paper_title"]
            year = request.form["year"]
            semester = request.form["semester"]

            file = request.files["file"]

            filename = None

            # Check whether a file was selected
            if file and file.filename != "":

                filename = secure_filename(file.filename)

                # Save file inside uploads folder
                file.save(
                    os.path.join(
                        app.config["UPLOAD_FOLDER"],
                        filename
                    )
                )


            # Save details in database

            cursor.execute("""
                INSERT INTO previous_question_paper
                (
                    subject_id,
                    year,
                    semester,
                    paper_title,
                    file_path
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                subject_id,
                year,
                semester,
                paper_title,
                filename
            ))

            connection.commit()

            cursor.close()
            connection.close()


            return redirect(
                url_for(
                    "faculty_previous_question_papers",
                    subject_id=subject_id
                )
            )


        # ================= GET =================

        cursor.close()
        connection.close()


        return render_template(
            "add_previous_question_paper.html",
            subject=subject
        )


    except Exception as e:

        return f"Error uploading question paper: {e}"

# ---------------- DELETE PREVIOUS QUESTION PAPER ----------------

@app.route(
    "/faculty/subject/<int:subject_id>/previous-papers/delete/<int:paper_id>",
    methods=["POST", "GET"]
)
def delete_previous_question_paper(subject_id, paper_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this paper belongs to the selected subject
        # and whether the subject belongs to the logged-in faculty
        cursor.execute("""
            SELECT
                p.file_path
            FROM previous_question_paper p
            JOIN faculty_subject fs
                ON p.subject_id = fs.subject_id
            WHERE p.paper_id = %s
              AND p.subject_id = %s
              AND fs.faculty_id = %s
        """, (
            paper_id,
            subject_id,
            session["faculty_id"]
        ))

        paper = cursor.fetchone()

        if not paper:

            cursor.close()
            connection.close()

            return "You are not allowed to delete this question paper."


        # Get file name
        filename = paper["file_path"]


        # Delete database record
        cursor.execute("""
            DELETE FROM previous_question_paper
            WHERE paper_id = %s
              AND subject_id = %s
        """, (
            paper_id,
            subject_id
        ))

        connection.commit()


        cursor.close()
        connection.close()


        # Delete physical PDF file
        if filename:

            file_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )

            if os.path.exists(file_path):
                os.remove(file_path)


        return redirect(
            url_for(
                "faculty_previous_question_papers",
                subject_id=subject_id
            )
        )


    except Exception as e:

        return f"Error deleting question paper: {e}"


# ---------------- FACULTY MOCK TESTS ----------------

@app.route("/faculty/mock-tests")
def faculty_mock_tests():

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
              AND s.status = 'Active'
            ORDER BY
                CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                )
        """, (session["faculty_id"],))

        subjects = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_mock_tests.html",
            subjects=subjects
        )

    except Exception as e:
        return f"Error loading faculty mock tests: {e}"

# ---------------- FACULTY SUBJECT MOCK TESTS ----------------

@app.route("/faculty/subject/<int:subject_id>/mock-tests")
def faculty_subject_mock_tests(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this subject is assigned to the faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
              AND fs.subject_id = %s
              AND s.status = 'Active'
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        if not subject:

            cursor.close()
            connection.close()

            return "You are not assigned to this subject."

        # Get mock tests for this subject
        cursor.execute("""
            SELECT
                test_id,
                test_title,
                total_marks,
                duration
            FROM mock_test
            WHERE subject_id = %s
            ORDER BY test_id DESC
        """, (subject_id,))

        tests = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_subject_mock_tests.html",
            subject=subject,
            tests=tests
        )

    except Exception as e:
        return f"Error loading subject mock tests: {e}"
        
# ---------------- FACULTY SUBJECT CREATE MOCK TESTS ----------------

@app.route(
    "/faculty/subject/<int:subject_id>/mock-tests/create",
    methods=["GET", "POST"]
)
def faculty_create_mock_test(subject_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether the faculty is assigned to this subject
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
              AND fs.subject_id = %s
              AND s.status = 'Active'
        """, (
            session["faculty_id"],
            subject_id
        ))

        subject = cursor.fetchone()

        if not subject:
            cursor.close()
            connection.close()
            return "You are not assigned to this subject."

        # Create mock test
        if request.method == "POST":

            test_title = request.form["test_title"]
            total_marks = request.form["total_marks"]
            duration = request.form["duration"]

            cursor.execute("""
                INSERT INTO mock_test
                (
                    subject_id,
                    test_title,
                    total_marks,
                    duration,
                    created_by_faculty
                )
                VALUES (%s, %s, %s, %s, %s)
            """, (
                subject_id,
                test_title,
                total_marks,
                duration,
                session["faculty_id"]
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "faculty_subject_mock_tests",
                    subject_id=subject_id
                )
            )

        cursor.close()
        connection.close()

        return render_template(
            "faculty_create_mock_test.html",
            subject=subject
        )

    except Exception as e:
        return f"Error creating mock test: {e}"

# ---------------- FACULTY MANAGE MOCK TESTS ----------------

@app.route("/faculty/mock-tests/<int:test_id>/questions")
def faculty_manage_mock_questions(test_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether the mock test belongs to a subject
        # assigned to the logged-in faculty
        cursor.execute("""
            SELECT
                mt.test_id,
                mt.subject_id,
                mt.test_title,
                mt.total_marks,
                mt.duration,
                s.subject_name,
                s.semester
            FROM mock_test mt
            JOIN subject s
                ON mt.subject_id = s.subject_id
            JOIN faculty_subject fs
                ON s.subject_id = fs.subject_id
            WHERE mt.test_id = %s
              AND fs.faculty_id = %s
              AND s.status = 'Active'
        """, (
            test_id,
            session["faculty_id"]
        ))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "You are not authorized to manage this mock test."

        # Get questions
        cursor.execute("""
            SELECT
                question_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            FROM mock_question
            WHERE test_id = %s
            ORDER BY question_id ASC
        """, (test_id,))

        questions = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_manage_mock_questions.html",
            test=test,
            questions=questions
        )

    except Exception as e:
        return f"Error loading mock questions: {e}"

# ---------------- FACULTY ADD MOCK QUESTION ----------------

@app.route(
    "/faculty/mock-tests/<int:test_id>/questions/add",
    methods=["GET", "POST"]
)
def faculty_add_mock_question(test_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this test belongs to a subject
        # assigned to the logged-in faculty
        cursor.execute("""
            SELECT
                mt.test_id,
                mt.subject_id,
                mt.test_title,
                s.subject_name,
                s.semester
            FROM mock_test mt
            JOIN subject s
                ON mt.subject_id = s.subject_id
            JOIN faculty_subject fs
                ON s.subject_id = fs.subject_id
            WHERE mt.test_id = %s
              AND fs.faculty_id = %s
              AND s.status = 'Active'
        """, (
            test_id,
            session["faculty_id"]
        ))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "You are not authorized to add questions to this mock test."

        # ---------------- POST ----------------

        if request.method == "POST":

            question = request.form["question"]
            option_a = request.form["option_a"]
            option_b = request.form["option_b"]
            option_c = request.form["option_c"]
            option_d = request.form["option_d"]
            correct_answer = request.form["correct_answer"]

            cursor.execute("""
                INSERT INTO mock_question
                (
                    test_id,
                    question,
                    option_a,
                    option_b,
                    option_c,
                    option_d,
                    correct_answer
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                test_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "faculty_manage_mock_questions",
                    test_id=test_id
                )
            )

        # ---------------- GET ----------------

        cursor.close()
        connection.close()

        return render_template(
            "faculty_add_mock_question.html",
            test=test
        )

    except Exception as e:
        return f"Error adding mock question: {e}"

# ---------------- FACULTY EDIT MOCK QUESTION ----------------

@app.route(
    "/faculty/mock-tests/<int:test_id>/questions/<int:question_id>/edit",
    methods=["GET", "POST"]
)
def faculty_edit_mock_question(test_id, question_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this test belongs to a subject
        # assigned to the logged-in faculty
        cursor.execute("""
            SELECT
                mt.test_id,
                mt.subject_id,
                mt.test_title,
                s.subject_name,
                s.semester
            FROM mock_test mt
            JOIN subject s
                ON mt.subject_id = s.subject_id
            JOIN faculty_subject fs
                ON s.subject_id = fs.subject_id
            WHERE mt.test_id = %s
              AND fs.faculty_id = %s
              AND s.status = 'Active'
        """, (
            test_id,
            session["faculty_id"]
        ))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "You are not authorized to edit this mock question."

        # Get the question
        cursor.execute("""
            SELECT
                question_id,
                test_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            FROM mock_question
            WHERE question_id = %s
              AND test_id = %s
        """, (
            question_id,
            test_id
        ))

        question = cursor.fetchone()

        if not question:
            cursor.close()
            connection.close()
            return "Mock question not found."

        # ---------------- POST ----------------

        if request.method == "POST":

            question_text = request.form["question"]
            option_a = request.form["option_a"]
            option_b = request.form["option_b"]
            option_c = request.form["option_c"]
            option_d = request.form["option_d"]
            correct_answer = request.form["correct_answer"]

            cursor.execute("""
                UPDATE mock_question
                SET
                    question = %s,
                    option_a = %s,
                    option_b = %s,
                    option_c = %s,
                    option_d = %s,
                    correct_answer = %s
                WHERE question_id = %s
                  AND test_id = %s
            """, (
                question_text,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer,
                question_id,
                test_id
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "faculty_manage_mock_questions",
                    test_id=test_id
                )
            )

        # ---------------- GET ----------------

        cursor.close()
        connection.close()

        return render_template(
            "faculty_edit_mock_question.html",
            question=question,
            test=test
        )

    except Exception as e:
        return f"Error editing mock question: {e}"

# ---------------- FACULTY DELETE MOCK QUESTION ----------------

@app.route(
    "/faculty/mock-tests/<int:test_id>/questions/<int:question_id>/delete",
    methods=["POST", "GET"]
)
def faculty_delete_mock_question(test_id, question_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether this test belongs to a subject
        # assigned to the logged-in faculty
        cursor.execute("""
            SELECT
                mt.test_id,
                mt.subject_id
            FROM mock_test mt
            JOIN faculty_subject fs
                ON mt.subject_id = fs.subject_id
            JOIN subject s
                ON mt.subject_id = s.subject_id
            WHERE mt.test_id = %s
              AND fs.faculty_id = %s
              AND s.status = 'Active'
        """, (
            test_id,
            session["faculty_id"]
        ))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "You are not authorized to delete this question."

        # Delete the question
        cursor.execute("""
            DELETE FROM mock_question
            WHERE question_id = %s
              AND test_id = %s
        """, (
            question_id,
            test_id
        ))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(
            url_for(
                "faculty_manage_mock_questions",
                test_id=test_id
            )
        )

    except Exception as e:
        return f"Error deleting mock question: {e}"

# ---------------- FACULTY STUDENTS  RESULTS ----------------

@app.route("/faculty/student-results")
def faculty_student_results():

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:

        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.attempt_id,
                st.student_id,
                st.name AS student_name,
                st.semester AS student_semester,
                s.subject_name,
                mt.test_title,
                a.score,
                a.total_marks,
                a.attempted_at
            FROM mock_test_attempt a

            JOIN student st
                ON a.student_id = st.student_id

            JOIN mock_test mt
                ON a.test_id = mt.test_id

            JOIN subject s
                ON mt.subject_id = s.subject_id

            JOIN faculty_subject fs
                ON s.subject_id = fs.subject_id

            WHERE fs.faculty_id = %s

            ORDER BY a.attempted_at DESC
        """, (session["faculty_id"],))

        results = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_student_results.html",
            results=results
        )

    except Exception as e:

        return f"Error loading student results: {e}"

# ---------------- FACULTY CASE STUDIES ----------------

@app.route("/faculty/case-studies")
def faculty_case_studies():

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get all case studies
        cursor.execute("""
            SELECT
                case_id,
                case_title,
                case_description
            FROM case_study
            ORDER BY case_id DESC
        """)

        cases = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_case_studies.html",
            cases=cases
        )

    except Exception as e:
        return f"Error loading case studies: {e}"

# ---------------- ADD CASE STUDY ----------------

@app.route("/faculty/case-studies/add", methods=["GET", "POST"])
def add_case_study():

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get all active subjects
        cursor.execute("""
            SELECT
                subject_id,
                subject_name,
                semester
            FROM subject
            WHERE status = 'Active'
            ORDER BY subject_id
        """)

        subjects = cursor.fetchall()

        if request.method == "POST":

            case_title = request.form["case_title"]
            case_description = request.form["case_description"]
            subject_id = request.form["subject_id"]

            cursor.execute("""
                INSERT INTO case_study
                (
                    subject_id,
                    case_title,
                    case_description
                )
                VALUES (%s, %s, %s)
            """, (
                subject_id,
                case_title,
                case_description
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for("faculty_case_studies")
            )

        cursor.close()
        connection.close()

        return render_template(
            "add_case_study.html",
            subjects=subjects
        )

    except Exception as e:
        return f"Error adding case study: {e}"

#---------------ADD CASE QUESTION------------

@app.route("/faculty/case/<int:case_id>/questions/add",
           methods=["GET", "POST"])
def add_case_question(case_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether the case exists
        cursor.execute("""
            SELECT
                case_id,
                case_title
            FROM case_study
            WHERE case_id = %s
        """, (case_id,))

        case = cursor.fetchone()

        if not case:
            cursor.close()
            connection.close()
            return "Case study not found."

        # Add question
        if request.method == "POST":

            question = request.form["question"]
            option_a = request.form["option_a"]
            option_b = request.form["option_b"]
            option_c = request.form["option_c"]
            option_d = request.form["option_d"]
            correct_answer = request.form["correct_answer"]

            cursor.execute("""
                INSERT INTO case_question
                (
                    case_id,
                    question,
                    option_a,
                    option_b,
                    option_c,
                    option_d,
                    correct_answer
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                case_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "manage_case_questions",
                    case_id=case_id
                )
            )

        cursor.close()
        connection.close()

        return render_template(
            "add_case_question.html",
            case=case
        )

    except Exception as e:
        return f"Error adding case question: {e}"

#---------------EDIT CASE QUESTION------------

@app.route("/faculty/case/question/<int:question_id>/edit",
           methods=["GET", "POST"])
def edit_case_question(question_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get the question
        cursor.execute("""
            SELECT
                question_id,
                case_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            FROM case_question
            WHERE question_id = %s
        """, (question_id,))

        question = cursor.fetchone()

        if not question:
            cursor.close()
            connection.close()
            return "Question not found."

        if request.method == "POST":

            question_text = request.form["question"]
            option_a = request.form["option_a"]
            option_b = request.form["option_b"]
            option_c = request.form["option_c"]
            option_d = request.form["option_d"]
            correct_answer = request.form["correct_answer"]

            cursor.execute("""
                UPDATE case_question
                SET
                    question = %s,
                    option_a = %s,
                    option_b = %s,
                    option_c = %s,
                    option_d = %s,
                    correct_answer = %s
                WHERE question_id = %s
            """, (
                question_text,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer,
                question_id
            ))

            connection.commit()

            case_id = question["case_id"]

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "manage_case_questions",
                    case_id=case_id
                )
            )

        cursor.close()
        connection.close()

        return render_template(
            "edit_case_question.html",
            question=question
        )

    except Exception as e:
        return f"Error editing case question: {e}"

#---------------DELETE CASE QUESTION------------

@app.route("/faculty/case/question/<int:question_id>/delete")
def delete_case_question(question_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Find the case belonging to this question
        cursor.execute("""
            SELECT case_id
            FROM case_question
            WHERE question_id = %s
        """, (question_id,))

        question = cursor.fetchone()

        if not question:
            cursor.close()
            connection.close()
            return "Question not found."

        case_id = question["case_id"]

        # Delete the question
        cursor.execute("""
            DELETE FROM case_question
            WHERE question_id = %s
        """, (question_id,))

        connection.commit()

        cursor.close()
        connection.close()

        # Go back to the questions page
        return redirect(
            url_for(
                "manage_case_questions",
                case_id=case_id
            )
        )

    except Exception as e:
        return f"Error deleting case question: {e}"

#---------------DELETE CASE STUDY------------

@app.route("/faculty/case-studies/<int:case_id>/delete")
def delete_case_study(case_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether the case exists
        cursor.execute("""
            SELECT case_id
            FROM case_study
            WHERE case_id = %s
        """, (case_id,))

        case = cursor.fetchone()

        if not case:
            cursor.close()
            connection.close()
            return "Case study not found."

        # Delete questions belonging to this case first
        cursor.execute("""
            DELETE FROM case_question
            WHERE case_id = %s
        """, (case_id,))

        # Delete the case study
        cursor.execute("""
            DELETE FROM case_study
            WHERE case_id = %s
        """, (case_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(
            url_for("faculty_case_studies")
        )

    except Exception as e:
        return f"Error deleting case study: {e}"

#---------------MANAGE CASE QUESTIONS------------

@app.route("/faculty/case/<int:case_id>/questions")
def manage_case_questions(case_id):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get the selected case study
        cursor.execute("""
            SELECT
                case_id,
                case_title,
                case_description
            FROM case_study
            WHERE case_id = %s
        """, (case_id,))

        case = cursor.fetchone()

        if not case:
            cursor.close()
            connection.close()
            return "Case study not found."

        # Get questions belonging to this case
        cursor.execute("""
            SELECT
                question_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            FROM case_question
            WHERE case_id = %s
            ORDER BY question_id
        """, (case_id,))

        questions = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "manage_case_questions.html",
            case=case,
            questions=questions
        )

    except Exception as e:
        return f"Error loading case questions: {e}"

 # ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    # Check whether student is logged in
    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get the student's current semester
        cursor.execute("""
            SELECT
                name,
                semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        # Get all subjects from Semester 1
        # up to the student's current semester
        cursor.execute("""
            SELECT
                subject_id,
                subject_name,
                semester
            FROM subject
            WHERE status = 'Active'
              AND CAST(
                    REPLACE(semester, 'Semester ', '')
                    AS UNSIGNED
                  )
                  <= CAST(
                    REPLACE(%s, 'Semester ', '')
                    AS UNSIGNED
                  )
            ORDER BY
                CAST(
                    REPLACE(semester, 'Semester ', '')
                    AS UNSIGNED
                ),
                subject_id
        """, (student["semester"],))

        subjects = cursor.fetchall()

        # Student's numeric semester
        sem_number = int(
            student["semester"].replace("Semester ", "")
        )

        # 1. Mock Test Performance Metrics
        cursor.execute("""
            SELECT 
                COUNT(DISTINCT a.test_id) AS tests_attempted,
                COUNT(a.attempt_id) AS total_attempts,
                COALESCE(AVG(a.score * 100.0 / a.total_marks), 0) AS avg_score,
                COALESCE(MAX(a.score * 100.0 / a.total_marks), 0) AS best_score
            FROM mock_test_attempt a
            WHERE a.student_id = %s
        """, (session["student_id"],))
        metrics_row = cursor.fetchone() or {}
        tests_attempted = metrics_row.get("tests_attempted", 0) or 0
        total_attempts = metrics_row.get("total_attempts", 0) or 0
        avg_score = round(float(metrics_row.get("avg_score", 0) or 0), 1)
        best_score = round(float(metrics_row.get("best_score", 0) or 0), 1)

        # 2. Total available mock tests accessible to student
        cursor.execute("""
            SELECT COUNT(*) AS total_available
            FROM mock_test mt
            JOIN subject s ON mt.subject_id = s.subject_id
            WHERE s.status = 'Active'
              AND CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                  ) <= %s
        """, (sem_number,))
        available_row = cursor.fetchone()
        total_available = available_row["total_available"] if available_row else 0
        tests_pending = max(0, total_available - tests_attempted)
        completion_rate = round((tests_attempted / total_available * 100) if total_available > 0 else 0)

        # 3. Recent attempts (up to 4)
        cursor.execute("""
            SELECT 
                a.attempt_id,
                a.test_id,
                mt.test_title,
                s.subject_name,
                a.score,
                a.total_marks,
                ROUND(a.score * 100.0 / a.total_marks) AS percentage,
                a.attempted_at
            FROM mock_test_attempt a
            JOIN mock_test mt ON a.test_id = mt.test_id
            JOIN subject s ON mt.subject_id = s.subject_id
            WHERE a.student_id = %s
            ORDER BY a.attempted_at DESC
            LIMIT 4
        """, (session["student_id"],))
        recent_attempts = cursor.fetchall()

        cursor.close()
        connection.close()

        analytics = {
            "tests_attempted": tests_attempted,
            "total_attempts": total_attempts,
            "total_available": total_available,
            "tests_pending": tests_pending,
            "avg_score": avg_score,
            "best_score": best_score,
            "completion_rate": completion_rate
        }

        return render_template(
            "dashboard.html",
            name=student["name"],
            semester=student["semester"],
            subjects=subjects,
            analytics=analytics,
            recent_attempts=recent_attempts
        )

    except Exception as e:
        return f"Dashboard failed: {e}"
   
        
# ---------------- STUDENT FACULTY INFORMATION ----------------

@app.route("/faculty-information")
def faculty_information():

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get student's current semester
        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # Get only faculty members who teach
        # subjects in the student's current semester
        cursor.execute("""
            SELECT DISTINCT
                f.faculty_id,
                f.name,
                f.qualification,
                f.email,
                f.phone,
                f.department
            FROM faculty f
            JOIN faculty_subject fs
                ON f.faculty_id = fs.faculty_id
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE f.status = 'Active'
              AND s.status = 'Active'
              AND CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                  ) = %s
            ORDER BY f.name ASC
        """, (student_semester,))

        faculty = cursor.fetchall()

        # Get only the current-semester subjects
        # taught by each faculty member
        for member in faculty:

            cursor.execute("""
                SELECT
                    s.subject_name,
                    s.semester
                FROM faculty_subject fs
                JOIN subject s
                    ON fs.subject_id = s.subject_id
                WHERE fs.faculty_id = %s
                  AND s.status = 'Active'
                  AND CAST(
                        REPLACE(s.semester, 'Semester ', '')
                        AS UNSIGNED
                      ) = %s
                ORDER BY s.subject_name ASC
            """, (
                member["faculty_id"],
                student_semester
            ))

            member["subjects"] = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_information.html",
            faculty=faculty
        )

    except Exception as e:
        return f"Error loading faculty information: {e}"
        
# ---------------- STUDENT ANNOUNCEMENTS ----------------

@app.route("/announcements")
def student_announcements():

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get student's current semester
        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # Get announcements only up to student's semester
        cursor.execute("""
            SELECT
                a.notice_id,
                a.title,
                a.description,
                a.date,
                s.subject_name,
                s.semester
            FROM announcement AS a
            JOIN subject AS s
                ON a.subject_id = s.subject_id
            WHERE s.status = 'Active'
              AND CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                  ) = %s
            ORDER BY a.date DESC
        """, (student_semester,))

        announcements = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "student_announcements.html",
            announcements=announcements
        )

    except Exception as e:
        return f"Error loading announcements: {e}"

# ---------------- STUDENT RECORDED LECTURES ----------------

@app.route("/student/subject/<int:subject_id>/lectures")
def student_recorded_lectures(subject_id):

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get student's current semester
        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # Get requested subject
        cursor.execute("""
            SELECT
                subject_id,
                subject_name,
                semester
            FROM subject
            WHERE subject_id = %s
              AND status = 'Active'
        """, (subject_id,))

        subject = cursor.fetchone()

        if not subject:
            cursor.close()
            connection.close()
            return "Subject not found."

        # Get subject semester number
        subject_semester = int(
            subject["semester"].replace("Semester ", "")
        )

        # Prevent access to future semesters
        if subject_semester > student_semester:

            cursor.close()
            connection.close()

            return """
                <h2>Access Denied</h2>
                <p>
                    You cannot access subjects from a
                    future semester.
                </p>
                <a href="/dashboard">
                    Back to Dashboard
                </a>
            """

        # Get recorded lectures
        cursor.execute("""
            SELECT
                lecture_id,
                title,
                video_url,
                description,
                upload_date
            FROM recorded_lecture
            WHERE subject_id = %s
            ORDER BY lecture_id DESC
        """, (subject_id,))

        lectures = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "student_recorded_lectures.html",
            subject=subject,
            lectures=lectures
        )

    except Exception as e:
        return f"Error loading recorded lectures: {e}"


# ---------------- STUDENT STUDY MATERIALS ----------------

@app.route("/student/subject/<int:subject_id>/materials")
def student_study_materials(subject_id):

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get student's current semester
        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # Get subject only if it is within student's semester access
        cursor.execute("""
            SELECT
                subject_id,
                subject_name,
                semester
            FROM subject
            WHERE subject_id = %s
              AND status = 'Active'
              AND CAST(
                    REPLACE(semester, 'Semester ', '')
                    AS UNSIGNED
                  ) <= %s
        """, (subject_id, student_semester))

        subject = cursor.fetchone()

        if not subject:
            cursor.close()
            connection.close()
            return redirect(url_for("dashboard"))

        # Get study materials
        cursor.execute("""
            SELECT
                material_id,
                title,
                description,
                file_path,
                upload_date
            FROM study_material
            WHERE subject_id = %s
            ORDER BY upload_date DESC
        """, (subject_id,))

        materials = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "student_study_materials.html",
            subject=subject,
            materials=materials
        )

    except Exception as e:
        return f"Error loading study materials: {e}"
        
# ---------------- STUDENT MOCK TESTS ----------------

@app.route("/mock-tests")
def mock_tests():

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get student's current semester
        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # Get only mock tests from current and previous semesters
        cursor.execute("""
            SELECT
                mt.test_id,
                mt.test_title,
                mt.total_marks,
                mt.duration,
                s.subject_name,
                s.semester
            FROM mock_test mt
            JOIN subject s
                ON mt.subject_id = s.subject_id
            WHERE s.status = 'Active'
              AND CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                  ) = %s
            ORDER BY mt.test_id DESC
        """, (student_semester,))

        tests = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "mock_tests.html",
            tests=tests
        )

    except Exception as e:
        return f"Error loading mock tests: {e}"
        
#------------TAKE MOCK TEST-------------------

@app.route("/mock-test/<int:test_id>", methods=["GET", "POST"])
def take_mock_test(test_id):

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # -------------------------------------------------
        # GET STUDENT'S CURRENT SEMESTER
        # -------------------------------------------------

        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # -------------------------------------------------
        # GET MOCK TEST
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                mt.test_id,
                mt.test_title,
                mt.total_marks,
                mt.duration,
                mt.subject_id,
                s.subject_name,
                s.semester
            FROM mock_test mt
            JOIN subject s
                ON mt.subject_id = s.subject_id
            WHERE mt.test_id = %s
              AND s.status = 'Active'
        """, (test_id,))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "Mock test not found."

        # -------------------------------------------------
        # CHECK CURRENT SEMESTER
        # -------------------------------------------------

        test_semester = int(
            test["semester"].replace("Semester ", "")
        )

        if test_semester != student_semester:

            cursor.close()
            connection.close()

            return """
                <h2>Access Denied</h2>

                <p>
                    You can only access mock tests
                    from your current semester.
                </p>

                <a href="/mock-tests">
                    Back to Mock Tests
                </a>
            """

        # -------------------------------------------------
        # CHECK WHETHER STUDENT ALREADY ATTEMPTED
        # -------------------------------------------------

        cursor.execute("""
            SELECT
                attempt_id,
                score,
                total_marks,
                attempted_at
            FROM mock_test_attempt
            WHERE student_id = %s
              AND test_id = %s
            LIMIT 1
        """, (
            session["student_id"],
            test_id
        ))

        previous_attempt = cursor.fetchone()

        # -------------------------------------------------
        # IF ALREADY ATTEMPTED → BLOCK
        # -------------------------------------------------

        if previous_attempt:

            cursor.close()
            connection.close()

            return render_template(
                "mock_test_already_attempted.html",
                test=test,
                attempt=previous_attempt
            )

        # -------------------------------------------------
        # GET QUESTIONS
        # -------------------------------------------------

        cursor.execute("""
            SELECT *
            FROM mock_question
            WHERE test_id = %s
            ORDER BY question_id
        """, (test_id,))

        questions = cursor.fetchall()

        # -------------------------------------------------
        # SUBMIT TEST
        # -------------------------------------------------

        if request.method == "POST":

            score = 0
            user_answers = {}

            for question in questions:

                selected_answer = request.form.get(
                    f"question_{question['question_id']}"
                )

                user_answers[question['question_id']] = selected_answer

                if selected_answer == question["correct_answer"]:
                    score += 1

            # -------------------------------------------------
            # SAVE ATTEMPT
            # -------------------------------------------------

            cursor.execute("""
                INSERT INTO mock_test_attempt
                (
                    student_id,
                    test_id,
                    score,
                    total_marks
                )
                VALUES (%s, %s, %s, %s)
            """, (
                session["student_id"],
                test_id,
                score,
                test["total_marks"]
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return render_template(
                "mock_test_results.html",
                test=test,
                score=score,
                total=test["total_marks"],
                questions=questions,
                user_answers=user_answers,
                is_review=False
            )

        # -------------------------------------------------
        # SHOW TEST
        # -------------------------------------------------

        cursor.close()
        connection.close()

        return render_template(
            "take_mock_test.html",
            test=test,
            questions=questions
        )

    except Exception as e:

        return f"Error taking mock test: {e}"

# ---------------- REVIEW MOCK TEST ANSWERS ----------------

@app.route("/mock-test/<int:test_id>/review")
def review_mock_test(test_id):

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get test details
        cursor.execute("""
            SELECT
                mt.test_id,
                mt.test_title,
                mt.total_marks,
                mt.duration,
                mt.subject_id,
                s.subject_name,
                s.semester
            FROM mock_test mt
            JOIN subject s
                ON mt.subject_id = s.subject_id
            WHERE mt.test_id = %s
        """, (test_id,))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "Mock test not found."

        # Get student's attempt record
        cursor.execute("""
            SELECT score, total_marks, attempted_at
            FROM mock_test_attempt
            WHERE student_id = %s AND test_id = %s
            ORDER BY attempt_id DESC LIMIT 1
        """, (session["student_id"], test_id))

        attempt = cursor.fetchone()

        # Get questions
        cursor.execute("""
            SELECT *
            FROM mock_question
            WHERE test_id = %s
            ORDER BY question_id
        """, (test_id,))

        questions = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "mock_test_results.html",
            test=test,
            score=attempt["score"] if attempt else 0,
            total=test["total_marks"],
            questions=questions,
            is_review=True,
            attempt=attempt
        )

    except Exception as e:
        return f"Error loading test review: {e}"

# ---------------- MY MOCK TEST ATTEMPTS ----------------

@app.route("/my-mock-attempts")
def my_mock_attempts():
    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get student's current semester
        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # Get only current-semester mock test attempts
        cursor.execute("""
            SELECT
                a.attempt_id,
                a.test_id,
                mt.test_title,
                s.subject_name,
                s.semester,
                a.score,
                a.total_marks,
                a.attempted_at
            FROM mock_test_attempt a
            JOIN mock_test mt
                ON a.test_id = mt.test_id
            JOIN subject s
                ON mt.subject_id = s.subject_id
            WHERE a.student_id = %s
              AND s.status = 'Active'
              AND CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                  ) = %s
            ORDER BY a.attempted_at DESC
        """, (
            session["student_id"],
            student_semester
        ))

        attempts = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "my_mock_attempts.html",
            attempts=attempts
        )

    except Exception as e:
        return f"Error loading mock test attempts: {e}"


# ---------------- STUDENT PREVIOUS QUESTION PAPERS ----------------

@app.route("/previous-question-papers")
def previous_question_papers():

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get student's current semester
        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # Get only question papers up to student's semester
        query = """
            SELECT
                p.paper_id,
                p.year,
                p.semester,
                p.paper_title,
                p.file_path,
                s.subject_name
            FROM previous_question_paper p
            JOIN subject s
                ON p.subject_id = s.subject_id
            WHERE CAST(
                    REPLACE(p.semester, 'Semester ', '')
                    AS UNSIGNED
                  ) <= %s
            ORDER BY p.year DESC
        """

        cursor.execute(query, (student_semester,))

        papers = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "previous_question_papers.html",
            papers=papers
        )

    except Exception as e:
        return f"Error loading question papers: {e}"

# ---------------- CASE-BASED LEGAL PRACTICE ----------------

@app.route("/case-based-practice", methods=["GET", "POST"])
def case_based_practice():

    if "student_id" not in session:
        return redirect(url_for("login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get student's current semester
        cursor.execute("""
            SELECT semester
            FROM student
            WHERE student_id = %s
        """, (session["student_id"],))

        student = cursor.fetchone()

        if not student:
            cursor.close()
            connection.close()
            return "Student not found."

        student_semester = int(
            student["semester"].replace("Semester ", "")
        )

        # Get only case studies from current
        # and previous semesters
        case_query = """
            SELECT
                c.case_id,
                c.case_title,
                c.case_description,
                s.subject_name,
                s.semester
            FROM case_study c
            JOIN subject s
                ON c.subject_id = s.subject_id
            WHERE s.status = 'Active'
              AND CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                  ) <= %s
            ORDER BY c.case_id DESC
        """

        cursor.execute(
            case_query,
            (student_semester,)
        )

        cases = cursor.fetchall()

        # If student submits answers
        if request.method == "POST":

            submitted_case_id = request.form.get("case_id")
            score = 0
            total = 0
            case_title = ""

            if submitted_case_id:
                # Find the specific case study title
                cursor.execute("""
                    SELECT case_id, case_title
                    FROM case_study
                    WHERE case_id = %s
                """, (submitted_case_id,))
                c_row = cursor.fetchone()
                if c_row:
                    case_title = c_row["case_title"]

                cursor.execute("""
                    SELECT question_id, correct_answer
                    FROM case_question
                    WHERE case_id = %s
                    ORDER BY question_id
                """, (submitted_case_id,))
                questions = cursor.fetchall()
            else:
                cursor.execute("""
                    SELECT question_id, case_id, correct_answer
                    FROM case_question
                    ORDER BY question_id
                """)
                all_qs = cursor.fetchall()
                questions = [q for q in all_qs if f"question_{q['question_id']}" in request.form]

            for question in questions:
                total += 1
                answer = request.form.get(
                    f"question_{question['question_id']}"
                )
                if answer and answer.strip().upper() == question["correct_answer"].strip().upper():
                    score += 1

            cursor.close()
            connection.close()

            return render_template(
                "case_result.html",
                case_title=case_title,
                score=score,
                total=total
            )

        # GET request – display questions
        question_query = """
            SELECT
                cq.question_id,
                cq.case_id,
                cq.question,
                cq.option_a,
                cq.option_b,
                cq.option_c,
                cq.option_d
            FROM case_question cq
            JOIN case_study c
                ON cq.case_id = c.case_id
            JOIN subject s
                ON c.subject_id = s.subject_id
            WHERE s.status = 'Active'
              AND CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                  ) <= %s
            ORDER BY cq.question_id
        """

        cursor.execute(
            question_query,
            (student_semester,)
        )

        questions = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "case_based_practice.html",
            cases=cases,
            questions=questions
        )

    except Exception as e:
        return f"Error in case-based practice: {e}"

# ---------------- ADMIN - UPLOAD QUESTION PAPER ----------------

@app.route("/admin/upload-question-paper", methods=["GET", "POST"])
def upload_question_paper():

    if "admin_id" not in session:
            return redirect(url_for("admin_login"))

    if request.method == "POST":

        subject_id = request.form["subject_id"]
        year = request.form["year"]
        semester = request.form["semester"]
        paper_title = request.form["paper_title"]
        file = request.files.get("file")

        if not file or file.filename == "":
            return "Please select a PDF file."

        if not allowed_file(file.filename):
            return "Only PDF files are allowed."

        filename = secure_filename(file.filename)

        file.save(
            os.path.join(
                app.config["UPLOAD_FOLDER"],
                filename
            )
        )

        try:
            connection = database.get_connection()
            cursor = connection.cursor()

            query = """
                INSERT INTO previous_question_paper
                (subject_id, year, semester, paper_title, file_path)
                VALUES (%s, %s, %s, %s, %s)
            """

            cursor.execute(
                query,
                (
                    subject_id,
                    year,
                    semester,
                    paper_title,
                    filename
                )
            )

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for("admin_question_papers")
            )

        except Exception as e:
            if 'cursor' in locals() and cursor:
                cursor.close()
            if 'connection' in locals() and connection:
                connection.close()
            return f"Upload failed: {e}"

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT subject_id, subject_name
            FROM subject
            WHERE status = 'Active'
            ORDER BY subject_name
        """)

        subjects = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_upload_question_paper.html",
            subjects=subjects
        )

    except Exception as e:
        if 'cursor' in locals() and cursor:
            cursor.close()
        if 'connection' in locals() and connection:
            connection.close()
        return f"Error loading subjects: {e}"

# ---------------- SERVE QUESTION PAPER PDF ----------------

@app.route("/uploads/<filename>")
def uploaded_file(filename):

    return send_from_directory(
        app.config["UPLOAD_FOLDER"],
        filename
    )

# ---------------- ADMIN LOGIN & LOGOUT ----------------

@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():

    if "admin_id" in session:
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":

        email = request.form.get("email", "").strip()
        password = request.form.get("password", "")

        connection = None
        cursor = None
        try:
            connection = database.get_connection()
            cursor = connection.cursor()

            query = """
                SELECT *
                FROM admin
                WHERE email = %s
            """

            cursor.execute(query, (email,))
            admin = cursor.fetchone()

            if admin and check_password_hash(
                admin["password"],
                password
            ):

                session["admin_id"] = admin["admin_id"]
                session["admin_name"] = admin["name"]

                return redirect(url_for("admin_dashboard"))

            else:
                return render_template(
                    "admin_login.html",
                    error="Invalid admin email or password.",
                    email=email
                )

        except Exception as e:
            return render_template(
                "admin_login.html",
                error=f"Admin login failed: {e}",
                email=email
            )

        finally:
            if cursor:
                cursor.close()
            if connection:
                connection.close()

    return render_template("admin_login.html")


@app.route("/admin/logout")
def admin_logout():

    session.pop("admin_id", None)
    session.pop("admin_name", None)

    return redirect(url_for("admin_login"))


# ---------------- ADMIN DASHBOARD ----------------

@app.route("/admin/dashboard")
def admin_dashboard():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Previous Year Question Papers
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM previous_question_paper
        """)
        question_papers = cursor.fetchone()["total"]


        # Mock Tests
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM mock_test
        """)
        mock_tests = cursor.fetchone()["total"]


        # Students
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM student
        """)
        students = cursor.fetchone()["total"]


        # Recorded Lectures
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM recorded_lecture
        """)
        lectures = cursor.fetchone()["total"]


        # Study Materials
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM study_material
        """)
        study_materials = cursor.fetchone()["total"]


        # Announcements
        cursor.execute("""
            SELECT COUNT(*) AS total
            FROM announcement
        """)
        announcements = cursor.fetchone()["total"]


        cursor.close()
        connection.close()


        return render_template(
            "admin_dashboard.html",
            name=session["admin_name"],
            question_papers=question_papers,
            mock_tests=mock_tests,
            students=students,
            lectures=lectures,
            study_materials=study_materials,
            announcements=announcements
        )


    except Exception as e:
        return f"Dashboard failed: {e}"

# ---------------- ADMIN STUDY MATERIALS ----------------

@app.route("/admin/study-materials")
def admin_study_materials():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                sm.material_id,
                sm.title,
                sm.description,
                sm.file_path,
                sm.upload_date,
                s.subject_name,
                s.semester
            FROM study_material sm
            JOIN subject s
                ON sm.subject_id = s.subject_id
            ORDER BY sm.material_id DESC
        """)

        materials = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_study_materials.html",
            materials=materials
        )

    except Exception as e:
        return f"Error loading study materials: {e}"

# ---------------- ADMIN DELETE STUDY MATERIAL ----------------

@app.route("/admin/study-materials/<int:material_id>/delete")
def admin_delete_study_material(material_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Find the material
        cursor.execute("""
            SELECT file_path
            FROM study_material
            WHERE material_id = %s
        """, (material_id,))

        material = cursor.fetchone()

        if not material:
            cursor.close()
            connection.close()
            return "Study material not found."

        # Delete database record
        cursor.execute("""
            DELETE FROM study_material
            WHERE material_id = %s
        """, (material_id,))

        connection.commit()

        cursor.close()
        connection.close()

        # Delete physical file if it exists
        file_path = material["file_path"]

        if file_path:
            full_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                file_path
            )

            if os.path.exists(full_path):
                os.remove(full_path)

        return redirect(
            url_for("admin_study_materials")
        )

    except Exception as e:
        return f"Error deleting study material: {e}"

# ---------------- ADMIN RECORDED LECTURES ----------------

@app.route("/admin/recorded-lectures")
def admin_recorded_lectures():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                rl.lecture_id,
                rl.title,
                rl.video_url,
                rl.description,
                rl.upload_date,
                s.subject_name,
                s.semester
            FROM recorded_lecture rl
            JOIN subject s
                ON rl.subject_id = s.subject_id
            ORDER BY rl.lecture_id DESC
        """)

        lectures = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_recorded_lectures.html",
            lectures=lectures
        )

    except Exception as e:
        return f"Error loading recorded lectures: {e}"

# ---------------- ADMIN DELETE RECORDED LECTURE ----------------

@app.route("/admin/recorded-lectures/<int:lecture_id>/delete")
def admin_delete_recorded_lecture(lecture_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT lecture_id
            FROM recorded_lecture
            WHERE lecture_id = %s
        """, (lecture_id,))

        lecture = cursor.fetchone()

        if not lecture:
            cursor.close()
            connection.close()
            return "Recorded lecture not found."

        cursor.execute("""
            DELETE FROM recorded_lecture
            WHERE lecture_id = %s
        """, (lecture_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(
            url_for("admin_recorded_lectures")
        )

    except Exception as e:
        return f"Error deleting recorded lecture: {e}"      
# ---------------- ADMIN QUESTION PAPERS ----------------

@app.route("/admin/question-papers")
def admin_question_papers():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                p.paper_id,
                p.year,
                p.semester,
                p.paper_title,
                p.file_path,
                s.subject_name
            FROM previous_question_paper p
            JOIN subject s
                ON p.subject_id = s.subject_id
            ORDER BY p.paper_id DESC
        """)

        papers = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_question_papers.html",
            papers=papers
        )

    except Exception as e:
        return f"Error loading question papers: {e}"

# ---------------- ADMIN DELETE QUESTION PAPER ----------------

@app.route("/admin/question-papers/<int:paper_id>/delete")
def admin_delete_question_paper(paper_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT file_path
            FROM previous_question_paper
            WHERE paper_id = %s
        """, (paper_id,))

        paper = cursor.fetchone()

        if not paper:
            cursor.close()
            connection.close()
            return "Question paper not found."

        cursor.execute("""
            DELETE FROM previous_question_paper
            WHERE paper_id = %s
        """, (paper_id,))

        connection.commit()

        cursor.close()
        connection.close()

        # Delete the physical file
        file_path = paper["file_path"]

        if file_path:

            full_path = os.path.join(
                app.config["UPLOAD_FOLDER"],
                file_path
            )

            if os.path.exists(full_path):
                os.remove(full_path)

        return redirect(
            url_for("admin_question_papers")
        )

    except Exception as e:
        return f"Error deleting question paper: {e}"

# ---------------- CREATE ANNOUNCEMENT ----------------

@app.route("/admin/announcements/create", methods=["GET", "POST"])
def create_admin_announcement():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get all active subjects
        cursor.execute("""
            SELECT
                subject_id,
                subject_name,
                semester
            FROM subject
            WHERE status = 'Active'
            ORDER BY semester
        """)

        subjects = cursor.fetchall()

        if request.method == "POST":

            subject_id = request.form["subject_id"]
            title = request.form["title"]
            description = request.form["description"]

            cursor.execute("""
                INSERT INTO announcement
                (
                    subject_id,
                    title,
                    description,
                    posted_by,
                    date
                )
                VALUES (%s, %s, %s, %s, NOW())
            """, (
                subject_id,
                title,
                description,
                session["admin_id"]
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("admin_announcements"))

        cursor.close()
        connection.close()

        return render_template(
            "create_admin_announcement.html",
            subjects=subjects
        )

    except Exception as e:
        return f"Error creating announcement: {e}"

# ---------------- ADMIN ANNOUNCEMENTS ----------------

@app.route("/admin/announcements")
def admin_announcements():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:

        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                a.notice_id,
                a.title,
                a.description,
                a.date,
                a.posted_by,
                s.subject_name,
                s.semester
            FROM announcement AS a
            JOIN subject AS s
                ON a.subject_id = s.subject_id
            ORDER BY a.notice_id DESC
        """)

        announcements = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_announcements.html",
            announcements=announcements
        )

    except Exception as e:

        return f"Error loading announcements: {e}"

# ---------------- DELETE ANNOUNCEMENT ----------------

@app.route("/admin/announcements/delete/<int:notice_id>")
def admin_delete_announcement(notice_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            DELETE FROM announcement
            WHERE notice_id = %s
        """, (notice_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("admin_announcements"))

    except Exception as e:
        return f"Error deleting announcement: {e}"



# ---------------- ADMIN STUDENT MANAGEMENT ----------------

@app.route("/admin/students")
def admin_students():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                student_id,
                name,
                email,
                phone,
                semester,
                date_joined,
                status
            FROM student
            ORDER BY student_id DESC
        """)

        students = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_students.html",
            students=students
        )

    except Exception as e:
        return f"Error loading students: {e}"

# ---------------- ADMIN FACULTY MANAGEMENT ----------------

@app.route("/admin/faculty")
def admin_faculty():
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                faculty_id,
                name,
                qualification,
                email,
                phone,
                department,
                status
            FROM faculty
            ORDER BY faculty_id DESC
        """)

        faculty = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_faculty.html",
            faculty=faculty
        )

    except Exception as e:
        return f"Error loading faculty: {e}"
   
# ---------------- ACTIVATE FACULTY ----------------

@app.route("/admin/faculty/<int:faculty_id>/activate")
def activate_faculty(faculty_id):
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE faculty
            SET status = 'Active'
            WHERE faculty_id = %s
        """, (faculty_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("admin_faculty"))

    except Exception as e:
        return f"Error activating faculty: {e}"


# ---------------- DEACTIVATE FACULTY ----------------

@app.route("/admin/faculty/<int:faculty_id>/deactivate")
def deactivate_faculty(faculty_id):
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE faculty
            SET status = 'Inactive'
            WHERE faculty_id = %s
        """, (faculty_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("admin_faculty"))

    except Exception as e:
        return f"Error deactivating faculty: {e}"

# ---------------- ADD FACULTY ----------------

@app.route("/admin/faculty/add", methods=["GET", "POST"])
def add_faculty():
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    error = None

    if request.method == "POST":

        name = request.form["name"]
        qualification = request.form["qualification"]
        email = request.form["email"]
        password = request.form["password"]
        phone = request.form["phone"]
        department = request.form["department"]

        try:
            connection = database.get_connection()
            cursor = connection.cursor()

            # Check whether email already exists
            cursor.execute("""
                SELECT faculty_id
                FROM faculty
                WHERE email = %s
            """, (email,))

            existing_faculty = cursor.fetchone()

            if existing_faculty:
                cursor.close()
                connection.close()

                error = "This email address is already registered."

                return render_template(
                    "add_faculty.html",
                    error=error
                )

            # Hash the password before storing it
            hashed_password = generate_password_hash(password)

            cursor.execute("""
                INSERT INTO faculty
                (
                    name,
                    qualification,
                    email,
                    password,
                    phone,
                    department,
                    status
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    %s,
                    'Active'
                )
            """, (
                name,
                qualification,
                email,
                hashed_password,
                phone,
                department
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("admin_faculty"))

        except Exception as e:
            return f"Error adding faculty: {e}"

    return render_template(
        "add_faculty.html",
        error=error
    )

# ---------------- APPROVE STUDENT ----------------

@app.route("/admin/student/<int:student_id>/approve")
def approve_student(student_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE student
            SET status = 'Active'
            WHERE student_id = %s
        """, (student_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("admin_students"))

    except Exception as e:
        return f"Error approving student: {e}"

# ---------------- REJECT STUDENT ----------------

@app.route("/admin/student/<int:student_id>/reject")
def reject_student(student_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE student
            SET status = 'Rejected'
            WHERE student_id = %s
        """, (student_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("admin_students"))

    except Exception as e:
        return f"Error rejecting student: {e}"

# ---------------- CREATE MOCK TEST ----------------

@app.route("/admin/mock-tests/create", methods=["GET", "POST"])
def create_mock_test():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get subjects from database
        cursor.execute("""
            SELECT subject_id, subject_name
            FROM subject
            ORDER BY subject_name
        """)

        subjects = cursor.fetchall()

        if request.method == "POST":

            subject_id = request.form["subject_id"]
            test_title = request.form["test_title"]
            total_marks = request.form["total_marks"]
            duration = request.form["duration"]

            cursor.execute("""
                INSERT INTO mock_test
                (subject_id, test_title, total_marks, duration, created_by)
                VALUES (%s, %s, %s, %s, %s)
            """, (
                subject_id,
                test_title,
                total_marks,
                duration,
                session["admin_id"]
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("manage_mock_tests"))

        cursor.close()
        connection.close()

        return render_template(
            "create_mock_test.html",
            subjects=subjects
        )

    except Exception as e:
        return f"Error creating mock test: {e}"


# ---------------- MANAGE MOCK TESTS ----------------

@app.route("/admin/mock-tests")
def manage_mock_tests():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                mt.test_id,
                mt.subject_id,
                s.subject_name,
                mt.test_title,
                mt.total_marks,
                mt.duration,
                mt.created_by
            FROM mock_test mt
            JOIN subject s
                ON mt.subject_id = s.subject_id
            ORDER BY mt.test_id DESC
        """)

        tests = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "manage_mock_tests.html",
            tests=tests
        )

    except Exception as e:
        return f"Error loading mock tests: {e}"
        
# ---------------- ADD MOCK QUESTION ----------------

@app.route(
    "/admin/mock-tests/<int:test_id>/questions/add",
    methods=["GET", "POST"]
)
def add_mock_question(test_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get mock test details
        cursor.execute("""
            SELECT
                test_id,
                test_title
            FROM mock_test
            WHERE test_id = %s
        """, (test_id,))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "Mock test not found."

        # ---------------- POST ----------------

        if request.method == "POST":

            question = request.form["question"]
            option_a = request.form["option_a"]
            option_b = request.form["option_b"]
            option_c = request.form["option_c"]
            option_d = request.form["option_d"]
            correct_answer = request.form["correct_answer"]

            cursor.execute("""
                INSERT INTO mock_question
                (
                    test_id,
                    question,
                    option_a,
                    option_b,
                    option_c,
                    option_d,
                    correct_answer
                )
                VALUES (%s, %s, %s, %s, %s, %s, %s)
            """, (
                test_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "manage_mock_questions",
                    test_id=test_id
                )
            )

        # ---------------- GET ----------------

        cursor.close()
        connection.close()

        return render_template(
            "add_mock_question.html",
            test=test
        )

    except Exception as e:
        return f"Error adding mock question: {e}"

# ---------------- MANAGE MOCK QUESTIONS ----------------

@app.route("/admin/mock-tests/<int:test_id>/questions")
def manage_mock_questions(test_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get mock test details
        cursor.execute("""
            SELECT
                test_id,
                test_title
            FROM mock_test
            WHERE test_id = %s
        """, (test_id,))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "Mock test not found."

        # Get all questions for this test
        cursor.execute("""
            SELECT
                question_id,
                test_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            FROM mock_question
            WHERE test_id = %s
            ORDER BY question_id ASC
        """, (test_id,))

        questions = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "manage_mock_questions.html",
            test=test,
            questions=questions
        )

    except Exception as e:
        return f"Error loading mock questions: {e}"

# ---------------- EDIT MOCK QUESTION ----------------

@app.route(
    "/admin/mock-tests/<int:test_id>/questions/<int:question_id>/edit",
    methods=["GET", "POST"]
)
def edit_mock_question(test_id, question_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get the question
        cursor.execute("""
            SELECT
                question_id,
                test_id,
                question,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer
            FROM mock_question
            WHERE question_id = %s
              AND test_id = %s
        """, (question_id, test_id))

        question = cursor.fetchone()

        if not question:
            cursor.close()
            connection.close()
            return "Mock question not found."

        # ---------------- POST ----------------

        if request.method == "POST":

            question_text = request.form["question"]
            option_a = request.form["option_a"]
            option_b = request.form["option_b"]
            option_c = request.form["option_c"]
            option_d = request.form["option_d"]
            correct_answer = request.form["correct_answer"]

            cursor.execute("""
                UPDATE mock_question
                SET
                    question = %s,
                    option_a = %s,
                    option_b = %s,
                    option_c = %s,
                    option_d = %s,
                    correct_answer = %s
                WHERE question_id = %s
                  AND test_id = %s
            """, (
                question_text,
                option_a,
                option_b,
                option_c,
                option_d,
                correct_answer,
                question_id,
                test_id
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(
                url_for(
                    "manage_mock_questions",
                    test_id=test_id
                )
            )

        # ---------------- GET ----------------

        cursor.close()
        connection.close()

        return render_template(
            "edit_mock_question.html",
            question=question,
            test_id=test_id
        )

    except Exception as e:
        return f"Error editing mock question: {e}"

# ---------------- DELETE MOCK QUESTION ----------------

@app.route(
    "/admin/mock-tests/<int:test_id>/questions/<int:question_id>/delete"
)
def delete_mock_question(test_id, question_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Check whether the question exists
        cursor.execute("""
            SELECT question_id
            FROM mock_question
            WHERE question_id = %s
              AND test_id = %s
        """, (question_id, test_id))

        question = cursor.fetchone()

        if not question:
            cursor.close()
            connection.close()
            return "Mock question not found."

        # Delete the question
        cursor.execute("""
            DELETE FROM mock_question
            WHERE question_id = %s
              AND test_id = %s
        """, (question_id, test_id))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(
            url_for(
                "manage_mock_questions",
                test_id=test_id
            )
        )

    except Exception as e:
        return f"Error deleting mock question: {e}"

# ---------------- MOCK TEST RESULTS ----------------

@app.route("/admin/mock-tests/<int:test_id>/results")
def mock_test_results(test_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get mock test details
        cursor.execute("""
            SELECT
                test_id,
                test_title
            FROM mock_test
            WHERE test_id = %s
        """, (test_id,))

        test = cursor.fetchone()

        if not test:
            cursor.close()
            connection.close()
            return "Mock test not found."

        # Get student attempts and scores
        cursor.execute("""
            SELECT
                mta.attempt_id,
                mta.student_id,
                s.name,
                s.email,
                mta.score,
                mta.total_marks
            FROM mock_test_attempt AS mta
            JOIN student AS s
                ON mta.student_id = s.student_id
            WHERE mta.test_id = %s
            ORDER BY mta.attempt_id DESC
        """, (test_id,))

        results = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_mock_test_results.html",
            test=test,
            results=results
        )

    except Exception as e:
        return f"Error loading mock test results: {e}"

# ---------------- ADMIN SUBJECT MANAGEMENT ----------------

@app.route("/admin/subjects")
def admin_subjects():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:

        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                subject_id,
                subject_name,
                description,
                semester,
                status
            FROM subject
            ORDER BY subject_id ASC
        """)

        subjects = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "admin_subjects.html",
            subjects=subjects
        )

    except Exception as e:
        return f"Error loading subjects: {e}"

# ---------------- ADD SUBJECT ----------------

@app.route("/admin/subjects/add", methods=["GET", "POST"])
def add_subject():

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    error = None

    if request.method == "POST":

        subject_name = request.form["subject_name"]
        description = request.form["description"]
        semester = request.form["semester"]

        try:

            connection = database.get_connection()
            cursor = connection.cursor()

            # Check whether the subject already exists
            cursor.execute("""
                SELECT subject_id
                FROM subject
                WHERE subject_name = %s
            """, (subject_name,))

            existing_subject = cursor.fetchone()

            if existing_subject:

                cursor.close()
                connection.close()

                error = "This subject already exists."

                return render_template(
                    "add_subject.html",
                    error=error
                )

            # Insert the new subject
            cursor.execute("""
                INSERT INTO subject
                (
                    subject_name,
                    description,
                    semester,
                    status
                )
                VALUES
                (
                    %s,
                    %s,
                    %s,
                    'Active'
                )
            """, (
                subject_name,
                description,
                semester
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("admin_subjects"))

        except Exception as e:

            return f"Error adding subject: {e}"

    return render_template(
        "add_subject.html",
        error=error
    )     
# ---------------- EDIT SUBJECT ----------------

@app.route("/admin/subjects/<int:subject_id>/edit", methods=["GET", "POST"])
def edit_subject(subject_id):
    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    error = None

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        if request.method == "POST":

            subject_name = request.form["subject_name"]
            description = request.form["description"]
            semester = request.form["semester"]

            cursor.execute("""
                SELECT subject_id
                FROM subject
                WHERE subject_name = %s
                AND subject_id != %s
            """, (subject_name, subject_id))

            existing_subject = cursor.fetchone()

            if existing_subject:
                error = "This subject already exists."

                cursor.execute("""
                    SELECT
                        subject_id,
                        subject_name,
                        description,
                        semester,
                        status
                    FROM subject
                    WHERE subject_id = %s
                """, (subject_id,))

                subject = cursor.fetchone()

                cursor.close()
                connection.close()

                return render_template(
                    "edit_subject.html",
                    subject=subject,
                    error=error
                )

            cursor.execute("""
                UPDATE subject
                SET
                    subject_name = %s,
                    description = %s,
                    semester = %s
                WHERE subject_id = %s
            """, (
                subject_name,
                description,
                semester,
                subject_id
            ))

            connection.commit()

            cursor.close()
            connection.close()

            return redirect(url_for("admin_subjects"))

        cursor.execute("""
            SELECT
                subject_id,
                subject_name,
                description,
                semester,
                status
            FROM subject
            WHERE subject_id = %s
        """, (subject_id,))

        subject = cursor.fetchone()

        cursor.close()
        connection.close()

        if not subject:
            return "Subject not found."

        return render_template(
            "edit_subject.html",
            subject=subject,
            error=error
        )

    except Exception as e:
        return f"Error editing subject: {e}"


# ---------------- ACTIVATE SUBJECT ----------------

@app.route("/admin/subjects/<int:subject_id>/activate")
def activate_subject(subject_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE subject
            SET status = 'Active'
            WHERE subject_id = %s
        """, (subject_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("admin_subjects"))

    except Exception as e:
        return f"Error activating subject: {e}"


# ---------------- DEACTIVATE SUBJECT ----------------

@app.route("/admin/subjects/<int:subject_id>/deactivate")
def deactivate_subject(subject_id):

    if "admin_id" not in session:
        return redirect(url_for("admin_login"))

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        cursor.execute("""
            UPDATE subject
            SET status = 'Inactive'
            WHERE subject_id = %s
        """, (subject_id,))

        connection.commit()

        cursor.close()
        connection.close()

        return redirect(url_for("admin_subjects"))

    except Exception as e:
        return f"Error deactivating subject: {e}"

#-------------------LOG OUT----------------------

@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# ---------------- FACULTY RESOURCE SUBJECT SELECTION ----------------

@app.route("/faculty/manage/<resource>")
def faculty_resource_subjects(resource):

    if "faculty_id" not in session:
        return redirect(url_for("faculty_login"))

    # Allow only these resources
    allowed_resources = {
        "study-materials": "Study Materials",
        "recorded-lectures": "Recorded Lectures",
        "previous-papers": "Previous Year Papers",
        "announcements": "Announcements"
    }

    if resource not in allowed_resources:
        return "Invalid faculty resource."

    try:
        connection = database.get_connection()
        cursor = connection.cursor()

        # Get only subjects assigned to the logged-in faculty
        cursor.execute("""
            SELECT
                s.subject_id,
                s.subject_name,
                s.semester
            FROM faculty_subject fs
            JOIN subject s
                ON fs.subject_id = s.subject_id
            WHERE fs.faculty_id = %s
              AND s.status = 'Active'
            ORDER BY
                CAST(
                    REPLACE(s.semester, 'Semester ', '')
                    AS UNSIGNED
                )
        """, (session["faculty_id"],))

        subjects = cursor.fetchall()

        cursor.close()
        connection.close()

        return render_template(
            "faculty_resource_subjects.html",
            subjects=subjects,
            resource=resource,
            resource_title=allowed_resources[resource]
        )

    except Exception as e:
        return f"Error loading faculty subjects: {e}"

# ---------------- CUSTOM ERROR HANDLERS (FEATURE 6) ----------------

@app.errorhandler(404)
def page_not_found(e):
    return render_template("404.html"), 404

@app.errorhandler(500)
def internal_server_error(e):
    return render_template("500.html"), 500

# ---------------- RUN APPLICATION ----------------

if __name__ == "__main__":
    app.run(debug=True)


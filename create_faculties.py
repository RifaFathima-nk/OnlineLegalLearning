from werkzeug.security import generate_password_hash
import database

faculties = [
    {
        "name": "Faculty 2",
        "qualification": "LLM",
        "email": "faculty2@lexmentora.com",
        "password": "Faculty@123",
        "phone": "9876543211",
        "department": "Department of Law",
        "status": "Active"
    },
    {
        "name": "Faculty 3",
        "qualification": "LLM",
        "email": "faculty3@lexmentora.com",
        "password": "Faculty@123",
        "phone": "9876543212",
        "department": "Department of Law",
        "status": "Active"
    },
    {
        "name": "Faculty 4",
        "qualification": "LLM",
        "email": "faculty4@lexmentora.com",
        "password": "Faculty@123",
        "phone": "9876543213",
        "department": "Department of Law",
        "status": "Active"
    }
]

connection = database.get_connection()
cursor = connection.cursor()

for faculty in faculties:

    hashed_password = generate_password_hash(
        faculty["password"]
    )

    cursor.execute("""
        INSERT INTO faculty
        (name, qualification, email, password, phone, department, status)
        VALUES (%s, %s, %s, %s, %s, %s, %s)
    """, (
        faculty["name"],
        faculty["qualification"],
        faculty["email"],
        hashed_password,
        faculty["phone"],
        faculty["department"],
        faculty["status"]
    ))

connection.commit()

cursor.close()
connection.close()

print("Faculty 2, Faculty 3 and Faculty 4 created successfully!")
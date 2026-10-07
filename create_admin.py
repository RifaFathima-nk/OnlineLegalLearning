from werkzeug.security import generate_password_hash
import database

name = "Administrator"
username = "admin2"
email = "admin2@legal.com"
password = "Admin@123"

print("Starting admin creation...")

hashed_password = generate_password_hash(password)

connection = database.get_connection()
cursor = connection.cursor()

cursor.execute("""
    INSERT INTO admin (name, username, email, password)
    VALUES (%s, %s, %s, %s)
""", (
    name,
    username,
    email,
    hashed_password
))

connection.commit()

cursor.close()
connection.close()

print("New admin created successfully!")
print("Email:", email)
print("Password:", password)
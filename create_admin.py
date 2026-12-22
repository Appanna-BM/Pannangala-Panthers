import getpass
from werkzeug.security import generate_password_hash

from club.models import get_connection

name = input("Admin Name :").strip()
email = input("Admin email :").strip().lower()
password=getpass.getpass("Admin Password :")

password_hash = generate_password_hash(password)

connection = get_connection()
cursor = connection.cursor()

try:
    query = """ insert into admins (name, email, password_hash) values (%s, %s, %s)"""
    cursor.execute(query, (name, email, password_hash))
    connection.commit()

    print("Admin account created successfully")

except Exception as e:
    connection.rollback()
    print("Error creating admin:", e)

finally:
    cursor.close()
    connection.close()

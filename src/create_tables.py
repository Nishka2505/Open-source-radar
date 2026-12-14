from db_connection import get_connection

connection = get_connection()
cursor = connection.cursor()

with open("sql/schema.sql", "r") as schema_file:
    cursor.execute(schema_file.read())

connection.commit()
cursor.close()
connection.close()
print("Tables created")
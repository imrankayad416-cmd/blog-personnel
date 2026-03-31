import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    passwd="",
    database="imran"
)

cursor = conn.cursor()
print("Connexion reussi")

cursor.execute("""
CREATE TABLE IF NOT EXISTS clients (
    id INT AUTO_INCREMENT PRIMARY KEY,
    nom VARCHAR(100),
    email VARCHAR(100)
)
""")



conn.commit()  # N'oubliez pas de valider la création de la table
cursor.close()
conn.close()




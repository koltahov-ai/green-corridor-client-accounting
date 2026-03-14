# models.py
from db_connection import get_connection

class Client:
    """Класс для представления клиента"""
    def __init__(self, row):
        self.ClientID = row[0]
        self.CompanyName = row[1] if row[1] else ""
        self.ContactPerson = row[2] if row[2] else ""
        self.Phone = row[3] if row[3] else ""
        self.Email = row[4] if row[4] else ""
        self.Address = row[5] if row[5] else ""
        self.INN = row[6] if row[6] else ""
        self.KPP = row[7] if row[7] else ""
        self.RegistrationDate = row[8] if len(row) > 8 else None

class ClientModel:
    @staticmethod
    def get_all_clients():
        """Возвращает список всех клиентов"""
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ClientID, FullName, ContactPerson, Phone, Email, Address, INN, KPP, RegistrationDate
                FROM Clients
                ORDER BY FullName
            """)
            rows = cursor.fetchall()
            cursor.close()
            conn.close()
            return [Client(row) for row in rows]
        except Exception as e:
            print(f"Ошибка при загрузке клиентов: {e}")
            return []

    @staticmethod
    def get_client_by_id(client_id):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                SELECT ClientID, FullName, ContactPerson, Phone, Email, Address, INN, KPP, RegistrationDate
                FROM Clients WHERE ClientID = ?
            """, (client_id,))
            row = cursor.fetchone()
            cursor.close()
            conn.close()
            if row:
                return Client(row)
            return None
        except Exception as e:
            print(f"Ошибка при получении клиента: {e}")
            return None

    @staticmethod
    def add_client(company, contact, phone, email, address, inn, kpp):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO Clients (FullName, ContactPerson, Phone, Email, Address, INN, KPP)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (company, contact, phone, email, address, inn, kpp))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при добавлении клиента: {e}")
            return False

    @staticmethod
    def update_client(client_id, company, contact, phone, email, address, inn, kpp):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("""
                UPDATE Clients
                SET FullName = ?, ContactPerson = ?, Phone = ?, Email = ?, Address = ?, INN = ?, KPP = ?
                WHERE ClientID = ?
            """, (company, contact, phone, email, address, inn, kpp, client_id))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при обновлении клиента: {e}")
            return False

    @staticmethod
    def delete_client(client_id):
        try:
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM Clients WHERE ClientID = ?", (client_id,))
            conn.commit()
            cursor.close()
            conn.close()
            return True
        except Exception as e:
            print(f"Ошибка при удалении клиента: {e}")
            return False
# config.py
# Настройки подключения к SQL Server

# Имя сервера (компьютер\экземпляр)
SERVER = 'LAPTOP-KU2A9T96\\SQLEXPRESS02'  # или 'localhost\\SQLEXPRESS02'
# Имя базы данных
DATABASE = 'GreenCorridorDB'
# Драйвер ODBC
DRIVER = 'ODBC Driver 17 for SQL Server'

# Использовать Windows аутентификацию (Trusted_Connection)
USE_WINDOWS_AUTH = True

# Если USE_WINDOWS_AUTH = False, укажите логин и пароль
USERNAME = ''
PASSWORD = ''

def get_connection_string():
    if USE_WINDOWS_AUTH:
        return f'DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};Trusted_Connection=yes;'
    else:
        return f'DRIVER={{{DRIVER}}};SERVER={SERVER};DATABASE={DATABASE};UID={USERNAME};PWD={PASSWORD};'
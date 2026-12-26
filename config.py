import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')

    # A web service must be given the real database host; localhost is the
    # web container itself on Render, not the separate MySQL service.
    DB_HOST = (os.getenv('DB_HOST') or os.getenv('MYSQL_HOST')
               or os.getenv('MYSQL_ADDON_HOST', ''))
    DB_PORT = int(os.getenv('DB_PORT') or os.getenv('MYSQL_PORT')
                  or os.getenv('MYSQL_ADDON_PORT', '3306'))
    DB_USER = (os.getenv('DB_USER') or os.getenv('MYSQL_USER')
               or os.getenv('MYSQL_ADDON_USER', ''))
    DB_PASSWORD = (os.getenv('DB_PASSWORD') or os.getenv('MYSQL_PASSWORD')
                   or os.getenv('MYSQL_ADDON_PASSWORD', ''))
    DB_NAME = (os.getenv('DB_NAME') or os.getenv('MYSQL_DATABASE')
               or os.getenv('MYSQL_ADDON_DB', ''))
    DB_POOL_NAME = os.getenv('DB_POOL_NAME', 'hostel_pool')
    DB_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', '32'))  # Number of connections to keep open (max limit in mysql.connector)
    DB_CONNECT_TIMEOUT = int(os.getenv('DB_CONNECT_TIMEOUT', '30'))  # How long to wait for a connection
    DB_SSL_MODE = os.getenv('DB_SSL_MODE', '').strip().upper() or None

    DEBUG = os.getenv('DEBUG', 'False').lower() in ('true', '1', 't')


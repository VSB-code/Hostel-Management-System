import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key')

    DB_HOST = os.getenv('DB_HOST', 'localhost')
    DB_PORT = int(os.getenv('DB_PORT', 3306))  
    DB_USER = os.getenv('DB_USER', 'root')
    DB_PASSWORD = os.getenv('DB_PASSWORD', '')
    DB_NAME = os.getenv('DB_NAME', 'defaultdb') 
    DB_POOL_NAME = os.getenv('DB_POOL_NAME', 'hostel_pool')
    DB_POOL_SIZE = int(os.getenv('DB_POOL_SIZE', '32'))  # Number of connections to keep open (max limit in mysql.connector)
    DB_CONNECT_TIMEOUT = int(os.getenv('DB_CONNECT_TIMEOUT', '30'))  # How long to wait for a connection

    DEBUG = os.getenv('DEBUG', 'False').lower() in ('true', '1', 't')


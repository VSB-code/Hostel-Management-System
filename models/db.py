import os
from threading import Lock
from mysql.connector.pooling import MySQLConnectionPool
from config import Config

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CA_PATH = os.path.join(BASE_DIR, "certs", "ca.pem")
_pool = None
_pool_lock = Lock()

def get_db_connection():
    """Borrow a connection; calling close() returns it to the shared pool."""
    global _pool
    if _pool is None:
        with _pool_lock:
            if _pool is None:
                options = {
                    "pool_name": Config.DB_POOL_NAME,
                    "pool_size": Config.DB_POOL_SIZE,
                    "host": Config.DB_HOST,
                    "port": Config.DB_PORT,
                    "user": Config.DB_USER,
                    "password": Config.DB_PASSWORD,
                    "database": Config.DB_NAME,
                    "connection_timeout": Config.DB_CONNECT_TIMEOUT,
                    "use_pure": True,
                }
                if os.path.isfile(CA_PATH):
                    options["ssl_ca"] = CA_PATH
                    options["ssl_verify_cert"] = True
                    options["ssl_verify_identity"] = True
                _pool = MySQLConnectionPool(**options)
    return _pool.get_connection()

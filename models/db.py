import os
from threading import Lock
from mysql.connector.pooling import MySQLConnectionPool
from mysql.connector import Error
from config import Config

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CA_PATH = os.path.join(BASE_DIR, "certs", "ca.pem")
_pool = None
_pool_lock = Lock()


class DatabaseUnavailableError(RuntimeError):
    """Raised when the application cannot obtain a usable database connection."""


def get_db_connection():
    """Borrow a connection; calling close() returns it to the shared pool."""
    global _pool
    missing = [
        name for name, value in (
            ('DB_HOST', Config.DB_HOST),
            ('DB_USER', Config.DB_USER),
            ('DB_NAME', Config.DB_NAME),
        ) if not value
    ]
    if missing:
        raise DatabaseUnavailableError(
            'Database configuration is incomplete. Set ' + ', '.join(missing) + '.'
        )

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
                elif Config.DB_SSL_MODE:
                    options["ssl_mode"] = Config.DB_SSL_MODE
                try:
                    _pool = MySQLConnectionPool(**options)
                except Error as exc:
                    _pool = None
                    raise DatabaseUnavailableError(
                        'Could not connect to the configured MySQL server. Check the '
                        'database host, port, credentials, and network access.'
                    ) from exc
    try:
        return _pool.get_connection()
    except Error as exc:
        raise DatabaseUnavailableError(
            'Could not get a connection from the MySQL connection pool.'
        ) from exc

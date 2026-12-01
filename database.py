"""MySQL connection and one-time schema initialization."""
import mysql.connector
from mysql.connector import Error

from config import DB_CONFIG, DB_HOST, DB_PORT, DB_USER, DB_PASSWORD, DB_NAME

# Single source of truth for the app's database schema. No separate SQL file.
TABLES = (
    """CREATE TABLE IF NOT EXISTS users (
        id INT AUTO_INCREMENT PRIMARY KEY,
        username VARCHAR(100) NOT NULL UNIQUE,
        password VARCHAR(255) NOT NULL,
        role ENUM('citizen', 'agency') NOT NULL,
        location VARCHAR(255) NULL,
        phone VARCHAR(30) NOT NULL,
        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS agencies (
        id INT AUTO_INCREMENT PRIMARY KEY,
        user_id INT NOT NULL UNIQUE,
        agency_name VARCHAR(150) NOT NULL,
        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        CONSTRAINT fk_agencies_user FOREIGN KEY (user_id)
            REFERENCES users(id) ON DELETE CASCADE
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS agency_locations (
        id INT AUTO_INCREMENT PRIMARY KEY,
        agency_id INT NOT NULL,
        location VARCHAR(255) NOT NULL,
        CONSTRAINT fk_locations_agency FOREIGN KEY (agency_id)
            REFERENCES agencies(id) ON DELETE CASCADE,
        INDEX idx_agency_locations_location (location),
        INDEX idx_agency_locations_agency (agency_id)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
    """CREATE TABLE IF NOT EXISTS complaints (
        id INT AUTO_INCREMENT PRIMARY KEY,
        citizen_id INT NOT NULL,
        agency_id INT NULL,
        description TEXT NOT NULL,
        location VARCHAR(255) NOT NULL,
        status VARCHAR(30) NOT NULL DEFAULT 'Pending',
        created_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP NOT NULL DEFAULT CURRENT_TIMESTAMP
            ON UPDATE CURRENT_TIMESTAMP,
        CONSTRAINT fk_complaints_citizen
            FOREIGN KEY (citizen_id) REFERENCES users(id),
        CONSTRAINT fk_complaints_agency
            FOREIGN KEY (agency_id) REFERENCES agencies(id) ON DELETE SET NULL,
        INDEX idx_complaints_citizen_created (citizen_id, created_at),
        INDEX idx_complaints_location (location),
        INDEX idx_complaints_agency_status (agency_id, status)
    ) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4""",
)


def initialize_database():
    """Create the configured database and tables if missing; preserve records."""
    server_config = {
        "host": DB_HOST,
        "port": DB_PORT,
        "user": DB_USER,
        "password": DB_PASSWORD,
    }
    connection = cursor = None
    try:
        connection = mysql.connector.connect(**server_config)
        cursor = connection.cursor()
        # Quote the configured database name as a MySQL identifier.
        safe_db_name = DB_NAME.replace("`", "``")
        cursor.execute(
            f"CREATE DATABASE IF NOT EXISTS `{safe_db_name}` "
            "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
        )
        cursor.execute(f"USE `{safe_db_name}`")
        for statement in TABLES:
            cursor.execute(statement)
        connection.commit()
    except Error as exc:
        raise RuntimeError(
            f"Could not initialize MySQL database '{DB_NAME}': {exc}"
        ) from exc
    finally:
        if cursor is not None:
            cursor.close()
        if connection is not None and connection.is_connected():
            connection.close()


def get_db_conn():
    """Return a buffered connection to the configured application database."""
    return mysql.connector.connect(buffered=True, **DB_CONFIG)

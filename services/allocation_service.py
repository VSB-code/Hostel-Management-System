"""Atomic room-allocation business logic."""
import logging
from typing import Tuple, Optional, Dict, Any

from werkzeug.security import generate_password_hash

from models.db import get_db_connection

logger = logging.getLogger(__name__)


def allocate_room(roll_number: str, student_name: str) -> Tuple[bool, str, Optional[Dict[str, Any]]]:
    """Allocate one available bed without overbooking under concurrent load."""
    conn = None
    cursor = None

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        conn.start_transaction()

        cursor.execute("SELECT id FROM Users WHERE username = %s", (roll_number,))
        user = cursor.fetchone()

        if user:
            user_id = user["id"]
        else:
            email = f"{roll_number}@nitdgp.ac.in"
            cursor.execute(
                """
                INSERT INTO Users (username, email, password_hash, role, is_active)
                VALUES (%s, %s, %s, 'student', TRUE)
                """,
                (roll_number, email, generate_password_hash(roll_number)),
            )
            user_id = cursor.lastrowid
            cursor.execute(
                """
                INSERT INTO Students (student_id, roll_number, full_name, email)
                VALUES (%s, %s, %s, %s)
                """,
                (user_id, roll_number, student_name, email),
            )

        cursor.execute(
            """
            SELECT a.allocation_id, h.hostel_name, r.room_number
            FROM Allocations a
            JOIN Rooms r ON a.room_id = r.room_id
            JOIN Hostels h ON r.hostel_id = h.hostel_id
            WHERE a.student_id = %s AND a.status = 'ACTIVE'
            LIMIT 1
            """,
            (user_id,),
        )
        existing = cursor.fetchone()
        if existing:
            conn.rollback()
            return (
                False,
                f"❌ Student already allocated to {existing['hostel_name']} - Room {existing['room_number']}",
                None,
            )

        # MySQL 8's SKIP LOCKED avoids a queue when several students book at once.
        cursor.execute(
            """
            SELECT r.room_id, r.room_number, h.hostel_name
            FROM Rooms r
            JOIN Hostels h ON h.hostel_id = r.hostel_id
            WHERE r.status = 'AVAILABLE' AND r.occupied_count < r.capacity
            ORDER BY r.hostel_id, r.room_number
            LIMIT 1
            FOR UPDATE SKIP LOCKED
            """
        )
        room = cursor.fetchone()
        if not room:
            conn.rollback()
            return False, "❌ No rooms available in any hostel", None

        cursor.execute(
            """
            INSERT INTO Allocations (student_id, room_id, status)
            VALUES (%s, %s, 'ACTIVE')
            """,
            (user_id, room["room_id"]),
        )
        cursor.execute(
            """
            UPDATE Rooms
            SET occupied_count = occupied_count + 1,
                status = CASE
                    WHEN occupied_count + 1 >= capacity THEN 'FULL'
                    ELSE 'AVAILABLE'
                END
            WHERE room_id = %s
            """,
            (room["room_id"],),
        )
        conn.commit()

        logger.info("Allocated room %s to %s", room["room_id"], roll_number)
        return (
            True,
            f"✅ Success! Allotted {room['hostel_name']} - Room {room['room_number']}",
            room,
        )

    except Exception:
        if conn:
            conn.rollback()
        logger.exception("Allocation failed for %s", roll_number)
        raise
    finally:
        if cursor:
            cursor.close()
        if conn:
            conn.close()

from database import get_db
from datetime import datetime

def create_notification(username, sender, ntype, message, link=None):
    """
    Creates a new notification record in the database.
    """
    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("""
        INSERT INTO notifications (
            username,
            sender,
            type,
            message,
            link,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?)
    """, (
        username,
        sender,
        ntype,
        message,
        link,
        datetime.now().strftime("%d %b %Y %H:%M")
    ))

    conn.commit()
    conn.close()
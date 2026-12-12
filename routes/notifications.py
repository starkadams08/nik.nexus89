from flask import Blueprint, render_template, session, redirect, url_for
from database import get_db

notifications = Blueprint("notifications", __name__)

@notifications.route("/notifications")
def notification_center():
    # NOTE: If your login route saves user session as session["username"], 
    # change "user" to "username" here and below!
    if "user" not in session:
        return redirect(url_for("auth.login"))

    current_user = session["user"]

    conn = get_db()
    cursor = conn.cursor()

    # 1. Fetch all notifications for the logged-in user (newest first)
    cursor.execute("""
        SELECT * FROM notifications
        WHERE username=?
        ORDER BY id DESC
    """, (current_user,))
    notices = cursor.fetchall()

    # 2. Automatically mark them as read once the user visits this page
    cursor.execute("""
        UPDATE notifications
        SET is_read=1
        WHERE username=?
    """, (current_user,))

    conn.commit()
    conn.close()

    return render_template(
        "notifications.html",
        notifications=notices
    )
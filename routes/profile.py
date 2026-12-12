
from flask import Blueprint, session, url_for, request, redirect, render_template 
from database import get_db
from werkzeug.utils import secure_filename
from utils import create_notification
import os

profile = Blueprint("profile", __name__)

@profile.route("/<username>", methods=["GET", "POST"])
def view_profile(username):  # Changed function name to view_profile
    if "username" not in session:
        return redirect(url_for("auth.login"))

    current_user = session["username"]
    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        bio = request.form.get("bio")
        location = request.form.get("location")
        status = request.form.get("status")
        skills = request.form.get("skills")
        file = request.files.get("profile_picture")
        
        filename = None
        if file and file.filename != '':
            filename = secure_filename(file.filename)
            upload_path = os.path.join("static", "uploads")
            if not os.path.exists(upload_path):
                os.makedirs(upload_path)
            file.save(os.path.join(upload_path, filename))

        if filename:
            cursor.execute("""
                UPDATE users 
                SET bio=?, location=?, status=?, skills=?, profile_picture=? 
                WHERE username=?
            """, (bio, location, status, skills, filename, current_user))
        else:
            cursor.execute("""
                UPDATE users 
                SET bio=?, location=?, status=?, skills=? 
                WHERE username=?
            """, (bio, location, status, skills, current_user))
            
        conn.commit()
        conn.close()
        
        # Fixed: Now using the correct function name
        return redirect(url_for("profile.view_profile", username=username))

    # GET Request
    cursor.execute("SELECT * FROM users WHERE username=?", (username,))
    user_record = cursor.fetchone()

    if not user_record:
        conn.close()
        return "User not found", 404

    cursor.execute("SELECT COUNT(*) FROM followers WHERE following=?", (username,))
    followers_count = cursor.fetchone()[0]

    cursor.execute("SELECT COUNT(*) FROM followers WHERE follower=?", (username,))
    following_count = cursor.fetchone()[0]

    cursor.execute("SELECT * FROM followers WHERE follower=? AND following=?", (current_user, username))
    is_following = cursor.fetchone() is not None

    conn.close()

    return render_template(
        "profile.html",
        user=user_record,
        followers=followers_count,
        following=following_count,
        is_following=is_following
    )

@profile.route("/follow/<username>")
def follow(username):
    if "username" not in session:
        return redirect(url_for("auth.login"))

    current_user = session["username"]
    if username == current_user:
        return redirect(url_for("profile.view_profile", username=username))  # Also fix this redirect

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM followers WHERE follower=? AND following=?", (current_user, username))
    existing = cursor.fetchone()

    if existing:
        cursor.execute("DELETE FROM followers WHERE follower=? AND following=?", (current_user, username))
    else:
        cursor.execute("INSERT INTO followers (follower, following) VALUES (?, ?)", (current_user, username))
        
        create_notification(
            username=username,
            sender=current_user,
            ntype="follow",
            message=f"@{current_user} started following you.",
            link=f"/profile/{current_user}"
        )

    conn.commit()
    conn.close()

    return redirect(url_for("profile.view_profile", username=username))  # Also fix this redirect # Also fix this redirect
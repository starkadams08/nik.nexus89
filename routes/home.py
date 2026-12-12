import os
from flask import Blueprint, render_template, session, redirect, url_for, request
from werkzeug.utils import secure_filename
from database import get_db
from config import UPLOAD_FOLDER

home = Blueprint("home", __name__)

@home.route("/home")
def dashboard():
    if 'username' not in session:
        return redirect(url_for("auth.login"))
        
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=?", (session["username"],))
    user_row = cursor.fetchone()
    conn.close()

    if not user_row:
        return redirect(url_for("auth.login"))

    user_data = {
        "username": user_row["username"],
        "bio": user_row["bio"] if user_row["bio"] else "No bio added yet.",
        "location": user_row["location"] if user_row["location"] else "Unknown Location",
        "profile_pic": user_row["profile_picture"]
    }
        
    return render_template(
        "home.html",
        user=user_data,
        username=user_row["fullname"] if user_row["fullname"] else user_row["username"],
        join_date=user_row["join_date"] if user_row["join_date"] else "June 2026"
    )

@home.route("/my-profile")
def my_profile():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM users WHERE username=?", (session["username"],))
    user_row = cursor.fetchone()
    conn.close()

    if not user_row:
        return redirect(url_for("auth.login"))

    user_data = {
        "username": user_row["username"],
        "bio": user_row["bio"] if user_row["bio"] else "No bio written yet.",
        "location": user_row["location"] if user_row["location"] else "Unknown",
        "skills": user_row["skills"] if user_row["skills"] else "None listed yet",
        "projects": user_row["projects"] if user_row["projects"] is not None else 0,
        "followers": user_row["followers"] if user_row["followers"] is not None else 0,
        "messages": user_row["messages"] if user_row["messages"] is not None else 0,
        "achievements": user_row["achievements"] if user_row["achievements"] is not None else 0,
        "profile_pic": user_row["profile_picture"]
    }

    return render_template(
        "profile.view_profile", 
        username=session["username"],
        user=user_data
    )

@home.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        bio = request.form.get("bio")
        location = request.form.get("location")
        image = request.files.get("profile_picture")
        skills = request.form.get("skills")

        if image and image.filename != "":
            filename = secure_filename(image.filename)
            image.save(os.path.join(UPLOAD_FOLDER, filename))

            cursor.execute("""
                UPDATE users
                SET bio=?, location=?, profile_picture=?, skills=?
                WHERE username=?
            """, (bio, location, filename, skills, session["username"]))
        else:
            cursor.execute("""
                UPDATE users
                SET bio=?, location=?, skills=?
                WHERE username=?
            """, (bio, location, skills, session["username"]))

        conn.commit()
        conn.close()
        return redirect(url_for("home.profile"))

    cursor.execute("SELECT * FROM users WHERE username=?", (session["username"],))
    user = cursor.fetchone()
    conn.close()
    
    return render_template("edit_profile.html", user=user)
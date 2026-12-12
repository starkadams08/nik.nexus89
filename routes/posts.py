import os
from flask import Blueprint, render_template, request, redirect, url_for, session
from datetime import datetime
from database import get_db
from werkzeug.utils import secure_filename
from utils import create_notification

posts = Blueprint("posts", __name__)

@posts.route("/feed")
def feed():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cursor = conn.cursor()
    
    # Fetch posts along with like counts
    cursor.execute("""
        SELECT
        posts.*,
        COUNT(likes.id) AS likes_count
        FROM posts
        LEFT JOIN likes
        ON posts.id = likes.post_id
        GROUP BY posts.id
        ORDER BY posts.id DESC
    """)
    all_posts = cursor.fetchall()
    
    # Map comments cleanly to their respective post IDs
    comments = {}
    for post in all_posts:
        cursor.execute("""
            SELECT *
            FROM comments
            WHERE post_id=?
            ORDER BY id ASC
        """, (post["id"],))
        comments[post["id"]] = cursor.fetchall()

    conn.close()

    return render_template(
        "feed.html",
        posts=all_posts,
        comments=comments,
        username=session["username"]
    )
    
@posts.route("/create-post", methods=["POST"])
def create_post():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    content = request.form.get("content")
    file = request.files.get("image")
    
    filename = None
    if file and file.filename != "":
        filename = secure_filename(file.filename)
        upload_path = os.path.join("static", "uploads")
        if not os.path.exists(upload_path):
            os.makedirs(upload_path)
        file.save(os.path.join(upload_path, filename))

    if content or filename:
        conn = get_db()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO posts (username, content, created_at, image)
            VALUES (?, ?, ?, ?)
        """, (
            session["username"],
            content,
            datetime.now().strftime("%d %b %Y %H:%M"),
            filename
        ))
        conn.commit()
        conn.close()

    return redirect(url_for("posts.feed"))

@posts.route("/like-post/<int:post_id>")
def like_post(post_id):
    if "username" not in session:
        return redirect(url_for("auth.login"))

    user = session["username"]
    conn = get_db()
    cursor = conn.cursor()

    # Get the post owner first to target notifications correctly
    cursor.execute("SELECT username FROM posts WHERE id=?", (post_id,))
    post_record = cursor.fetchone()
    
    if not post_record:
        conn.close()
        return redirect(url_for("posts.feed"))
        
    post_owner = post_record["username"]

    # Check if like already exists
    cursor.execute("SELECT * FROM likes WHERE post_id=? AND username=?", (post_id, user))
    existing_like = cursor.fetchone()

    if existing_like:
        cursor.execute("DELETE FROM likes WHERE post_id=? AND username=?", (post_id, user))
    else:
        cursor.execute("INSERT INTO likes (post_id, username) VALUES (?, ?)", (post_id, user))
        
        # Trigger notification if liking someone else's post
        if post_owner != user:
            create_notification(
                username=post_owner,
                sender=user,
                ntype="like",
                message=f"@{user} liked your post.",
                link="/feed"
            )

    conn.commit()
    conn.close()
    return redirect(url_for("posts.feed"))

@posts.route("/comment-post/<int:post_id>", methods=["POST"])
def comment_post(post_id):
    if "username" not in session:
        return redirect(url_for("auth.login"))

    user = session["username"]
    comment_text = request.form.get("comment")

    if not comment_text:
        return redirect(url_for("posts.feed"))

    conn = get_db()
    cursor = conn.cursor()

    # Get the post owner to target notifications correctly
    cursor.execute("SELECT username FROM posts WHERE id=?", (post_id,))
    post_record = cursor.fetchone()
    
    if not post_record:
        conn.close()
        return redirect(url_for("posts.feed"))
        
    post_owner = post_record["username"]

    # Insert comment
    cursor.execute("""
        INSERT INTO comments (post_id, username, comment, created_at)
        VALUES (?, ?, ?, ?)
    """, (
        post_id,
        user,
        comment_text,
        datetime.now().strftime("%d %b %Y %H:%M")
    ))

    # Trigger notification if commenting on someone else's post
    if post_owner != user:
        create_notification(
            username=post_owner,
            sender=user,
            ntype="comment",
            message=f"@{user} commented on your post.",
            link="/feed"
        )

    conn.commit()
    conn.close()
    return redirect(url_for("posts.feed"))



@posts.route("/delete-comment/<int:comment_id>", methods=["POST"])
def delete_comment(comment_id):
    if "username" not in session:
        return redirect(url_for("auth.login"))

    user = session["username"]

    conn = get_db()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM comments WHERE id=?", (comment_id,))
    comment_record = cursor.fetchone()

    if not comment_record:
        conn.close()
        return redirect(url_for("posts.feed"))

    cursor.execute("SELECT username FROM posts WHERE id=?", (comment_record["post_id"],))
    post_record = cursor.fetchone()
    post_owner = post_record["username"] if post_record else None

    if comment_record["username"] != user and post_owner != user:
        conn.close()
        return "Unauthorized", 403

    cursor.execute("DELETE FROM comments WHERE id=?", (comment_id,))
    conn.commit()
    conn.close()

    return redirect(url_for("posts.feed"))

@posts.route("/delete-post/<int:post_id>")
def delete_post(post_id):
    if "username" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cursor = conn.cursor()

    # Safeguard validation rule to ensure only owners can delete elements
    cursor.execute(
        "DELETE FROM posts WHERE id=? AND username=?",
        (post_id, session["username"])
    )
    cursor.execute(
        "DELETE FROM likes WHERE post_id=?",
        (post_id,)
    )
    cursor.execute(
        "DELETE FROM comments WHERE post_id=?",
        (post_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("posts.feed"))

@posts.route("/edit-post/<int:post_id>", methods=["GET", "POST"])
def edit_post(post_id):
    if "username" not in session:
        return redirect(url_for("auth.login"))

    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        content = request.form["content"]

        cursor.execute(
            """
            UPDATE posts
            SET content=?
            WHERE id=? AND username=?
            """,
            (content, post_id, session["username"])
        )

        conn.commit()
        conn.close()
        return redirect(url_for("posts.feed"))

    cursor.execute(
        "SELECT * FROM posts WHERE id=? AND username=?",
        (post_id, session["username"])
    )
    post = cursor.fetchone()
    conn.close()

    if not post:
        return redirect(url_for("posts.feed"))

    return render_template(
        "edit_post.html",
        post=post,
        username=session["username"]
    )
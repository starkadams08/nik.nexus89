import os
from flask import Blueprint, request, session, redirect, url_for, render_template
from database import get_db
from utils import create_notification

chat = Blueprint("chat", __name__)

@chat.route("/chat/<receiver_username>", methods=["GET", "POST"])
def view_chat(receiver_username):
    if "username" not in session:
        return redirect(url_for("auth.login"))
        
    sender = session["username"]
    conn = get_db()
    cursor = conn.cursor()

    if request.method == "POST":
        message_text = request.form.get("message")
        
        if message_text:
            # 1. Save the message to your database
            cursor.execute("""
                INSERT INTO messages (sender, receiver, message, created_at)
                VALUES (?, ?, ?, datetime('now'))
            """, (sender, receiver_username, message_text))
            conn.commit()
            
            # 2. Trigger the message notification to the receiver
            if sender != receiver_username:
                create_notification(
                    username=receiver_username,
                    sender=sender,
                    ntype="message",
                    message="You received a new message.",
                    link=f"/chat/{sender}"
                )
                
            return redirect(url_for("chat.view_chat", receiver_username=receiver_username))

    # GET: Retrieve chat history between these two users
    cursor.execute("""
        SELECT * FROM messages 
        WHERE (sender=? AND receiver=?) OR (sender=? AND receiver=?)
        ORDER BY id ASC
    """, (sender, receiver_username, receiver_username, sender))
    messages_history = cursor.fetchall()
    
    conn.close()
    
    return render_template(
        "chat.html", 
        messages=messages_history, 
        receiver=receiver_username,
        username=sender
    )
    
@chat.route("/messages")
def inbox():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    current_user = session["username"]
    conn = get_db()
    cursor = conn.cursor()

    # Get the most recent message per conversation partner
    cursor.execute("""
        SELECT 
            CASE WHEN sender = ? THEN receiver ELSE sender END AS partner,
            message,
            created_at
        FROM messages
        WHERE sender = ? OR receiver = ?
        ORDER BY id DESC
    """, (current_user, current_user, current_user))

    rows = cursor.fetchall()
    conn.close()

    # Keep only the first (most recent) row per partner
    seen = set()
    conversations = []
    for row in rows:
        partner = row["partner"]
        if partner not in seen:
            seen.add(partner)
            conversations.append(row)

    return render_template("messages.html", conversations=conversations, username=current_user)

@chat.route("/start-chat", methods=["POST"])
def start_chat():
    if "username" not in session:
        return redirect(url_for("auth.login"))

    target_username = request.form.get("username", "").strip()

    if not target_username:
        return redirect(url_for("chat.inbox"))

    # Don't let someone start a chat with themselves
    if target_username == session["username"]:
        return redirect(url_for("chat.inbox"))

    # Verify the user actually exists before redirecting
    conn = get_db()
    cursor = conn.cursor()
    cursor.execute("SELECT username FROM users WHERE username=?", (target_username,))
    user_exists = cursor.fetchone()
    conn.close()

    if not user_exists:
        return redirect(url_for("chat.inbox"))

    return redirect(url_for("chat.view_chat", receiver_username=target_username))
from pathlib import Path
from flask import Flask, render_template
from config import SECRET_KEY, UPLOAD_FOLDER
from database import init_db

# Import blueprints cleanly
from routes.auth import auth
from routes.home import home
from routes.profile import profile
from routes.posts import posts
from routes.messages import chat
from routes.notifications import notifications

BASE_DIR = Path(__file__).resolve().parent

app = Flask(
    __name__,
template_folder=str(BASE_DIR / 'templates'),
static_folder=str(BASE_DIR / 'static'))

print("PROJECT DIRECTORY:", BASE_DIR)
print("TEMPLATES DIRECTORY:", BASE_DIR / "templates")
print("INDEX EXISTS:", (BASE_DIR / "templates" / "index.html").exists())

app.secret_key = SECRET_KEY
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# Register the blueprints
app.register_blueprint(auth)
app.register_blueprint(home)
app.register_blueprint(profile, url_prefix='/my-profile')
app.register_blueprint(posts)
app.register_blueprint(chat)
app.register_blueprint(notifications)

# Initialize database schemas safely
init_db()

@app.route('/')
def index():
    return render_template('index.html')

if __name__ == '__main__':
    app.run(debug=True)

from flask import Flask, request, redirect, send_from_directory
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import os
from datetime import datetime

app = Flask(__name__)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
app.config['SECRET_KEY'] = 'insta-key'
app.config['SQLALCHEMY_DATABASE_URI'] = f'sqlite:///{os.path.join(BASE_DIR, "insta.db")}'
app.config['UPLOAD_FOLDER'] = os.path.join(BASE_DIR, 'uploads')

db = SQLAlchemy(app)

class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Post(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    image = db.Column(db.String(200))
    caption = db.Column(db.String(300))
    username = db.Column(db.String(80))
    likes = db.Column(db.Integer, default=0)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

with app.app_context():
    db.create_all()
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)

def get_html(posts, current_user=None, page="feed"):
    if page == "login":
        return "<h2 style='text-align:center'>Insta Clone - Login</h2><form method='POST' style='text-align:center'><input name='username' placeholder='Username' required><br><br><input name='password' type='password' placeholder='Password' required><br><br><button>Login</button></form><p style='text-align:center'><a href='/register'>Naya account?</a></p>"
    if page == "register":
        return "<h2 style='text-align:center'>Register</h2><form method='POST' style='text-align:center'><input name='username' placeholder='Username' required><br><br><input name='password' type='password' placeholder='Password' required><br><br><button>Register</button></form>"
    post_html = ""
    for p in posts:
        img = f"<img src='/uploads/{p.image}' style='width:100%'>" if p.image else ""
        post_html += f"<div style='background:white; border:1px solid #ddd; margin:15px 0; border-radius:8px; padding:10px'><b>@{p.username}</b><br>{img}<p>{p.caption}</p><a href='/like/{p.id}'>Like {p.likes}</a></div>"
    return f"<body style='background:#fafafa; max-width:500px; margin:auto; padding:10px'><h3>Insta Clone - @{current_user} <a href='/logout' style='float:right; font-size:13px'>Logout</a></h3><form action='/upload' method='POST' enctype='multipart/form-data' style='background:white; padding:10px; border:1px solid #ddd; border-radius:8px'><input type='file' name='photo'><br><br><input type='text' name='caption' placeholder='Caption...' style='width:70%'><button>Post</button></form>{post_html}</body>"

from flask import session
@app.route('/')
def home():
    if 'user_id' not in session: return redirect('/login')
    posts = Post.query.order_by(Post.created_at.desc()).all()
    return get_html(posts, session.get('username'), "feed")
@app.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        user = User.query.filter_by(username=request.form['username']).first()
        if user and check_password_hash(user.password, request.form['password']):
            session['user_id']=user.id; session['username']=user.username
            return redirect('/')
        return "Galat password! <a href='/login'>Try again</a>"
    return get_html([], page="login")
@app.route('/register', methods=['GET','POST'])
def register():
    if request.method == 'POST':
        if User.query.filter_by(username=request.form['username']).first():
            return "Username already hai!"
        u = User(username=request.form['username'], password=generate_password_hash(request.form['password']))
        db.session.add(u); db.session.commit()
        return redirect('/login')
    return get_html([], page="register")
@app.route('/upload', methods=['POST'])
def upload():
    if 'user_id' not in session: return redirect('/login')
    file = request.files.get('photo')
    caption = request.form.get('caption','')
    filename = ""
    if file and file.filename != "":
        filename = f"{int(datetime.now().timestamp())}_{file.filename}"
        file.save(os.path.join(app.config['UPLOAD_FOLDER'], filename))
    p = Post(image=filename, caption=caption, username=session['username'])
    db.session.add(p); db.session.commit()
    return redirect('/')
@app.route('/uploads/<filename>')
def upfile(filename): return send_from_directory(app.config['UPLOAD_FOLDER'], filename)
@app.route('/like/<int:post_id>')
def like(post_id):
    post = Post.query.get(post_id); post.likes+=1; db.session.commit()
    return redirect('/')
@app.route('/logout')
def logout(): session.clear(); return redirect('/login')
if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

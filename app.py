#intentionally contains insecure practices like plaintext passwords, no CSRF tokens, no parameterized queries
from flask import Flask, request, session, redirect, render_template, g, url_for
import sqlite3

app = Flask(__name__)
app.secret_key = "dev-secret-key"  # intentionally simple for lab

DATABASE = "app.db"

def get_db():
    if 'db' not in g:
        g.db = sqlite3.connect(DATABASE)
        g.db.row_factory = sqlite3.Row
    return g.db

@app.teardown_appcontext
def close_db(exc):
    db = g.pop('db', None)
    if db:
        db.close()

# Home: list posts
@app.route('/')
def index():
    db = get_db()
    posts = db.execute("SELECT id, title, body, author FROM posts ORDER BY id DESC").fetchall()
    return render_template('index.html', posts=posts)

# Register (vulnerable: stores plaintext password)
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        db = get_db()
        # intentionally vulnerable: no checks, direct insertion
        db.execute(f"INSERT INTO users (username, password) VALUES ('{username}', '{password}')")
        db.commit()
        return redirect(url_for('login'))
    return render_template('register.html')

# Login (vulnerable: direct SQL, no rate limiting)
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username', '')
        password = request.form.get('password', '')
        db = get_db()
        # intentionally vulnerable: SQL injection possible
        user = db.execute(f"SELECT id, username FROM users WHERE username = '{username}' AND password = '{password}'").fetchone()
        if user:
            session['user_id'] = user['id']
            session['username'] = user['username']
            return redirect(url_for('index'))
        return "Invalid credentials", 401
    return render_template('login.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect(url_for('index'))

# New Post (no input sanitization)
@app.route('/post/new', methods=['GET', 'POST'])
def new_post():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    if request.method == 'POST':
        title = request.form.get('title', '')
        body = request.form.get('body', '')
        author = session.get('username', 'anon')
        db = get_db()
        # intentionally vulnerable: direct query building
        db.execute(f"INSERT INTO posts (title, body, author) VALUES ('{title}', '{body}', '{author}')")
        db.commit()
        return redirect(url_for('index'))
    return render_template('new_post.html')

# Edit/Delete Post (no authorization check)
@app.route('/post/<int:post_id>/edit', methods=['GET', 'POST'])
def edit_post(post_id):
    db = get_db()
    if request.method == 'POST':
        title = request.form.get('title', '')
        body = request.form.get('body', '')
        # vulnerable: no check whether editor is the author
        db.execute(f"UPDATE posts SET title = '{title}', body = '{body}' WHERE id = {post_id}")
        db.commit()
        return redirect(url_for('index'))
    post = db.execute(f"SELECT * FROM posts WHERE id = {post_id}").fetchone()
    return render_template('edit_post.html', post=post)

@app.route('/post/<int:post_id>/delete', methods=['POST'])
def delete_post(post_id):
    db = get_db()
    db.execute(f"DELETE FROM posts WHERE id = {post_id}")
    db.commit()
    return redirect(url_for('index'))

if __name__ == '__main__':
    app.run(debug=True)

from flask import Flask, render_template, request, redirect, session
import sqlite3
import os

app = Flask(__name__)
app.secret_key = 'smarthire_secret_key'

# Database initialization + Dummy Data Insertion
def init_db():
    conn = sqlite3.connect('smarthire.db')
    cur = conn.cursor()
    
    # Create users table
    cur.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        name TEXT,
        email TEXT,
        password TEXT,
        skills TEXT
    )""")

    # Create jobs table
    cur.execute("""CREATE TABLE IF NOT EXISTS jobs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        skill TEXT,
        role TEXT,
        company TEXT,
        location TEXT
    )""")

    # Create alternate skills table
    cur.execute("""CREATE TABLE IF NOT EXISTS alt_skills (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        input_skill TEXT,
        suggested_skill TEXT
    )""")

    # Insert dummy job roles if table is empty
    cur.execute("SELECT COUNT(*) FROM jobs")
    if cur.fetchone()[0] == 0:
        job_data = [
            ("python", "Backend Developer", "TechNova", "Chennai"),
            ("html", "Frontend Developer", "DesignPro", "Bangalore"),
            ("java", "Full Stack Developer", "CodeWorks", "Hyderabad"),
            ("sql", "Data Analyst", "InsightCorp", "Pune")
        ]
        cur.executemany("INSERT INTO jobs (skill, role, company, location) VALUES (?, ?, ?, ?)", job_data)

    # Insert dummy alternate skills if table is empty
    cur.execute("SELECT COUNT(*) FROM alt_skills")
    if cur.fetchone()[0] == 0:
        alt_data = [
            ("cobol", "python"),
            ("excel", "sql"),
            ("bootstrap", "html"),
            ("assembly", "java")
        ]
        cur.executemany("INSERT INTO alt_skills (input_skill, suggested_skill) VALUES (?, ?)", alt_data)

    conn.commit()
    conn.close()

# Homepage
@app.route('/')
def home():
    return render_template('home.html')

# Register
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        name  = request.form['name']
        email = request.form['email']
        password = request.form['password']
        
        conn = sqlite3.connect('smarthire.db')
        cur = conn.cursor()
        cur.execute("INSERT INTO users (name, email, password) VALUES (?, ?, ?)", (name, email, password))
        conn.commit()
        conn.close()
        return redirect('/login')
    return render_template('register.html')

# Login
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        email    = request.form['email']
        password = request.form['password']
        
        conn = sqlite3.connect('smarthire.db')
        cur = conn.cursor()
        cur.execute("SELECT * FROM users WHERE email = ? AND password = ?", (email, password))
        user = cur.fetchone()
        conn.close()
        
        if user:
            session['user_id'] = user[0]
            session['user_name'] = user[1]
            return redirect('/dashboard')
        else:
            return "Invalid credentials"
    return render_template('login.html')

# Dashboard
@app.route('/dashboard', methods=['GET', 'POST'])
def dashboard():
    if 'user_id' not in session:
        return redirect('/login')
    
    job_roles = []
    suggestions = []
    
    if request.method == 'POST':
        skills = request.form['skills']
        
        conn = sqlite3.connect('smarthire.db')
        cur = conn.cursor()
        cur.execute("UPDATE users SET skills = ? WHERE id = ?", (skills, session['user_id']))
        conn.commit()
        
        skill_list = [skill.strip().lower() for skill in skills.split(',')]
        
        for skill in skill_list:
            cur.execute("SELECT role, company, location FROM jobs WHERE LOWER(skill) = ?", (skill,))
            matches = cur.fetchall()
            job_roles.extend(matches)
            
            if not matches:
                cur.execute("SELECT suggested_skill FROM alt_skills WHERE LOWER(input_skill) = ?", (skill,))
                suggestion = cur.fetchone()
                if suggestion:
                    suggestions.append((skill, suggestion[0]))
        
        conn.close()
    
    return render_template('dashboard.html', name=session['user_name'], jobs=job_roles, suggestions=suggestions)

# Admin
@app.route('/admin', methods=['GET', 'POST'])
def admin():
    if request.method == 'POST':
        skill = request.form['skill']
        role = request.form['role']
        company = request.form['company']
        location = request.form['location']
        
        conn = sqlite3.connect('smarthire.db')
        cur = conn.cursor()
        cur.execute("INSERT INTO jobs (skill, role, company, location) VALUES (?, ?, ?, ?)",
                    (skill.lower(), role, company, location))
        conn.commit()
        conn.close()
        return redirect('/admin')
    
    return render_template('admin.html')

# Logout
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

# Run server
if __name__ == '__main__':
    init_db()
    app.run(debug=True)

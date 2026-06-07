import pandas as pd
from flask import send_file
from flask import Flask, render_template, request, redirect, session
import mysql.connector

app = Flask(__name__)
app.secret_key = "student_secret_key"

# MySQL Connection
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="Adsrdx@2101004",
    database="student_db"
)

cursor = db.cursor()

@app.route('/')
def home():

    if 'admin' not in session:
        return redirect('/login')

    search = request.args.get('search')

    if search:
        cursor.execute(
            "SELECT * FROM students WHERE name LIKE %s",
            ('%' + search + '%',)
        )
    else:
        cursor.execute("SELECT * FROM students")

    students = cursor.fetchall()

    return render_template(
        "index.html",
        students=students
    )


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        username = request.form['username']
        password = request.form['password']

        cursor.execute(
            "SELECT * FROM admin WHERE username=%s AND password=%s",
            (username, password)
        )

        admin = cursor.fetchone()

        if admin:
            session['admin'] = username
            return redirect('/')

        return "Invalid Username or Password"

    return render_template('login.html')


@app.route('/logout')
def logout():

    session.pop('admin', None)

    return redirect('/login')


@app.route('/delete/<int:id>')
def delete_student(id):

    cursor.execute(
        "DELETE FROM students WHERE id=%s",
        (id,)
    )

    db.commit()

    return redirect('/')


@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit_student(id):

    if request.method == 'POST':

        name = request.form['name']
        email = request.form['email']
        course = request.form['course']

        cursor.execute(
            """
            UPDATE students
            SET name=%s,
                email=%s,
                course=%s
            WHERE id=%s
            """,
            (name, email, course, id)
        )

        db.commit()

        return redirect('/')

    cursor.execute(
        "SELECT * FROM students WHERE id=%s",
        (id,)
    )

    student = cursor.fetchone()

    return render_template(
        'edit.html',
        student=student
    )


@app.route('/add', methods=['POST'])
def add_student():

    name = request.form['name']
    email = request.form['email']
    course = request.form['course']

    sql = "INSERT INTO students(name,email,course) VALUES(%s,%s,%s)"
    values = (name, email, course)

    cursor.execute(sql, values)
    db.commit()

    return redirect('/')
@app.route('/export')
def export_excel():

    cursor.execute("SELECT * FROM students")
    students = cursor.fetchall()

    df = pd.DataFrame(
        students,
        columns=["ID", "Name", "Email", "Course"]
    )

    file_name = "students.xlsx"

    df.to_excel(file_name, index=False)

    return send_file(
        file_name,
        as_attachment=True
    )

if __name__ == "__main__":
    app.run(debug=True)
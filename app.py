from flask import Flask, render_template, request, redirect, url_for
import sqlite3

app = Flask(__name__)
DB_FILE = "database/books.db"

# Initialize the database connection
def connect_db():
    conn = sqlite3.connect(DB_FILE)
    conn.row_factory = sqlite3.Row
    return conn

# Initialize the database with the required schema
def init_db():
    conn = connect_db()
    with open("database/init.sql", "r", encoding="utf-8") as f:
        conn.executescript(f.read())

    conn.commit()
    conn.close()

    return "Database initialized."

# Execute a given SQL query with parameters
def exec_query(query, params):
    conn = connect_db()
    conn.execute(query, params)
    conn.commit()
    conn.close()
    return f"Query '{query}' executed."

# Route for the home page displaying all books
@app.route('/')
def index():
    conn = connect_db()
    books = conn.execute("SELECT * FROM books").fetchall()
    return render_template('index.html', books=books)

# Route for adding a new book
@app.route('/add', methods=['GET', 'POST'])
def add():
    if request.method == 'POST':
        judul = request.form['judul']
        penulis = request.form['penulis']
        exec_query("INSERT INTO books (judul, penulis) VALUES (?, ?)", (judul, penulis))
        return redirect(url_for('index'))
    return render_template('add.html')

# Route for editing an existing book
@app.route('/edit/<int:id>', methods=['GET', 'POST'])
def edit(id):
    book = exec_query("SELECT * FROM books WHERE id = ?", (id,)).fetchone()

    if not book:
        return "Buku tidak ditemukan.", 404

    if request.method == 'POST':
        judul = request.form['judul']
        penulis = request.form['penulis']
        exec_query("UPDATE books SET judul = ?, penulis = ? WHERE id = ?", (judul, penulis, id))
        return redirect(url_for('index'))
    
    return render_template('edit.html', book=book)

# Route for deleting a book
@app.route('/delete/<int:id>')
def delete(id):
    exec_query("DELETE FROM books WHERE id = ?", (id,))
    return redirect(url_for('index'))

# Run the Flask application
if __name__ == '__main__':
    init_db()
    app.run(host='0.0.0.0', port=6001, debug=True)
import sqlite3
import json

DB_NAME = "bookstore.sqlite"

def get_db_connection():
    connection = sqlite3.connect(DB_NAME)
    connection.row_factory = sqlite3.Row
    return connection

connection = sqlite3.connect(DB_NAME)
cursor = connection.cursor()

cursor.execute("""
CREATE TABLE IF NOT EXISTS books (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               title TEXT NOT NULL,
               publisher TEXT NOT NULL,
               year INTEGER NOT NULL,
               is_new INTEGER NOT NULL,
               pages INTEGER NOT NULL,
               subject TEXT NOT NULL,
               category TEXT NOT NULL,
               price REAL NOT NULL,
               available INTEGER 0,
               quantity INTEGER 0,
               demand_rating INTEGER 0)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS authors (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               name TEXT NOT NULL)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS books_authors (
               book_id INTEGER,
               author_id INTEGER,
               PRIMARY KEY (book_id, author_id)
               FOREIGN KEY book_id REFERENCES books(id) DELETE ON CASCADE,
               FOREIGN KEY author_id REFERENCES authors(id) DELETE ON CASCADE)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS clients (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               surname TEXT NOT NULL,
               phone_number TEXT,
               email TEXT)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS orders (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               client_id INTEGER,
               FOREIGN KEY client_id REFERENCES clients(id) DELETE ON CASCADE)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS books_orders (
               order_id INTEGER,
               book_id INTEGER,
               quantity INTEGER NOT NULL,
               PRIMARY KEY (order_id, book_id),
               FOREIGN KEY order_id REFERENCES orders(id) DELETE ON CASCADE,
               FOREIGN KEY book_id REFERENCES books(id) DELETE ON CASCADE)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS publish_requests (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               publisher TEXT NOT NULL,
               delivery_time INTEGER NOT NULL,
               delivery_cntr INTEGER NOT NULL,
               status INTEGER 0)
""")

cursor.execute("""
CREATE TABLE IF NOT EXISTS books_publish_requests (
               request_id INTEGER,
               book_id INTEGER,
               quantity INTEGER NOT NULL,
               PRIMARY KEY (request_id, book_id),
               FOREIGN KEY request_id REFERENCES publish_requests(id) DELETE ON CASCADE,
               FOREIGN KEY book_id REFERENCES books(id) DELETE ON CASCADE)
""")

with open("books.json", encoding="UTF-8") as file:
    books_dicts = json.load(file)
    authors = set()
    for d in books_dicts:
        cursor.execute("BEGIN")
        cursor.execute("""
INSERT INTO books (title, publisher, year, is_new, pages, subject, category, price) 
VALUES (:title, :publisher, :year, :is_new, :pages, :subject, :category, :price)
RETURNING id
""", d)
        book_id = cursor.fetchone()
        for author in d["authors"]:
            if author not in authors:
                authors.add(author)
                cursor.execute("INSERT INTO authors (name) VALUES (?) RETURNING id", (author,))
            else:
                cursor.execute("SELECT id FROM authors WHERE name = ?", (author,))
            author_id = cursor.fetchone()
            cursor.execute("INSERT INTO books_authors (book_id, author_id) VALUES (?, ?)",
                           (book_id, author_id,))
        cursor.execute("COMMIT")

connection.commit()
connection.close()
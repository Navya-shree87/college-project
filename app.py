import os
import sqlite3
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, urlparse

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "database.db")


def init_database():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            email TEXT NOT NULL UNIQUE,
            password TEXT NOT NULL
        )
    """)
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS dashboard_stats (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            value TEXT NOT NULL
        )
    """)

    cursor.execute(
        """
        INSERT INTO users (email, password)
        VALUES (?, ?)
        ON CONFLICT(email) DO UPDATE SET password = excluded.password
    """,
        ("student@college.edu", "123456"),
    )

    cursor.execute("SELECT COUNT(*) FROM dashboard_stats")
    if cursor.fetchone()[0] == 0:
        cursor.executemany(
            "INSERT INTO dashboard_stats (title, value) VALUES (?, ?)",
            [
                ("Total Students", "1,248"),
                ("Attendance", "92%"),
                ("Assignments", "18"),
                ("Grades", "A−"),
            ],
        )

    connection.commit()
    connection.close()


def read_template(name):
    path = os.path.join(BASE_DIR, "templates", name)
    with open(path, "r", encoding="utf-8") as template_file:
        return template_file.read()


def get_stats():
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    cursor.execute("SELECT title, value FROM dashboard_stats ORDER BY id")
    stats = cursor.fetchall()
    connection.close()
    return stats


def validate_user(email, password):
    connection = sqlite3.connect(DB_PATH)
    cursor = connection.cursor()
    cursor.execute(
        "SELECT id FROM users WHERE LOWER(email) = ? AND password = ?",
        (email.strip().lower(), password.strip()),
    )
    user = cursor.fetchone()
    connection.close()
    return user is not None


class CampusPortalHandler(BaseHTTPRequestHandler):

    def send_html(self, html, status=200, extra_headers=None):
        body = html.encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "text/html; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        if extra_headers:
            for name, value in extra_headers:
                self.send_header(name, value)
        self.end_headers()
        self.wfile.write(body)

    def send_redirect(self, location, cookie=None):
        self.send_response(302)
        self.send_header("Location", location)
        if cookie:
            self.send_header("Set-Cookie", cookie)
        self.end_headers()

    def is_logged_in(self):
        cookie_header = self.headers.get("Cookie", "")
        return "campus_session=authenticated" in cookie_header

    def do_GET(self):
        path = urlparse(self.path).path

        if path == "/":
            self.send_redirect("/dashboard" if self.is_logged_in() else "/login")
        elif path == "/login":
            if self.is_logged_in():
                self.send_redirect("/dashboard")
            else:
                html = read_template("login.html").replace("{{LOGIN_ERROR}}", "")
                self.send_html(html)
        elif path == "/dashboard":
            if not self.is_logged_in():
                self.send_redirect("/login")
                return

            stats = get_stats()
            default_titles = ["Total Students", "Attendance", "Assignments", "Grades"]
            default_values = ["1,248", "92%", "18", "A−"]

            while len(stats) < 4:
                index = len(stats)
                stats.append((default_titles[index], default_values[index]))

            cards = ""
            colors = ["blue", "green", "orange", "purple"]
            icons = [
                '<svg viewBox="0 0 24 24"><path d="M16 21v-2a4 4 0 0 0-4-4H6a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M22 21v-2a4 4 0 0 0-3-3.87M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
                '<svg viewBox="0 0 24 24"><rect x="3" y="4" width="18" height="17" rx="2"/><path d="M8 2v4M16 2v4M3 10h18M8 14l2 2 4-4"/></svg>',
                '<svg viewBox="0 0 24 24"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M8 13h8M8 17h6"/></svg>',
                '<svg viewBox="0 0 24 24"><path d="M3 3v18h18M7 16l4-4 3 3 5-7"/></svg>',
            ]

            for index in range(4):
                title, value = stats[index]
                cards += (
                    '<article class="summary-card">'
                    f'<div class="summary-icon {colors[index]}">{icons[index]}</div>'
                    f'<div><span class="summary-label">{title}</span><strong>{value}</strong>'
                    '<small>Updated today</small></div></article>'
                )

            html = read_template("dashboard.html").replace("{{STAT_CARDS}}", cards)
            self.send_html(html)
        elif path == "/logout":
            self.send_redirect("/login", "campus_session=; HttpOnly; Path=/; Max-Age=0")
        elif path.startswith("/static/"):
            relative_path = path[len("/static/"):]
            file_path = os.path.normpath(os.path.join(BASE_DIR, "static", relative_path))
            static_dir = os.path.join(BASE_DIR, "static")
            if not file_path.startswith(static_dir) or not os.path.isfile(file_path):
                self.send_error(404)
                return

            content_type = "text/css" if file_path.endswith(".css") else "application/octet-stream"
            with open(file_path, "rb") as static_file:
                body = static_file.read()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
        else:
            self.send_error(404, "Page not found")

    def do_POST(self):
        path = urlparse(self.path).path
        if path != "/login":
            self.send_error(404, "Page not found")
            return

        content_length = int(self.headers.get("Content-Length", 0))
        form_data = parse_qs(self.rfile.read(content_length).decode("utf-8"))
        email = form_data.get("email", [""])[0].strip().lower()
        password = form_data.get("password", [""])[0].strip()

        if validate_user(email, password):
            self.send_redirect("/dashboard", "campus_session=authenticated; HttpOnly; Path=/; Max-Age=86400")
        else:
            error_html = '<p class="login-error">Invalid email or password. Please try again.</p>'
            html = read_template("login.html").replace("{{LOGIN_ERROR}}", error_html)
            self.send_html(html, status=401)

    def log_message(self, format, *args):
        print("%s - %s" % (self.address_string(), format % args))


if __name__ == "__main__":
    init_database()
    server = HTTPServer(("127.0.0.1", 8000), CampusPortalHandler)
    print("Campus Portal running at http://127.0.0.1:8000")
    print("Login: student@college.edu / 123456")
    server.serve_forever()




import os
import secrets

from flask import Flask, render_template, request, redirect, session, flash
from werkzeug.security import generate_password_hash, check_password_hash
from database import get_connection

app = Flask(__name__, static_folder="public/static", static_url_path="/static")
secret_key = os.environ.get("SECRET_KEY")
if not secret_key and os.environ.get("VERCEL") == "1":
    raise RuntimeError("Set SECRET_KEY in the Vercel project environment.")
app.secret_key = secret_key or secrets.token_hex(32)


@app.route("/")
def home():
    return render_template("index.html")


@app.route('/login', methods=['GET', 'POST'])
def login():

    if request.method == 'POST':

        email = request.form['email']
        password = request.form['password']

        conn = get_connection()
        cur = conn.cursor()

        cur.execute(
            "SELECT * FROM users WHERE email=%s",
            (email,)
        )

        user = cur.fetchone()

        cur.close()
        conn.close()


        if user and check_password_hash(user[3], password):

            session['user'] = user[0]

            flash("Login successful!")

            return redirect("/dashboard")

        else:

            flash("Invalid email or password")

            return redirect("/login")


    return render_template('login.html')


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = request.form["password"]
        address = request.form["address"]


        # Check empty fields
        if not name or not email or not phone or not password or not address:
            flash("Please fill all fields!")
            return redirect("/register")


        conn = get_connection()
        cur = conn.cursor()


        # Check duplicate email
        cur.execute(
            "SELECT * FROM users WHERE email=%s",
            (email,)
        )

        existing_user = cur.fetchone()


        if existing_user:

            flash("Email already registered!")

            cur.close()
            conn.close()

            return redirect("/register")


        # Hash password before storing
        hashed_password = generate_password_hash(password)


        # Insert new user
        cur.execute(
            """
            INSERT INTO users
            (name, email, password, phone, address)
            VALUES (%s,%s,%s,%s,%s)
            """,
            (
                name,
                email,
                hashed_password,
                phone,
                address
            )
        )


        conn.commit()


        cur.close()
        conn.close()


        flash("Account created successfully!")

        return redirect("/login")


    return render_template("register.html")


@app.route("/dashboard")
def dashboard():

    if 'user' not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    cur.execute(
        "SELECT COUNT(*) FROM helprequests WHERE user_id = %s",
        (session['user'],)
    )
    total = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM helprequests WHERE user_id = %s AND status = 'Pending'",
        (session['user'],)
    )
    pending = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM helprequests WHERE user_id = %s AND status = 'Accepted'",
        (session['user'],)
    )
    accepted = cur.fetchone()[0]

    cur.execute(
        "SELECT COUNT(*) FROM helprequests WHERE user_id = %s AND status = 'Completed'",
        (session['user'],)
    )
    completed = cur.fetchone()[0]

    cur.close()
    conn.close()

    return render_template(
        "dashboard.html",
        total=total,
        pending=pending,
        accepted=accepted,
        completed=completed
    )

@app.route("/logout")
def logout():

    session.clear()

    flash("Logged out successfully!")

    return redirect("/login")



@app.route("/create-request", methods=["GET","POST"])
def create_request():

    if 'user' not in session:
        return redirect("/login")


    if request.method == "POST":

        title = request.form["title"]
        category = request.form["category"]
        description = request.form["description"]
        location = request.form["location"]


        if not title or not category or not description or not location:
            flash("Please fill all fields!")
            return redirect("/create-request")


        conn = get_connection()
        cur = conn.cursor()


        cur.execute(
            """
            INSERT INTO helprequests
            (user_id, title, category, description, location, status)
            VALUES (%s,%s,%s,%s,%s,%s)
            """,
            (
                session['user'],
                title,
                category,
                description,
                location,
                "Pending"
            )
        )


        conn.commit()

        cur.close()
        conn.close()


        flash("Help request submitted successfully!")

        return redirect("/dashboard")


    return render_template("create_request.html")

@app.route("/my-requests")
def my_requests():

    if 'user' not in session:
        return redirect("/login")


    conn = get_connection()

    cur = conn.cursor()


    cur.execute(
        """
        SELECT id, title, category, description, location, status
        FROM helprequests
        WHERE user_id=%s
        """,
        (session['user'],)
    )


    requests = cur.fetchall()


    cur.close()
    conn.close()


    return render_template(
        "my_requests.html",
        requests=requests
    )


@app.route("/volunteer")
def volunteer():

    if 'user' not in session:
        return redirect("/login")


    search = request.args.get("search")


    conn = get_connection()
    cur = conn.cursor()


    if search:

        cur.execute(
            """
            SELECT id, title, category, description, location, status
            FROM helprequests
            WHERE status='Pending'
            AND (
                category ILIKE %s
                OR location ILIKE %s
                OR title ILIKE %s
            )
            """,
            (
                "%" + search + "%",
                "%" + search + "%",
                "%" + search + "%"
            )
        )

    else:

        cur.execute(
            """
            SELECT id, title, category, description, location, status
            FROM helprequests
            WHERE status='Pending'
            """
        )


    requests = cur.fetchall()


    cur.close()
    conn.close()


    return render_template(
        "volunteer_dashboard.html",
        requests=requests
    )

@app.route("/accept/<int:id>")
def accept_request(id):

    if 'user' not in session:
        return redirect("/login")


    conn = get_connection()
    cur = conn.cursor()


    cur.execute(
        """
        UPDATE helprequests
        SET status='Accepted',
            volunteer_id=%s
        WHERE id=%s
        AND status='Pending'
        """,
        (
            session['user'],
            id
        )
    )


    conn.commit()

    cur.close()
    conn.close()


    flash("Request accepted successfully!")

    return redirect("/volunteer")

@app.route("/profile")
def profile():

    if 'user' not in session:
        return redirect("/login")

    conn = get_connection()

    cur = conn.cursor()

    cur.execute(
        """
        SELECT name, email, phone, address
        FROM users
        WHERE id=%s
        """,
        (session['user'],)
    )

    user = cur.fetchone()

    cur.close()
    conn.close()

    return render_template(
        "profile.html",
        user=user
    )


@app.route("/about")
def about():
    return render_template("about.html")


@app.route("/contact")
def contact():
    return render_template("contact.html")

@app.route("/complete/<int:request_id>")
def complete_request(request_id):

    if 'user' not in session:
        return redirect("/login")


    conn = get_connection()
    cur = conn.cursor()


    cur.execute(
        """
        UPDATE helprequests
        SET status='Completed'
        WHERE id=%s
        AND volunteer_id=%s
        AND status='Accepted'
        """,
        (
            request_id,
            session['user']
        )
    )


    conn.commit()


    cur.close()
    conn.close()


    flash("Request marked as completed!")

    return redirect("/volunteer")

@app.route("/edit-profile", methods=["GET", "POST"])
def edit_profile():

    if 'user' not in session:
        return redirect("/login")

    conn = get_connection()
    cur = conn.cursor()

    if request.method == "POST":

        name = request.form["name"]
        phone = request.form["phone"]
        address = request.form["address"]

        cur.execute(
            """
            UPDATE users
            SET name=%s,
                phone=%s,
                address=%s
            WHERE id=%s
            """,
            (name, phone, address, session["user"])
        )

        conn.commit()

        flash("Profile updated successfully!")

        cur.close()
        conn.close()

        return redirect("/profile")

    cur.execute(
        """
        SELECT name,email,phone,address
        FROM users
        WHERE id=%s
        """,
        (session["user"],)
    )

    user = cur.fetchone()

    cur.close()
    conn.close()

    return render_template(
        "edit_profile.html",
        user=user
    )

@app.route("/delete-request/<int:request_id>")
def delete_request(request_id):

    if 'user' not in session:
        return redirect("/login")


    conn = get_connection()
    cur = conn.cursor()


    cur.execute(
        """
        DELETE FROM helprequests
        WHERE id=%s
        AND user_id=%s
        AND status='Pending'
        """,
        (
            request_id,
            session['user']
        )
    )


    conn.commit()


    cur.close()
    conn.close()


    flash("Request cancelled successfully!")

    return redirect("/my-requests")

@app.errorhandler(404)
def page_not_found(error):
    return render_template("404.html"), 404



@app.errorhandler(500)
def internal_error(error):
    return render_template("500.html"), 500

if __name__ == "__main__":
    app.run(debug=True)
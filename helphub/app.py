


from flask import Flask, render_template, request, redirect, session
from database import get_connection

app = Flask(__name__)
app.secret_key = "helphub_secret_key"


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
            "SELECT * FROM users WHERE email=%s AND password=%s",
            (email, password)
        )

        user = cur.fetchone()

        cur.close()
        conn.close()

        if user:
            session['user'] = user[0]
            return redirect('/dashboard')

        else:
            return "Invalid email or password"


    return render_template('login.html')


@app.route("/register", methods=["GET", "POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        phone = request.form["phone"]
        password = request.form["password"]
        address = request.form["address"]


        conn = get_connection()

        cur = conn.cursor()

        
        cur.execute(
            """
            INSERT INTO users
            (name, email, password, phone, address)
            VALUES (%s,%s,%s,%s,%s)
            """,
            (name, email, password, phone, address)
        )


        conn.commit()

        cur.close()
        conn.close()


        return redirect("/login")


    return render_template("register.html")


@app.route("/dashboard")
def dashboard():

    if 'user' not in session:
        return redirect("/login")

    return render_template("dashboard.html")

@app.route("/logout")
def logout():

    session.clear()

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


        return redirect("/dashboard")


    return render_template("create_request.html")

@app.route("/my-requests")
def my_requests():

    if 'user' not in session:
        return redirect("/login")


@app.route("/volunteer")
def volunteer():

    conn = get_connection()

    cur = conn.cursor()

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

    conn = get_connection()

    cur = conn.cursor()


    cur.execute(
        """
        UPDATE helprequests
        SET status='Accepted',
            volunteer_id=%s
        WHERE id=%s
        """,
        (
            session['user'],
            id
        )
    )


    conn.commit()

    cur.close()
    conn.close()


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


if __name__ == "__main__":
    app.run(debug=True)
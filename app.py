from flask import Flask,render_template,request,redirect,session
import sqlite3
import random
import smtplib

app = Flask(__name__)
app.secret_key="secret123"

# ---------------- DATABASE ----------------

def get_db():
    conn=sqlite3.connect("voting.db")
    conn.row_factory=sqlite3.Row
    return conn


# ---------------- SEND OTP EMAIL ----------------

def send_otp(email,otp):

    sender="p.sindhu917645@gmail.com"
    password="xvfsfxxapanrcyaz"

    message=f"Subject: Voting OTP\n\nYour OTP is {otp}"

    server=smtplib.SMTP("smtp.gmail.com",587)
    server.starttls()
    server.login(sender,password)
    server.sendmail(sender,email,message)
    server.quit()


# ---------------- REGISTER ----------------

@app.route("/register",methods=["GET","POST"])
def register():

    if request.method=="POST":

        email=request.form["email"]
        password=request.form["password"]

        otp=random.randint(1000,9999)

        session["otp"]=otp
        session["temp_email"]=email
        session["temp_pass"]=password

        send_otp(email,otp)

        return redirect("/verify_otp")

    return render_template("register.html")


# ---------------- OTP VERIFY ----------------

@app.route("/verify_otp",methods=["GET","POST"])
def verify_otp():

    if request.method=="POST":

        user_otp=request.form["otp"]

        if int(user_otp)==session.get("otp"):

            conn=get_db()
            cur=conn.cursor()

            try:

                cur.execute(
                "INSERT INTO users(email,password) VALUES(?,?)",
                (session["temp_email"],session["temp_pass"])
                )

                conn.commit()

                # AUTO LOGIN AFTER OTP
                session["user"]=session["temp_email"]

                return redirect("/vote")

            except:
                return "Email already exists"

        else:
            return "Wrong OTP"

    return render_template("otp.html")


# ---------------- LOGIN ----------------

@app.route("/",methods=["GET","POST"])
@app.route("/login",methods=["GET","POST"])
def login():

    if request.method=="POST":

        email=request.form["email"]
        password=request.form["password"]

        conn=get_db()
        cur=conn.cursor()

        user=cur.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email,password)
        ).fetchone()

        if user:

            session["user"]=user["email"]
            return redirect("/vote")

        else:
            return "Invalid Login"

    return render_template("login.html")


# ---------------- VOTE PAGE ----------------

@app.route("/vote",methods=["GET","POST"])
def vote():

    if "user" not in session:
        return redirect("/login")

    conn=get_db()
    cur=conn.cursor()

    user=cur.execute(
    "SELECT * FROM users WHERE email=?",
    (session["user"],)
    ).fetchone()

    if user["voted"]==1:
        return "You already voted"

    if request.method=="POST":

        cid=request.form["candidate"]

        cur.execute(
        "UPDATE candidates SET votes=votes+1 WHERE id=?",
        (cid,)
        )

        cur.execute(
        "UPDATE users SET voted=1 WHERE email=?",
        (session["user"],)
        )

        conn.commit()

        return render_template("vote_success.html")

    candidates=cur.execute("SELECT * FROM candidates").fetchall()

    return render_template("vote.html",candidates=candidates)


# ---------------- ADMIN LOGIN ----------------

@app.route("/admin",methods=["GET","POST"])
def admin():

    if request.method=="POST":

        user=request.form["username"]
        password=request.form["password"]

        if user=="admin" and password=="admin123":

            session["admin"]=True
            return redirect("/dashboard")

    return render_template("admin_login.html")


# ---------------- DASHBOARD ----------------

@app.route("/dashboard")
def dashboard():

    if "admin" not in session:
        return redirect("/admin")

    return render_template("admin_dashboard.html")


# ---------------- ADD CANDIDATE ----------------

@app.route("/add_candidate",methods=["GET","POST"])
def add_candidate():

    if "admin" not in session:
        return redirect("/admin")

    if request.method=="POST":

        name=request.form["name"]
        party=request.form["party"]

        conn=get_db()
        cur=conn.cursor()

        cur.execute(
        "INSERT INTO candidates(name,party) VALUES(?,?)",
        (name,party)
        )

        conn.commit()

        return redirect("/view_candidate")

    return render_template("add_candidate.html")


# ---------------- VIEW CANDIDATE ----------------

@app.route("/view_candidate")
def view_candidate():

    if "admin" not in session:
        return redirect("/admin")

    conn=get_db()
    cur=conn.cursor()

    candidates=cur.execute("SELECT * FROM candidates").fetchall()

    return render_template("view_candidate.html",candidates=candidates)


# ---------------- RESULT ----------------

@app.route("/result")
def result():

    conn=get_db()
    cur=conn.cursor()

    candidates=cur.execute("SELECT * FROM candidates").fetchall()

    return render_template("view_result.html",candidates=candidates)


# ---------------- LOGOUT ----------------

@app.route("/logout")
def logout():

    session.clear()
    return redirect("/login")


if __name__=="__main__":
    app.run(debug=True)
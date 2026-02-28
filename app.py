from flask import Flask, render_template, request, redirect, url_for, session, flash
import pyodbc

app = Flask(__name__)
app.secret_key = "votre_cle_secrete"

# Fonction pour tester la connexion SQL
def test_connection(server, database, uid, pwd):
    try:
        conn = pyodbc.connect(
            f"DRIVER={{SQL Server}};"
            f"SERVER={server};"
            f"DATABASE={database};"
            f"UID={uid};"
            f"PWD={pwd};"
        )
        conn.close()
        return True
    except pyodbc.Error:
        return False

# Page login
@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        server = request.form["server"]
        database = request.form["database"]
        uid = request.form["uid"]
        pwd = request.form["pwd"]

        if test_connection(server, database, uid, pwd):
            session["server"] = server
            session["database"] = database
            session["uid"] = uid
            session["pwd"] = pwd
            return redirect(url_for("index"))
        else:
            flash("Connexion échouée. Vérifiez vos identifiants.")

    return render_template("login.html")

# Connexion SQL via session
def get_connection():
    return pyodbc.connect(
        f"DRIVER={{SQL Server}};"
        f"SERVER={session['server']};"
        f"DATABASE={session['database']};"
        f"UID={session['uid']};"
        f"PWD={session['pwd']};"
    )

# Page principale / index
@app.route("/")
def index():
    if "uid" not in session:
        return redirect(url_for("login"))

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT NumD, Abrev, Destination FROM Agence")
    agences = cursor.fetchall()
    conn.close()
    return render_template("agence_form.html", agences=agences)

# Déconnexion
@app.route("/logout")
def logout():
    session.clear()
    return redirect(url_for("login"))

# Ajouter une agence
@app.route("/add", methods=["POST"])
def add_agence():
    numd = request.form["NumD"]
    abrev = request.form["Abrev"]
    destination = request.form["Destination"]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "INSERT INTO Agence (NumD, Abrev, Destination) VALUES (?, ?, ?)",
        numd, abrev, destination
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

# Supprimer une agence
@app.route("/delete/<int:numd>")
def delete_agence(numd):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Agence WHERE NumD=?", numd)
    conn.commit()
    conn.close()
    return redirect(url_for("index"))

# Modifier une agence (pré-remplie)
@app.route("/edit/<int:numd>")
def edit_agence(numd):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT NumD, Abrev, Destination FROM Agence WHERE NumD=?", numd)
    agence = cursor.fetchone()
    conn.close()
    return render_template("edit_agence.html", agence=agence)

# Sauvegarder les modifications
@app.route("/update/<int:numd>", methods=["POST"])
def update_agence(numd):
    abrev = request.form["Abrev"]
    destination = request.form["Destination"]

    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE Agence SET Abrev=?, Destination=? WHERE NumD=?",
        abrev, destination, numd
    )
    conn.commit()
    conn.close()
    return redirect(url_for("index"))




from flask import Flask, render_template, request, session
import random
import sqlite3

app = Flask(__name__)
app.secret_key = "number-game-secret"

def database():
    con = sqlite3.connect("game.db")
    con.execute("""
        CREATE TABLE IF NOT EXISTS history (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            attempts INTEGER,
            result TEXT
        )
    """)
    con.commit()
    return con

@app.route("/", methods=["GET", "POST"])
def home():
    if "number" not in session:
        session["number"] = random.randint(1, 100)
        session["attempts"] = 0

    message = "Guess a number between 1 and 100"

    if request.method == "POST":
        guess = int(request.form["guess"])
        session["attempts"] += 1

        if guess < session["number"]:
            message = "Too Low! Try Again."
        elif guess > session["number"]:
            message = "Too High! Try Again."
        else:
            message = "Congratulations! You Won!"

            con = database()
            con.execute(
                "INSERT INTO history (attempts, result) VALUES (?, ?)",
                (session["attempts"], "Won")
            )
            con.commit()
            con.close()

            session.pop("number")
            session.pop("attempts")

    return render_template(
        "index.html",
        message=message,
        attempts=session.get("attempts", 0)
    )

@app.route("/restart")
def restart():
    session.clear()
    return home()

if __name__ == "__main__":
    database().close()
    app.run(debug=True)
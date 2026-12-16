import os
import secrets
import sqlite3
from pathlib import Path
from contextlib import closing

from flask import Flask, abort, render_template, request, session, redirect, url_for
from screening import assess

app = Flask(__name__)
app.config.update(SECRET_KEY=secrets.token_hex(32), MAX_CONTENT_LENGTH=100000,
                  DATABASE=Path(app.instance_path) / "reports.sqlite")
if os.getenv("VERCEL") == "1":
    app.config.update(SECRET_KEY=os.environ["FLASK_SECRET"], DATABASE=":memory:",
                      SESSION_COOKIE_SECURE=True, SESSION_COOKIE_SAMESITE="Lax")
else:
    Path(app.instance_path).mkdir(exist_ok=True)
reasons = ["Payment request", "Misleading promise", "Company identity", "Personal data request", "Other"]


@app.get("/")
def index():
    return render_template("index.html", data={}, saved=session.pop("saved", False))


@app.post("/check")
def check():
    data = {k: request.form.get(k, "").strip() for k in ("ad", "company", "website", "email")}
    if not data["ad"] or len(data["ad"]) > 8000 or any(len(data[k]) > 254 for k in ("company","website","email")):
        return render_template("index.html", data=data, error="Enter 1–8,000 characters and keep each company field under 255 characters."), 400
    result = assess(**data)
    session["token"] = secrets.token_hex(16)
    return render_template("index.html", data=data, result=result, reasons=reasons)


@app.post("/report")
def report():
    if not session.get("token") or request.form.get("token") != session["token"]:
        abort(400, "Please check the ad again before reporting.")
    reason = request.form.get("reason")
    notes = request.form.get("notes", "").strip()
    data = [request.form.get(k, "").strip() for k in ("ad", "company", "website", "email")]
    if reason not in reasons or len(notes)>500 or not 0<len(data[0])<=8000 or any(len(s)>254 for s in data[1:]):
        abort(400)
    with closing(sqlite3.connect(app.config["DATABASE"])) as db, db:
        db.execute("""CREATE TABLE IF NOT EXISTS reports (
            id TEXT PRIMARY KEY, ad TEXT, company TEXT, website TEXT, email TEXT,
            score INTEGER, reason TEXT, notes TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)""")
        db.execute("INSERT OR IGNORE INTO reports VALUES (?,?,?,?,?,?,?,?,CURRENT_TIMESTAMP)",
                   (session["token"], *data, assess(*data)["score"], reason, notes))
        if app.config["DATABASE"] == ":memory:":
            from vercel.blob.sync import put_blob
            db.commit()
            put_blob(f"reports/{session['token']}.sqlite", db.serialize(), access="private")
    session.pop("token")
    session["saved"] = True
    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run()

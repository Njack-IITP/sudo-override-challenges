from flask import Flask, request, render_template, redirect, make_response
import jwt
import datetime

app = Flask(__name__)

SECRET = "supersecretkey"

users = {
    "user": {"password": "user123", "role": "user"},
    "admin": {"password": "adminpass", "role": "admin"}
}

notes = {
    "user": ["buy milk", "finish assignment"],
    "admin": ["company secrets", "vault password"]
}


def generate_token(username):
    payload = {
        "user": username,
        "role": users[username]["role"],
        "exp": datetime.datetime.now(datetime.UTC) + datetime.timedelta(hours=2)
    }
    token = jwt.encode(payload, SECRET, algorithm="HS256")
    return token


def decode_token(token):
    return jwt.decode(token, options={"verify_signature": False})


@app.route("/", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        u = request.form["username"]
        p = request.form["password"]

        if u in users and users[u]["password"] == p:
            token = generate_token(u)
            resp = make_response(redirect("/dashboard"))
            resp.set_cookie("session", token)
            return resp

    return render_template("login.html")


@app.route("/dashboard")
def dashboard():
    token = request.cookies.get("session")

    if not token:
        return redirect("/")

    data = decode_token(token)
    user = data["user"]

    return render_template("dashboard.html", notes=notes[user], user=user)


@app.route("/vault")
def vault():
    token = request.cookies.get("session")

    if not token:
        return redirect("/")

    data = decode_token(token)

    if data["role"] != "admin":
        return "Access denied"

    flag = open("flag.txt").read()

    return render_template("vault.html", flag=flag)


if __name__ == "__main__":
    app.run(debug=True)

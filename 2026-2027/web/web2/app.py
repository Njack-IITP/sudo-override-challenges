from flask import Flask, request, render_template
from flask import render_template_string

app = Flask(__name__)

notes = []

@app.route("/")
def home():
    return render_template("index.html", notes=notes)


@app.route("/create", methods=["POST"])
def create():

    note = request.form["note"]
    notes.append(note)

    return "Note added!"


@app.route("/preview")
def preview():

    content = request.args.get("note")

    if not content:
        return "Nothing to preview"

    return render_template_string(content)


@app.route("/admin")
def admin():
    return "Admin area coming soon"


if __name__ == "__main__":
    app.run()
        
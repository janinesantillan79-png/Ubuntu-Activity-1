import os
from urllib.parse import quote_plus
from flask import Flask, request, jsonify
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)

pw = quote_plus(os.environ["DB_PASS"])
uri = f"mysql+pymysql://appuser:{pw}@127.0.0.1/schooldb"
app.config["SQLALCHEMY_DATABASE_URI"] = uri
db = SQLAlchemy(app)


class Student(db.Model):
    __tablename__ = "students"
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(50))
    email = db.Column(db.String(80))

    def to_dict(self):
        return dict(id=self.id, name=self.name, email=self.email)


@app.route("/")
def home():
    return """<!doctype html>
<html>
<head><title>Flask App</title></head>
<body>
  <h1>Hello from Flask!</h1>
  <h2>Endpoints</h2>
  <ul>
    <li><a href="/">GET /</a></li>
    <li><a href="/health">GET /health</a></li>
    <li><a href="/students">GET /students</a></li>
    <li><a href="/phpmyadmin">phpMyAdmin</a></li>
  </ul>

  <h2>Get One Student (GET /students/&lt;id&gt;)</h2>
  <form onsubmit="location.href='/students/' + this.sid.value; return false;">
    ID: <input type="number" name="sid" min="1" required>
    <button type="submit">Go</button>
  </form>

  <h2>Create Student (POST /students)</h2>
  <form onsubmit="sendReq('POST', '/students', {name: this.sname.value, email: this.semail.value}); return false;">
    Name: <input type="text" name="sname" required>
    Email: <input type="email" name="semail" required>
    <button type="submit">Create</button>
  </form>

  <h2>Update Student (PUT /students/&lt;id&gt;)</h2>
  <form onsubmit="sendReq('PUT', '/students/' + this.sid.value, {name: this.sname.value, email: this.semail.value}); return false;">
    ID: <input type="number" name="sid" min="1" required>
    Name: <input type="text" name="sname" required>
    Email: <input type="email" name="semail" required>
    <button type="submit">Update</button>
  </form>

  <h2>Delete Student (DELETE /students/&lt;id&gt;)</h2>
  <form onsubmit="sendReq('DELETE', '/students/' + this.sid.value); return false;">
    ID: <input type="number" name="sid" min="1" required>
    <button type="submit">Delete</button>
  </form>

  <h2>Response</h2>
  <pre id="out"></pre>

  <script>
    async function sendReq(method, url, body) {
      const opts = { method };
      if (body) {
        opts.headers = { 'Content-Type': 'application/json' };
        opts.body = JSON.stringify(body);
      }
      const res = await fetch(url, opts);
      const text = await res.text();
      document.getElementById('out').textContent = res.status + ' ' + res.statusText + '\\n' + text;
    }
  </script>
</body>
</html>"""


@app.route("/health")
def health():
    return {"status": "ok"}


@app.route("/students", methods=["POST"])
def create():
    d = request.get_json()
    s = Student(name=d["name"], email=d["email"])
    db.session.add(s)
    db.session.commit()
    return jsonify(s.to_dict()), 201


@app.route("/students")
def read_all():
    rows = Student.query.all()
    return jsonify([s.to_dict() for s in rows])


@app.route("/students/<int:i>")
def read_one(i):
    s = db.get_or_404(Student, i)
    return jsonify(s.to_dict())


@app.route("/students/<int:i>", methods=["PUT"])
def update(i):
    s = db.get_or_404(Student, i)
    d = request.get_json()
    s.name, s.email = d["name"], d["email"]
    db.session.commit()
    return jsonify(s.to_dict())


@app.route("/students/<int:i>", methods=["DELETE"])
def delete(i):
    s = db.get_or_404(Student, i)
    db.session.delete(s)
    db.session.commit()
    return "", 204


if __name__ == "__main__":
    app.run(debug=True)
import os
import random
import string
from datetime import datetime, timezone
from urllib.parse import urlparse

from flask import Flask, jsonify, redirect, render_template, request
from flask_sqlalchemy import SQLAlchemy

# ---------- App + database setup ----------
app = Flask(__name__)

basedir = os.path.abspath(os.path.dirname(__file__))
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///" + os.path.join(basedir, "urls.db")
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)
CODE_LENGTH = 6
ALPHABET = string.ascii_letters + string.digits


# ---------- Database model ----------
class URL(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    short_code = db.Column(db.String(10), unique=True, nullable=False, index=True)
    original_url = db.Column(db.Text, nullable=False)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    clicks = db.Column(db.Integer, default=0)

    def to_dict(self):
        return {
            "short_code": self.short_code,
            "original_url": self.original_url,
            "short_url": request.host_url + self.short_code,
            "clicks": self.clicks,
            "created_at": self.created_at.isoformat() if self.created_at else None,
        }


with app.app_context():
    db.create_all()


# ---------- Helper functions ----------
def generate_code():
    """Make a random 6-character code that is not already in the database."""
    while True:
        code = "".join(random.choices(ALPHABET, k=CODE_LENGTH))
        if not URL.query.filter_by(short_code=code).first():
            return code


def is_valid_url(url):
    """Accept only http/https URLs that have a host name."""
    if any(ch.isspace() for ch in url):
        return False
    try:
        parsed = urlparse(url)
        host = parsed.hostname
    except ValueError:
        return False
    if parsed.scheme not in ("http", "https") or not host:
        return False
    # Real hosts have a dot (example.com); allow localhost for testing
    return "." in host or host == "localhost"


# ---------- Routes ----------
@app.route("/")
def index():
    return render_template("index.html")


@app.route("/shorten", methods=["POST"])
def shorten():
    # Accept JSON ({"url": "..."}) or normal form data
    data = request.get_json(silent=True) or request.form
    long_url = (data.get("url") or "").strip()

    if not long_url:
        return jsonify(error="Please provide a 'url' value."), 400

    # Be friendly: add https:// if the user forgot the scheme
    if "://" not in long_url:
        long_url = "https://" + long_url

    if not is_valid_url(long_url):
        return jsonify(error="That does not look like a valid http/https URL."), 400

    # Reuse the existing short code if this URL was already shortened
    existing = URL.query.filter_by(original_url=long_url).first()
    if existing:
        return jsonify(existing.to_dict()), 200

    entry = URL(short_code=generate_code(), original_url=long_url)
    db.session.add(entry)
    db.session.commit()
    return jsonify(entry.to_dict()), 201


@app.route("/api/urls", methods=["GET"])
def list_urls():
    """Bonus endpoint: see everything that has been shortened."""
    entries = URL.query.order_by(URL.id.desc()).all()
    return jsonify([e.to_dict() for e in entries])


@app.route("/<string:code>")
def redirect_to_original(code):
    entry = URL.query.filter_by(short_code=code).first()
    if entry is None:
        return jsonify(error="Short URL not found."), 404

    entry.clicks += 1
    db.session.commit()
    return redirect(entry.original_url, code=302)


if __name__ == "__main__":
    app.run(debug=True)

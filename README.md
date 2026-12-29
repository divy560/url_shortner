# CodeAlpha_URLShortener

A simple URL shortener backend built with **Flask** and **SQLite** (CodeAlpha Backend Development Internship, Task 1).

## Features
- `POST /shorten` accepts a long URL and returns a unique 6-character short code
- Short code to original URL mapping stored in SQLite
- `GET /<code>` redirects to the original URL and counts clicks
- Input validation (http/https only) and duplicate detection
- `GET /api/urls` lists all shortened URLs
- Optional simple HTML frontend at `/`

## Setup
```bash
python -m venv venv
venv\Scripts\activate          # Windows
# source venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## API
**Shorten a URL**
```bash
curl -X POST http://127.0.0.1:5000/shorten -H "Content-Type: application/json" -d "{\"url\": \"https://www.example.com/some/very/long/path\"}"
```
Response:
```json
{
  "short_code": "aB3xYz",
  "short_url": "http://127.0.0.1:5000/aB3xYz",
  "original_url": "https://www.example.com/some/very/long/path",
  "clicks": 0,
  "created_at": "2026-10-24T00:00:00"
}
```

**Use the short URL:** open `http://127.0.0.1:5000/aB3xYz` in a browser and you are redirected.

| Method | Route | What it does |
|---|---|---|
| GET | `/` | HTML page to shorten a URL |
| POST | `/shorten` | Create a short URL (JSON `{"url": "..."}`) |
| GET | `/<code>` | Redirect to the original URL |
| GET | `/api/urls` | List all stored URLs |

## Project structure
```
CodeAlpha_URLShortener/
  app.py
  requirements.txt
  templates/index.html
```

---

# Build it yourself (learning guide)

Type each step yourself, run it, then move on. Do not copy the whole file at once.

### Step 1: Hello Flask
```python
from flask import Flask
app = Flask(__name__)

@app.route("/")
def index():
    return "It works"

if __name__ == "__main__":
    app.run(debug=True)
```
Run `python app.py`, open the link. If you see "It works", Flask is fine.

### Step 2: Add the database
Add Flask-SQLAlchemy, a `URL` model with `short_code` and `original_url`, and `db.create_all()`.
Idea: one row in the table = one shortened link.

### Step 3: Generate a short code
Write `generate_code()` using `random.choices(string.ascii_letters + string.digits, k=6)`.
Idea: keep generating until the code is not already in the table.

### Step 4: POST /shorten
Read `url` from the request, validate it, create a `URL` row, save it, return JSON.
Test with curl or Postman before touching HTML.

### Step 5: Redirect route
`@app.route("/<code>")`: find the row by `short_code`, then `return redirect(row.original_url)`. If not found, return 404.

### Step 6: Frontend (optional)
One input, one button, and a `fetch("/shorten", ...)` call that shows the result.

### Step 7: Bonus
Click counter, duplicate URL check, `/api/urls` list.

## Author
Divyansh (GitHub: divy560)

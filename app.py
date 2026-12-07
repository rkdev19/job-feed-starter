"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first.
Optional: fresher=false to include experienced roles. Run: python app.py"""
from flask import Flask, jsonify, request
from jobfeed.feed import load, search

app = Flask(__name__)
JOBS = load()  # 325 rows, small enough to keep in memory

@app.get("/jobs")
def jobs():
    fresher_only = request.args.get("fresher", "true").lower() not in ("false", "0", "no")
    results = search(JOBS, city=request.args.get("city"), role_contains=request.args.get("q"),
                     fresher_only=fresher_only)
    resp = jsonify(results)
    resp.headers["Access-Control-Allow-Origin"] = "*"  # so any frontend can call it
    return resp

@app.get("/")
def index():
    return jsonify(endpoint="/jobs", params={"city": "Pune", "q": "analyst", "fresher": "true|false"})

if __name__ == "__main__":
    app.run(debug=True, port=8000)

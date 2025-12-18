from flask import Flask, request, jsonify
from flask_cors import CORS
import oracledb

# Initialize Oracle client
oracledb.init_oracle_client(lib_dir=r"C:\instantclient-basic-windows\instantclient_23_8")

app = Flask(__name__)
CORS(app)

# Connection pool
pool = oracledb.create_pool(
    user="MOVIES_USER",
    password="movies_pass",
    dsn="localhost:1521/XE",
    min=2,
    max=5,
    increment=1
)

@app.route("/testdb", methods=["GET"])
def test_db():
    try:
        with pool.acquire() as conn:
            cur = conn.cursor()
            cur.execute("SELECT 'Connected to Oracle!' FROM dual")
            msg = cur.fetchone()[0]
            return jsonify({"message": msg})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/query", methods=["POST"])
def run_query():
    data = request.json
    query = data.get("query", "").strip()

    if query.endswith(";"):
        query = query[:-1]

    if not query:
        return jsonify({"status": "error", "message": "No query provided"}), 400

    movies_columns = [
        "id","Series_Title","Released_Year","Certificates","Runtime","Genre","IMDB_Rating",
        "Overview","Meta_score","Director","Star1","Star2","Star3","Star4",
        "No_of_Votes","Gross"
    ]

    try:
        with pool.acquire() as conn:
            cur = conn.cursor()

            if query.lower().startswith("select * from movies"):
                query = f"SELECT {', '.join(movies_columns)} FROM movies"

            cur.execute(query)

            cols = [d[0].lower() for d in cur.description] if cur.description else []

            rows = []
            for row in cur:
                row_dict = {}
                for i, value in enumerate(row):
                    if isinstance(value, oracledb.LOB):
                        row_dict[cols[i]] = value.read() if value is not None else None
                    else:
                        row_dict[cols[i]] = value
                rows.append(row_dict)

        return jsonify({"status": "success", "data": rows})

    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


@app.route("/full_overview/<int:movie_id>", methods=["GET"])
def full_overview(movie_id):
    try:
        with pool.acquire() as conn:
            cur = conn.cursor()
            cur.execute("SELECT Overview FROM movies WHERE id = :id", [movie_id])
            row = cur.fetchone()
            if row:
                overview = row[0].read() if isinstance(row[0], oracledb.LOB) else row[0]
                return jsonify({"status": "success", "overview": overview})
            else:
                return jsonify({"status": "error", "message": "Movie not found"}), 404
    except Exception as e:
        return jsonify({"status": "error", "message": str(e)})


if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

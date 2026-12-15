import os
import psycopg
from flask import Flask, jsonify

app = Flask(__name__)


def db():
    return psycopg.connect(
        host=os.environ["DB_HOST"], dbname=os.environ["POSTGRES_DB"],
        user=os.environ["POSTGRES_USER"], password=os.environ["POSTGRES_PASSWORD"],
        connect_timeout=3,
    )


@app.get("/api/health")
def health():
    return "ok - TP8 GitOps"


@app.get("/api/visites")
def visites():
    with db() as c:
        # Serialize first-use DDL across replicas; lock released at commit.
        c.execute("SELECT pg_advisory_xact_lock(6006)")
        c.execute("CREATE TABLE IF NOT EXISTS visites(id serial, t timestamptz default now())")
        c.execute("INSERT INTO visites DEFAULT VALUES")
        n = c.execute("SELECT count(*) FROM visites").fetchone()[0]
    return jsonify(pod=os.environ.get("HOSTNAME"), visites=n,
                   version=os.environ.get("APP_VERSION", "1.0"))


@app.get("/api/cpu")
def cpu():
    return str(sum(i * i for i in range(2_000_000)))

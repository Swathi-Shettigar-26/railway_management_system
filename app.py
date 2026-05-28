from flask import Flask, render_template, request, jsonify
import sqlite3, os

app = Flask(__name__)
DB = os.path.join(os.path.dirname(__file__), "railway.db")

def query_db(sql, args=(), one=False, write=False):
    conn = sqlite3.connect(DB)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    cur = conn.cursor()
    try:
        cur.execute(sql, args)
        if write:
            conn.commit()
            return {"rowcount": cur.rowcount, "lastrowid": cur.lastrowid}
        rv = cur.fetchone() if one else cur.fetchall()
        return rv
    except Exception as e:
        conn.rollback()
        raise e
    finally:
        conn.close()

# ── Pages ──────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/trains")
def trains():
    return render_template("trains.html")

@app.route("/stations")
def stations():
    return render_template("stations.html")

@app.route("/schedules")
def schedules():
    return render_template("schedules.html")

@app.route("/passengers")
def passengers():
    return render_template("passengers.html")

@app.route("/tickets")
def tickets():
    return render_template("tickets.html")

@app.route("/query")
def query_page():
    return render_template("query.html")

# ── API: Dashboard stats ───────────────────────────────────────────────
@app.route("/api/stats")
def stats():
    return jsonify({
        "trains":     query_db("SELECT COUNT(*) c FROM Train", one=True)["c"],
        "stations":   query_db("SELECT COUNT(*) c FROM Station", one=True)["c"],
        "passengers": query_db("SELECT COUNT(*) c FROM Passenger", one=True)["c"],
        "tickets":    query_db("SELECT COUNT(*) c FROM Ticket", one=True)["c"],
        "revenue":    round(query_db("SELECT COALESCE(SUM(fare),0) c FROM Ticket WHERE status='Confirmed'", one=True)["c"], 2),
        "confirmed":  query_db("SELECT COUNT(*) c FROM Ticket WHERE status='Confirmed'", one=True)["c"],
    })

# ── API: Trains ────────────────────────────────────────────────────────
@app.route("/api/trains", methods=["GET","POST"])
def api_trains():
    if request.method == "POST":
        d = request.json
        r = query_db(
            "INSERT INTO Train(train_number,train_name,train_type,total_seats) VALUES(?,?,?,?)",
            (d["train_number"], d["train_name"], d["train_type"], d["total_seats"]), write=True)
        return jsonify({"success": True, "id": r["lastrowid"]})
    rows = query_db("SELECT * FROM Train ORDER BY train_id")
    return jsonify([dict(r) for r in rows])

@app.route("/api/trains/<int:tid>", methods=["DELETE"])
def delete_train(tid):
    query_db("DELETE FROM Train WHERE train_id=?", (tid,), write=True)
    return jsonify({"success": True})

# ── API: Stations ──────────────────────────────────────────────────────
@app.route("/api/stations", methods=["GET","POST"])
def api_stations():
    if request.method == "POST":
        d = request.json
        r = query_db(
            "INSERT INTO Station(name,city,state,platform_count) VALUES(?,?,?,?)",
            (d["name"], d["city"], d["state"], d["platform_count"]), write=True)
        return jsonify({"success": True, "id": r["lastrowid"]})
    rows = query_db("SELECT * FROM Station ORDER BY station_id")
    return jsonify([dict(r) for r in rows])

@app.route("/api/stations/<int:sid>", methods=["DELETE"])
def delete_station(sid):
    query_db("DELETE FROM Station WHERE station_id=?", (sid,), write=True)
    return jsonify({"success": True})

# ── API: Schedules ─────────────────────────────────────────────────────
@app.route("/api/schedules", methods=["GET","POST"])
def api_schedules():
    if request.method == "POST":
        d = request.json
        r = query_db(
            "INSERT INTO Schedule(train_id,journey_date,available_seats,status) VALUES(?,?,?,?)",
            (d["train_id"], d["journey_date"], d["available_seats"], d.get("status","On Time")), write=True)
        return jsonify({"success": True, "id": r["lastrowid"]})
    rows = query_db("""
        SELECT s.schedule_id, t.train_name, t.train_number, s.journey_date,
               s.available_seats, (t.total_seats - s.available_seats) AS reserved_seats, s.status
        FROM Schedule s JOIN Train t ON s.train_id=t.train_id
        ORDER BY s.journey_date DESC
    """)
    return jsonify([dict(r) for r in rows])

# ── API: Passengers ────────────────────────────────────────────────────
@app.route("/api/passengers", methods=["GET","POST"])
def api_passengers():
    if request.method == "POST":
        d = request.json
        r = query_db(
            "INSERT INTO Passenger(name,age,gender,email,phone,is_handicapped) VALUES(?,?,?,?,?,?)",
            (d["name"], d["age"], d["gender"], d.get("email",""), d.get("phone",""), int(d.get("is_handicapped", 0))), write=True)
        return jsonify({"success": True, "id": r["lastrowid"]})
    rows = query_db("SELECT * FROM Passenger ORDER BY passenger_id")
    return jsonify([dict(r) for r in rows])

@app.route("/api/passengers/<int:pid>", methods=["DELETE"])
def delete_passenger(pid):
    query_db("DELETE FROM Passenger WHERE passenger_id=?", (pid,), write=True)
    return jsonify({"success": True})

# ── API: Tickets ───────────────────────────────────────────────────────
@app.route("/api/tickets", methods=["GET","POST"])
def api_tickets():
    if request.method == "POST":
        d = request.json
        passenger = query_db("SELECT age, is_handicapped FROM Passenger WHERE passenger_id=?", (d["passenger_id"],), one=True)
        
        fare = float(d["fare"])
        seat_number = d.get("seat_number", "")
        if not seat_number: seat_number = "AUTO"
        status = d.get("status", "Confirmed")
        
        if passenger and (passenger["age"] >= 60 or passenger["is_handicapped"]):
            fare = fare * 0.5  # 50% concession for priority
            if seat_number == "AUTO":
                seat_number = "Lower"  # Assured Lower Berth
            status = "Confirmed"  # Assured Confirmation
            
        r = query_db(
            """INSERT INTO Ticket(passenger_id,schedule_id,from_station,to_station,
               seat_number,class,fare,booking_date,status)
               VALUES(?,?,?,?,?,?,?,DATE('now'),?)""",
            (d["passenger_id"], d["schedule_id"], d["from_station"], d["to_station"],
             seat_number, d["class"], fare, status), write=True)
        return jsonify({"success": True, "id": r["lastrowid"]})
    rows = query_db("""
        SELECT tk.ticket_id, p.name passenger, t.train_name, t.train_number,
               s.journey_date, sf.name from_station, st2.name to_station,
               tk.seat_number, tk.class, tk.fare, tk.status, tk.booking_date
        FROM Ticket tk
        JOIN Passenger p ON tk.passenger_id=p.passenger_id
        JOIN Schedule  s ON tk.schedule_id=s.schedule_id
        JOIN Train     t ON s.train_id=t.train_id
        JOIN Station  sf ON tk.from_station=sf.station_id
        JOIN Station st2 ON tk.to_station=st2.station_id
        ORDER BY tk.ticket_id DESC
    """)
    return jsonify([dict(r) for r in rows])

@app.route("/api/tickets/<int:tid>/cancel", methods=["POST"])
def cancel_ticket(tid):
    query_db("UPDATE Ticket SET status='Cancelled' WHERE ticket_id=?", (tid,), write=True)
    return jsonify({"success": True})

# ── API: Custom SQL Query Runner ───────────────────────────────────────
@app.route("/api/run-query", methods=["POST"])
def run_query():
    sql = request.json.get("sql","").strip()
    if not sql:
        return jsonify({"error": "Empty query"}), 400
    try:
        conn = sqlite3.connect(DB)
        conn.row_factory = sqlite3.Row
        cur = conn.cursor()
        cur.execute(sql)
        is_write = sql.upper().startswith(("INSERT","UPDATE","DELETE","CREATE","DROP","ALTER"))
        if is_write:
            conn.commit()
            result = {"message": f"Query OK — {cur.rowcount} row(s) affected.", "rows": [], "columns": []}
        else:
            rows = cur.fetchall()
            cols = [d[0] for d in cur.description] if cur.description else []
            result = {"columns": cols, "rows": [list(r) for r in rows], "message": f"{len(rows)} row(s) returned."}
        conn.close()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 400

# ── API: Table list for schema browser ────────────────────────────────
@app.route("/api/schema")
def schema():
    conn = sqlite3.connect(DB)
    cur = conn.cursor()
    cur.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")
    tables = [r[0] for r in cur.fetchall()]
    result = {}
    for t in tables:
        cur.execute(f"PRAGMA table_info({t})")
        result[t] = [{"cid":r[0],"name":r[1],"type":r[2],"notnull":r[3],"pk":r[5]} for r in cur.fetchall()]
    conn.close()
    return jsonify(result)

# ── Dropdown helpers ───────────────────────────────────────────────────
@app.route("/api/dropdown/trains")
def dd_trains():
    rows = query_db("SELECT train_id, train_number||' - '||train_name label FROM Train ORDER BY train_name")
    return jsonify([dict(r) for r in rows])

@app.route("/api/dropdown/stations")
def dd_stations():
    rows = query_db("SELECT station_id, name||' ('||city||')' label FROM Station ORDER BY name")
    return jsonify([dict(r) for r in rows])

@app.route("/api/dropdown/schedules")
def dd_schedules():
    rows = query_db("""SELECT s.schedule_id,
        t.train_number||' - '||t.train_name||' ('||s.journey_date||')' label
        FROM Schedule s JOIN Train t ON s.train_id=t.train_id ORDER BY s.journey_date""")
    return jsonify([dict(r) for r in rows])

@app.route("/api/dropdown/passengers")
def dd_passengers():
    rows = query_db("SELECT passenger_id, name||' (ID:'||passenger_id||')' label FROM Passenger ORDER BY name")
    return jsonify([dict(r) for r in rows])

if __name__ == "__main__":
    if not os.path.exists(DB):
        from init_db import init_db
        init_db()
    app.run(debug=True, port=5000)

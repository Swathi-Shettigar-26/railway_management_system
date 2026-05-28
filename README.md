# 🚆 Railway Management System — DBMS Project

A full-stack web app built with **Python Flask + SQLite** for managing a railway system.

---

## 📁 Project Structure

```
railway_app/
├── app.py          ← Flask backend (all API routes)
├── init_db.py      ← Database setup & seed data
├── railway.db      ← SQLite database (auto-created)
├── start.bat       ← One-click startup (Windows)
├── templates/
│   ├── base.html       ← Shared layout & sidebar
│   ├── index.html      ← Dashboard
│   ├── trains.html     ← Train management
│   ├── stations.html   ← Station management
│   ├── schedules.html  ← Schedule management
│   ├── passengers.html ← Passenger management
│   ├── tickets.html    ← Ticket booking
│   └── query.html      ← SQL Runner (demo tool)
```

---

## 🚀 How to Run

### Step 1 — Install Python
Download from https://python.org → check **"Add Python to PATH"** during install.

### Step 2 — Start the app
Double-click **`start.bat`**  
OR open a terminal in this folder and run:
```
pip install flask
python init_db.py
python app.py
```

### Step 3 — Open in browser
Go to: **http://127.0.0.1:5000**

---

## 🗄️ Database Schema

| Table       | Description                          |
|-------------|--------------------------------------|
| `Station`   | Railway stations with city/state     |
| `Train`     | Train details (number, name, type)   |
| `Route`     | Train stops with arrival/departure   |
| `Schedule`  | Train runs on specific dates         |
| `Passenger` | Passenger personal details           |
| `Ticket`    | Bookings linking passengers & trains |

---

## ✨ Features

- 📊 **Dashboard** — Live stats + quick SQL widget
- 🚂 **Trains** — Add/delete trains
- 🏟️ **Stations** — Add/delete stations
- 🗓️ **Schedules** — Manage train runs by date
- 👥 **Passengers** — Add/search passengers
- 🎫 **Tickets** — Book & cancel tickets (with JOINs)
- 💻 **SQL Runner** — Run any SQL query live, with preset examples for demos

---

## 💡 Demo Tips (for your teacher)

1. Open **SQL Runner** → click any preset query to show JOINs, GROUP BY, etc.
2. Show the **Schema panel** on the left to explain the ER structure.
3. Use `Ctrl+Enter` in the SQL editor to run queries quickly.
4. Book a ticket on the Tickets page → show it appear in the SQL results.

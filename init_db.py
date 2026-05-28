import sqlite3

def init_db():
    conn = sqlite3.connect("railway.db")
    cur = conn.cursor()

    cur.executescript("""
    PRAGMA foreign_keys = ON;

    CREATE TABLE IF NOT EXISTS Station (
        station_id   INTEGER PRIMARY KEY AUTOINCREMENT,
        name         TEXT NOT NULL,
        city         TEXT NOT NULL,
        state        TEXT NOT NULL,
        platform_count INTEGER DEFAULT 1
    );

    CREATE TABLE IF NOT EXISTS Train (
        train_id     INTEGER PRIMARY KEY AUTOINCREMENT,
        train_number TEXT NOT NULL UNIQUE,
        train_name   TEXT NOT NULL,
        train_type   TEXT CHECK(train_type IN ('Express','Superfast','Local','Rajdhani','Shatabdi')),
        total_seats  INTEGER NOT NULL
    );

    CREATE TABLE IF NOT EXISTS Route (
        route_id        INTEGER PRIMARY KEY AUTOINCREMENT,
        train_id        INTEGER NOT NULL REFERENCES Train(train_id),
        station_id      INTEGER NOT NULL REFERENCES Station(station_id),
        stop_number     INTEGER NOT NULL,
        arrival_time    TEXT,
        departure_time  TEXT,
        distance_km     INTEGER DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS Schedule (
        schedule_id  INTEGER PRIMARY KEY AUTOINCREMENT,
        train_id     INTEGER NOT NULL REFERENCES Train(train_id),
        journey_date TEXT NOT NULL,
        available_seats INTEGER NOT NULL,
        status       TEXT DEFAULT 'On Time' CHECK(status IN ('On Time','Delayed','Cancelled'))
    );

    CREATE TABLE IF NOT EXISTS Passenger (
        passenger_id INTEGER PRIMARY KEY AUTOINCREMENT,
        name         TEXT NOT NULL,
        age          INTEGER NOT NULL,
        gender       TEXT CHECK(gender IN ('Male','Female','Other')),
        email        TEXT,
        phone        TEXT,
        is_handicapped BOOLEAN DEFAULT 0
    );

    CREATE TABLE IF NOT EXISTS Ticket (
        ticket_id    INTEGER PRIMARY KEY AUTOINCREMENT,
        passenger_id INTEGER NOT NULL REFERENCES Passenger(passenger_id),
        schedule_id  INTEGER NOT NULL REFERENCES Schedule(schedule_id),
        from_station INTEGER NOT NULL REFERENCES Station(station_id),
        to_station   INTEGER NOT NULL REFERENCES Station(station_id),
        seat_number  TEXT,
        class        TEXT CHECK(class IN ('Sleeper','AC 3-Tier','AC 2-Tier','AC First Class','General')),
        fare         REAL NOT NULL,
        booking_date TEXT NOT NULL,
        status       TEXT DEFAULT 'Confirmed' CHECK(status IN ('Confirmed','Waitlisted','Cancelled'))
    );

    -- Seed: Stations
    INSERT OR IGNORE INTO Station (name, city, state, platform_count) VALUES
        ('Mysuru Junction',     'Mysuru',    'Karnataka', 5),
        ('KSR Bengaluru',       'Bengaluru', 'Karnataka', 10),
        ('Chennai Central',     'Chennai',   'Tamil Nadu', 12),
        ('Mumbai CST',          'Mumbai',    'Maharashtra', 18),
        ('New Delhi',           'New Delhi', 'Delhi', 16),
        ('Hyderabad Deccan',    'Hyderabad', 'Telangana', 6),
        ('Kochi Central',       'Kochi',     'Kerala', 4),
        ('Pune Junction',       'Pune',      'Maharashtra', 6),
        ('Ahmedabad Junction',  'Ahmedabad', 'Gujarat', 8),
        ('Kolkata Howrah',      'Kolkata',   'West Bengal', 23);

    -- Seed: Trains
    INSERT OR IGNORE INTO Train (train_number, train_name, train_type, total_seats) VALUES
        ('12007', 'Shatabdi Express',      'Shatabdi',   500),
        ('22691', 'Rajdhani Express',      'Rajdhani',   700),
        ('16021', 'Kaveri Express',        'Express',    800),
        ('12628', 'Karnataka Express',     'Superfast',  900),
        ('11013', 'Mumbai Express',        'Express',    750),
        ('12163', 'Dadar Express',         'Express',    600),
        ('12295', 'Sanghamitra Express',   'Superfast',  850),
        ('12601', 'Chennai Mail',          'Express',    780),
        ('16525', 'Island Express',        'Express',    660),
        ('12657', 'Bengaluru Mail',        'Superfast',  820);

    -- Seed: Routes (simplified)
    INSERT OR IGNORE INTO Route (train_id, station_id, stop_number, arrival_time, departure_time, distance_km) VALUES
        (1, 1, 1, NULL,    '06:00', 0),
        (1, 2, 2, '08:00','08:10', 139),
        (1, 3, 3, '13:00', NULL,   528),
        (2, 2, 1, NULL,    '20:00', 0),
        (2, 5, 2, '08:00', NULL,   2150),
        (3, 1, 1, NULL,    '07:30', 0),
        (3, 2, 2, '09:30','09:40', 139),
        (3, 6, 3, '18:00', NULL,   700),
        (4, 2, 1, NULL,    '19:00', 0),
        (4, 5, 2, '07:30', NULL,   2150);

    -- Seed: Schedules
    INSERT OR IGNORE INTO Schedule (train_id, journey_date, available_seats, status) VALUES
        (1, '2026-05-10', 120, 'On Time'),
        (1, '2026-05-11', 80,  'On Time'),
        (2, '2026-05-10', 200, 'On Time'),
        (2, '2026-05-12', 150, 'Delayed'),
        (3, '2026-05-10', 300, 'On Time'),
        (4, '2026-05-11', 50,  'On Time'),
        (5, '2026-05-10', 400, 'On Time'),
        (6, '2026-05-13', 180, 'On Time'),
        (7, '2026-05-10', 220, 'Cancelled'),
        (8, '2026-05-14', 310, 'On Time');

    -- Seed: Passengers
    INSERT OR IGNORE INTO Passenger (name, age, gender, email, phone) VALUES
        ('Arjun Sharma',   24, 'Male',   'arjun@email.com',  '9876543210'),
        ('Priya Nair',     31, 'Female', 'priya@email.com',  '9876543211'),
        ('Rahul Verma',    45, 'Male',   'rahul@email.com',  '9876543212'),
        ('Sneha Rao',      27, 'Female', 'sneha@email.com',  '9876543213'),
        ('Kiran Patil',    38, 'Male',   'kiran@email.com',  '9876543214'),
        ('Meena Iyer',     52, 'Female', 'meena@email.com',  '9876543215'),
        ('Aditya Kumar',   19, 'Male',   'aditya@email.com', '9876543216'),
        ('Divya Menon',    33, 'Female', 'divya@email.com',  '9876543217'),
        ('Suresh Babu',    60, 'Male',   'suresh@email.com', '9876543218'),
        ('Lakshmi Devi',   41, 'Female', 'lakshmi@email.com','9876543219');

    -- Seed: Tickets
    INSERT OR IGNORE INTO Ticket (passenger_id, schedule_id, from_station, to_station, seat_number, class, fare, booking_date, status) VALUES
        (1, 1, 1, 3, 'A1-12', 'AC 2-Tier',      850.00, '2026-04-20', 'Confirmed'),
        (2, 1, 1, 2, 'B2-05', 'Sleeper',         320.00, '2026-04-21', 'Confirmed'),
        (3, 2, 2, 5, 'C1-18', 'AC First Class', 2400.00, '2026-04-22', 'Confirmed'),
        (4, 3, 1, 6, 'D3-09', 'AC 3-Tier',       620.00, '2026-04-23', 'Confirmed'),
        (5, 4, 2, 5, 'E2-22', 'Sleeper',         780.00, '2026-04-24', 'Waitlisted'),
        (6, 5, 1, 2, 'F1-03', 'General',         120.00, '2026-04-25', 'Confirmed'),
        (7, 6, 2, 5, 'G2-14', 'AC 2-Tier',      1800.00, '2026-04-26', 'Confirmed'),
        (8, 7, 1, 3, 'H1-07', 'Sleeper',         450.00, '2026-04-27', 'Cancelled'),
        (9, 8, 2, 4, 'I3-11', 'AC 3-Tier',       950.00, '2026-04-28', 'Confirmed'),
        (10,9, 1, 2, 'J2-16', 'Sleeper',         290.00, '2026-04-29', 'Confirmed');
    """)

    conn.commit()
    conn.close()
    print("✅ Database initialized with sample data!")

if __name__ == "__main__":
    init_db()

# db_init.py
# Creates tables and inserts sample data for quick demo.
import os, random, datetime
from db import init_schema, query

def seed_tenants(n=20):
    first_names = ["Ali","Aisha","Bala","Chen","Devi","Ethan","Fatimah","Goh","Hassan","Irene"]
    last_names = ["Tan","Lee","Lim","Wong","Ong","Chong","Ng","Kumar","Rahman","Teo"]
    for i in range(n):
        fn = random.choice(first_names)
        ln = random.choice(last_names)
        email = f"{fn.lower()}.{ln.lower()}{i}@gmail.com"
        unit = f"A-{random.randint(1,20)}-{random.randint(1,10)}"
        phone = f"+60{random.randint(100000000, 199999999)}"
        lease = (datetime.date.today() - datetime.timedelta(days=random.randint(30, 900))).isoformat()
        emerg = f"{fn}'s friend: +60{random.randint(200000000, 299999999)}"
        query("""INSERT INTO tenants(first_name,last_name,email,unit_number,phone,lease_start_date,emergency_contact)
                 VALUES(?,?,?,?,?,?,?)""", (fn, ln, email, unit, phone, lease, emerg), fetch=None)

def seed_vendors():
    vendors = [
        ("Bright Sparks Sdn Bhd", "Mr Lim", "electrical@gmail.com", "+60123456789", "Electrical", 120.0, 4.6),
        ("CoolAir Services", "Ms Tan", "hvac@gmail.com", "+60199887766", "HVAC", 150.0, 4.5),
        ("PipeMasters", "Mr Kumar", "plumbing@gmail.com", "+60111222333", "Plumbing", 110.0, 4.4),
        ("GreenClean", "Ms Wong", "clean@gmail.com", "+60135557788", "Cleaning", 80.0, 4.2),
    ]
    for v in vendors:
        query("""INSERT INTO vendors(company_name, contact_person, email, phone, specialization, hourly_rate, rating)
                 VALUES(?,?,?,?,?,?,?)""", v, fetch=None)

def seed_solutions_from_csv():
    import csv
    with open("data/sample_solutions.csv", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            query("""INSERT INTO solutions_database(issue_category, problem_description, solution_steps, estimated_cost, estimated_time, difficulty_level)
                     VALUES(?,?,?,?,?,?)""",
                  (row["issue_category"], row["problem_description"], row["solution_steps"], float(row["estimated_cost"]), row["estimated_time"], row["difficulty_level"]),
                  fetch=None)

def main():
    init_schema()
    seed_tenants(20)
    seed_vendors()
    seed_solutions_from_csv()
    print("Database initialized with sample data.")

if __name__ == "__main__":
    main()

import os
import psycopg2
from dotenv import load_dotenv
import random

def get_connection():
    """Establishes and returns a connection to the PostgreSQL database."""
    load_dotenv()
    return psycopg2.connect(
        host=os.getenv("DB_HOST", "localhost"),
        port=os.getenv("DB_PORT", "5432"),
        dbname=os.getenv("DB_NAME", "college_predictor"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", "yourpassword")
    )

def setup_database():
    """Creates the necessary tables and seeds the database with mock data."""
    conn = get_connection()
    cur = conn.cursor()

    # Drop existing tables
    cur.execute("DROP TABLE IF EXISTS students CASCADE;")
    cur.execute("DROP TABLE IF EXISTS cutoffs CASCADE;")
    cur.execute("DROP TABLE IF EXISTS colleges CASCADE;")

    # Create colleges table
    cur.execute('''
        CREATE TABLE colleges (
            college_id SERIAL PRIMARY KEY,
            college_name VARCHAR(255) NOT NULL,
            state VARCHAR(100) NOT NULL,
            college_type VARCHAR(50) NOT NULL,
            total_seats INT
        );
    ''')

    # Create cutoffs table
    cur.execute('''
        CREATE TABLE cutoffs (
            cutoff_id SERIAL PRIMARY KEY,
            college_id INT REFERENCES colleges(college_id),
            branch_name VARCHAR(100) NOT NULL,
            category VARCHAR(50) NOT NULL,
            round INT NOT NULL,
            opening_rank INT NOT NULL,
            closing_rank INT NOT NULL,
            year INT NOT NULL
        );
    ''')

    # Create students table
    cur.execute('''
        CREATE TABLE students (
            student_id SERIAL PRIMARY KEY,
            percentile FLOAT NOT NULL,
            predicted_rank INT NOT NULL,
            category VARCHAR(50) NOT NULL,
            queried_at TIMESTAMP DEFAULT NOW()
        );
    ''')

    # Seed data
    colleges_data = [
        ('NIT Trichy', 'Tamil Nadu', 'NIT', 1000),
        ('NIT Warangal', 'Telangana', 'NIT', 900),
        ('IIIT Hyderabad', 'Telangana', 'IIIT', 500),
        ('IIIT Allahabad', 'Uttar Pradesh', 'IIIT', 600),
        ('NIT Surathkal', 'Karnataka', 'NIT', 950),
        ('MNIT Jaipur', 'Rajasthan', 'NIT', 850),
        ('MNNIT Allahabad', 'Uttar Pradesh', 'NIT', 800),
        ('IIIT Gwalior', 'Madhya Pradesh', 'IIIT', 500),
        ('BIT Mesra', 'Jharkhand', 'GFTI', 1200),
        ('PEC Chandigarh', 'Chandigarh', 'GFTI', 700),
        ('JNU Delhi', 'Delhi', 'GFTI', 400)
    ]

    for college in colleges_data:
        cur.execute('''
            INSERT INTO colleges (college_name, state, college_type, total_seats)
            VALUES (%s, %s, %s, %s)
        ''', college)

    cur.execute("SELECT college_id, college_name FROM colleges;")
    colleges = cur.fetchall()

    branches = ['Computer Science', 'Electronics', 'Mechanical']
    categories = ['OPEN', 'OBC-NCL', 'SC', 'ST', 'EWS']
    rounds = [1, 6]

    for cid, cname in colleges:
        for branch in branches:
            for category in categories:
                for r in rounds:
                    # Realistic data generation based on tier and branch
                    base_rank = 1000
                    if 'Trichy' in cname or 'Hyderabad' in cname:
                        base_rank = 500
                    elif 'Warangal' in cname or 'Surathkal' in cname or 'Allahabad' in cname:
                        base_rank = 1500
                    elif 'IIIT' in cname:
                        base_rank = 5000
                    elif 'NIT' in cname:
                        base_rank = 8000
                    else:
                        base_rank = 20000
                    
                    if branch == 'Electronics':
                        base_rank *= 2
                    elif branch == 'Mechanical':
                        base_rank *= 3.5
                    
                    if category == 'EWS':
                        base_rank = int(base_rank * 1.2)
                    elif category == 'OBC-NCL':
                        base_rank = int(base_rank * 3)
                    elif category == 'SC':
                        base_rank = int(base_rank * 8)
                    elif category == 'ST':
                        base_rank = int(base_rank * 15)
                    
                    # Round 1 vs Round 6 adjustments
                    if r == 1:
                        open_r = int(base_rank * random.uniform(0.9, 1.1))
                        close_r = int(open_r * random.uniform(1.2, 1.5))
                    else:
                        open_r = int(base_rank * random.uniform(0.9, 1.1) * 1.1)
                        close_r = int(open_r * random.uniform(1.2, 1.8))
                        
                    # specific overrides requested
                    if cname == 'NIT Trichy' and branch == 'Computer Science' and category == 'OPEN':
                        if r == 1: open_r, close_r = 1000, 2500
                        else: open_r, close_r = 1200, 3500
                    elif cname == 'NIT Warangal' and branch == 'Computer Science' and category == 'OPEN':
                        if r == 1: open_r, close_r = 1500, 3500
                        else: open_r, close_r = 2000, 5000
                    elif cname == 'IIIT Hyderabad' and branch == 'Computer Science' and category == 'OPEN':
                        if r == 1: open_r, close_r = 300, 1000
                        else: open_r, close_r = 500, 1500

                    cur.execute('''
                        INSERT INTO cutoffs (college_id, branch_name, category, round, opening_rank, closing_rank, year)
                        VALUES (%s, %s, %s, %s, %s, %s, %s)
                    ''', (cid, branch, category, r, open_r, close_r, 2024))

    conn.commit()
    cur.close()
    conn.close()
    print("Database setup and seeded successfully!")

if __name__ == "__main__":
    setup_database()

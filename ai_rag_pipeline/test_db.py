import os
import psycopg2
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

try:

    conn = psycopg2.connect(DATABASE_URL)

    print("✅ Connected to Neon Database!")

    cursor = conn.cursor()

    tables = ["users", "dbt_applications", "chat_history"]

    for table in tables:

        print("\n" + "=" * 50)
        print(f"TABLE: {table}")
        print("=" * 50)

    # Count rows
    cursor.execute(f"""
    SELECT COUNT(*)
    FROM {table};
    """)

    print("Rows:", cursor.fetchone()[0])

    # Display first 5 records
    cursor.execute(f"""
    SELECT *
    FROM {table}
    LIMIT 5;
    """)

    rows = cursor.fetchall()

    if len(rows) == 0:
        print("No records found.")
    else:
        for row in rows:
            print(row)

    cursor.close()
    conn.close()

    print("\nConnection Closed Successfully.")

except Exception as e:

    print("Connection Failed!")

    print(e)
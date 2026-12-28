import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError("DATABASE_URL is missing from the .env file.")

    return psycopg.connect(database_url)


def test_connection():
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute("""
                SELECT table_name
                FROM information_schema.tables
                WHERE table_schema = 'public'
                ORDER BY table_name;
            """)

            tables = cursor.fetchall()

        print("PostgreSQL connection successful!")

        for table in tables:
            print("-", table[0])

        return True

    except Exception as error:
        print("PostgreSQL connection failed:", error)
        return False

    finally:
        if connection:
            connection.close()


def save_customer_visit(customer_name, appliance_problem, address_landmark, visit_date, time_slot):
    connection = None

    try:
        connection = get_connection()

        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT customer_id FROM customers WHERE customer_name = %s LIMIT 1",
                (customer_name,)
            )

            customer = cursor.fetchone()

            if not customer:
                print("Customer not found:", customer_name)
                return False

            cursor.execute("""
                INSERT INTO visits
                (customer_id, appliance_problem, address_landmark,
                 visit_date, preferred_time_slot, visit_status)
                VALUES (%s, %s, %s, %s, %s, %s)
                RETURNING visit_id
            """, (
                customer[0],
                appliance_problem,
                address_landmark,
                visit_date,
                time_slot,
                "confirmed"
            ))

            visit_id = cursor.fetchone()[0]

        connection.commit()
        print("PostgreSQL: Visit saved. Visit ID:", visit_id)
        return True

    except Exception as error:
        if connection:
            connection.rollback()
        print("PostgreSQL save failed:", error)
        return False

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    test_connection()
import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def get_connection():
    """Connect to the Shramii PostgreSQL database."""
    database_url = os.getenv("DATABASE_URL")

    if not database_url:
        raise ValueError(
            "DATABASE_URL is missing from the .env file."
        )

    return psycopg.connect(database_url)


def test_connection():
    """Test PostgreSQL connection and list project tables."""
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
        print("Database tables:")

        for table in tables:
            print("-", table[0])

        return True

    except Exception as error:
        print("PostgreSQL connection failed:", error)
        return False

    finally:
        if connection:
            connection.close()


if __name__ == "__main__":
    test_connection()
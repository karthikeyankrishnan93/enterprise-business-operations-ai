from app.database import get_connection

with get_connection() as connection:
    sales = connection.execute(
        "SELECT month, total_sales FROM sales ORDER BY id"
    ).fetchall()

    march = connection.execute(
        "SELECT total_sales FROM sales WHERE month = ?",
        ("March",)
    ).fetchone()

    print("Total sales records:", len(sales))
    print("March sales:", march["total_sales"])
    print("Database verification successful.")
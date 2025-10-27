# create_azure_function/__init__.py

import logging
import azure.functions as func
import pymssql
from .sum import add_numbers  # if sum.py is in same folder

def main(req: func.HttpRequest) -> func.HttpResponse:
    logging.info("HTTP trigger function processed a request to calculate sums.")

    # Azure SQL connection details
    # conn_str = (
    #     "Driver={ODBC Driver 18 for SQL Server};"
    #     "Server=tcp:loan-sql.database.windows.net, 1433;"
    #     "Database=loan_db;"
    #     "Uid=sqladmin;"
    #     "Pwd=Password1;"
    #     "Encrypt=yes;TrustServerCertificate=no;"
    #     "Connection Timeout=30;"
    # )

    server = "loan-sql-server.database.windows.net"
    database = "loan_db"
    username = "sqladmin"
    password = "Password1"

    # password = os.environ["SQL_PASSWORD"]  # store securely in App Settings
    try:
        conn = pymssql.connect(server, username, password, database)
        cursor = conn.cursor()
        logging.info("Connected to Azure SQL Database.")

        # Fetch rows where sum is NULL
        cursor.execute("SELECT id, integer1, integer2 FROM loan WHERE sum IS NULL")
        rows = cursor.fetchall()

        if not rows:
            return func.HttpResponse("✅ No rows to update.", status_code=200)

        # Process rows
        for row in rows:
            record_id, int1, int2 = row
            result = add_numbers(int1, int2)
            logging.info(f"Updating row {record_id}: {int1} + {int2} = {result}")
            cursor.execute("UPDATE loan SET sum = ? WHERE id = ?", (result, record_id))

        conn.commit()
        message = f"✅ Updated {len(rows)} rows successfully."
        logging.info(message)
        return func.HttpResponse(message, status_code=200)

    except Exception as e:
        logging.error(f"Error: {e}")
        return func.HttpResponse(f"❌ Error processing data: {e}", status_code=500)

    finally:
        try:
            cursor.close()
            conn.close()
        except:
            pass

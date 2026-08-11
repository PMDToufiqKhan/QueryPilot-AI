# =========================
# mysql_db.py
# =========================

import os
import pandas as pd
import mysql.connector


def get_connection():

    connection = mysql.connector.connect(
        host=os.getenv("MYSQL_HOST", "localhost"),
        port=int(os.getenv("MYSQL_PORT", "3306")),
        user=os.getenv("MYSQL_USER", "root"),
        password=os.getenv("MYSQL_PASSWORD", ""),
        database=os.getenv("MYSQL_DATABASE")
    )

    return connection


def get_schema():

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(
        """
        SELECT
            TABLE_NAME,
            COLUMN_NAME,
            DATA_TYPE
        FROM INFORMATION_SCHEMA.COLUMNS
        WHERE TABLE_SCHEMA = %s
        ORDER BY TABLE_NAME, ORDINAL_POSITION
        """,
        (os.getenv("MYSQL_DATABASE"),)
    )

    rows = cursor.fetchall()

    cursor.close()
    connection.close()

    schema = {}

    for table_name, column_name, data_type in rows:

        if table_name not in schema:
            schema[table_name] = []

        schema[table_name].append(
            f"{column_name} ({data_type})"
        )


    schema_text = ""

    for table_name, columns in schema.items():

        schema_text += f"\nTABLE: {table_name}\n"

        for column in columns:

            schema_text += f"  - {column}\n"


    return schema_text


def read_sql_query(sql):

    connection = get_connection()

    cursor = connection.cursor()

    cursor.execute(sql)

    rows = cursor.fetchall()

    columns = [
        column[0]
        for column in cursor.description
    ]

    cursor.close()
    connection.close()

    return pd.DataFrame(
        rows,
        columns=columns
    )
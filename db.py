import sqlite3


def get_connection():
    connection = sqlite3.connect("database.db")
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def query(sql, params=()):
    connection = get_connection()

    try:
        result = connection.execute(sql, params).fetchall()
        return result

    finally:
        connection.close()


def execute(sql, params=()):
    connection = get_connection()

    try:
        cursor = connection.execute(sql, params)
        connection.commit()
        return cursor.lastrowid

    finally:
        connection.close()
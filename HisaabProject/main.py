"""Hisaab Project - application entry point.

Run with:  python main.py
"""

import sys
import tkinter as tk
from tkinter import messagebox

import mysql.connector

from db import get_connection


def check_database():
    """Fail early with a readable message if the database cannot be reached."""
    try:
        get_connection().close()
    except mysql.connector.Error as exc:
        root = tk.Tk()
        root.withdraw()
        messagebox.showerror(
            "Cannot connect to database",
            "The application could not connect to MySQL.\n\n"
            f"{exc}\n\n"
            "Please check DB_HOST, DB_USER, DB_PASSWORD and DB_NAME in your "
            ".env file and make sure the MySQL server is running.")
        root.destroy()
        return False
    return True


def main():
    if not check_database():
        sys.exit(1)

    from ui.app_window import App
    App().mainloop()


if __name__ == "__main__":
    main()

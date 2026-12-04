"""Small shared helpers: money / date formatting, parsing, error handling."""

import functools
from datetime import date, datetime
from decimal import Decimal, InvalidOperation
from tkinter import messagebox

import mysql.connector

DATE_FORMAT = "%d-%m-%Y"
DATE_HINT = "DD-MM-YYYY"


def format_money(value):
    """Format a number as Indian-style rupees, e.g. ₹1,23,456.50"""
    value = Decimal(str(value or 0)).quantize(Decimal("0.01"))
    sign = "-" if value < 0 else ""
    whole, frac = f"{abs(value):.2f}".split(".")
    if len(whole) > 3:
        head, tail = whole[:-3], whole[-3:]
        groups = []
        while len(head) > 2:
            groups.insert(0, head[-2:])
            head = head[:-2]
        if head:
            groups.insert(0, head)
        whole = ",".join(groups + [tail])
    return f"{sign}₹{whole}.{frac}"


def format_date(value):
    if isinstance(value, (date, datetime)):
        return value.strftime(DATE_FORMAT)
    return str(value or "")


def today_text():
    return date.today().strftime(DATE_FORMAT)


def parse_date(text):
    text = (text or "").strip()
    if not text:
        raise ValueError("Date is required.")
    try:
        return datetime.strptime(text, DATE_FORMAT).date()
    except ValueError:
        raise ValueError(f"Date must be in {DATE_HINT} format.")


def parse_amount(text, label="Amount"):
    text = (text or "").strip().replace(",", "")
    if not text:
        raise ValueError(f"{label} is required.")
    try:
        value = Decimal(text)
    except InvalidOperation:
        raise ValueError(f"{label} must be a valid number.")
    if not value.is_finite():
        raise ValueError(f"{label} must be a valid number.")
    return value


def guarded(method):
    """Decorator for UI handlers: show friendly dialogs instead of tracebacks."""

    @functools.wraps(method)
    def wrapper(self, *args, **kwargs):
        try:
            return method(self, *args, **kwargs)
        except ValueError as exc:
            messagebox.showwarning("Please check", str(exc))
        except mysql.connector.Error as exc:
            messagebox.showerror("Database error", str(exc))
        except Exception as exc:  # last resort - never crash the window
            messagebox.showerror("Unexpected error", f"{type(exc).__name__}: {exc}")
        return None

    return wrapper


def info(title, message):
    messagebox.showinfo(title, message)

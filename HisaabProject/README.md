# Hisaab Project – Tkinter Frontend

A modern dark-themed desktop interface for your existing Python + MySQL expense-splitting backend (database: Hisaab).
All data is read from and written to your existing database through your backend modules.

## Run

1. Install Python 3.9+ (Tkinter ships with the standard Windows/macOS installers;
   on Debian/Ubuntu run `sudo apt install python3-tk`).
2. `pip install -r requirements.txt`
3. Make sure your `.env` file (same one your backend already uses) is in this folder:
   ```
   DB_HOST=...
   DB_USER=...
   DB_PASSWORD=...
   DB_NAME=...
   ```
   (`.env.example` shows the format.)
4. `python main.py`

## Screens

| Screen | What it does (backend used) |
|---|---|
| Groups & Members | create groups, register members, add members to a group (`groups.py`) |
| Expenses | add equal / exact / percentage expenses, list them, view each split (`expenses.py`, `splitting.py`) |
| Balances | who gets money back / who owes (`balances.py`) |
| Settlements | record a payment, view history (`settlements.py`) |
| Reports | total, by category, member summary, top 3, daily (`reports.py`) |

Use the **Active Group** selector at the top to switch groups. Dates are entered as DD-MM-YYYY.

## Changes made to your existing backend files

Bug fixes
- `groups.py` – `get_group_members` SQL was missing a space (`...Member_Id` + `where` became `Member_Idwhere`), so it always failed.
- `settlements.py` – `get_settlements` SQL had the same problem (`s.Paid_By` + `join`).
- `splitting.py` – exact and percent splits now reject negative values and empty input.
- `expenses.py` / `settlements.py` – amounts with more than 2 decimal places are rejected; expense titles are trimmed before saving.

Cohesion
- `groups.py` – `create_group` and `add_member_to_group` turn database duplicate-key errors into friendly `ValueError`s; `create_group` checks for an existing name; `get_group_members` also returns `Phone`.
- `groups.py` – new `get_all_members()` (needed so the UI can offer existing members to add to a group).
- `balances.py` – now reuses `groups.get_group_members` instead of keeping its own copy.
- `settlements.py` – history query also returns payer/receiver ids and orders ties by id.

## Project layout

```
main.py                 entry point
db.py groups.py expenses.py splitting.py balances.py settlements.py reports.py
Insert_Data.py test_splitting.py     (your files)
ui/                     the Tkinter frontend
tests/test_ui_flow.py   automated end-to-end UI test
tests/Schema.sql          your schema (used to build a test database)
```

## Running the automated test (optional)

`tests/test_ui_flow.py` drives the real screens against a database and **empties all its tables first**.
Only run it against a throw-away database, never your real data.

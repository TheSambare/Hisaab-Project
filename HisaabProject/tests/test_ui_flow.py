"""End-to-end UI test: drives the real widgets against a real MySQL/MariaDB database.

Run (needs a display; on a headless box use: xvfb-run -a python tests/test_ui_flow.py)
WARNING: it EMPTIES all tables of the database named in .env - use a test database.
"""

import os
import sys
from decimal import Decimal
from tkinter import messagebox

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from db import execute, fetch_all, fetch_one  # noqa: E402

SHOTS = os.environ.get("SHOTS")  # directory for screenshots (optional)

# ---- capture dialogs instead of blocking on them --------------------------
dialogs = []
for kind in ("showinfo", "showwarning", "showerror"):
    setattr(messagebox, kind,
            lambda title, msg, _k=kind, **kw: dialogs.append((_k, title, msg)))


def last_dialog():
    return dialogs[-1] if dialogs else None


results = []


def check(name, condition, detail=""):
    results.append((name, bool(condition)))
    print(("PASS  " if condition else "FAIL  ") + name + (f"   [{detail}]" if detail and not condition else ""))


def expect_dialog(kind, text_part):
    d = last_dialog()
    return d is not None and d[0] == kind and text_part.lower() in d[2].lower()


# ---- clean database --------------------------------------------------------
for table in ("Expense_Splits", "Settlements", "Expenses", "Group_Members",
              "Expense_Groups", "Members"):
    execute(f"delete from {table}")
    execute(f"alter table {table} auto_increment = 1") if table not in (
        "Expense_Splits", "Group_Members") else None

from ui.app_window import App  # noqa: E402

app = App()
app.update()


def shot(name):
    if not SHOTS:
        return
    import subprocess
    app.update_idletasks(); app.update()
    subprocess.run(["import", "-window", "root", os.path.join(SHOTS, name + ".png")],
                   check=False)


def table_rows(table):
    tree = table.tree
    return [tree.item(i, "values") for i in tree.get_children()]


G = app.pages["groups"]; E = app.pages["expenses"]; B = app.pages["balances"]
S = app.pages["settlements"]; R = app.pages["reports"]

# ============================ empty state ===================================
app.show_page("expenses"); app.update()
check("expenses page shows empty state with no group", E.empty.winfo_ismapped())
app.show_page("groups"); app.update()
shot("00_empty")

# ============================ groups =======================================
G.group_name_var.set("   "); G.on_create_group()
check("empty group name rejected", expect_dialog("showwarning", "required"))

G.group_name_var.set("Goa Trip"); G.on_create_group(); app.update()
check("group created in DB", fetch_one("select * from Expense_Groups where Group_Name='Goa Trip'"))
check("new group becomes active", app.group_name == "Goa Trip")
check("group appears in table", len(table_rows(G.groups_table)) == 1)
check("combobox shows group", app.group_combo.get() == "Goa Trip")

G.group_name_var.set("Goa Trip"); G.on_create_group()
check("duplicate group rejected", expect_dialog("showwarning", "already exists"))
check("still one group in DB", fetch_one("select count(*) c from Expense_Groups")["c"] == 1)

G.group_name_var.set("Weekend Camp"); G.on_create_group(); app.update()
check("second group created", len(app.groups) == 2)
app.select_group(app.groups[[g["Group_Name"] for g in app.groups].index("Goa Trip")]["Group_Id"])
app.update()
check("switching group via select_group", app.group_name == "Goa Trip")

# members
people = [("Rohan", "9876543210"), ("Sneha", "9876543211"),
          ("Amit", "9876543212"), ("Priya", "9876543213")]
for name, phone in people:
    G.member_name_var.set(name); G.member_phone_var.set(phone); G.add_to_group_var.set(True)
    G.on_add_member()
app.update()
check("4 members registered", fetch_one("select count(*) c from Members")["c"] == 4)
check("4 members in group table", len(table_rows(G.members_table)) == 4)
check("member form cleared", G.member_name_var.get() == "" and G.member_phone_var.get() == "")

G.member_name_var.set("X"); G.member_phone_var.set("12345"); G.on_add_member()
check("invalid phone rejected", expect_dialog("showwarning", "valid 10-digit"))
G.member_name_var.set("Dup"); G.member_phone_var.set("9876543210"); G.on_add_member()
check("duplicate phone rejected", expect_dialog("showwarning", "already exists"))
G.member_name_var.set(""); G.member_phone_var.set("9876543219"); G.on_add_member()
check("blank member name rejected", expect_dialog("showwarning", "name is required"))

# member registered but NOT added to group, then added via the combobox
G.member_name_var.set("Kiran"); G.member_phone_var.set("9876543214"); G.add_to_group_var.set(False)
G.on_add_member(); app.update()
check("member registered without group", fetch_one("select count(*) c from Members")["c"] == 5
      and len(table_rows(G.members_table)) == 4)
G.add_to_group_var.set(True)
check("existing-member combobox lists Kiran", any("Kiran" in v for v in G.existing_combo["values"]))
G.on_add_existing()
check("add existing with nothing chosen rejected", expect_dialog("showwarning", "choose a member"))
G.existing_combo.current(0); G.on_add_existing(); app.update()
check("existing member added to group", len(table_rows(G.members_table)) == 5)
shot("01_groups")

ids = {m["Member_Name"]: m["Member_Id"] for m in fetch_all("select * from Members")}

# ============================ expenses =====================================
app.show_page("expenses"); app.update()
check("expense form lists 5 members", len(E._member_rows) == 5)
# Kiran is not part of the trip's spending - uncheck later per expense


def fill_expense(title, amount, payer, category="Food", date="01-12-2026",
                 split="equal", values=None, members=None):
    E.title_var.set(title); E.amount_var.set(amount); E.date_var.set(date)
    E.category_combo.set(category)
    names = [m["Member_Name"] for m in E._members]
    E.payer_combo.set(payer) if payer else E.payer_combo.set("")
    E.split_type_var.set(split); E._on_split_type_changed()
    for m in E._members:
        checked, value, _e, _s = E._member_rows[m["Member_Id"]]
        checked.set(members is None or m["Member_Name"] in members)
        value.set(str((values or {}).get(m["Member_Name"], "")))


# validation
fill_expense("", "100", "Rohan"); E.on_add_expense()
check("missing title rejected", expect_dialog("showwarning", "title"))
fill_expense("Lunch", "abc", "Rohan"); E.on_add_expense()
check("bad amount rejected", expect_dialog("showwarning", "valid number"))
fill_expense("Lunch", "100", ""); E.on_add_expense()
check("missing payer rejected", expect_dialog("showwarning", "who paid"))
fill_expense("Lunch", "100", "Rohan", date="2026-12-01"); E.on_add_expense()
check("bad date rejected", expect_dialog("showwarning", "DD-MM-YYYY"))
fill_expense("Lunch", "100", "Rohan", members=[]); E.on_add_expense()
check("no members selected rejected", expect_dialog("showwarning", "at least one"))
fill_expense("Lunch", "-5", "Rohan"); E.on_add_expense()
check("negative amount rejected", expect_dialog("showwarning", "greater than zero"))
fill_expense("Lunch", "10.555", "Rohan"); E.on_add_expense()
check("3-decimal amount rejected", expect_dialog("showwarning", "2 decimal"))
fill_expense("Lunch", "100", "Rohan", split="exact",
             values={"Rohan": "50", "Sneha": "40"}, members=["Rohan", "Sneha"]); E.on_add_expense()
check("exact split mismatch rejected", expect_dialog("showwarning", "missing"))
fill_expense("Lunch", "100", "Rohan", split="exact",
             values={"Rohan": "50", "Sneha": "-50", "Amit": "100"}, members=["Rohan", "Sneha", "Amit"]); E.on_add_expense()
check("negative exact share rejected", expect_dialog("showwarning", "negative"))
fill_expense("Lunch", "100", "Rohan", split="percent",
             values={"Rohan": "60", "Sneha": "30"}, members=["Rohan", "Sneha"]); E.on_add_expense()
check("percent != 100 rejected", expect_dialog("showwarning", "100"))
fill_expense("Lunch", "100", "Rohan", split="exact",
             values={"Rohan": "", "Sneha": "100"}, members=["Rohan", "Sneha"]); E.on_add_expense()
check("blank exact share rejected", expect_dialog("showwarning", "share for rohan"))
check("nothing saved by invalid attempts", fetch_one("select count(*) c from Expenses")["c"] == 0)

# valid expenses
four = ["Rohan", "Sneha", "Amit", "Priya"]
fill_expense("Hotel", "10000", "Rohan", "Stay", "01-12-2026", members=four); E.on_add_expense()
check("equal expense saved", expect_dialog("showinfo", "saved"))
fill_expense("Dinner", "1000.01", "Sneha", "Food", "02-12-2026", members=four); E.on_add_expense()
fill_expense("Taxi", "900", "Amit", "Travel", "02-12-2026", split="exact",
             values={"Rohan": "300", "Amit": "300", "Priya": "300"},
             members=["Rohan", "Amit", "Priya"]); E.on_add_expense()
fill_expense("Souvenirs", "500", "Priya", "Shopping", "03-12-2026", split="percent",
             values={"Rohan": "50", "Priya": "30", "Sneha": "20"},
             members=["Rohan", "Priya", "Sneha"]); E.on_add_expense()
app.update()
check("4 expenses in DB", fetch_one("select count(*) c from Expenses")["c"] == 4)
check("expense table shows 4 rows", len(table_rows(E.expense_table)) == 4)
check("form cleared after add", E.title_var.get() == "" and E.amount_var.get() == "")

shares = {r["Member_Id"]: r["Share_Amount"] for r in fetch_all(
    "select es.* from Expense_Splits es join Expenses e using(Expense_Id) where e.Title='Dinner'")}
check("equal split remainder (1000.01/4)", sorted(shares.values(), reverse=True) ==
      [Decimal("250.01"), Decimal("250.00"), Decimal("250.00"), Decimal("250.00")], str(shares))
check("Kiran excluded from splits", ids["Kiran"] not in
      {r["Member_Id"] for r in fetch_all("select Member_Id from Expense_Splits")})

# select an expense and look at the split details
tree = E.expense_table.tree
hotel_iid = [i for i in tree.get_children() if tree.item(i, "values")[2] == "Hotel"][0]
tree.selection_set(hotel_iid); app.update()
check("split details show 4 shares", len(table_rows(E.shares_table)) == 4)
check("details title mentions expense", "Hotel" in E.details_title.cget("text"))
check("details amount formatted", table_rows(E.shares_table)[0][1] == "₹2,500.00")
shot("02_expenses")

# ============================ balances =====================================
app.show_page("balances"); app.update()
bal = {r[0]: r[1] for r in table_rows(B.table)}
# paid: Rohan 10000, Sneha 1000.01, Amit 900, Priya 500
# shares: Rohan 2500+250+300+250=3300(.00 or .01?) -> verify by DB sum instead
db_bal = {}
for m in fetch_all("select Member_Id, Member_Name from Members"):
    paid = fetch_one("select coalesce(sum(Amount),0) s from Expenses where Paid_By=%s", (m["Member_Id"],))["s"]
    share = fetch_one("select coalesce(sum(Share_Amount),0) s from Expense_Splits where Member_Id=%s", (m["Member_Id"],))["s"]
    db_bal[m["Member_Name"]] = paid - share
check("balances table has 5 members", len(bal) == 5)
check("balances sum to zero", sum(db_bal.values()) == 0, str(db_bal))
from ui.helpers import format_money  # noqa: E402
check("balances match independent DB computation",
      all(bal[n] == format_money(v) for n, v in db_bal.items()), f"{bal} vs {db_bal}")
shot("03_balances")

# ============================ settlements ==================================
app.show_page("settlements"); app.update()
debtors = [n for n, v in db_bal.items() if v < 0]
creditor = max(db_bal, key=db_bal.get)
debtor = debtors[0]
owed = abs(db_bal[debtor])

S.payer_combo.set(debtor); S._on_payer_changed()
check("owed hint shown", "owes" in S.owed_label.cget("text").lower(), S.owed_label.cget("text"))

def settle(payer, receiver, amount, date="04-12-2026"):
    S.payer_combo.set(payer); S.receiver_combo.set(receiver)
    S.amount_var.set(str(amount)); S.date_var.set(date); S.on_record()

settle(debtor, creditor, owed + 1)
check("over-settlement rejected", expect_dialog("showwarning", "maximum settlement"))
settle(debtor, debtor, 10)
check("same payer/receiver rejected", expect_dialog("showwarning", "different"))
settle(creditor, debtor, 10)
check("creditor cannot pay (does not owe)", expect_dialog("showwarning", "does not owe"))
settle("", creditor, 10)
check("missing payer rejected", expect_dialog("showwarning", "who is paying"))
settle(debtor, creditor, "0")
check("zero amount rejected", expect_dialog("showwarning", "greater than zero"))
settle(debtor, creditor, "5", date="bad")
check("bad settlement date rejected", expect_dialog("showwarning", "DD-MM-YYYY"))
check("no settlement saved by invalid attempts", fetch_one("select count(*) c from Settlements")["c"] == 0)

partial = Decimal("100.00")
settle(debtor, creditor, partial); app.update()
check("partial settlement saved", fetch_one("select count(*) c from Settlements")["c"] == 1)
check("history table shows it", len(table_rows(S.table)) == 1
      and table_rows(S.table)[0][4] == format_money(partial))
check("history shows names", table_rows(S.table)[0][2] == debtor and table_rows(S.table)[0][3] == creditor)
settle(debtor, creditor, owed - partial); app.update()
app.show_page("balances"); app.update()
bal2 = {r[0]: r[1] for r in table_rows(B.table)}
check("debtor now settled up", bal2[debtor] == "₹0.00", bal2[debtor])
check("settlement history has 2 rows", fetch_one("select count(*) c from Settlements")["c"] == 2)
shot("04_balances_after")
app.show_page("settlements"); app.update()
shot("05_settlements")

# ============================ reports ======================================
app.show_page("reports"); app.update()
total = fetch_one("select sum(Amount) s from Expenses")["s"]
check("report total spending", R.total_card.value.cget("text") == format_money(total))
cats = {r[0]: r[1] for r in table_rows(R.category_table)}
check("category table", cats.get("Stay") == "₹10,000.00" and len(cats) == 4, str(cats))
check("category sorted desc", table_rows(R.category_table)[0][0] == "Stay")
check("member summary has 5 rows", len(table_rows(R.member_table)) == 5)
check("top expenses limited to 3", len(table_rows(R.top_table)) == 3
      and table_rows(R.top_table)[0][0] == "Hotel")
check("daily spending 3 days", len(table_rows(R.daily_table)) == 3)
shot("06_reports")

# ====================== second group is isolated ===========================
camp = [g for g in app.groups if g["Group_Name"] == "Weekend Camp"][0]["Group_Id"]
app.select_group(camp); app.update()
check("other group has no expenses", len(table_rows(R.category_table)) == 0
      and R.total_card.value.cget("text") == "₹0.00")
app.show_page("expenses"); app.update()
check("other group has no expense rows", len(table_rows(E.expense_table)) == 0)
fill_expense("Solo", "50", "")
E.on_add_expense()
check("adding expense to empty group rejected", expect_dialog("showwarning", "no members"))
app.show_page("balances"); app.update()
check("empty group balances table empty", len(table_rows(B.table)) == 0)

# ============================ summary ======================================
failed = [n for n, ok in results if not ok]
print(f"\n{len(results) - len(failed)}/{len(results)} checks passed")
app.destroy()
sys.exit(1 if failed else 0)

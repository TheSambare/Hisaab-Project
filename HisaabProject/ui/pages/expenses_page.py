"""Expenses screen: add an expense, browse expenses, inspect how each is split."""

import tkinter as tk
from tkinter import ttk

from expenses import CATEGORIES, add_expense, get_expense_shares, get_expenses
from groups import get_group_members

from .. import theme
from ..helpers import (
    format_date, format_money, guarded, info, parse_amount, parse_date,
    today_text, DATE_HINT,
)
from ..widgets import Card, DataTable, Page, ScrollableFrame, field

_PREFERRED_ORDER = ("Food", "Travel", "Stay", "Shopping", "Other")
CATEGORY_LIST = [c for c in _PREFERRED_ORDER if c in CATEGORIES] + sorted(
    c for c in CATEGORIES if c not in _PREFERRED_ORDER)

SPLIT_LABELS = {"equal": "Equal", "exact": "Exact amounts", "percent": "Percentages"}
SPLIT_SHORT = {"equal": "Equal", "exact": "Exact", "percent": "Percent"}
SUFFIX = {"equal": "equal share", "exact": "₹", "percent": "%"}


class ExpensesPage(Page):
    title = "Expenses"
    subtitle = "Record what was spent, who paid and how it is shared."

    def build(self, body):
        body.columnconfigure(0, weight=0, minsize=350)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)

        self._members = []              # members of the active group
        self._form_group_id = None
        self._member_rows = {}          # member_id -> (checked_var, value_var, entry, suffix)
        self._member_signature = None

        self._build_form(body)
        self._build_lists(body)

    # --------------------------------------------------------------- form --
    def _build_form(self, body):
        card = Card(body, "Add Expense")
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))

        grid = ttk.Frame(card, style="Plain.TFrame")
        grid.pack(side="top", fill="x")
        grid.columnconfigure(0, weight=1, uniform="f")
        grid.columnconfigure(1, weight=1, uniform="f")

        self.title_var = tk.StringVar()
        self.amount_var = tk.StringVar()
        self.date_var = tk.StringVar(value=today_text())
        self.split_type_var = tk.StringVar(value="equal")

        cell = field(grid, "Title", 0, 0, columnspan=2)
        ttk.Entry(cell, textvariable=self.title_var).pack(fill="x")

        cell = field(grid, "Category", 1, 0, padx=(0, 6))
        self.category_combo = ttk.Combobox(cell, state="readonly", values=CATEGORY_LIST)
        self.category_combo.pack(fill="x")
        self.category_combo.current(0)

        cell = field(grid, "Amount (₹)", 1, 1, padx=(6, 0))
        ttk.Entry(cell, textvariable=self.amount_var).pack(fill="x")

        cell = field(grid, f"Date ({DATE_HINT})", 2, 0, padx=(0, 6))
        ttk.Entry(cell, textvariable=self.date_var).pack(fill="x")

        cell = field(grid, "Paid by", 2, 1, padx=(6, 0))
        self.payer_combo = ttk.Combobox(cell, state="readonly")
        self.payer_combo.pack(fill="x")

        cell = field(grid, "Split type", 3, 0, columnspan=2, pady=(0, 6))
        radios = ttk.Frame(cell, style="Plain.TFrame")
        radios.pack(fill="x")
        for value, label in SPLIT_LABELS.items():
            ttk.Radiobutton(radios, text=label, value=value,
                            variable=self.split_type_var,
                            style="Card.TRadiobutton",
                            command=self._on_split_type_changed).pack(
                side="left", padx=(0, 14))

        buttons = ttk.Frame(card, style="Plain.TFrame")
        buttons.pack(side="bottom", fill="x", pady=(14, 0))

        ttk.Label(card, text="SPLIT BETWEEN", style="Field.TLabel").pack(
            anchor="w", pady=(4, 3))
        self.members_scroll = ScrollableFrame(card, max_height=120)
        self.members_scroll.pack(fill="both", expand=True)

        ttk.Button(buttons, text="Add Expense", style="Accent.TButton",
                   command=self.on_add_expense).pack(side="left")
        ttk.Button(buttons, text="Clear", style="Soft.TButton",
                   command=self.reset_form).pack(side="left", padx=(10, 0))

    def _build_lists(self, body):
        right = ttk.Frame(body)
        right.grid(row=0, column=1, sticky="nsew")
        right.columnconfigure(0, weight=1)
        right.rowconfigure(0, weight=3)
        right.rowconfigure(1, weight=2)

        listing = Card(right, "Expenses")
        listing.grid(row=0, column=0, sticky="nsew", pady=(0, 12))
        self.expense_table = DataTable(listing, [
            ("id", "#", 30, "center"),
            ("date", "DATE", 94, "w"),
            ("title", "TITLE", 100, "w"),
            ("category", "CATEGORY", 86, "w"),
            ("paid_by", "PAID BY", 76, "w"),
            ("amount", "AMOUNT", 96, "e"),
            ("split", "SPLIT", 70, "w"),
        ], height=8)
        self.expense_table.pack(fill="both", expand=True)
        self.expense_table.bind_select(self.on_expense_selected)

        details = Card(right)
        details.grid(row=1, column=0, sticky="nsew")
        self.details_title = ttk.Label(details, text="Split Details",
                                       style="CardTitle.TLabel")
        self.details_title.pack(anchor="w", pady=(0, 8))
        self.shares_table = DataTable(details, [
            ("member", "MEMBER", 240, "w"),
            ("share", "SHARE", 140, "e"),
        ], height=4)
        self.shares_table.pack(fill="both", expand=True)

    # ------------------------------------------------------- member rows --
    def _rebuild_member_rows(self):
        for child in self.members_scroll.inner.winfo_children():
            child.destroy()
        self._member_rows = {}
        inner = self.members_scroll.inner
        inner.columnconfigure(0, weight=1)

        for row, member in enumerate(self._members):
            checked = tk.BooleanVar(value=True)
            value = tk.StringVar()
            ttk.Checkbutton(inner, text=member["Member_Name"], variable=checked,
                            style="Card.TCheckbutton").grid(
                row=row, column=0, sticky="w", pady=3)
            entry = ttk.Entry(inner, textvariable=value, width=10, justify="right")
            entry.grid(row=row, column=1, padx=(8, 6), pady=3)
            suffix = ttk.Label(inner, text="", style="Muted.TLabel", width=10)
            suffix.grid(row=row, column=2, sticky="w")
            self._member_rows[member["Member_Id"]] = (checked, value, entry, suffix)

        self._on_split_type_changed()

    def _on_split_type_changed(self):
        split_type = self.split_type_var.get()
        for _mid, (_checked, _value, entry, suffix) in self._member_rows.items():
            entry.configure(state="disabled" if split_type == "equal" else "normal")
            suffix.configure(text=SUFFIX[split_type])

    # ------------------------------------------------------------- data --
    @guarded
    def refresh(self):
        gid = self.app.group_id
        self._members = get_group_members(gid)

        signature = (gid, tuple(m["Member_Id"] for m in self._members))
        if signature != self._member_signature:
            self._member_signature = signature
            self._rebuild_member_rows()
            self.payer_combo.configure(
                values=[m["Member_Name"] for m in self._members])
            self.payer_combo.set("")
            if gid != self._form_group_id:
                self._form_group_id = gid
                self.reset_form()

        rows = [
            (e["Expense_Id"], (
                e["Expense_Id"], format_date(e["Expense_Date"]), e["Title"],
                e["Category"], e["Paid_By"], format_money(e["Amount"]),
                SPLIT_SHORT.get(e["Split_Type"], e["Split_Type"]),
            ))
            for e in get_expenses(gid)
        ]
        self.expense_table.load(rows)
        self._clear_details()

    def _clear_details(self):
        self.details_title.configure(text="Split Details")
        self.shares_table.clear()

    @guarded
    def on_expense_selected(self):
        selected = self.expense_table.selected_id()
        if selected is None:
            return
        values = self.expense_table.tree.item(selected, "values")
        self.details_title.configure(text=f"Split Details  ·  {values[2]}")
        shares = get_expense_shares(int(selected))
        self.shares_table.load([
            (i, (s["Member_Name"], format_money(s["Share_Amount"])))
            for i, s in enumerate(shares)
        ])

    def reset_form(self):
        self.title_var.set("")
        self.amount_var.set("")
        self.date_var.set(today_text())
        self.category_combo.current(0)
        self.payer_combo.set("")
        self.split_type_var.set("equal")
        for checked, value, _entry, _suffix in self._member_rows.values():
            checked.set(True)
            value.set("")
        self._on_split_type_changed()

    # ---------------------------------------------------------- handlers --
    @guarded
    def on_add_expense(self):
        gid = self.app.group_id
        if not self._members:
            raise ValueError("This group has no members yet. Add members first.")

        title = self.title_var.get().strip()
        if not title:
            raise ValueError("Title is required.")

        amount = parse_amount(self.amount_var.get())
        expense_date = parse_date(self.date_var.get())

        payer_index = self.payer_combo.current()
        if payer_index < 0:
            raise ValueError("Choose who paid.")
        paid_by = self._members[payer_index]["Member_Id"]

        split_type = self.split_type_var.get()
        split_data = {}
        for member in self._members:
            checked, value, _entry, _suffix = self._member_rows[member["Member_Id"]]
            if not checked.get():
                continue
            if split_type == "equal":
                split_data[member["Member_Id"]] = None
            else:
                label = "Share" if split_type == "exact" else "Percentage"
                split_data[member["Member_Id"]] = parse_amount(
                    value.get(), f'{label} for {member["Member_Name"]}')

        if not split_data:
            raise ValueError("Select at least one member to split between.")

        add_expense(gid, paid_by, title, self.category_combo.get(), amount,
                    split_type, split_data, expense_date)

        self.title_var.set("")
        self.amount_var.set("")
        for _checked, value, _entry, _suffix in self._member_rows.values():
            value.set("")
        self.refresh()
        info("Expense added", "The expense was saved and split between the members.")

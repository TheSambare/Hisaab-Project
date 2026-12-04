"""Settlements screen: record a payment between members and view the history."""

import tkinter as tk
from tkinter import ttk

from groups import get_group_members
from settlements import get_member_balance, get_settlements, record_settlement

from ..helpers import (
    DATE_HINT, format_date, format_money, guarded, info, parse_amount,
    parse_date, today_text,
)
from ..widgets import Card, DataTable, Page, field


class SettlementsPage(Page):
    title = "Settlements"
    subtitle = "Record when a member pays back what they owe."

    def build(self, body):
        body.columnconfigure(0, weight=0, minsize=380)
        body.columnconfigure(1, weight=1)
        body.rowconfigure(0, weight=1)
        self._members = []

        # form
        card = Card(body, "Record Settlement")
        card.grid(row=0, column=0, sticky="nsew", padx=(0, 12))
        form = ttk.Frame(card, style="Plain.TFrame")
        form.pack(fill="x")
        form.columnconfigure(0, weight=1)

        self.amount_var = tk.StringVar()
        self.date_var = tk.StringVar(value=today_text())

        cell = field(form, "Paid by (the member who owes)", 0)
        self.payer_combo = ttk.Combobox(cell, state="readonly")
        self.payer_combo.pack(fill="x")
        self.payer_combo.bind("<<ComboboxSelected>>", self._on_payer_changed)
        self.owed_label = ttk.Label(cell, text="", style="Hint.TLabel")
        self.owed_label.pack(anchor="w", pady=(4, 0))

        cell = field(form, "Paid to", 1)
        self.receiver_combo = ttk.Combobox(cell, state="readonly")
        self.receiver_combo.pack(fill="x")

        cell = field(form, "Amount (₹)", 2)
        ttk.Entry(cell, textvariable=self.amount_var).pack(fill="x")

        cell = field(form, f"Date ({DATE_HINT})", 3)
        ttk.Entry(cell, textvariable=self.date_var).pack(fill="x")

        buttons = ttk.Frame(card, style="Plain.TFrame")
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Record Settlement", style="Accent.TButton",
                   command=self.on_record).pack(side="left")
        ttk.Button(buttons, text="Clear", style="Soft.TButton",
                   command=self.reset_form).pack(side="left", padx=(10, 0))

        # history
        history = Card(body, "Settlement History")
        history.grid(row=0, column=1, sticky="nsew")
        self.table = DataTable(history, [
            ("id", "#", 40, "center"),
            ("date", "DATE", 100, "w"),
            ("payer", "PAID BY", 150, "w"),
            ("receiver", "PAID TO", 150, "w"),
            ("amount", "AMOUNT", 110, "e"),
        ], height=14)
        self.table.pack(fill="both", expand=True)

    # ------------------------------------------------------------- data --
    @guarded
    def refresh(self):
        gid = self.app.group_id
        self._members = get_group_members(gid)
        names = [m["Member_Name"] for m in self._members]
        self.payer_combo.configure(values=names)
        self.receiver_combo.configure(values=names)
        self.payer_combo.set("")
        self.receiver_combo.set("")
        self.owed_label.configure(text="")

        self.table.load([
            (s["Settlement_Id"], (
                s["Settlement_Id"], format_date(s["Settled_On"]),
                s["Paid_By_Name"], s["Paid_To_Name"], format_money(s["Amount"])))
            for s in get_settlements(gid)
        ])

    def reset_form(self):
        self.payer_combo.set("")
        self.receiver_combo.set("")
        self.owed_label.configure(text="")
        self.amount_var.set("")
        self.date_var.set(today_text())

    @guarded
    def _on_payer_changed(self, _event=None):
        index = self.payer_combo.current()
        if index < 0:
            return
        balance = get_member_balance(self.app.group_id,
                                     self._members[index]["Member_Id"])
        if balance < 0:
            self.owed_label.configure(text=f"Currently owes {format_money(abs(balance))}")
        else:
            self.owed_label.configure(text="This member does not owe anything.")

    # --------------------------------------------------------- handlers --
    @guarded
    def on_record(self):
        payer_index = self.payer_combo.current()
        receiver_index = self.receiver_combo.current()
        if payer_index < 0:
            raise ValueError("Choose who is paying.")
        if receiver_index < 0:
            raise ValueError("Choose who is being paid.")

        amount = parse_amount(self.amount_var.get())
        settled_on = parse_date(self.date_var.get())

        record_settlement(self.app.group_id,
                          self._members[payer_index]["Member_Id"],
                          self._members[receiver_index]["Member_Id"],
                          amount, settled_on)

        self.refresh()
        self.amount_var.set("")
        info("Settlement recorded", "The settlement was saved and balances are updated.")

"""Balances screen: who is owed money and who owes money in the active group."""

from decimal import Decimal
from tkinter import ttk

from balances import get_balances

from ..helpers import format_money, guarded
from ..widgets import Card, DataTable, Page

ZERO = Decimal("0.00")


class BalancesPage(Page):
    title = "Balances"
    subtitle = "Net position of every member after expenses and settlements."

    def build(self, body):
        card = Card(body)
        card.pack(fill="both", expand=True)

        top = ttk.Frame(card, style="Plain.TFrame")
        top.pack(fill="x", pady=(0, 10))
        ttk.Label(top, text="Member Balances", style="CardTitle.TLabel").pack(side="left")
        ttk.Button(top, text="Refresh", style="Soft.TButton",
                   command=self.refresh).pack(side="right")

        self.table = DataTable(card, [
            ("member", "MEMBER", 260, "w"),
            ("balance", "BALANCE", 150, "e"),
            ("status", "STATUS", 260, "w"),
        ], height=12)
        self.table.pack(fill="both", expand=True)

        ttk.Label(card, text="Positive balance: the member gets money back.  "
                             "Negative balance: the member owes money.",
                  style="Muted.TLabel").pack(anchor="w", pady=(10, 0))

    @guarded
    def refresh(self):
        balances = get_balances(self.app.group_id)
        rows = []
        for member in sorted(balances, key=lambda m: m["member_name"].lower()):
            amount = member["balance"]
            if amount > ZERO:
                status, tag = f"Gets back {format_money(amount)}", "positive"
            elif amount < ZERO:
                status, tag = f"Owes {format_money(abs(amount))}", "negative"
            else:
                status, tag = "Settled up", ""
            rows.append((member["member_id"],
                         (member["member_name"], format_money(amount), status), tag))
        self.table.load(rows)

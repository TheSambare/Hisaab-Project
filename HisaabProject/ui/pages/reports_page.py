"""Reports screen: totals and breakdowns for the active group."""

from tkinter import ttk

from reports import (
    get_daily_spending,
    get_member_summary,
    get_spending_by_category,
    get_top_expenses,
    get_total_spending,
)

from ..helpers import format_date, format_money, guarded
from ..widgets import Card, DataTable, Page, StatCard


class ReportsPage(Page):
    title = "Reports"
    subtitle = "Spending summaries for the active group."

    def build(self, body):
        body.columnconfigure(0, weight=1, uniform="r")
        body.columnconfigure(1, weight=1, uniform="r")
        body.rowconfigure(1, weight=3)
        body.rowconfigure(2, weight=2)

        top = ttk.Frame(body)
        top.grid(row=0, column=0, columnspan=2, sticky="ew", pady=(0, 12))
        self.total_card = StatCard(top, "Total group spending")
        self.total_card.pack(side="left")
        ttk.Button(top, text="Refresh", style="Soft.TButton",
                   command=self.refresh).pack(side="right", anchor="s")

        card = Card(body, "Spending by Category")
        card.grid(row=1, column=0, sticky="nsew", padx=(0, 6), pady=(0, 12))
        self.category_table = DataTable(card, [
            ("category", "CATEGORY", 200, "w"),
            ("total", "TOTAL", 130, "e"),
        ], height=4)
        self.category_table.pack(fill="both", expand=True)

        card = Card(body, "Member Summary")
        card.grid(row=1, column=1, sticky="nsew", padx=(6, 0), pady=(0, 12))
        self.member_table = DataTable(card, [
            ("member", "MEMBER", 120, "w"),
            ("paid", "PAID", 95, "e"),
            ("share", "SHARE", 95, "e"),
            ("diff", "DIFFERENCE", 105, "e"),
        ], height=4)
        self.member_table.pack(fill="both", expand=True)

        card = Card(body, "Top 3 Expenses")
        card.grid(row=2, column=0, sticky="nsew", padx=(0, 6))
        self.top_table = DataTable(card, [
            ("title", "TITLE", 140, "w"),
            ("category", "CATEGORY", 80, "w"),
            ("paid_by", "PAID BY", 80, "w"),
            ("amount", "AMOUNT", 100, "e"),
        ], height=3)
        self.top_table.pack(fill="both", expand=True)

        card = Card(body, "Daily Spending")
        card.grid(row=2, column=1, sticky="nsew", padx=(6, 0))
        self.daily_table = DataTable(card, [
            ("date", "DATE", 160, "w"),
            ("total", "TOTAL", 140, "e"),
        ], height=3)
        self.daily_table.pack(fill="both", expand=True)

    @guarded
    def refresh(self):
        gid = self.app.group_id

        self.total_card.set(format_money(get_total_spending(gid)["Total_Spending"]))

        self.category_table.load([
            (i, (r["Category"], format_money(r["Total_Amount"])))
            for i, r in enumerate(get_spending_by_category(gid))
        ])

        member_rows = []
        for r in get_member_summary(gid):
            diff = r["Difference"]
            tag = "positive" if diff > 0 else "negative" if diff < 0 else ""
            member_rows.append((r["Member_Id"], (
                r["Member_Name"], format_money(r["Total_Paid"]),
                format_money(r["Total_Share"]), format_money(diff)), tag))
        self.member_table.load(member_rows)

        self.top_table.load([
            (r["Expense_Id"], (r["Title"], r["Category"], r["Paid_By"],
                               format_money(r["Amount"])))
            for r in get_top_expenses(gid)
        ])

        self.daily_table.load([
            (i, (format_date(r["Expense_Date"]), format_money(r["Total_Amount"])))
            for i, r in enumerate(get_daily_spending(gid))
        ])

from decimal import Decimal

from db import fetch_all

from groups import get_group_members

ZERO = Decimal("0.00")

def get_paid_totals(group_id):
    return fetch_all("select Paid_By as Member_Id, sum(Amount) as Amount from Expenses where Group_Id = %s "
                     "group by Paid_By",(group_id,))

def get_share_totals(group_id):
    return fetch_all("select es.Member_Id, sum(es.Share_Amount) as Amount from Expense_Splits es "
                     "join Expenses e on e.Expense_Id = es.Expense_Id where e.Group_Id = %s group by es.Member_Id",
                     (group_id,))

def get_settlement_outflow(group_id):
    return fetch_all("select Paid_By as Member_Id, sum(Amount) as Amount from Settlements "
                     "where Group_Id = %s group by Paid_By", (group_id,))

def get_settlement_inflow(group_id):
    return fetch_all("select Paid_To as Member_Id, sum(Amount) as Amount from Settlements "
                     "where Group_Id = %s group by Paid_To", (group_id,))

def get_balances(group_id):
    balances = {}

    for member in get_group_members(group_id):
        balances[member["Member_Id"]] = {
            "member_id": member["Member_Id"],
            "member_name": member["Member_Name"],
            "balance": ZERO
        }

    for row in get_paid_totals(group_id):
        balances[row["Member_Id"]]["balance"] += (
            Decimal(str(row["Amount"]))
        )

    for row in get_share_totals(group_id):
        balances[row["Member_Id"]]["balance"] -= (
            Decimal(str(row["Amount"]))
        )

    for row in get_settlement_outflow(group_id):
        balances[row["Member_Id"]]["balance"] += (
            Decimal(str(row["Amount"]))
        )

    for row in get_settlement_inflow(group_id):
        balances[row["Member_Id"]]["balance"] -= (
            Decimal(str(row["Amount"]))
        )

    verify_balances(balances)

    return list(balances.values())

def verify_balances(balances):
    total = sum(
        member["balance"]
        for member in balances.values()
    )

    if total != ZERO:
        raise ValueError(
            f"Balance mismatch: {total}"
        )


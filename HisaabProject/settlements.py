from decimal import Decimal

from db import execute, fetch_all

from groups import is_member

from balances import get_balances


ZERO = Decimal("0.00")


def get_member_balance(group_id, member_id):
    balances = get_balances(group_id)

    for member in balances:
        if member["member_id"] == member_id:
            return member["balance"]

    return ZERO


def validate_settlement(
    group_id,
    paid_by,
    paid_to,
    amount
):
    amount = Decimal(str(amount))

    if amount <= ZERO:
        raise ValueError(
            "Amount must be greater than zero."
        )

    if amount.as_tuple().exponent < -2:
        raise ValueError(
            "Amount can have at most 2 decimal places."
        )

    if paid_by == paid_to:
        raise ValueError(
            "Payer and receiver must be different."
        )

    if not is_member(group_id, paid_by):
        raise ValueError(
            "Payer is not a member of this group."
        )

    if not is_member(group_id, paid_to):
        raise ValueError(
            "Receiver is not a member of this group."
        )

    balance = get_member_balance(
        group_id,
        paid_by
    )

    if balance >= ZERO:
        raise ValueError(
            "This member does not owe money."
        )

    owed_amount = abs(balance)

    if amount > owed_amount:
        raise ValueError(
            f"Maximum settlement allowed is ₹{owed_amount}"
        )


def record_settlement(
    group_id,
    paid_by,
    paid_to,
    amount,
    settled_on
):
    validate_settlement(
        group_id,
        paid_by,
        paid_to,
        amount
    )

    settlement_id, _ = execute(
        "insert into Settlements (Group_Id, Paid_By, Paid_To, Amount, Settled_On) "
        "values (%s, %s, %s, %s, %s)", (group_id, paid_by, paid_to, amount, settled_on))

    return settlement_id


def get_settlements(group_id):
    return fetch_all("select s.Settlement_Id, s.Amount, s.Settled_On, s.Paid_By, s.Paid_To, payer.Member_Name as Paid_By_Name, "
        "receiver.Member_Name as Paid_To_Name from Settlements s join Members payer on payer.Member_Id = s.Paid_By "
        "join Members receiver on receiver.Member_Id = s.Paid_To where s.Group_Id = %s order by s.Settled_On desc, s.Settlement_Id desc",
        (group_id,))


from decimal import Decimal

from db import get_connection, fetch_all

from groups import is_member

from splitting import split_equal, split_exact, split_percent


CATEGORIES = {
    "Food",
    "Travel",
    "Stay",
    "Shopping",
    "Other"
}

SPLIT_TYPES = {
    "equal",
    "exact",
    "percent"
}


def validate_expense(
    group_id,
    paid_by,
    title,
    category,
    amount,
    split_type,
    split_data
):
    if Decimal(str(amount)) <= 0:
        raise ValueError(
            "Amount must be greater than zero."
        )

    if Decimal(str(amount)).as_tuple().exponent < -2:
        raise ValueError(
            "Amount can have at most 2 decimal places."
        )

    if not title.strip():
        raise ValueError(
            "Title is required."
        )

    if category not in CATEGORIES:
        raise ValueError(
            "Invalid category."
        )

    if split_type not in SPLIT_TYPES:
        raise ValueError(
            "Invalid split type."
        )

    if not is_member(group_id, paid_by):
        raise ValueError(
            "Payer is not a member of this group."
        )

    for member_id in split_data:
        if not is_member(group_id, member_id):
            raise ValueError(
                f"Member {member_id} is not in this group."
            )


def calculate_shares(
    amount,
    split_type,
    split_data
):
    if split_type == "equal":
        return split_equal(
            amount,
            list(split_data.keys())
        )

    if split_type == "exact":
        return split_exact(
            amount,
            split_data
        )

    return split_percent(
        amount,
        split_data
    )


def add_expense(
    group_id,
    paid_by,
    title,
    category,
    amount,
    split_type,
    split_data,
    expense_date
):
    validate_expense(
        group_id,
        paid_by,
        title,
        category,
        amount,
        split_type,
        split_data
    )

    shares = calculate_shares(
        amount,
        split_type,
        split_data
    )

    conn = None
    cursor = None

    try:
        conn = get_connection()
        cursor = conn.cursor()

        expense_sql = ("insert into Expenses (Group_Id, Paid_By, Title, Category, "
            "Amount, Split_Type, Expense_Date) values (%s, %s, %s, %s, %s, %s, %s)")

        cursor.execute(
            expense_sql,
            (
                group_id,
                paid_by,
                title.strip(),
                category,
                amount,
                split_type,
                expense_date
            )
        )

        expense_id = cursor.lastrowid

        split_sql = ("insert into Expense_Splits (Expense_Id, Member_Id, Share_Amount) "
            "values (%s, %s, %s)")

        for member_id, share_amount in shares.items():
            cursor.execute(
                split_sql,
                (
                    expense_id,
                    member_id,
                    share_amount
                )
            )

        conn.commit()

        return expense_id

    except Exception:
        if conn:
            conn.rollback()
        raise

    finally:
        if cursor:
            cursor.close()

        if conn:
            conn.close()


def get_expenses(group_id):
    sql = ("select e.Expense_Id, e.Title, e.Category, e.Amount, e.Split_Type, e.Expense_Date, "
        "m.Member_Name as Paid_By from Expenses e join Members m on m.Member_Id = e.Paid_By "
        "where e.Group_Id = %s order by e.Expense_Date desc")

    return fetch_all(
        sql,
        (group_id,)
    )


def get_expense_shares(expense_id):
    sql = ("select es.Member_Id, m.Member_Name, es.Share_Amount from Expense_Splits es "
        "join Members m on m.Member_Id = es.Member_Id where es.Expense_Id = %s "
        "order by m.Member_Name")

    return fetch_all(
        sql,
        (expense_id,)
    )
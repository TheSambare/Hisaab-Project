from db import fetch_all, fetch_one

def get_total_spending(group_id):
    return fetch_one("select coalesce(sum(Amount), 0) as Total_Spending from Expenses where Group_Id = %s",
        (group_id,))

def get_spending_by_category(group_id):
    return fetch_all("select Category, sum(Amount) as Total_Amount from Expenses "
        "where Group_Id = %s group by Category order by Total_Amount desc", (group_id,))

def get_member_summary(group_id):
    return fetch_all(
        "select m.Member_Id, m.Member_Name, coalesce(p.Total_Paid, 0) as Total_Paid, coalesce(s.Total_Share, 0) as Total_Share, "
        "coalesce(p.Total_Paid, 0) - coalesce(s.Total_Share, 0) as Difference "
        "from Members m "
        "join Group_Members gm "
        "on gm.Member_Id = m.Member_Id "
        "left join ( select Paid_By, sum(Amount) as Total_Paid from Expenses where Group_Id = %s group by Paid_By ) p "
        "on p.Paid_By = m.Member_Id "
        "left join ( select es.Member_Id, sum(es.Share_Amount) as Total_Share from Expense_Splits es "
            "join Expenses e "
            "on e.Expense_Id = es.Expense_Id "
            "where e.Group_Id = %s "
            "group by es.Member_Id ) s "
        "on s.Member_Id = m.Member_Id "
        "where gm.Group_Id = %s "
        "order by m.Member_Name",
        (
            group_id,
            group_id,
            group_id
        )
    )

def get_top_expenses(group_id):
    return fetch_all(
        "select e.Expense_Id, e.Title, e.Amount, e.Category, m.Member_Name as Paid_By "
        "from Expenses e "
        "join Members m "
        "on m.Member_Id = e.Paid_By "
        "where e.Group_Id = %s "
        "order by e.Amount desc "
        "limit 3", (group_id,))

def get_daily_spending(group_id):
    return fetch_all(
        "select Expense_Date, sum(Amount) as Total_Amount from Expenses where Group_Id = %s "
        "group by Expense_Date order by Expense_Date", (group_id,))


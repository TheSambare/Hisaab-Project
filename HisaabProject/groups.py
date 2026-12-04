import re

from mysql.connector import IntegrityError

from db import fetch_all, fetch_one, execute


def add_member(member_name, phone):
    member_name = member_name.strip()
    phone = phone.strip()

    if not member_name:
        raise ValueError("Member name is required.")

    if not re.fullmatch(r"[6-9]\d{9}", phone):
        raise ValueError("Phone must be a valid 10-digit Indian mobile number.")

    existing_member = fetch_one("select Member_Id from Members where Phone = %s", (phone,))

    if existing_member:
        raise ValueError("Phone number already exists.")

    try:
        member_id, _ = execute("insert into Members (Member_Name, Phone) values (%s, %s)", (member_name, phone))

        return member_id

    except IntegrityError:
        raise ValueError("Phone number already exists.")


def create_group(group_name):
    group_name = group_name.strip()

    if not group_name:
        raise ValueError("Group name is required.")

    if fetch_one("select Group_Id from Expense_Groups where Group_Name = %s", (group_name,)):
        raise ValueError("A group with this name already exists.")

    try:
        group_id, _ = execute("insert into Expense_Groups (Group_Name) values (%s)", (group_name,))

    except IntegrityError:
        raise ValueError("A group with this name already exists.")

    return group_id


def add_member_to_group(group_id, member_id):
    row = fetch_one("select 1 from Group_Members where Group_Id = %s and Member_Id = %s", (group_id, member_id))

    if row:
        raise ValueError("Member is already part of this group.")

    try:
        execute("insert into Group_Members (Group_Id, Member_Id) values (%s, %s)", (group_id, member_id))

    except IntegrityError:
        raise ValueError("Member is already part of this group.")

    return True


def get_group_members(group_id):
    return fetch_all("select m.Member_Id, m.Member_Name, m.Phone from Group_Members gm "
                     "join Members m on gm.Member_Id = m.Member_Id "
                     "where gm.Group_Id = %s order by m.Member_Name", (group_id,))


def is_member(group_id, member_id):
    row = fetch_one("select 1 from Group_Members where Group_Id = %s and Member_Id = %s", (group_id, member_id))

    return bool(row)


def get_all_groups():
    return fetch_all("select Group_Id, Group_Name, Created_At from Expense_Groups order by Group_Name")


def get_all_members():
    return fetch_all("select Member_Id, Member_Name, Phone from Members order by Member_Name")

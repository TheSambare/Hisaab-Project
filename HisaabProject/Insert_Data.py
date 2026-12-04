from groups import add_member, create_group, add_member_to_group


from db import fetch_one


def get_member_id(phone):
    member = fetch_one(
        """
        select Member_Id
        from Members
        where Phone = %s
        """,
        (phone,)
    )

    return member["Member_Id"] if member else None


def get_group_id(group_name):
    group = fetch_one(
        """
        select Group_Id
        from Expense_Groups
        where Group_Name = %s
        """,
        (group_name,)
    )

    return group["Group_Id"] if group else None


def seed_members():
    members = [
        ("Rohan", "9876543210"),
        ("Sneha", "9876543211"),
        ("Amit", "9876543212"),
        ("Priya", "9876543213")
    ]

    for name, phone in members:
        try:
            add_member(name, phone)
            print(f"Added member: {name}")
        except ValueError:
            print(f"Member already exists: {name}")


def seed_group():
    group_name = "Goa Trip"

    group_id = get_group_id(group_name)

    if group_id:
        print("Group already exists.")
        return group_id

    group_id = create_group(group_name)

    print("Created group: Goa Trip")

    return group_id


def seed_group_members():
    group_id = get_group_id("Goa Trip")

    phones = [
        "9876543210",
        "9876543211",
        "9876543212",
        "9876543213"
    ]

    for phone in phones:
        member_id = get_member_id(phone)

        try:
            add_member_to_group(group_id, member_id)
            print(f"Added member {member_id} to group.")
        except ValueError:
            print(f"Member {member_id} already in group.")


def seed_data():
    seed_members()
    seed_group()
    seed_group_members()

    print("\nSample data loaded successfully.")


if __name__ == "__main__":
    seed_data()
from decimal import Decimal, ROUND_DOWN


PAISA = Decimal("0.01")


def split_equal(amount, member_ids):
    amount = Decimal(str(amount))

    if amount <= 0:
        raise ValueError("Amount must be greater than zero.")

    if not member_ids:
        raise ValueError("At least one member is required.")

    count = len(member_ids)

    equal_share = (
        amount / Decimal(count)
    ).quantize(PAISA, rounding=ROUND_DOWN)

    shares = {
        member_id: equal_share
        for member_id in member_ids
    }

    allocated = equal_share * count
    leftover = amount - allocated

    index = 0

    while leftover > 0:
        shares[member_ids[index]] += PAISA
        leftover -= PAISA
        index += 1

    return shares


def split_exact(amount, shares):
    amount = Decimal(str(amount))

    if not shares:
        raise ValueError("At least one member is required.")

    if any(Decimal(str(share)) < 0 for share in shares.values()):
        raise ValueError("Shares cannot be negative.")

    total = sum(
        Decimal(str(share))
        for share in shares.values()
    )

    if total != amount:

        difference = amount - total

        if difference > 0:
            raise ValueError(
                f"₹{difference} is missing from the split."
            )

        raise ValueError(
            f"₹{abs(difference)} is extra in the split."
        )

    return {
        member_id: Decimal(str(share))
        for member_id, share in shares.items()
    }


def split_percent(amount, percents):
    amount = Decimal(str(amount))

    if not percents:
        raise ValueError("At least one member is required.")

    if any(Decimal(str(percent)) < 0 for percent in percents.values()):
        raise ValueError("Percentages cannot be negative.")

    total_percent = sum(
        Decimal(str(percent))
        for percent in percents.values()
    )

    if total_percent != Decimal("100"):
        raise ValueError(
            "Percentages must add up to exactly 100."
        )

    shares = {}

    allocated = Decimal("0.00")

    for member_id, percent in percents.items():

        share = (
            amount *
            Decimal(str(percent))
            / Decimal("100")
        ).quantize(
            PAISA,
            rounding=ROUND_DOWN
        )

        shares[member_id] = share
        allocated += share

    leftover = amount - allocated

    member_ids = list(percents.keys())

    index = 0

    while leftover > 0:
        shares[member_ids[index]] += PAISA
        leftover -= PAISA
        index += 1

    return shares
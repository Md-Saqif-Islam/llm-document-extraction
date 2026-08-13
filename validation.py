import re
ALLOWED_CURRENCIES = {"AUD","USD","EUR","GBP","other"}


def validate(data: dict) -> list:
    """Return a list of problems with the extracted values. Empty = valid."""
    errors=[]

    if data.get("total_amount",0) <=0:
        errors.append("total_amount must be greater than 0")

    if data.get("currency") not in ALLOWED_CURRENCIES:
        errors.append(f"currency must be one of {sorted(ALLOWED_CURRENCIES)}")

    due = data.get("due_date")

    if due is not None and not re.match(r"^\d{4}-\d{2}-\d{2}$", due):
        errors.append("due_date must be formatted YYYY-MM-DD or be null")

    items = data.get("line_items", [])
    if items:
        total_items = round(sum(i["amount"] for i in items), 2)
        if abs(total_items - round(data["total_amount"], 2)) > 0.01:
            errors.append(
                f"line items sum to {total_items} "
                f"but total_amount is {data['total_amount']}")
            
    return errors
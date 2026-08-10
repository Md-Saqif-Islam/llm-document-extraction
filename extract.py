import json, re
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()
MODEL = "claude-sonnet-5"
ALLOWED_CURRENCIES = {"AUD", "USD", "EUR", "GBP", "other"}

RECORD_ORDER_TOOL = {
}

def call_model(prompt: str) -> dict:
    """Ask Claude to extract an order, forcing the record_order tool."""
    resp = client.messages.create(
        model=MODEL,
        max_tokens=1024,
        tools=[RECORD_ORDER_TOOL],
        tool_choice={"type": "tool", "name": "record_order"},
        messages=[{"role": "user", "content": prompt}],
    )
    for block in resp.content:
        if block.type == "tool_use":
            return block.input
    return {}

def validate(data: dict) -> list:
    """Return a list of problems with the extracted values. Empty = valid."""
    errors = []

    if data.get("total_amount", 0) <= 0:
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
                f"but total_amount is {data['total_amount']}"
            )

    return errors

if __name__ == "__main__":
    email = open("samples/order_01.txt").read()
    data = call_model(f"Extract the order from this email:\n\n{email}")
    print(json.dumps(data, indent=2))
    print("problems:", validate(data))
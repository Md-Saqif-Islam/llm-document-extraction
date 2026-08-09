import json
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()
MODEL = "claude-sonnet-5"

RECORD_ORDER_TOOL = {
    "name": "record_order",
    "description": "Record the structured details of a supplier order "
        "extracted from an email.",
    "input_schema": {
        "type": "object",
        "properties": {
            "supplier": {"type": "string", "description": "Supplier name."},
            "order_number": {
                "type": "string",
                "description": "Order or invoice number."
            },
            "currency": {
                "type": "string",
                "enum": ["AUD", "USD", "EUR", "GBP", "other"],
                "description": "3-letter currency code, or 'other'."
            },
            "total_amount": {
                "type": "number",
                "description": "The total amount as a number."
            },
            "due_date": {
                "type": ["string", "null"],
                "description": "Payment due date as YYYY-MM-DD, "
                    "or null if the email does not state one."
            },
            "line_items": {
                "type": "array",
                "description": "Line items if listed, otherwise an empty array.",
                "items": {
                    "type": "object",
                    "properties": {
                        "description": {"type": "string"},
                        "amount": {"type": "number"},
                    },
                    "required": ["description", "amount"],
                },
            },
        },
        "required": [
            "supplier",
            "order_number",
            "currency",
            "total_amount",
            "line_items"
        ],
    },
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
            return block.input # the structured dict
    return {}

if __name__ == "__main__":
    email = open("samples/order_01.txt").read()
    data = call_model(f"Extract the order from this email:\n\n{email}")
    print(json.dumps(data, indent=2))
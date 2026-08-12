import os
import json
import re
from dotenv import load_dotenv
from anthropic import Anthropic

load_dotenv()
client = Anthropic()
MODEL = "claude-sonnet-5"
ALLOWED_CURRENCIES = {"AUD","USD","EUR","GBP","other"}


RECORD_ORDER_TOOL = {
    "name": "record_order",
    "description": "Record the structured details of a supplier order extracted from an email.",

    "input_schema": {
        "type": "object",
        "properties": {
            "supplier": {"type": "string",
                         "description": "Supplier name."},
            "order_number": {"type": "string",
                             "description": "Order or invoice number."},
            "currency": {"type": "string",
                         "enum": ["AUD", "USD", "EUR", "GBP", "other"],
                         "description": "3-letter currency code, or 'other'."
                        },
            "total_amount": {"type":"number",
                             "description": "The total amount as number."
                             },
            "due_date": {"type": ["string", "null"],
                         "description": "Payment due date as YYYY-MM-DD or null if the email does not state one."
                        },

            "line_items": {
                "type": "array",
                "description": "Line items if listed, otherwise an empty array",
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
        "required": ["supplier", "order_number","currency","total_amount","line_items"]

    }
}



def call_model(prompt: str) -> dict:
    """Ask Claude to extract an order, forcing the record_order tool."""
    resp= client.messages.create(
        model= MODEL,
        max_tokens=1024,
        tools= [RECORD_ORDER_TOOL],
        tool_choice = {"type": "tool",
                       "name":"record_order"
                       },
        messages= [{"role": "user",
                    "content": prompt}],
    )
    for block in resp.content:
        if block.type == "tool_use":
            return block.input
    return {}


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
    

def extract(email_text: str, max_attempts: int = 3 ) -> dict:
    """Extract an order, validating and retrying on failure (bounded)."""
    base = f"Extract the order details from this supplier email.\n\n{email_text}"
    feedback=""
    data = {}

    for attempt in range(1, max_attempts+1):
        data = call_model(base + feedback)
        errors = validate(data)

        if not errors:
            return {"ok": True, "attempts": attempt, "data": data}
        
        feedback = (
            "\n\nYour previous extraction had these problems. Fix them: \n" +
            "\n".join(f"- {e}" for e in errors)
            + f"\n\nPrevious answer: {json.dumps(data)}"
        )
    return {"ok": False, "attempts": max_attempts,
            "errors" : validate(data), "data": data}



if __name__ == "__main__":
   ''' email = open("samples/order_01.txt").read()
    data = call_model(f"Extract the order from this email:\n\n{email}")
    print(json.dumps(data,indent=2))
    print("problems:", validate(data)) '''
   
   from extract import extract
   results = extract(open("samples/order_03_no_due_date.txt").read())
   print(results["data"]["due_date"])
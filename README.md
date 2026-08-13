# llm-document-extraction

This project turns messy supplier documents into clean, structured records using Claude. The goal is to make the extraction reliable by combining a fixed schema, value checks, and a limited retry process when something looks wrong.

## The problem

Supplier emails, invoices, and delivery notes can all be written in different ways. If this information needs to go into a database, someone would normally have to read each document and enter the details manually.

This project automates that process. It extracts the important fields, checks the result, and avoids making up information when something is missing.

## What it demonstrates

- **Consistent structured output.** Claude is forced to use a JSON schema, so the returned data follows the same structure each time.
- **Handling missing information properly.** Fields such as `due_date` can be `null`, which gives the model a way to say that the information was not provided instead of guessing.
- **Checking the actual values.** The schema controls the structure, but the values still need to be checked. The validator makes sure things such as the line item amounts match the stated total.
- **Retrying when something is wrong.** If validation finds a problem, the error is sent back to Claude so it can try again. The process stops after three attempts.
- **Processing multiple files without stopping on one failure.** If one document fails, the rest of the batch can still continue.

## How it works

```text
supplier email
-> Claude extracts the data using a fixed schema
-> validate() checks the extracted values
-> if there is a problem, the error is sent back to Claude
-> Claude retries, up to 3 attempts
-> the result is saved as either a successful record or a failed record with the error details
```

If a document still fails after three attempts, the result is kept instead of being silently dropped:

```json
{
  "ok": false,
  "attempts": 3,
  "errors": [
    "line items sum to 590.00 but total_amount is 612.50"
  ],
  "data": {
    "...": "the last attempt"
  },
  "source": "order_02.txt"
}
```

## Running it

Requires Python 3.11+ and an Anthropic API key.

```bash
git clone https://github.com/Md-Saqif-Islam/llm-document-extraction.git
cd llm-document-extraction
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Then add your Anthropic API key to `.env`.

To extract a single document:

```bash
python extract.py
```

To process every `.txt` file in `samples/` and write the results to `results.json`:

```bash
python batch.py
```

To run the validation tests:

```bash
pytest -q
```

The tests only cover the validation logic, so they do not need to call the Claude API.

## Design decisions

See [DECISIONS.md](DECISIONS.md) for a short explanation of the main design choices, including the forced schema, nullable fields, validation, retries, and batch behaviour.
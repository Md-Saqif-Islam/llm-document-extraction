# Design decisions

## Why I used a forced tool schema

I used a forced tool with a JSON schema because I wanted the model to return data in a predictable structure every time. Asking for free-text JSON is more fragile, since extra text or formatting can break the output.

## Why `due_date` can be null

A due date is not always included in the source email, so I made `due_date` nullable instead of forcing the model to return a value.

This gives the model a proper way to say that the date was not provided, rather than guessing one just to satisfy the schema.

## Why the batch keeps going after a failure

If one document cannot be extracted correctly, the whole batch should not stop.

Instead, that document is saved with `ok: false`, along with the errors and source filename, while the rest of the files continue processing.

## Why validation is separate from the schema

The schema makes sure the output has the right structure, but it cannot guarantee that the values are correct.

For that reason, I added a separate validation step to check things such as whether the line items add up to the stated total.

If validation fails, the specific problem is sent back to the model and it gets another chance to correct the result. The retry is limited to three attempts so the process cannot continue indefinitely.

Then write it as a decision you already made, not as a possible future refactor.

## Separate validation logic into `validation.py`

I moved `validate()` and `ALLOWED_CURRENCIES` into a separate `validation.py` file.

The validation logic does not need the Anthropic API, so keeping it separate from `extract.py` makes the structure cleaner and avoids importing API-related code just to run validation.

This also makes the validation code easier to test and keeps the responsibilities of each file clearer.
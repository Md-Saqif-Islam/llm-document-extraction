from validation import validate


def test_good_record_passes():
    data = {"supplier": "X",
            "order_number": "1",
            "currency": "AUD",
            "total_amount" : 100.0,
            "due_date": "2026-08-01",
            "line_items": [{"description": "a", "amount": 60.0},
                           {"description": "b", "amount": 40.0}]
            }
    assert validate(data) == []


def test_mismatched_total_is_flagged():
    data = {"supplier": "X", "order_number":"1", "currency": "AUD",
            "total_amount": 100.0, "due_date": None,
            "line_items": [{"description":"a", "amount": 60.0},
                           {"description": "b", "amount": 30.0}]
            }
    assert any("line items sum" in e for e in validate(data))


def test_null_due_date_is_allowed():
    data = {"supplier": "X", "order_number": "1", "currency" : "AUD",
            "total_amount":50.0, "due_date": None, "line_items": []
            }
    assert validate(data) == []


def test_bad_currency_is_flagged():
    data = {"supplier": "X", "order_number": "1", "currency": "YEN",
            "total_amount": 50.0, "due_date": None, "line_items": []
            }
    assert any("currency" in e for e in validate(data))
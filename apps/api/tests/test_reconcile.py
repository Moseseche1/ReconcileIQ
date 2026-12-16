from datetime import date
from decimal import Decimal
from app.reconcile import Entry, reconcile

def e(id, amount, ref=None, day="2026-12-01"):
    return Entry(id, date.fromisoformat(day), "test", Decimal(amount), "NGN", ref)

def test_reference_match():
    r = reconcile([e("b1", "100", "REF")], [e("l1", "100", "ref", "2026-12-03")])
    assert r["matches"][0]["method"] == "exact_reference_amount"

def test_date_amount_match():
    r = reconcile([e("b1", "75")], [e("l1", "75")])
    assert r["counts"]["matched"] == 1

def test_ambiguous_rows_stay_unmatched():
    r = reconcile([e("b1", "50"), e("b2", "50")], [e("l1", "50"), e("l2", "50")])
    assert not r["matches"] and len(r["unmatched_bank"]) == 2

def test_currency_mismatch():
    a = [Entry("b", date(2026,12,1), "x", Decimal("10"), "NGN")]
    b = [Entry("l", date(2026,12,1), "x", Decimal("10"), "USD")]
    assert not reconcile(a,b)["matches"]

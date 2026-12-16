"""Deterministic reconciliation primitives. Monetary values use Decimal."""
from __future__ import annotations
from collections import defaultdict
from dataclasses import dataclass
from datetime import date
from decimal import Decimal, InvalidOperation
from typing import Iterable

@dataclass(frozen=True)
class Entry:
    id: str
    date: date
    description: str
    amount: Decimal
    currency: str = "NGN"
    reference: str | None = None

    @classmethod
    def from_dict(cls, row: dict) -> "Entry":
        try:
            amount = Decimal(str(row["amount"]))
        except (KeyError, InvalidOperation, ValueError) as exc:
            raise ValueError("amount must be a valid decimal") from exc
        if not amount.is_finite():
            raise ValueError("amount must be finite")
        return cls(str(row["id"]), date.fromisoformat(str(row["date"])),
                   str(row.get("description", "")), amount,
                   str(row.get("currency", "NGN")).upper(),
                   str(row["reference"]).strip() if row.get("reference") else None)

def reconcile(bank: Iterable[Entry], ledger: Iterable[Entry]) -> dict:
    """Auto-pair unique exact keys only; ambiguous and fuzzy cases remain unmatched."""
    left, right = list(bank), list(ledger)
    if len({x.id for x in left}) != len(left) or len({x.id for x in right}) != len(right):
        raise ValueError("entry IDs must be unique within each source")
    used_l: set[str] = set(); used_r: set[str] = set(); matches: list[dict] = []
    def pair_unique(key_fn, method: str) -> None:
        lm: dict[tuple, list[Entry]] = defaultdict(list)
        rm: dict[tuple, list[Entry]] = defaultdict(list)
        for x in left:
            if x.id not in used_l: lm[key_fn(x)].append(x)
        for x in right:
            if x.id not in used_r: rm[key_fn(x)].append(x)
        for key, ls in lm.items():
            rs = rm.get(key, [])
            if key is None or len(ls) != 1 or len(rs) != 1: continue
            a, b = ls[0], rs[0]
            if a.currency != b.currency: continue
            used_l.add(a.id); used_r.add(b.id)
            matches.append({"bank_id": a.id, "ledger_id": b.id, "method": method,
                            "amount": str(a.amount), "currency": a.currency, "status": "matched"})
    pair_unique(lambda x: (x.reference.casefold(), x.amount, x.currency) if x.reference else None,
                "exact_reference_amount")
    pair_unique(lambda x: (x.date, x.amount, x.currency), "exact_date_amount")
    return {"matches": matches,
            "unmatched_bank": [x.id for x in left if x.id not in used_l],
            "unmatched_ledger": [x.id for x in right if x.id not in used_r],
            "counts": {"bank": len(left), "ledger": len(right), "matched": len(matches),
                       "unmatched_bank": sum(x.id not in used_l for x in left),
                       "unmatched_ledger": sum(x.id not in used_r for x in right)},
            "policy": "Unique deterministic matches only; ambiguous and fuzzy cases require review."}

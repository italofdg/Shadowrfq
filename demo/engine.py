from __future__ import annotations

from dataclasses import dataclass, asdict
from decimal import Decimal, InvalidOperation
from hashlib import sha256
from threading import RLock
from time import time
from typing import Dict, List
import json


class RFQError(ValueError):
    pass


@dataclass(frozen=True)
class Quote:
    provider: str
    price: str
    submitted_at: int
    commitment: str


@dataclass
class RFQ:
    rfq_id: str
    requester: str
    base_asset: str
    quote_asset: str
    amount: str
    deadline: int
    requester_buys: bool
    created_at: int
    status: str = "OPEN"
    winner: str | None = None
    winning_price: str | None = None
    winning_commitment: str | None = None


class ShadowRFQEngine:
    """Reference engine for the logic executed inside a Flare Confidential Compute TEE.

    While an RFQ is open, public state exposes metadata and quote count only.
    Providers and quote prices remain private inside the engine. Closing the RFQ
    reveals only the winning provider, winning price, and winning quote commitment.
    """

    def __init__(self) -> None:
        self._rfqs: Dict[str, RFQ] = {}
        self._quotes: Dict[str, List[Quote]] = {}
        self._lock = RLock()

    @staticmethod
    def _now(now: int | None = None) -> int:
        return int(time()) if now is None else int(now)

    @staticmethod
    def _decimal(value: str, field: str) -> Decimal:
        try:
            parsed = Decimal(value)
        except (InvalidOperation, TypeError) as exc:
            raise RFQError(f"{field} must be a valid decimal") from exc
        if not parsed.is_finite() or parsed <= 0:
            raise RFQError(f"{field} must be a positive finite decimal")
        return parsed

    @staticmethod
    def _commit(rfq_id: str, provider: str, price: str, submitted_at: int) -> str:
        payload = json.dumps(
            [rfq_id, provider.lower(), price, submitted_at],
            separators=(",", ":"),
            ensure_ascii=True,
        ).encode()
        return "0x" + sha256(payload).hexdigest()

    def create_rfq(
        self,
        *,
        rfq_id: str,
        requester: str,
        base_asset: str,
        quote_asset: str,
        amount: str,
        deadline: int,
        requester_buys: bool,
        now: int | None = None,
    ) -> dict:
        ts = self._now(now)
        if not rfq_id:
            raise RFQError("rfq_id is required")
        if not requester:
            raise RFQError("requester is required")
        if not base_asset or not quote_asset or base_asset == quote_asset:
            raise RFQError("base_asset and quote_asset must be different")
        self._decimal(amount, "amount")
        if int(deadline) <= ts:
            raise RFQError("deadline must be in the future")

        with self._lock:
            if rfq_id in self._rfqs:
                raise RFQError("rfq already exists")
            rfq = RFQ(
                rfq_id=rfq_id,
                requester=requester,
                base_asset=base_asset,
                quote_asset=quote_asset,
                amount=str(amount),
                deadline=int(deadline),
                requester_buys=bool(requester_buys),
                created_at=ts,
            )
            self._rfqs[rfq_id] = rfq
            self._quotes[rfq_id] = []
        return self.public_state(rfq_id)

    def submit_quote(
        self,
        *,
        rfq_id: str,
        provider: str,
        price: str,
        now: int | None = None,
    ) -> dict:
        ts = self._now(now)
        px = self._decimal(price, "price")
        if not provider:
            raise RFQError("provider is required")

        with self._lock:
            rfq = self._require_rfq(rfq_id)
            if rfq.status != "OPEN":
                raise RFQError("rfq is not open")
            if ts > rfq.deadline:
                raise RFQError("rfq deadline has passed")
            if provider.lower() == rfq.requester.lower():
                raise RFQError("requester cannot quote its own rfq")
            if any(q.provider.lower() == provider.lower() for q in self._quotes[rfq_id]):
                raise RFQError("provider already submitted a quote")

            canonical_price = format(px.normalize(), "f")
            commitment = self._commit(rfq_id, provider, canonical_price, ts)
            self._quotes[rfq_id].append(
                Quote(
                    provider=provider,
                    price=canonical_price,
                    submitted_at=ts,
                    commitment=commitment,
                )
            )

        # Deliberately does not return the quote price or provider list.
        return {
            "rfq_id": rfq_id,
            "accepted": True,
            "quote_count": len(self._quotes[rfq_id]),
            "commitment": commitment,
        }

    def close_rfq(
        self,
        *,
        rfq_id: str,
        caller: str,
        now: int | None = None,
        allow_early_close: bool = False,
    ) -> dict:
        ts = self._now(now)
        with self._lock:
            rfq = self._require_rfq(rfq_id)
            if caller.lower() != rfq.requester.lower():
                raise RFQError("only requester may close rfq")
            if rfq.status != "OPEN":
                raise RFQError("rfq is not open")
            if ts < rfq.deadline and not allow_early_close:
                raise RFQError("rfq cannot close before deadline")
            quotes = self._quotes[rfq_id]
            if not quotes:
                rfq.status = "CLOSED_NO_QUOTES"
                return self.public_state(rfq_id)

            # Buyer wants lowest price. Seller wants highest price.
            # submitted_at provides deterministic tie breaking.
            if rfq.requester_buys:
                winner = min(quotes, key=lambda q: (Decimal(q.price), q.submitted_at, q.provider.lower()))
            else:
                winner = max(quotes, key=lambda q: (Decimal(q.price), -q.submitted_at, q.provider.lower()))

            rfq.status = "CLOSED"
            rfq.winner = winner.provider
            rfq.winning_price = winner.price
            rfq.winning_commitment = winner.commitment
            return self.public_state(rfq_id)

    def public_state(self, rfq_id: str) -> dict:
        with self._lock:
            rfq = self._require_rfq(rfq_id)
            result = {
                "rfq_id": rfq.rfq_id,
                "requester": rfq.requester,
                "pair": f"{rfq.base_asset}/{rfq.quote_asset}",
                "amount": rfq.amount,
                "deadline": rfq.deadline,
                "requester_side": "BUY" if rfq.requester_buys else "SELL",
                "status": rfq.status,
                "quote_count": len(self._quotes.get(rfq_id, [])),
            }
            if rfq.status == "CLOSED":
                result.update(
                    winner=rfq.winner,
                    winning_price=rfq.winning_price,
                    winning_commitment=rfq.winning_commitment,
                )
            return result

    def _require_rfq(self, rfq_id: str) -> RFQ:
        try:
            return self._rfqs[rfq_id]
        except KeyError as exc:
            raise RFQError("unknown rfq") from exc

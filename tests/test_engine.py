import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).parents[1] / "demo"))

import unittest
from engine import ShadowRFQEngine, RFQError


class EngineTests(unittest.TestCase):
    def setUp(self):
        self.e = ShadowRFQEngine()
        self.e.create_rfq(
            rfq_id="rfq-001", requester="0xBUYER", base_asset="FXRP",
            quote_asset="USDT0", amount="10000", deadline=2000,
            requester_buys=True, now=1000,
        )

    def test_private_until_close_and_lowest_wins(self):
        a = self.e.submit_quote(rfq_id="rfq-001", provider="0xLP1", price="2.15", now=1100)
        b = self.e.submit_quote(rfq_id="rfq-001", provider="0xLP2", price="2.10", now=1200)
        state = self.e.public_state("rfq-001")
        self.assertEqual(state["quote_count"], 2)
        self.assertNotIn("winning_price", state)
        self.assertNotIn("winner", state)
        self.assertNotIn("providers", state)
        self.assertTrue(a["commitment"].startswith("0x"))
        self.assertNotEqual(a["commitment"], b["commitment"])

        closed = self.e.close_rfq(rfq_id="rfq-001", caller="0xBUYER", now=2001)
        self.assertEqual(closed["winner"], "0xLP2")
        self.assertEqual(closed["winning_price"], "2.1")

    def test_highest_wins_when_requester_sells(self):
        e = ShadowRFQEngine()
        e.create_rfq(rfq_id="sell", requester="0xS", base_asset="FXRP", quote_asset="USDT0",
                     amount="5", deadline=2000, requester_buys=False, now=1000)
        e.submit_quote(rfq_id="sell", provider="0x1", price="2.10", now=1100)
        e.submit_quote(rfq_id="sell", provider="0x2", price="2.20", now=1200)
        out = e.close_rfq(rfq_id="sell", caller="0xS", now=2001)
        self.assertEqual(out["winner"], "0x2")
        self.assertEqual(out["winning_price"], "2.2")

    def test_duplicate_provider_rejected(self):
        self.e.submit_quote(rfq_id="rfq-001", provider="0xLP1", price="2.15", now=1100)
        with self.assertRaises(RFQError):
            self.e.submit_quote(rfq_id="rfq-001", provider="0xLP1", price="2.16", now=1200)

    def test_requester_cannot_quote(self):
        with self.assertRaises(RFQError):
            self.e.submit_quote(rfq_id="rfq-001", provider="0xBUYER", price="2.15", now=1100)

    def test_non_requester_cannot_close(self):
        with self.assertRaises(RFQError):
            self.e.close_rfq(rfq_id="rfq-001", caller="0xATTACKER", now=2001)

    def test_quote_after_deadline_rejected(self):
        with self.assertRaises(RFQError):
            self.e.submit_quote(rfq_id="rfq-001", provider="0xLP1", price="2.15", now=2001)

    def test_cannot_close_early_by_default(self):
        self.e.submit_quote(rfq_id="rfq-001", provider="0xLP1", price="2.15", now=1100)
        with self.assertRaises(RFQError):
            self.e.close_rfq(rfq_id="rfq-001", caller="0xBUYER", now=1500)

    def test_no_quotes_closes_safely(self):
        out = self.e.close_rfq(rfq_id="rfq-001", caller="0xBUYER", now=2001)
        self.assertEqual(out["status"], "CLOSED_NO_QUOTES")
        self.assertEqual(out["quote_count"], 0)
        self.assertNotIn("winner", out)

    def test_earliest_quote_wins_equal_buy_price(self):
        self.e.submit_quote(rfq_id="rfq-001", provider="0xLPA", price="2.10", now=1100)
        self.e.submit_quote(rfq_id="rfq-001", provider="0xLPB", price="2.10", now=1200)
        out = self.e.close_rfq(rfq_id="rfq-001", caller="0xBUYER", now=2001)
        self.assertEqual(out["winner"], "0xLPA")

    def test_invalid_amount_and_price_rejected(self):
        e = ShadowRFQEngine()
        with self.assertRaises(RFQError):
            e.create_rfq(rfq_id="bad", requester="0xA", base_asset="FXRP", quote_asset="USDT0",
                         amount="0", deadline=2000, requester_buys=True, now=1000)
        with self.assertRaises(RFQError):
            self.e.submit_quote(rfq_id="rfq-001", provider="0xLP1", price="NaN", now=1100)


if __name__ == "__main__":
    unittest.main()

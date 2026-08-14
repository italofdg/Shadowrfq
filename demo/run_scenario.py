from engine import ShadowRFQEngine

NOW = 1_800_000_000
engine = ShadowRFQEngine()
print("CREATE")
print(engine.create_rfq(rfq_id="FXRP-2026-0814", requester="0xBuyer", base_asset="FXRP", quote_asset="USDT0", amount="10000", deadline=NOW+60, requester_buys=True, now=NOW))
print("\nQUOTE #1")
print(engine.submit_quote(rfq_id="FXRP-2026-0814", provider="0xLPAlpha", price="2.154", now=NOW+10))
print("\nQUOTE #2")
print(engine.submit_quote(rfq_id="FXRP-2026-0814", provider="0xLPDelta", price="2.109", now=NOW+20))
print("\nPUBLIC BEFORE CLOSE")
print(engine.public_state("FXRP-2026-0814"))
print("\nCLOSE")
print(engine.close_rfq(rfq_id="FXRP-2026-0814", caller="0xBuyer", now=NOW+61))

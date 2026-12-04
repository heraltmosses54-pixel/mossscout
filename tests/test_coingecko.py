import json
import unittest

from mossscout import coingecko


class FakeResponse:
    def __init__(self, payload):
        self._body = json.dumps(payload).encode()

    def read(self):
        return self._body

    def __enter__(self):
        return self

    def __exit__(self, *args):
        return False


class TestClient(unittest.TestCase):
    def test_demo_header_and_base(self):
        seen = {}

        def opener(req, timeout=None):
            seen["url"] = req.full_url
            seen["headers"] = {k.lower(): v for k, v in req.header_items()}
            return FakeResponse({"data": {"attributes": {}}})

        client = coingecko.CoinGeckoClient(api_key="dummy-key-for-tests", plan="demo", opener=opener)
        client.token_data("Mint111")
        self.assertTrue(seen["url"].startswith("https://api.coingecko.com/api/v3/onchain/"))
        self.assertEqual(seen["headers"].get("x-cg-demo-api-key"), "dummy-key-for-tests")
        self.assertNotIn("dummy-key-for-tests", seen["url"])  # key never travels in the URL

    def test_pro_header_and_base(self):
        seen = {}

        def opener(req, timeout=None):
            seen["url"] = req.full_url
            seen["headers"] = {k.lower(): v for k, v in req.header_items()}
            return FakeResponse({})

        client = coingecko.CoinGeckoClient(api_key="dummy-key-for-tests", plan="pro", opener=opener)
        client.token_info("Mint111")
        self.assertTrue(seen["url"].startswith("https://pro-api.coingecko.com/"))
        self.assertEqual(seen["headers"].get("x-cg-pro-api-key"), "dummy-key-for-tests")

    def test_bad_plan_rejected(self):
        with self.assertRaises(ValueError):
            coingecko.CoinGeckoClient(api_key="x", plan="enterprise-plus")


class TestParsing(unittest.TestCase):
    def test_parse_token(self):
        payload = {"data": {"attributes": {
            "name": "Tok", "symbol": "TOK", "address": "Mint111", "decimals": 6,
            "price_usd": "0.5", "fdv_usd": "1000000", "market_cap_usd": None,
            "total_reserve_in_usd": "80000",
            "volume_usd": {"h24": "12345"},
            "price_change_percentage": {"h24": "-3.5"}}}}
        token = coingecko.parse_token(payload)
        self.assertEqual(token["price_usd"], 0.5)
        self.assertIsNone(token["market_cap_usd"])  # missing stays missing
        self.assertEqual(token["volume_24h_usd"], 12345.0)

    def test_parse_pools_sorted_by_reserve(self):
        payload = {"data": [
            {"attributes": {"name": "A/SOL", "reserve_in_usd": "10"},
             "relationships": {"dex": {"data": {"id": "orca"}}}},
            {"attributes": {"name": "A/USDC", "reserve_in_usd": "99"},
             "relationships": {"dex": {"data": {"id": "raydium"}}}}]}
        pools = coingecko.parse_pools(payload)
        self.assertEqual([p["dex"] for p in pools], ["raydium", "orca"])

    def test_parse_token_info_optional_fields(self):
        info = coingecko.parse_token_info({"data": {"attributes": {}}})
        self.assertIsNone(info["gt_score"])
        self.assertEqual(info["categories"], [])

    def test_resolve_ticker_picks_solana(self):
        payload = {"data": [
            {"relationships": {"network": {"data": {"id": "eth"}},
                               "base_token": {"data": {"id": "eth_0xabc"}}}},
            {"relationships": {"network": {"data": {"id": "solana"}},
                               "base_token": {"data": {"id": "solana_Mint111"}}}}]}

        class Stub:
            def search_pools(self, q):
                return payload

        self.assertEqual(coingecko.resolve_ticker(Stub(), "TOK"), "Mint111")


if __name__ == "__main__":
    unittest.main()

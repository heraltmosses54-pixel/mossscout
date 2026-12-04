import struct
import unittest

from mossscout import agent, risk, solana


def mint_bytes(mint_auth: bool, freeze_auth: bool, supply=1_000_000, decimals=6):
    raw = bytearray(82)
    struct.pack_into("<I", raw, 0, 1 if mint_auth else 0)
    struct.pack_into("<Q", raw, 36, supply)
    raw[44] = decimals
    raw[45] = 1
    struct.pack_into("<I", raw, 46, 1 if freeze_auth else 0)
    return bytes(raw)


class TestSolana(unittest.TestCase):
    def test_parse_mint_authorities(self):
        parsed = solana.parse_mint(mint_bytes(True, False))
        self.assertTrue(parsed["mint_authority_active"])
        self.assertFalse(parsed["freeze_authority_active"])
        self.assertEqual(parsed["supply_ui"], 1.0)

    def test_parse_mint_rejects_short(self):
        with self.assertRaises(solana.SolanaError):
            solana.parse_mint(b"\x00" * 10)

    def test_concentration(self):
        largest = [{"ui_amount": 30.0}, {"ui_amount": 20.0}, {"ui_amount": 10.0}]
        conc = solana.concentration(largest, 100.0)
        self.assertEqual(conc["top1_pct"], 30.0)
        self.assertEqual(conc["top10_pct"], 60.0)
        self.assertIsNone(solana.concentration(largest, None)["top10_pct"])

    def test_looks_like_address(self):
        self.assertTrue(agent.looks_like_address("EPjFWdd5AufqSSqeM2qN1xzybapC8G4wEGGkZwyTDt1v"))
        self.assertFalse(agent.looks_like_address("BONK"))
        self.assertFalse(agent.looks_like_address("not an address!"))


class TestRisk(unittest.TestCase):
    def test_thin_liquidity_and_mint_authority_are_high(self):
        token = {"total_reserve_usd": 5_000, "volume_24h_usd": 500,
                 "fdv_usd": 5_000_000, "price_change_24h_pct": 80}
        flags = risk.evaluate(token, [], {"top10_holder_pct": 70, "gt_score": 20},
                              {"mint_authority_active": True})
        codes = {f["code"] for f in flags}
        self.assertTrue({"thin_liquidity", "fdv_dwarfs_liquidity", "no_pools_found",
                         "holder_concentration", "mint_authority_active"} <= codes)
        self.assertEqual(risk.verdict(flags), "high")
        for flag in flags:  # every flag must name its source
            self.assertTrue(flag["source"])

    def test_clean_token_is_low(self):
        token = {"total_reserve_usd": 900_000, "volume_24h_usd": 200_000,
                 "fdv_usd": 5_000_000, "price_change_24h_pct": 3}
        flags = risk.evaluate(token, [{"name": "X/SOL"}],
                              {"top10_holder_pct": 25, "gt_score": 80},
                              {"mint_authority_active": False,
                               "freeze_authority_active": False})
        self.assertEqual(flags, [])
        self.assertEqual(risk.verdict(flags), "low")


if __name__ == "__main__":
    unittest.main()

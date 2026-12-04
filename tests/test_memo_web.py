import unittest

from mossscout import agent, memo, web


class TestMemo(unittest.TestCase):
    def setUp(self):
        self.report = agent.sample_report()

    def test_sample_banner_both_languages(self):
        self.assertIn("SAMPLE DATA", memo.render(self.report, "en"))
        self.assertIn("DATA CONTOH", memo.render(self.report, "id"))

    def test_every_figure_has_source_and_disclaimer(self):
        text = memo.render(self.report, "en")
        self.assertIn("CoinGecko", text)
        self.assertIn("Solana RPC", text)
        self.assertIn("not financial advice", text)
        self.assertIn("Data provided by CoinGecko", text)

    def test_indonesian_memo(self):
        text = memo.render(self.report, "id")
        self.assertIn("Putusan risiko", text)
        self.assertIn("bukan nasihat keuangan", text)

    def test_missing_data_printed_as_unknown(self):
        report = agent.sample_report()
        report["token"] = {**report["token"], "market_cap_usd": None}
        self.assertIn("unknown", memo.render(report, "en"))

    def test_bad_language_rejected(self):
        with self.assertRaises(ValueError):
            memo.render(self.report, "fr")


class TestWeb(unittest.TestCase):
    def test_page_escapes_query_and_aligns_panels(self):
        page = web.render_page('"><script>alert(1)</script>', "id", "<p>x</p>")
        self.assertNotIn("<script>alert(1)</script>", page)
        self.assertIn("Bahasa Indonesia", page)
        self.assertIn('class="panel"', page)


if __name__ == "__main__":
    unittest.main()

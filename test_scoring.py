import unittest
import datetime as dt

from scoring import legal_form_points, age_points, score


class TestLegalForm(unittest.TestCase):

    def test_ag_scores_highest(self):
        self.assertEqual(legal_form_points("Wuppermann AG"), 50)

    def test_plain_gmbh(self):
        self.assertEqual(legal_form_points("Muster GmbH"), 40)

    def test_gmbh_spelled_out_as_mbh(self):
        self.assertEqual(legal_form_points("Beispiel Verwaltungsgesellschaft mbH"), 40)

    def test_gmbh_co_kg_beats_plain_gmbh(self):
        self.assertGreater(
            legal_form_points("Mueller GmbH & Co. KG"),
            legal_form_points("Mueller GmbH"),
        )

    def test_ug_scores_low(self):
        self.assertEqual(legal_form_points("Beispiel UG (haftungsbeschraenkt)"), 5)

    def test_sole_trader_scores_zero(self):
        self.assertEqual(legal_form_points("Max Mustermann e.K."), 0)

    def test_sonntag_is_not_an_ag(self):
        self.assertEqual(legal_form_points("Sonntag Baustoffe GmbH"), 40)


class TestAge(unittest.TestCase):
    TODAY = dt.date(2026, 12, 8)

    def test_old_company(self):
        self.assertEqual(age_points("1960-01-01", self.TODAY), 30)

    def test_new_company(self):
        self.assertEqual(age_points("2025-01-01", self.TODAY), 0)

    def test_missing_date_scores_zero(self):
        self.assertEqual(age_points(None, self.TODAY), 0)


class TestTotal(unittest.TestCase):

    def test_best_possible_is_100(self):
        self.assertEqual(score("Beispiel Holding AG", "1900-01-01", dt.date(2026, 12, 8)), 100)


if __name__ == "__main__":
    unittest.main()
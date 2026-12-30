import unittest.mock
from pathlib import Path
from tempfile import TemporaryDirectory

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

import analysis as pv


class AntalyaTests(unittest.TestCase):
    def setUp(self):
        self.df = pv.load_monthly()

    def test_report_page_four(self):
        self.assertEqual(self.df.Energy_kWh.tolist(), [
            1485, 1621, 2472, 2969, 3601, 3866,
            3942, 3550, 3015, 2174, 1605, 1312])
        stats = pv.summarize(self.df)
        self.assertEqual(stats["total"], 31612)
        self.assertEqual(31613 - stats["total"], 1)
        self.assertAlmostEqual(stats["specific"], 1437, delta=0.5)
        self.assertEqual((stats["peak"], stats["low"]), ("July", "December"))

    def test_seasons(self):
        self.assertEqual(list(pv.seasonal_energy(self.df).values()),
                         [4418, 9042, 11358, 6794])

    def test_training_fit(self):
        mae, r2 = pv.baseline(self.df)
        self.assertEqual(round(mae), 856)
        self.assertEqual(round(r2, 3), 0.003)

    def test_missing_file(self):
        with TemporaryDirectory() as folder, self.assertRaises(FileNotFoundError):
            pv.load_monthly(Path(folder) / "missing.xlsx")

    def test_invalid_rows(self):
        raw = self.df.rename(columns={"Energy_kWh": "Energy (kWh)"}).astype(object)
        raw.loc[12, "Month"] = "TOTAL"
        cases = [raw.drop(columns="Month"), raw.drop(index=2)]
        for col, val in [("Month", "April"), ("Energy (kWh)", -1),
                         ("Energy (kWh)", None), ("Energy (kWh)", "bad")]:
            changed = raw.copy()
            changed.loc[0, col] = val
            cases.append(changed)
        for frame in cases:
            with unittest.mock.patch.object(pd, "read_excel", return_value=frame):
                with self.assertRaises(ValueError):
                    pv.load_monthly()

    def test_png(self):
        with TemporaryDirectory() as folder:
            path = Path(folder) / "plot.png"
            pv.dashboard(self.df, path)
            self.assertGreater(plt.imread(path).std(), 0)

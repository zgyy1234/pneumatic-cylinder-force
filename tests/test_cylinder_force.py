import os
import sys
import unittest

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from cylinder_force import calc, main


class TestCalc(unittest.TestCase):
    def test_known_value(self):
        # 缸径 63mm、0.5MPa：π/4 × 63² × 0.5 ≈ 1558.6 N
        r = calc(bore_mm=63, rod_mm=20, pressure_mpa=0.5)
        self.assertAlmostEqual(r["push_n"], 1558.6, delta=1.0)
        # 拉力：π/4 × (63² − 20²) × 0.5 ≈ 1401.5 N
        self.assertAlmostEqual(r["pull_n"], 1401.5, delta=1.0)
        # kgf 换算：1558.6 / 9.80665 ≈ 158.9 kgf
        self.assertAlmostEqual(r["push_kgf"], 158.9, delta=0.5)

    def test_pull_less_than_push(self):
        r = calc(bore_mm=50, rod_mm=16, pressure_mpa=0.6)
        self.assertLess(r["pull_n"], r["push_n"])
        # 不填杆径时拉力等于推力
        r0 = calc(bore_mm=50, pressure_mpa=0.6)
        self.assertAlmostEqual(r0["pull_n"], r0["push_n"])

    def test_efficiency_scales_output(self):
        full = calc(bore_mm=63, rod_mm=20, pressure_mpa=0.5)
        derated = calc(bore_mm=63, rod_mm=20, pressure_mpa=0.5, efficiency=0.85)
        self.assertAlmostEqual(derated["push_n"], full["push_n"] * 0.85)

    def test_invalid_params(self):
        with self.assertRaises(ValueError):
            calc(bore_mm=0, pressure_mpa=0.5)
        with self.assertRaises(ValueError):
            calc(bore_mm=-10, pressure_mpa=0.5)
        with self.assertRaises(ValueError):
            calc(bore_mm=63, rod_mm=63, pressure_mpa=0.5)
        with self.assertRaises(ValueError):
            calc(bore_mm=63, rod_mm=80, pressure_mpa=0.5)
        with self.assertRaises(ValueError):
            calc(bore_mm=63, pressure_mpa=0)
        with self.assertRaises(ValueError):
            calc(bore_mm=63, pressure_mpa=-0.5)
        with self.assertRaises(ValueError):
            calc(bore_mm=63, pressure_mpa=0.5, efficiency=1.5)

    def test_main_exit_codes(self):
        self.assertEqual(
            main(["--bore", "63", "--rod", "20", "--pressure", "0.5"]), 0
        )
        self.assertNotEqual(
            main(["--bore", "63", "--rod", "63", "--pressure", "0.5"]), 0
        )


if __name__ == "__main__":
    unittest.main()

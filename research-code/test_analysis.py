"""Analytical and input-validation checks for the demonstration utilities."""
import unittest
from math import exp, isclose
from diffusion import estimate as diffusion
from thermal_expansion import estimate as thermal
from prediction_errors import evaluate


class AnalysisTests(unittest.TestCase):
    def test_diffusion(self):
        self.assertTrue(isclose(diffusion([(0,0),(1,6),(2,12)],0,2)["D_m2_per_s"],1e-8))

    def test_thermal(self):
        rows = [(T,100*exp(-1e-4*(T-300))) for T in [300,350,400]]
        self.assertTrue(isclose(thermal(rows,300,400)["alpha_V_per_K"],-1e-4))

    def test_errors(self):
        energy = [dict(frame_id="a",n_atoms="1",ref_eV="-1",pred_eV="-0.99")]
        force = [dict(frame_id="a",atom_index="0",ref_fx="0",ref_fy="0",ref_fz="0",
                      pred_fx="0.1",pred_fy="-0.1",pred_fz="0")]
        r = evaluate(energy,force)
        self.assertTrue(isclose(r["energy_meV_per_atom"]["MAE"],10))
        self.assertTrue(isclose(r["force_eV_per_A"]["RMSE"],(0.02/3)**.5))

    def test_short_window(self):
        with self.assertRaises(ValueError):
            diffusion([(0,0),(1,1)],0,1)

    def test_duplicate_temperature(self):
        with self.assertRaises(ValueError):
            thermal([(300,100),(300,100),(400,100)],300,400)

    def test_missing_force(self):
        with self.assertRaises(ValueError):
            evaluate([dict(frame_id="a",n_atoms="1",ref_eV="0",pred_eV="1")],[])


if __name__ == "__main__":
    unittest.main()

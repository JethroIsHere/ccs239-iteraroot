"""Check Duke's Newton tangent data against the solver history."""

import unittest

from iteraroot.expressions import parse_expression
from iteraroot.newton_plot import make_newton_figure, tangent_step
from iteraroot.solvers import newton_raphson

SETTINGS = dict(x_tolerance=1e-6, residual_tolerance=1e-8, max_iterations=100)


class NewtonPlotTests(unittest.TestCase):
    def solve(self, source, x0):
        f = parse_expression(source)
        derivative = f.derivative()
        return f, derivative, newton_raphson(f, derivative, x0, **SETTINGS)

    def test_first_tangent_matches_hand_calculation(self):
        _, derivative, result = self.solve("x^3 + x - 1", 0.5)
        step = tangent_step(derivative, result, 0)
        self.assertEqual(step["x"], 0.5)
        self.assertAlmostEqual(step["fx"], -0.375)
        self.assertAlmostEqual(step["slope"], 1.75)
        self.assertAlmostEqual(step["next_x"], 0.7142857142857143)
        self.assertFalse(step["zero_derivative"])

    def test_final_estimate_has_no_next_update(self):
        _, derivative, result = self.solve("x^3 + x - 1", 0.5)
        step = tangent_step(derivative, result, result.iterations)
        self.assertIsNone(step["next_x"])
        self.assertFalse(step["zero_derivative"])

    def test_zero_derivative_step_is_flagged_without_an_update(self):
        _, derivative, result = self.solve("x^2 - 2", 0.0)
        step = tangent_step(derivative, result, 0)
        self.assertEqual(result.status, "zero_derivative")
        self.assertEqual(step["slope"], 0.0)
        self.assertIsNone(step["next_x"])
        self.assertTrue(step["zero_derivative"])

    def test_figure_labels_curve_tangent_and_next_estimate(self):
        f, derivative, result = self.solve("x^3 + x - 1", 0.5)
        figure = make_newton_figure(f, derivative, result, 0, -1.0, 2.0)
        names = [trace.name for trace in figure.data]
        self.assertIn("y = f(x)", names)
        self.assertIn("Tangent at x₀", names)
        self.assertIn("Next estimate x₁", names)


if __name__ == "__main__":
    unittest.main()

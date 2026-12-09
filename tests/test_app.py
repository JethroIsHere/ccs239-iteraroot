"""Exercise actual Streamlit form and result behavior without a browser."""

import json
from pathlib import Path
import unittest

from streamlit.testing.v1 import AppTest

APP = Path(__file__).resolve().parents[1] / "app.py"


def run_calculation(app):
    next(button for button in app.button if button.label == "Run calculation").click()
    return app.run()


class ApplicationTests(unittest.TestCase):
    def start(self):
        app = AppTest.from_file(str(APP), default_timeout=20).run()
        self.assertFalse(app.exception)
        return app

    def test_compare_mode_displays_two_converged_results_and_tables(self):
        app = run_calculation(self.start())
        self.assertFalse(app.exception)
        self.assertEqual(len(app.success), 2)
        self.assertEqual(len(app.dataframe), 2)
        self.assertTrue(all(result.converged for result in app.session_state["run"]["results"]))

    def test_newton_mode_does_not_require_a_valid_g(self):
        app = self.start()
        app.radio(key="method").set_value("Newton–Raphson")
        app.text_input(key="g_source").set_value("invalid")
        app = run_calculation(app)
        self.assertFalse(app.exception)
        self.assertEqual(len(app.success), 1)
        self.assertEqual(len(app.session_state["run"]["results"]), 1)

    def test_graphs_tab_shows_the_charts_for_each_method(self):
        shared = {"Function and final estimates", "Estimate at each iteration"}
        cobweb = {"Fixed Point Cobweb — Step 0"}
        tangent = {"Newton–Raphson Tangent — Step 0"}
        for method, expected in (
            ("Newton–Raphson", shared | tangent),
            ("Fixed Point Iteration", shared | cobweb),
            ("Compare both", shared | cobweb | tangent),
        ):
            with self.subTest(method=method):
                app = self.start()
                app.radio(key="method").set_value(method)
                app = run_calculation(app)
                self.assertFalse(app.exception)
                graphs = next(tab for tab in app.tabs if tab.label == "Graphs")
                charts = graphs.get("plotly_chart")
                titles = [json.loads(chart.proto.spec)["layout"]["title"]["text"] for chart in charts]
                self.assertCountEqual(titles, expected)
                self.assertEqual(len(app.get("plotly_chart")), len(charts))

    def test_cobweb_navigation_and_reset_on_new_calculation(self):
        app = self.start()
        app.number_input(key="max_iterations").set_value(1)
        app = run_calculation(app)
        previous = "fixed_point_cobweb_previous"
        forward = "fixed_point_cobweb_next"
        self.assertTrue(app.button(key=previous).disabled)
        self.assertFalse(app.button(key=forward).disabled)

        app.button(key=forward).click().run()
        self.assertFalse(app.button(key=previous).disabled)
        self.assertTrue(app.button(key=forward).disabled)
        self.assertTrue(any("1 of 1" in item.value for item in app.markdown))

        app.button(key=previous).click().run()
        self.assertTrue(app.button(key=previous).disabled)
        self.assertFalse(app.button(key=forward).disabled)

        app.button(key=forward).click().run()
        app = run_calculation(app)
        self.assertTrue(any("0 of 1" in item.value for item in app.markdown))
        self.assertTrue(app.button(key=previous).disabled)
        self.assertFalse(app.button(key=forward).disabled)

    def test_cobweb_with_an_exact_starting_root_has_no_steps(self):
        app = self.start()
        app.radio(key="method").set_value("Fixed Point Iteration")
        app.text_input(key="f_source").set_value("x - 1")
        app.text_input(key="g_source").set_value("(x + 1) / 2")
        app.number_input(key="x0").set_value(1.0)
        app = run_calculation(app)
        self.assertFalse(app.exception)
        self.assertTrue(any("0 of 0" in item.value for item in app.markdown))
        self.assertTrue(app.button(key="fixed_point_cobweb_previous").disabled)
        self.assertTrue(app.button(key="fixed_point_cobweb_next").disabled)

    def test_newton_tangent_navigation_and_reset_on_new_calculation(self):
        app = self.start()
        app.radio(key="method").set_value("Newton–Raphson")
        app.number_input(key="max_iterations").set_value(1)
        app = run_calculation(app)
        previous = "newton_tangent_previous"
        forward = "newton_tangent_next"
        self.assertTrue(app.button(key=previous).disabled)
        self.assertFalse(app.button(key=forward).disabled)
        self.assertTrue(any("0.7142857143" in item.value for item in app.markdown))

        app.button(key=forward).click().run()
        self.assertFalse(app.button(key=previous).disabled)
        self.assertTrue(app.button(key=forward).disabled)
        self.assertTrue(any("1 of 1" in item.value for item in app.markdown))

        app = run_calculation(app)
        self.assertTrue(any("0 of 1" in item.value for item in app.markdown))
        self.assertTrue(app.button(key=previous).disabled)
        self.assertFalse(app.button(key=forward).disabled)

    def test_newton_tangent_zero_derivative_has_no_next_step(self):
        app = self.start()
        app.radio(key="method").set_value("Newton–Raphson")
        app.text_input(key="f_source").set_value("x^2 - 2")
        app.number_input(key="x0").set_value(0.0)
        app = run_calculation(app)
        self.assertFalse(app.exception)
        self.assertTrue(app.button(key="newton_tangent_previous").disabled)
        self.assertTrue(app.button(key="newton_tangent_next").disabled)
        self.assertTrue(any("horizontal" in item.value for item in app.error))

    def test_invalid_new_input_clears_old_results(self):
        app = run_calculation(self.start())
        app.text_input(key="f_source").set_value("__import__('os')")
        app = run_calculation(app)
        self.assertFalse(app.exception)
        self.assertGreater(len(app.error), 0)
        self.assertNotIn("run", app.session_state)

    def test_load_example_and_show_newton_failure(self):
        app = self.start()
        app.selectbox(key="example_name").select("Newton zero derivative")
        next(button for button in app.button if button.label == "Load example").click()
        app.run()
        app = run_calculation(app)
        self.assertFalse(app.exception)
        results = app.session_state["run"]["results"]
        self.assertTrue(results[0].converged)
        self.assertEqual(results[1].status, "zero_derivative")

    def test_try_cubic_example_runs_compare_mode_with_expected_counts(self):
        app = self.start()
        app.button(key="try_cubic_example").click().run()
        self.assertFalse(app.exception)
        self.assertEqual(len(app.success), 2)
        self.assertEqual(len(app.dataframe), 2)
        results = app.session_state["run"]["results"]
        self.assertEqual(results[0].iterations, 39)
        self.assertEqual(results[1].iterations, 4)
        self.assertAlmostEqual(results[0].estimate, 0.6823278, places=6)
        self.assertAlmostEqual(results[1].estimate, 0.6823278, places=6)

    def test_try_cubic_example_resets_step_plots(self):
        app = self.start()
        app.button(key="try_cubic_example").click().run()
        app.button(key="fixed_point_cobweb_next").click().run()
        app.button(key="newton_tangent_next").click().run()
        self.assertTrue(any("1 of 39" in item.value for item in app.markdown))
        self.assertTrue(any("1 of 4" in item.value for item in app.markdown))

        app.button(key="try_cubic_example").click().run()
        self.assertTrue(any("0 of 39" in item.value for item in app.markdown))
        self.assertTrue(any("0 of 4" in item.value for item in app.markdown))
        
if __name__ == "__main__":
    unittest.main()

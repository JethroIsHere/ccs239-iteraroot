# Validation

Local validation first performed November 17, 2026, with updates recorded below. This record describes local checks, not a deployed service; remote results are in [GitHub Actions](https://github.com/JethroIsHere/ccs239-iteraroot/actions).

## Environment

| Component | Version |
| --- | --- |
| Python | 3.12.14 |
| Streamlit | 1.67.0 |
| SymPy | 1.14.0 |
| NumPy | 2.3.5 |
| pandas | 2.2.3 |
| Plotly | 6.9.0 |

Direct dependencies are pinned to these tested versions in `requirements.txt`. Transitive dependencies are resolved by pip.

## Automated checks

Command: `python -m unittest discover -s tests -v`

Result: **25 tests passed**, including four Streamlit AppTest scenarios. The application tests run the actual form submission and inspect resulting states and tables; they do not replace live visual review on the group's own devices.

The Streamlit server was also started in headless mode; its local health endpoint returned **HTTP 200, `ok`**, after which the smoke-test server was stopped. Python compilation and the staged Git whitespace check passed.

Coverage includes known roots, actual first updates, row-0 counting, exact initial roots, small nonzero derivatives, zero derivatives, cycles, incorrect iteration functions, small steps with a large residual, domain errors, non-finite values, iteration limits, parser restrictions, comparison results, example loading, and clearing stale results after invalid input.

## Numerical examples

Settings: absolute step tolerance `1e-6`, residual tolerance `1e-8`, maximum `100` iterations. Counts exclude row 0. The exact-zero floating-point stopping rule can end a run even when the final step is larger than the step tolerance.

| Function | g(x) | x0 | Method | Updates | Final estimate | Residual |
| --- | --- | --- | --- | --- | --- | --- |
| `x^3+x-1` | `1/(1+x^2)` | 0.5 | Fixed Point | 39 | 0.6823278075761247 | 8.9831e-9 |
| `x^3+x-1` | — | 0.5 | Newton–Raphson | 4 | 0.6823278038283471 | 7.8559e-13 |
| `x^2-2` | `(x+2)/(x+1)` | 1.0 | Fixed Point | 11 | 1.4142135642135643 | 5.2056e-9 |
| `x^2-2` | — | 1.0 | Newton–Raphson | 5 | 1.4142135623730951 | 4.4409e-16 |
| `cos(x)-x` | `cos(x)` | 0.5 | Fixed Point | 44 | 0.7390851272464174 | 9.9894e-9 |
| `cos(x)-x` | — | 0.5 | Newton–Raphson | 4 | 0.7390851332151607 | 0 in floating-point arithmetic |

## Failure demonstrations

- Newton applied to `x^2-2` from `x0=0` reports a zero derivative and performs zero updates.
- Newton applied to `x^3-2*x+2` from `x0=0` detects the cycle `0 → 1 → 0`.
- Fixed point with `f(x)=x-1`, `g(x)=0`, and `x0=2` stops as stagnated rather than falsely accepting the unrelated fixed point.
- A non-converging update reaches the iteration limit without labeling its last estimate as a root.
- The divergent built-in polynomial iteration eventually exceeds real finite numeric evaluation limits and reports failure.

## Update — December 9, 2026

Christine's Fixed Point cobweb plot was merged on December 7 and the graphs were restored in every solver mode on December 8. Duke's Newton–Raphson tangent plot was integrated into the Graphs tab on December 9, with tests covering the tangent data (first step from `x0 = 0.5`: point `(0.5, -0.375)`, slope `1.75`, next estimate `0.7142857142857143`), step navigation and reset, the zero-derivative case, and the chart set shown in each solver mode. The suite now runs **34 tests**, including nine Streamlit AppTest scenarios.

## Independent numerical verification (Jazylle) — December 9, 2026

Independent hand calculations for `f(x) = x^3 + x - 1` starting at `x₀ = 0.5` (with `g(x) = 1/(1 + x^2)` for Fixed Point Iteration, `f′(x) = 3x^2 + 1` for Newton–Raphson, step tolerance `1e-6`, residual tolerance `1e-8`, and maximum `100` iterations) match the application's iteration tables and interactive step-through plots to full displayed precision:

| Method | Update | Hand-calculated estimate | App estimate | Difference |
| --- | --- | --- | --- | --- |
| Fixed Point Iteration | 0 | `0.5` | `0.5` | `0` |
| Fixed Point Iteration | 1 | `0.8` | `0.8` | `0` |
| Fixed Point Iteration | 2 | `0.6097560975609756` | `0.6097560975609756` | `0` |
| Fixed Point Iteration | 3 | `0.7289679098005204` | `0.7289679098005204` | `0` |
| Fixed Point Iteration | 39 (final) | `0.6823278075761247` | `0.6823278075761247` | `0` |
| Newton–Raphson | 0 | `0.5` | `0.5` | `0` |
| Newton–Raphson | 1 | `0.7142857142857143` | `0.7142857142857143` | `0` |
| Newton–Raphson | 2 | `0.6831797235023042` | `0.6831797235023042` | `0` |
| Newton–Raphson | 3 | `0.6823278907908781` | `0.6823278907908781` | `0` |
| Newton–Raphson | 4 (final) | `0.6823278038283471` | `0.6823278038283471` | `0` |

### Plot and failure-mode verification

- **Interactive plots (`Graphs` tab):** Stepping through updates `0` to `3` in **Fixed Point Iteration — Cobweb Visualization** (`0.5` → `0.8` → `0.6097560976` → `0.7289679098`) and **Newton–Raphson — Tangent Visualization** (`0.5` → `0.7142857143` → `0.6831797235` → `0.6823278908`) matches the iteration table rows and exact update formulas.
- **Fixed point divergence (`f(x) = x^2 - 2`, `g(x) = x^2 + x - 2`, `x₀ = 1.5`):** Fixed Point Iteration shows **Stopped without convergence** and reports **Last valid estimate** (without claiming an approximate root) once the iteration exceeds finite real evaluation limits (`x₁ = 1.75`, `x₂ = 2.8125`, `x₃ = 8.72265625`, growing until float overflow).
- **Newton zero derivative (`f(x) = x^2 - 2`, `x₀ = 0.0`):** Newton–Raphson shows **Stopped without convergence**, displays **Last valid estimate** `0` with **Iterations** `0`, and renders a horizontal tangent (`y = -2`) in the tangent plot explaining that `f'(x) = 0` never crosses the x-axis.

## Pending review

The group still needs to confirm the instructor's preferred error convention, finish Kurt's interface redesign and Jazylle's independent numerical check, and review the interface on its presentation device.

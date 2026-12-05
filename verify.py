"""
verify.py - check the engine against known textbook cases.

    python verify.py

Every case is a number that can be checked by hand or against the literature.
The script prints PASS / FAIL per case and exits non-zero if anything fails.
"""

from __future__ import annotations

import math
import sys

import numpy as np
import sympy as sp

import core

CASES = []


def check(name: str, ok: bool, got, want):
    CASES.append((name, ok, got, want))


def close(a, b, tol=1e-9) -> bool:
    return abs(a - b) <= tol


def main() -> int:
    # 1. Newton-Raphson and Secant on x^2 - 2
    r = core.open_methods(core.parse_function("x^2-2"), 1.0, 2.0, 1e-10, 50)
    check("Newton x^2-2 -> sqrt(2)", close(r["newton"]["root"], math.sqrt(2), 1e-12),
          r["newton"]["root"], math.sqrt(2))
    check("Newton x^2-2 iterations <= 6", r["newton"]["iterations"] <= 6,
          r["newton"]["iterations"], "<= 6")
    check("Newton order ~ 2", close(r["newton"]["order"], 2.0, 0.05),
          r["newton"]["order"], "2")
    check("Secant x^2-2 -> sqrt(2)", close(r["secant"]["root"], math.sqrt(2), 1e-12),
          r["secant"]["root"], math.sqrt(2))
    check("Secant order ~ 1.618", close(r["secant"]["order"], 1.618, 0.15),
          r["secant"]["order"], "1.618")

    # 2. cos(x) - x  ->  0.7390851332
    r = core.open_methods(core.parse_function("cos(x)-x"), 0.0, 1.0, 1e-12, 50)
    check("cos(x)-x root", close(r["newton"]["root"], 0.7390851332151607, 1e-10),
          r["newton"]["root"], 0.7390851332151607)

    # 3. x^3 - 2x - 5  ->  2.0945514815
    r = core.open_methods(core.parse_function("x^3-2*x-5"), 2.0, 3.0, 1e-12, 50)
    check("x^3-2x-5 root", close(r["newton"]["root"], 2.0945514815423265, 1e-10),
          r["newton"]["root"], 2.0945514815423265)

    # 4. repeated root: both methods drop to order 1
    r = core.open_methods(core.parse_function("(x-1)^2"), 2.0, 3.0, 1e-10, 80)
    check("(x-1)^2 root = 1", close(r["newton"]["root"], 1.0, 1e-6),
          r["newton"]["root"], 1.0)
    check("(x-1)^2 order ~ 1 (repeated root)",
          close(r["newton"]["order"], 1.0, 0.05) and close(r["secant"]["order"], 1.0, 0.05),
          f"{r['newton']['order']:.3f} / {r['secant']['order']:.3f}", "1 / 1")

    # 5. automatic derivative is really the derivative
    for text, want in (("x^3-2*x-5", "3*x**2 - 2"), ("cos(x)-x", "-sin(x) - 1"),
                       ("exp(x)-3*x", "exp(x) - 3"), ("1/(1+x)", "-1/(x + 1)**2")):
        got = str(core.derivative(core.parse_function(text)))
        check(f"d/dx [{text}]", got.replace(" ", "") == want.replace(" ", ""), got, want)

    # 6. bisection on x^3-2x-5 in [2,3]
    b = core.bisection(core.make_function(core.parse_function("x^3-2*x-5")), 2, 3, 1e-6, 100)
    check("bisection root x^3-2x-5", close(b["root"], 2.0945514815423265, 1e-5),
          b["root"], 2.0945514815423265)
    check("bisection needs 20 halvings for 1e-6 on width 1", b["iterations"] == 20,
          b["iterations"], 20)

    # 7. interpolation of x^2 through (1,1),(2,4),(4,16) must give 9 at x=3
    ip = core.interpolate([1, 2, 4], [1, 4, 16], 3.0)
    check("Newton interpolation P(3) = 9", close(ip["newton_value"], 9.0, 1e-12),
          ip["newton_value"], 9.0)
    check("Lagrange interpolation P(3) = 9", close(ip["lagrange_value"], 9.0, 1e-12),
          ip["lagrange_value"], 9.0)
    check("both interpolations agree", close(ip["difference"], 0.0, 1e-12),
          ip["difference"], 0.0)

    # 8. integration: sin on [0, pi]
    I = core.integrate_numerically(core.parse_function("sin(x)"), 0, sp.pi, 10)
    check("integral of sin = 2 (exact)", close(I["exact"], 2.0, 1e-9), I["exact"], 2.0)
    check("Simpson closer than trapezoid",
          I["simpson"]["error"] < I["trapezoid"]["error"],
          f"{I['simpson']['error']:.3e} < {I['trapezoid']['error']:.3e}", True)
    I2 = core.integrate_numerically(core.parse_function("x^2"), 0, 1, 2)
    check("Simpson exact for x^2 with n=2", close(I2["simpson"]["value"], 1 / 3, 1e-12),
          I2["simpson"]["value"], 1 / 3)
    I3 = core.integrate_numerically(core.parse_function("1/(1+x)"), 0, 1, 10)
    check("Simpson 1/(1+x) on [0,1] ~ ln 2",
          close(I3["simpson"]["value"], math.log(2), 1e-4),
          I3["simpson"]["value"], math.log(2))

    # 9. linear systems
    A = [[4, -1, 0], [-1, 4, -1], [0, -1, 3]]
    bb = [15, 10, 10]
    ls = core.solve_linear(A, bb, 1e-10, 200)
    check("Jacobi solution [5,5,5]",
          np.allclose(ls["jacobi"]["x"], [5, 5, 5], atol=1e-6), ls["jacobi"]["x"], "[5 5 5]")
    check("Gauss-Seidel solution [5,5,5]",
          np.allclose(ls["gauss_seidel"]["x"], [5, 5, 5], atol=1e-6),
          ls["gauss_seidel"]["x"], "[5 5 5]")
    check("Gauss-Seidel needs fewer iterations",
          ls["gauss_seidel"]["iterations"] < ls["jacobi"]["iterations"],
          f"{ls['gauss_seidel']['iterations']} < {ls['jacobi']['iterations']}", True)
    check("matrix is diagonally dominant", ls["dominant"], ls["dominant"], True)

    # 10. LU
    lu = core.lu_decompose(A, bb)
    check("LU solution [5,5,5]", np.allclose(lu["x"], [5, 5, 5], atol=1e-9),
          lu["x"], "[5 5 5]")
    check("LU residual ~ 0", lu["residual"] < 1e-12, lu["residual"], 0.0)
    check("LU determinant = 41", close(lu["det"], 41.0, 1e-9), lu["det"], 41.0)
    check("L is unit lower triangular",
          np.allclose(np.triu(lu["L"], 1), 0) and np.allclose(np.diag(lu["L"]), 1),
          "unit lower", "unit lower")
    check("P A = L U", np.allclose(lu["P"] @ np.array(A, float), lu["L"] @ lu["U"]),
          "equal", "equal")

    # 11. curve fitting on exponential data
    xs = [1, 2, 3, 4, 5]
    ys = [2.1, 4.3, 7.9, 16.2, 31.5]
    f = core.fit_curves(xs, ys)
    check("exponential beats linear on exponential data",
          f["exponential"]["r2"] > f["linear"]["r2"],
          f"{f['exponential']['r2']:.5f} > {f['linear']['r2']:.5f}", True)
    check("exponential R^2 > 0.99", f["exponential"]["r2"] > 0.99,
          f["exponential"]["r2"], "> 0.99")
    check("exponential fit recovers a ~ 1.08",
          close(f["exponential"]["params"]["a"], 1.0808, 0.01),
          f["exponential"]["params"]["a"], 1.0808)

    # ---- report
    width = max(len(c[0]) for c in CASES)
    failures = 0
    print(f"{'case'.ljust(width)}  result   got / expected")
    print("-" * (width + 42))
    for name, ok, got, want in CASES:
        if not ok:
            failures += 1
        print(f"{name.ljust(width)}  {'PASS' if ok else 'FAIL':<7}  {got}  /  {want}")
    print("-" * (width + 42))
    print(f"{len(CASES) - failures}/{len(CASES)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())

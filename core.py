"""
core.py - the numerical engine behind NEXUS MATH-3.

Every routine here is pure Python + sympy/numpy, takes the user's own input and
returns plain dictionaries so the GUI, the CSV export and the PDF report can all
use the same numbers.  Nothing is hardcoded: no example functions, no example
matrices, no sample data.
"""

from __future__ import annotations

import math
import re
import time
from typing import Callable, Sequence

import numpy as np
import sympy as sp

X = sp.Symbol("x")

_SYMPY_LOCALS = {
    "x": X,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "asin": sp.asin,
    "acos": sp.acos,
    "atan": sp.atan,
    "sinh": sp.sinh,
    "cosh": sp.cosh,
    "tanh": sp.tanh,
    "exp": sp.exp,
    "log": sp.log,
    "ln": sp.log,
    "sqrt": sp.sqrt,
    "abs": sp.Abs,
    "pi": sp.pi,
    "e": sp.E,
    "E": sp.E,
}


class InputError(ValueError):
    """Raised for anything the user typed that we cannot use."""


# ---------------------------------------------------------------------------
# expression handling
# ---------------------------------------------------------------------------
def parse_function(text: str) -> sp.Expr:
    """Turn 'x^3 - 2*x - 5' into a sympy expression in x."""
    raw = (text or "").strip()
    if not raw:
        raise InputError("empty")
    s = raw.replace("^", "**").replace("−", "-").replace("×", "*")
    s = s.replace("÷", "/")
    # light implicit-multiplication fix: 2x -> 2*x, 3sin(x) -> 3*sin(x), x( -> x*(
    s = re.sub(r"(?<=\d)\s*(?=[a-zA-Z(])", "*", s)
    s = re.sub(r"(?<=[x)])\s*(?=\()", "*", s)
    try:
        expr = sp.sympify(s, locals=_SYMPY_LOCALS)
    except Exception as exc:  # sympify raises many types
        raise InputError(f"cannot read the expression: {exc}") from exc
    if not isinstance(expr, sp.Basic):
        raise InputError("not a mathematical expression")
    extra = expr.free_symbols - {X}
    if extra:
        names = ", ".join(sorted(str(s) for s in extra))
        raise InputError(f"unknown symbol(s): {names}")
    if expr.free_symbols == set():
        expr = sp.sympify(expr)
    return sp.simplify(expr)


def make_function(expr: sp.Expr) -> Callable[[float], float]:
    """Fast float evaluation of a sympy expression, nan on domain errors."""
    f = sp.lambdify(X, expr, modules=["math"])

    def _f(v: float) -> float:
        try:
            out = f(v)
        except Exception:
            return float("nan")
        try:
            out = float(out)
        except (TypeError, ValueError):
            return float("nan")
        return out

    return _f


def derivative(expr: sp.Expr) -> sp.Expr:
    return sp.simplify(sp.diff(expr, X))


def _timed(fn: Callable, repeats: int = 200) -> tuple[float, float]:
    """Return (result, microseconds per call) - the fastest of a few runs."""
    t0 = time.perf_counter()
    out = fn()
    single = (time.perf_counter() - t0) * 1e6
    if repeats:
        t0 = time.perf_counter()
        for _ in range(repeats):
            fn()
        per_call = (time.perf_counter() - t0) * 1e6 / repeats
    else:
        per_call = single
    return out, per_call


def parse_number(text: str, name: str) -> float:
    raw = (text or "").strip().replace("−", "-")
    if not raw:
        raise InputError(f"{name} must be a number")
    try:
        val = float(raw)
    except ValueError:
        try:
            val = float(sp.N(sp.sympify(raw, locals=_SYMPY_LOCALS)))
        except Exception as exc:
            raise InputError(f"{name} must be a number") from exc
    if not math.isfinite(val):
        raise InputError(f"{name} must be a number")
    return val


def parse_number_list(text: str, name: str) -> list[float]:
    raw = (text or "").replace(";", ",").replace("\n", ",")
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    if not parts:
        raise InputError(f"{name} must be a number")
    return [parse_number(p, name) for p in parts]


def _fmt(v: float, digits: int = 10) -> str:
    if v is None:
        return ""
    if isinstance(v, (int, np.integer)):
        return str(int(v))
    if math.isnan(v):
        return "nan"
    if math.isinf(v):
        return "inf" if v > 0 else "-inf"
    return f"{v:.{digits}g}"


# ---------------------------------------------------------------------------
# 1. interpolation - Newton divided differences vs Lagrange
# ---------------------------------------------------------------------------
def newton_divided_difference(xs: Sequence[float], ys: Sequence[float]):
    n = len(xs)
    table = [[0.0] * n for _ in range(n)]
    for i in range(n):
        table[i][0] = float(ys[i])
    for j in range(1, n):
        for i in range(n - j):
            table[i][j] = (table[i + 1][j - 1] - table[i][j - 1]) / (xs[i + j] - xs[i])
    coeffs = [table[0][j] for j in range(n)]

    def evaluate(xq: float) -> float:
        total = coeffs[-1]
        for k in range(n - 2, -1, -1):
            total = total * (xq - xs[k]) + coeffs[k]
        return total

    return coeffs, table, evaluate


def lagrange(xs: Sequence[float], ys: Sequence[float]):
    n = len(xs)

    def evaluate(xq: float) -> float:
        total = 0.0
        for i in range(n):
            term = float(ys[i])
            for j in range(n):
                if i != j:
                    term *= (xq - xs[j]) / (xs[i] - xs[j])
            total += term
        return total

    def terms(xq: float):
        out = []
        for i in range(n):
            basis = 1.0
            for j in range(n):
                if i != j:
                    basis *= (xq - xs[j]) / (xs[i] - xs[j])
            out.append((xs[i], ys[i], basis, float(ys[i]) * basis))
        return out

    return evaluate, terms


def interpolate(xs: Sequence[float], ys: Sequence[float], xq: float) -> dict:
    if len(xs) != len(ys):
        raise InputError("x and y must have the same number of points")
    if len(xs) < 2:
        raise InputError("at least two points are needed")
    if len(set(xs)) != len(xs):
        raise InputError("duplicate x values")
    order = sorted(range(len(xs)), key=lambda i: xs[i])
    xs = [float(xs[i]) for i in order]
    ys = [float(ys[i]) for i in order]

    coeffs, table, newton_eval = newton_divided_difference(xs, ys)
    lag_eval, lag_terms = lagrange(xs, ys)

    newton_value, newton_us = _timed(lambda: newton_eval(xq), repeats=500)
    lagrange_value, lagrange_us = _timed(lambda: lag_eval(xq), repeats=500)

    # a dense sampling of both curves for the plot
    lo, hi = min(xs + [xq]), max(xs + [xq])
    pad = (hi - lo) * 0.12 or 1.0
    grid = np.linspace(lo - pad, hi + pad, 400)
    newton_curve = np.array([newton_eval(float(g)) for g in grid])
    lagrange_curve = np.array([lag_eval(float(g)) for g in grid])
    max_diff = float(np.max(np.abs(newton_curve - lagrange_curve))) if len(grid) else 0.0

    return {
        "xs": xs,
        "ys": ys,
        "xq": xq,
        "coeffs": coeffs,
        "table": table,
        "newton_value": newton_value,
        "newton_us": newton_us,
        "lagrange_value": lagrange_value,
        "lagrange_us": lagrange_us,
        "lagrange_terms": lag_terms(xq),
        "grid": grid,
        "newton_curve": newton_curve,
        "lagrange_curve": lagrange_curve,
        "max_curve_diff": max_diff,
        "difference": abs(newton_value - lagrange_value),
        "degree": len(xs) - 1,
    }


# ---------------------------------------------------------------------------
# 2. bisection
# ---------------------------------------------------------------------------
def bisection(f: Callable[[float], float], xl: float, xu: float, tol: float,
              max_iter: int) -> dict:
    if xu <= xl:
        raise InputError("xu must be greater than xl")
    if tol <= 0:
        raise InputError("tolerance must be positive")
    fl, fu = f(xl), f(xu)
    if not (math.isfinite(fl) and math.isfinite(fu)):
        raise InputError("f(x) is undefined at one end of the interval")
    if fl == 0:
        return _bisection_root(xl, 0, [])
    if fu == 0:
        return _bisection_root(xu, 0, [])
    if fl * fu > 0:
        raise InputError("no sign change")

    rows = []
    a, b = xl, xu
    fa = fl
    c_old = None
    root = None
    converged = False
    for i in range(1, max_iter + 1):
        c = 0.5 * (a + b)
        fc = f(c)
        err = abs(b - a) / 2.0
        ea = abs(c - c_old) / abs(c) * 100 if c_old not in (None, 0) else None
        rows.append({
            "i": i, "a": a, "b": b, "c": c, "fc": fc,
            "err": err, "ea": ea, "fa": fa,
        })
        c_old = c
        if fc == 0 or err <= tol:
            root = c
            converged = True
            break
        if fa * fc < 0:
            b = c
        else:
            a, fa = c, fc
    if root is None:
        root = rows[-1]["c"]
    return _bisection_root(root, len(rows), rows, converged, f)


def _bisection_root(root, iterations, rows, converged=False, f=None) -> dict:
    return {
        "root": root,
        "iterations": iterations,
        "rows": rows,
        "converged": converged,
        "f_root": f(root) if f else None,
    }


# ---------------------------------------------------------------------------
# 3. open methods - Newton-Raphson vs Secant
# ---------------------------------------------------------------------------
def newton_raphson(f: Callable[[float], float], df: Callable[[float], float],
                   x0: float, tol: float, max_iter: int) -> dict:
    rows = []
    x = float(x0)
    converged = False
    for i in range(1, max_iter + 1):
        fx = f(x)
        dfx = df(x)
        if not math.isfinite(fx) or not math.isfinite(dfx):
            raise InputError("f(x) or f'(x) is undefined at x0")
        if dfx == 0:
            raise InputError("f'(x) = 0 - Newton-Raphson stops")
        x_new = x - fx / dfx
        ea = abs(x_new - x) / abs(x_new) * 100 if x_new != 0 else abs(x_new - x) * 100
        rows.append({"i": i, "x": x, "fx": fx, "dfx": dfx, "x_new": x_new,
                     "ea": ea, "step": fx / dfx})
        x = x_new
        if ea < tol:
            converged = True
            break
    return {"rows": rows, "root": x, "converged": converged,
            "iterations": len(rows)}


def secant(f: Callable[[float], float], x0: float, x1: float, tol: float,
           max_iter: int) -> dict:
    rows = []
    x_prev, x_cur = float(x0), float(x1)
    if x_prev == x_cur:
        raise InputError("x0 and x1 must differ")
    converged = False
    for i in range(1, max_iter + 1):
        f_prev, f_cur = f(x_prev), f(x_cur)
        if not (math.isfinite(f_prev) and math.isfinite(f_cur)):
            raise InputError("f(x) is undefined at one of the starting points")
        denom = f_cur - f_prev
        if denom == 0:
            raise InputError("f(x1) = f(x0) - the secant line is horizontal")
        x_new = x_cur - f_cur * (x_cur - x_prev) / denom
        ea = abs(x_new - x_cur) / abs(x_new) * 100 if x_new != 0 else abs(x_new - x_cur) * 100
        rows.append({"i": i, "x0": x_prev, "x1": x_cur, "fx0": f_prev, "fx1": f_cur,
                     "x_new": x_new, "ea": ea})
        x_prev, x_cur = x_cur, x_new
        if ea < tol:
            converged = True
            break
    return {"rows": rows, "root": x_cur, "converged": converged,
            "iterations": len(rows)}


def convergence_order(errors: Sequence[float]) -> float | None:
    """Estimate p from |e_{k+1}| ~ C|e_k|^p using the last usable triple.

    Errors below ~1e-13 are floating-point noise, not convergence: they would
    give a meaningless p, so they are dropped first.
    """
    e = [x for x in errors if x is not None and x > 1e-13 and math.isfinite(x)]
    if len(e) < 3:
        return None
    e1, e2, e3 = e[-3], e[-2], e[-1]
    try:
        p = math.log(e3 / e2) / math.log(e2 / e1)
    except (ValueError, ZeroDivisionError):
        return None
    return p if math.isfinite(p) else None


def open_methods(expr: sp.Expr, x0: float, x1: float, tol: float,
                 max_iter: int) -> dict:
    f = make_function(expr)
    dexpr = derivative(expr)
    df = make_function(dexpr)

    t0 = time.perf_counter()
    newton = newton_raphson(f, df, x0, tol, max_iter)
    newton_ms = (time.perf_counter() - t0) * 1000

    t0 = time.perf_counter()
    sec = secant(f, x0, x1, tol, max_iter)
    secant_ms = (time.perf_counter() - t0) * 1000

    newton["ms"] = newton_ms
    sec["ms"] = secant_ms

    # true error against a high-precision root, when sympy can find one
    true_root = None
    try:
        roots = sp.nroots(expr)
        real = [complex(r).real for r in roots if abs(complex(r).imag) < 1e-12]
        if real:
            true_root = min(real, key=lambda r: abs(r - newton["root"]))
    except Exception:
        true_root = None

    for res in (newton, sec):
        res["true_error"] = (abs(res["root"] - true_root) if true_root is not None else None)
        errs = [r["ea"] / 100.0 for r in res["rows"]]
        res["errors"] = errs
        res["order"] = convergence_order(errs)

    return {
        "expr": expr,
        "dexpr": dexpr,
        "f": f,
        "df": df,
        "newton": newton,
        "secant": sec,
        "true_root": true_root,
        "x0": x0,
        "x1": x1,
        "tol": tol,
        "max_iter": max_iter,
    }


# ---------------------------------------------------------------------------
# 4. numerical integration
# ---------------------------------------------------------------------------
def _panel_rows_trapezoid(f, a, b, n):
    h = (b - a) / n
    rows = []
    total = 0.0
    for i in range(n):
        x0 = a + i * h
        x1 = x0 + h
        f0, f1 = f(x0), f(x1)
        area = 0.5 * (f0 + f1) * h
        total += area
        rows.append({"i": i + 1, "x0": x0, "x1": x1, "f0": f0, "f1": f1,
                     "area": area, "total": total})
    return rows, total, h


def _panel_rows_simpson(f, a, b, n):
    h = (b - a) / n
    rows = []
    total = 0.0
    for i in range(0, n, 2):
        x0 = a + i * h
        x1 = x0 + h
        x2 = x0 + 2 * h
        f0, f1, f2 = f(x0), f(x1), f(x2)
        area = (h / 3.0) * (f0 + 4 * f1 + f2)
        total += area
        rows.append({"i": i // 2 + 1, "x0": x0, "x1": x1, "x2": x2,
                     "f0": f0, "f1": f1, "f2": f2, "area": area, "total": total})
    return rows, total, h


def integrate_numerically(expr: sp.Expr, a: float, b: float, n: int) -> dict:
    a = float(a)
    b = float(b)
    if b <= a:
        raise InputError("b must be greater than a")
    if n < 2:
        raise InputError("n must be at least 2")
    if n % 2 != 0:
        raise InputError("Simpson 1/3 needs an even n")
    f = make_function(expr)
    trap_rows, trap_total, h = _panel_rows_trapezoid(f, a, b, n)
    simp_rows, simp_total, _ = _panel_rows_simpson(f, a, b, n)

    exact = None
    exact_error = None
    try:
        val = sp.integrate(expr, (X, sp.Float(a), sp.Float(b)))
        if val.is_number and val.is_real:
            exact = float(sp.N(val, 20))
    except Exception:
        exact = None
    if exact is not None:
        exact_error = abs(simp_total - exact)

    grid = np.linspace(a, b, 400)
    ys = np.array([f(float(g)) for g in grid])
    return {
        "expr": expr,
        "f": f,
        "a": a,
        "b": b,
        "n": n,
        "h": h,
        "trapezoid": {"rows": trap_rows, "value": trap_total,
                      "error": abs(trap_total - exact) if exact is not None else None},
        "simpson": {"rows": simp_rows, "value": simp_total,
                    "error": abs(simp_total - exact) if exact is not None else None},
        "exact": exact,
        "grid": grid,
        "ys": ys,
    }


# ---------------------------------------------------------------------------
# 5. linear systems - Jacobi vs Gauss-Seidel
# ---------------------------------------------------------------------------
def _check_square(A: np.ndarray, b: np.ndarray):
    if A.ndim != 2 or A.shape[0] != A.shape[1]:
        raise InputError("A must be square")
    if A.shape[0] != len(b):
        raise InputError("b must have one entry per row of A")
    if np.any(~np.isfinite(A)) or np.any(~np.isfinite(b)):
        raise InputError("A and b must be numbers")


def diagonal_dominance(A: np.ndarray) -> bool:
    diag = np.abs(np.diag(A))
    off = np.sum(np.abs(A), axis=1) - diag
    return bool(np.all(diag >= off))


def jacobi(A: np.ndarray, b: np.ndarray, tol: float, max_iter: int,
           x0: np.ndarray | None = None) -> dict:
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)
    _check_square(A, b)
    if np.any(np.diag(A) == 0):
        raise InputError("a diagonal entry of A is zero")
    n = len(b)
    x = np.zeros(n) if x0 is None else np.array(x0, dtype=float)
    rows = []
    converged = False
    for k in range(1, max_iter + 1):
        x_new = np.zeros(n)
        for i in range(n):
            s = b[i] - sum(A[i][j] * x[j] for j in range(n) if j != i)
            x_new[i] = s / A[i][i]
        err = float(np.max(np.abs(x_new - x)))
        rows.append({"i": k, "x": x_new.copy(), "err": err})
        x = x_new
        if err < tol:
            converged = True
            break
    return {"rows": rows, "x": x, "iterations": len(rows),
            "converged": converged, "final_error": rows[-1]["err"] if rows else None}


def gauss_seidel(A: np.ndarray, b: np.ndarray, tol: float, max_iter: int,
                 x0: np.ndarray | None = None) -> dict:
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)
    _check_square(A, b)
    if np.any(np.diag(A) == 0):
        raise InputError("a diagonal entry of A is zero")
    n = len(b)
    x = np.zeros(n) if x0 is None else np.array(x0, dtype=float)
    rows = []
    converged = False
    for k in range(1, max_iter + 1):
        x_old = x.copy()
        for i in range(n):
            s = b[i] - sum(A[i][j] * x[j] for j in range(n) if j != i)
            x[i] = s / A[i][i]
        err = float(np.max(np.abs(x - x_old)))
        rows.append({"i": k, "x": x.copy(), "err": err})
        if err < tol:
            converged = True
            break
    return {"rows": rows, "x": x, "iterations": len(rows),
            "converged": converged, "final_error": rows[-1]["err"] if rows else None}


def solve_linear(A, b, tol, max_iter) -> dict:
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)
    _check_square(A, b)
    if tol <= 0:
        raise InputError("tolerance must be positive")
    t0 = time.perf_counter()
    jac = jacobi(A, b, tol, max_iter)
    jac_ms = (time.perf_counter() - t0) * 1000
    t0 = time.perf_counter()
    gs = gauss_seidel(A, b, tol, max_iter)
    gs_ms = (time.perf_counter() - t0) * 1000
    jac["ms"] = jac_ms
    gs["ms"] = gs_ms
    for res in (jac, gs):
        res["residual"] = float(np.max(np.abs(A @ res["x"] - b)))
    exact = None
    if abs(np.linalg.det(A)) > 1e-14:
        exact = np.linalg.solve(A, b)
    return {
        "A": A, "b": b, "jacobi": jac, "gauss_seidel": gs,
        "dominant": diagonal_dominance(A), "exact": exact,
        "n": len(b), "tol": tol, "max_iter": max_iter,
    }


# ---------------------------------------------------------------------------
# 6. LU decomposition
# ---------------------------------------------------------------------------
def lu_decompose(A, b) -> dict:
    A = np.asarray(A, dtype=float)
    b = np.asarray(b, dtype=float)
    _check_square(A, b)
    n = A.shape[0]
    U = A.copy()
    L = np.eye(n)
    P = np.eye(n)
    steps = []
    swaps = 0
    for k in range(n - 1):
        piv = int(np.argmax(np.abs(U[k:, k]))) + k
        if abs(U[piv, k]) < 1e-14:
            raise InputError("A is singular")
        if piv != k:
            U[[k, piv], :] = U[[piv, k], :]
            P[[k, piv], :] = P[[piv, k], :]
            if k > 0:
                L[[k, piv], :k] = L[[piv, k], :k]
            swaps += 1
            steps.append({"kind": "swap", "k": k + 1, "pivot": piv + 1,
                          "matrix": U.copy()})
        for i in range(k + 1, n):
            m = U[i, k] / U[k, k]
            L[i, k] = m
            U[i, k:] = U[i, k:] - m * U[k, k:]
            steps.append({"kind": "eliminate", "k": k + 1, "row": i + 1,
                          "multiplier": m, "matrix": U.copy()})

    # forward substitution L y = P b, then back substitution U x = y
    pb = P @ b
    y = np.zeros(n)
    for i in range(n):
        y[i] = pb[i] - sum(L[i, j] * y[j] for j in range(i))
    xsol = np.zeros(n)
    for i in range(n - 1, -1, -1):
        if abs(U[i, i]) < 1e-14:
            raise InputError("A is singular")
        xsol[i] = (y[i] - sum(U[i, j] * xsol[j] for j in range(i + 1, n))) / U[i, i]

    return {
        "A": A, "b": b, "L": L, "U": U, "P": P,
        "y": y, "x": xsol, "steps": steps, "swaps": swaps,
        "residual": float(np.max(np.abs(A @ xsol - b))) if n else 0.0,
        "det": float(np.prod(np.diag(U)) * (-1) ** swaps),
        "n": n,
    }


# ---------------------------------------------------------------------------
# 7. curve fitting
# ---------------------------------------------------------------------------
def fit_linear(xs, ys) -> dict:
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    if len(xs) < 2:
        raise InputError("at least two points are needed")
    if len(set(xs.tolist())) != len(xs):
        raise InputError("duplicate x values")
    a1, a0 = np.polyfit(xs, ys, 1)
    pred = a0 + a1 * xs
    return _fit_summary("linear", xs, ys, pred,
                        {"a0": float(a0), "a1": float(a1)})


def fit_exponential(xs, ys) -> dict:
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    if len(xs) < 2:
        raise InputError("at least two points are needed")
    if np.any(ys <= 0):
        raise InputError("exponential fit needs y > 0 for every point")
    b, ln_a = np.polyfit(xs, np.log(ys), 1)
    a = math.exp(ln_a)
    pred = a * np.exp(b * xs)
    return _fit_summary("exponential", xs, ys, pred,
                        {"a": float(a), "b": float(b)})


def _fit_summary(kind, xs, ys, pred, params) -> dict:
    ss_res = float(np.sum((ys - pred) ** 2))
    ss_tot = float(np.sum((ys - np.mean(ys)) ** 2))
    r2 = 1.0 - ss_res / ss_tot if ss_tot > 0 else 1.0
    n = len(xs)
    rmse = math.sqrt(ss_res / n)
    max_err = float(np.max(np.abs(ys - pred)))
    return {
        "kind": kind, "params": params, "r2": r2, "sse": ss_res,
        "rmse": rmse, "max_error": max_err, "pred": pred,
        "residuals": ys - pred,
    }


def fit_curves(xs, ys) -> dict:
    xs = np.asarray(xs, dtype=float)
    ys = np.asarray(ys, dtype=float)
    linear = fit_linear(xs, ys)
    expo = None
    expo_error = None
    try:
        expo = fit_exponential(xs, ys)
    except InputError as exc:
        expo_error = str(exc)
    lo, hi = float(min(xs)), float(max(xs))
    pad = (hi - lo) * 0.1 or 1.0
    grid = np.linspace(lo - pad, hi + pad, 300)
    linear_curve = linear["params"]["a0"] + linear["params"]["a1"] * grid
    expo_curve = None
    if expo is not None:
        expo_curve = expo["params"]["a"] * np.exp(expo["params"]["b"] * grid)
    best = "linear"
    if expo is not None and expo["r2"] > linear["r2"]:
        best = "exponential"
    return {
        "xs": xs, "ys": ys, "linear": linear, "exponential": expo,
        "exponential_error": expo_error, "grid": grid,
        "linear_curve": linear_curve, "expo_curve": expo_curve, "best": best,
    }


# ---------------------------------------------------------------------------
# matrix text parsing (shared by modules 5 and 6)
# ---------------------------------------------------------------------------
def parse_matrix(text: str, name: str = "A") -> np.ndarray:
    raw = (text or "").strip()
    if not raw:
        raise InputError(name)
    rows = [r for r in re.split(r"[;\n]+", raw) if r.strip()]
    parsed = []
    for r in rows:
        vals = [p for p in re.split(r"[,\s]+", r.strip()) if p]
        parsed.append([parse_number(v, name) for v in vals])
    width = len(parsed[0])
    if any(len(r) != width for r in parsed):
        raise InputError("every row must have the same number of entries")
    return np.array(parsed, dtype=float)

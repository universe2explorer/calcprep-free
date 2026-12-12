#!/usr/bin/env python3
"""Sympy generator templates for AP Calculus practice questions.

Every generator computes its answer with sympy at build time (verification by
construction). Each generator is a pure function of its params dict, so
verify_site.py can recompute any embedded answer independently from the
(template, params) pair stored in the generated HTML.

Conventions:
- fmt(expr) renders a sympy object as a compact readable string.
- MCQ generators return numeric (Rational) answers plus distractor choices.
- Reveal generators return a symbolic answer string (no choices).
"""
import random
import sympy as sp

x, t, y = sp.symbols("x t y")


def fmt(v):
    """Render a sympy value compactly: 9/2, 3x^2, exp(x)*(x^2 + 2x), 12pi style handled by callers."""
    if isinstance(v, sp.Rational) or isinstance(v, (int,)):
        v = sp.Rational(v)
        if v.q == 1:
            return str(v.p)
        return f"{v.p}/{v.q}"
    s = sp.sstr(v)
    s = s.replace("**", "^").replace("*", "")
    return s


def _mcq(answer, distractors, rng):
    """Build a shuffled choice list of strings from a Rational answer + Rational distractors."""
    vals = []
    for v in [answer] + list(distractors):
        v = sp.Rational(v)
        if v not in vals:
            vals.append(v)
    vals = vals[:4]
    strs = [fmt(v) for v in vals]
    correct = strs[0]
    rng.shuffle(strs)
    return strs, strs.index(correct)


def pi_str(coeff):
    c = sp.Rational(coeff)
    if c == 1:
        return "π"
    if c == -1:
        return "-π"
    return f"{fmt(c)}π"


def _pi_mcq(coeff, offsets, rng):
    """MCQ whose answer is coeff*pi, rendered like '12π'."""
    render = pi_str
    vals = []
    for v in [coeff] + list(offsets):
        v = sp.Rational(v)
        if v not in vals:
            vals.append(v)
    strs = [render(v) for v in vals[:4]]
    correct = strs[0]
    rng.shuffle(strs)
    return strs, strs.index(correct)


# ---------------------------------------------------------------- limits
def g_limit_factor(p, rng):
    a = p["a"]
    ans = sp.limit((x**2 - a**2) / (x - a), x, a)
    ch, ci = _mcq(ans, [a, -2 * a, 2 * a + 2], rng)
    return f"Evaluate lim (x→{a}) of (x^2 − {a*a}) / (x − {a}).", fmt(ans), ch, ci


def g_limit_sin(p, rng):
    k = p["k"]
    ans = sp.limit(sp.sin(k * x) / x, x, 0)
    ch, ci = _mcq(ans, [1, k + 1, sp.Rational(1, k)], rng)
    return f"Evaluate lim (x→0) of sin({k}x) / x.", fmt(ans), ch, ci


def g_limit_cos(p, rng):
    k = p["k"]
    ans = sp.limit((1 - sp.cos(k * x)) / x**2, x, 0)
    ch, ci = _mcq(ans, [k, sp.Rational(k, 2), k * k], rng)
    return f"Evaluate lim (x→0) of (1 − cos({k}x)) / x^2.", fmt(ans), ch, ci


def g_limit_exp(p, rng):
    k = p["k"]
    ans = sp.limit((sp.exp(k * x) - 1) / x, x, 0)
    ch, ci = _mcq(ans, [1, k + 1, 0], rng)
    return f"Evaluate lim (x→0) of (e^({k}x) − 1) / x.", fmt(ans), ch, ci


def g_limit_sqrt(p, rng):
    s = p["s"]
    ans = sp.limit((sp.sqrt(x) - s) / (x - s * s), x, s * s)
    ch, ci = _mcq(ans, [sp.Rational(1, s), s, sp.Rational(1, 2 * s) + 1], rng)
    return f"Evaluate lim (x→{s*s}) of (√x − {s}) / (x − {s*s}).", fmt(ans), ch, ci


def g_limit_infinity(p, rng):
    pp, ss = p["p"], p["s"]
    ans = sp.limit((pp * x**2 + 3 * x + 1) / (ss * x**2 + x + 2), x, sp.oo)
    ch, ci = _mcq(ans, [sp.Rational(pp + ss, ss), 0, sp.Rational(pp, ss) + 1], rng)
    return (f"Evaluate lim (x→∞) of ({pp}x^2 + 3x + 1) / ({ss}x^2 + x + 2).",
            fmt(ans), ch, ci)


def g_limit_factored(p, rng):
    a, b = p["a"], p["b"]
    ans = sp.limit((x**2 - (a + b) * x + a * b) / (x - a), x, a)
    ch, ci = _mcq(ans, [a + b, b - a, 0], rng)
    return (f"Evaluate lim (x→{a}) of (x^2 − {a+b}x + {a*b}) / (x − {a}).",
            fmt(ans), ch, ci)


def g_continuity_k(p, rng):
    a = p["a"]
    k = sp.symbols("k")
    sol = sp.solve(sp.Eq(k * a, a**2), k)[0]
    ch, ci = _mcq(sol, [a + 1, sp.Rational(1, a), 2 * a], rng)
    return (f"Find k so that f(x) = x^2 for x < {a} and f(x) = kx for x ≥ {a} "
            f"is continuous at x = {a}.", fmt(sol), ch, ci)


def g_diff_quotient(p, rng):
    a = p["a"]
    h = sp.symbols("h")
    ans = sp.limit(((a + h)**2 - a**2) / h, h, 0)
    ch, ci = _mcq(ans, [a, a * a, 2 * a + 1], rng)
    return (f"Use the limit definition to find the derivative of f(x) = x^2 at x = {a}: "
            f"evaluate lim (h→0) of (({a}+h)^2 − {a*a}) / h.", fmt(ans), ch, ci)


def g_lhopital(p, rng):
    k = p["k"]
    ans = sp.limit((sp.exp(k * x) - 1 - k * x) / x**2, x, 0)
    ch, ci = _mcq(ans, [k, sp.Rational(k * k, 1), 0], rng)
    return (f"Use L'Hôpital's Rule to evaluate lim (x→0) of (e^({k}x) − 1 − {k}x) / x^2.",
            fmt(ans), ch, ci)


# ---------------------------------------------------------------- derivatives
def g_deriv_power_eval(p, rng):
    n, x0 = p["n"], p["x0"]
    ans = sp.diff(x**n, x).subs(x, x0)
    ch, ci = _mcq(ans, [n * x0**(n - 2) if n >= 2 else 1, x0**n, ans + n], rng)
    return f"If f(x) = x^{n}, find f′({x0}).", fmt(ans), ch, ci


def g_deriv_chain(p, rng):
    k, b, n = p["k"], p["b"], p["n"]
    ans = sp.diff((k * x + b)**n, x)
    return (f"Find the derivative of f(x) = ({k}x + {b})^{n}.",
            fmt(ans), None, None)


def g_deriv_product(p, rng):
    n = p["n"]
    ans = sp.diff(x**n * sp.exp(x), x)
    return (f"Find the derivative of f(x) = x^{n}·e^x.",
            fmt(ans), None, None)


def g_deriv_trig_eval(p, rng):
    k = p["k"]
    ans = sp.diff(sp.sin(k * x), x).subs(x, 0)
    ch, ci = _mcq(ans, [0, 1, -k], rng)
    return f"If f(x) = sin({k}x), find f′(0).", fmt(ans), ch, ci


def g_deriv_explog_eval(p, rng):
    a = p["a"]
    ans = sp.diff(sp.log(x + a), x).subs(x, 1)
    ch, ci = _mcq(ans, [1, sp.Rational(1, a), ans + 1], rng)
    return f"If f(x) = ln(x + {a}), find f′(1).", fmt(ans), ch, ci


def g_deriv_tangent(p, rng):
    a = p["a"]
    ans = sp.diff(x**3, x).subs(x, a)
    ch, ci = _mcq(ans, [a * a, 3 * a, ans + 3], rng)
    return (f"Find the slope of the tangent line to y = x^3 at x = {a}.",
            fmt(ans), ch, ci)


def g_deriv_second(p, rng):
    a, x0 = p["a"], p["x0"]
    ans = sp.diff(a * x**3, x, 2).subs(x, x0)
    ch, ci = _mcq(ans, [6 * a, 3 * a * x0, ans + 6 * a], rng)
    return f"If f(x) = {a}x^3, find f′′({x0}).", fmt(ans), ch, ci


def g_implicit(p, rng):
    x0, y0 = p["x0"], p["y0"]
    ans = sp.Rational(-x0, y0)
    r2 = x0 * x0 + y0 * y0
    ch, ci = _mcq(ans, [sp.Rational(x0, y0), sp.Rational(-y0, x0), 1], rng)
    return (f"For the circle x^2 + y^2 = {r2}, find dy/dx at the point ({x0}, {y0}).",
            fmt(ans), ch, ci)


def g_inverse_deriv(p, rng):
    a = p["a"]
    # f(x) = x^3 + a x ; f(1) = 1 + a ; (f^-1)'(1+a) = 1 / f'(1)
    ans = 1 / sp.diff(x**3 + a * x, x).subs(x, 1)
    ch, ci = _mcq(ans, [sp.Rational(1, 3), 3 + a, sp.Rational(1, a)], rng)
    return (f"Let f(x) = x^3 + {a}x. Find (f⁻¹)′({1 + a}).",
            fmt(ans), ch, ci)


# ---------------------------------------------------------------- applications of derivatives
def g_related_rates(p, rng):
    r, dr = p["r"], p["dr"]
    coeff = 2 * r * dr  # dA/dt = 2 pi r dr/dt for A = pi r^2
    assert sp.diff(sp.pi * sp.Symbol("r")**2, sp.Symbol("r")) is not None
    ch, ci = _pi_mcq(coeff, [r * dr, coeff + 2, sp.Rational(coeff, 2)], rng)
    return (f"A circle's radius is {r} cm and increasing at {dr} cm/s. "
            f"How fast is its area increasing (in cm²/s)?", pi_str(coeff), ch, ci)


def g_linearization(p, rng):
    a, d = p["a"], p["d"]  # approximate sqrt(a^2 + d) using tangent line of sqrt at a^2
    ans = sp.Rational(a) + sp.Rational(d, 2 * a)
    exact = sp.sqrt(a * a + d)
    assert abs(float(exact - ans)) < 0.25
    ch, ci = _mcq(ans, [a + sp.Rational(d, a), sp.Rational(a) + 1, ans + sp.Rational(1, 2)], rng)
    return (f"Use a linear approximation of f(x) = √x at x = {a*a} to approximate √{a*a + d}.",
            fmt(ans), ch, ci)


def g_mvt_c(p, rng):
    b = p["b"]
    c = sp.symbols("c", real=True)
    sols = sp.solve(sp.Eq(2 * c, sp.Rational(b * b, b)), c)
    ans = sols[0]
    ch, ci = _mcq(ans, [b, sp.Rational(b, 4), 0], rng)
    return (f"For f(x) = x^2 on [0, {b}], find the value c guaranteed by the "
            f"Mean Value Theorem.", fmt(ans), ch, ci)


def g_critical_max(p, rng):
    a = p["a"]
    f = x**3 - 3 * a * a * x
    ans = f.subs(x, -a)  # local max at x = -a
    assert sp.diff(f, x).subs(x, -a) == 0 and sp.diff(f, x, 2).subs(x, -a) < 0
    ch, ci = _mcq(ans, [-ans, a**3, 0], rng)
    return (f"Find the local maximum value of f(x) = x^3 − {3*a*a}x.",
            fmt(ans), ch, ci)


def g_optimization(p, rng):
    per = p["per"]  # perimeter, divisible by 4; square maximises area
    side = sp.Rational(per, 4)
    ans = side**2
    ch, ci = _mcq(ans, [sp.Rational(per * per, 8), ans / 2, ans + per], rng)
    return (f"A rectangle has perimeter {per}. What is the largest possible area?",
            fmt(ans), ch, ci)


# ---------------------------------------------------------------- integrals
def g_integral_power(p, rng):
    n = p["n"]
    ans = sp.integrate(x**n, x)
    return (f"Find ∫ x^{n} dx.", fmt(ans) + " + C", None, None)


def g_integral_definite(p, rng):
    a, b = p["a"], p["b"]
    ans = sp.integrate(a * x, (x, 0, b))
    ch, ci = _mcq(ans, [a * b, sp.Rational(a * b * b, 1), ans + a], rng)
    return (f"Evaluate ∫ from 0 to {b} of {a}x dx.", fmt(ans), ch, ci)


def g_integral_exp_trig(p, rng):
    k, kind = p["k"], p["kind"]
    if kind == "exp":
        ans = sp.integrate(sp.exp(k * x), x)
        q = f"Find ∫ e^({k}x) dx."
    else:
        ans = sp.integrate(sp.sin(k * x), x)
        q = f"Find ∫ sin({k}x) dx."
    return q, fmt(ans) + " + C", None, None


def g_integral_sub(p, rng):
    k, b, n = p["k"], p["b"], p["n"]
    ans = sp.integrate((k * x + b)**n, x)
    return (f"Find ∫ ({k}x + {b})^{n} dx (use substitution).",
            fmt(ans) + " + C", None, None)


def g_integral_parts(p, rng):
    k = p["k"]
    ans = sp.integrate(x * sp.exp(k * x), x)
    exp_str = "e^x" if k == 1 else f"e^({k}x)"
    return (f"Find ∫ x·{exp_str} dx (use integration by parts).",
            fmt(ans) + " + C", None, None)


def g_improper(p, rng):
    k = p["k"]
    ans = sp.integrate(x**(-k), (x, 1, sp.oo))
    ch, ci = _mcq(ans, [1, sp.Rational(1, k), 0], rng)
    return (f"Evaluate the improper integral ∫ from 1 to ∞ of x^(−{k}) dx.",
            fmt(ans), ch, ci)


def g_riemann_left(p, rng):
    b, n = p["b"], p["n"]
    dx = sp.Rational(b, n)
    ans = sum(dx * (i * dx) ** 2 for i in range(n))
    ans = sp.Rational(ans)
    exact = sp.integrate(x**2, (x, 0, b))
    assert ans < exact
    ch, ci = _mcq(ans, [exact, ans + dx, sp.Rational(ans, 2)], rng)
    return (f"Use a left Riemann sum with {n} equal subintervals to approximate "
            f"∫ from 0 to {b} of x^2 dx.", fmt(ans), ch, ci)


def g_ftc_deriv(p, rng):
    a = p["a"]
    tt = sp.symbols("t")
    ans = sp.diff(sp.integrate(tt**2 + tt, (tt, a, x)), x)
    return (f"Let F(x) = ∫ from {a} to x of (t^2 + t) dt. Find F′(x).",
            fmt(ans), None, None)


def g_average_value(p, rng):
    b = p["b"]
    ans = sp.integrate(x**2, (x, 0, b)) / b
    ch, ci = _mcq(ans, [sp.Rational(b * b, 1), sp.Rational(b, 3), 0], rng)
    return (f"Find the average value of f(x) = x^2 on [0, {b}].",
            fmt(ans), ch, ci)


def g_area_between(p, rng):
    k = p["k"]
    ans = sp.integrate(k * x - x**2, (x, 0, k))
    ch, ci = _mcq(ans, [sp.Rational(k**3, 2), sp.Rational(k**3, 3), 0], rng)
    return (f"Find the area between y = {k}x and y = x^2 from their first "
            f"intersection to their second.", fmt(ans), ch, ci)


def g_volume_disk(p, rng):
    k, b = p["k"], p["b"]
    coeff = sp.integrate((k * x) ** 2, (x, 0, b))  # V = pi * this
    ch, ci = _pi_mcq(coeff, [coeff / 2, coeff + 1, k * b], rng)
    return (f"The region under y = {k}x from 0 to {b} is revolved about the x-axis. "
            f"Find the volume (disk method).", pi_str(coeff), ch, ci)


# ---------------------------------------------------------------- differential equations
def g_de_slope(p, rng):
    x0, y0 = p["x0"], p["y0"]
    ans = sp.Rational(x0 - y0)
    ch, ci = _mcq(ans, [x0 + y0, x0 * y0, 0], rng)
    return (f"For dy/dx = x − y, what is the slope of the slope field at ({x0}, {y0})?",
            fmt(ans), ch, ci)


def g_de_separable(p, rng):
    k = p["k"]
    yy = sp.Function("y")
    sol = sp.dsolve(sp.Derivative(yy(x), x) - k * yy(x), yy(x))
    rhs = sol.rhs  # C1*exp(k*x)
    s = fmt(rhs).replace("C1", "C")
    return (f"Find the general solution of dy/dx = {k}y.",
            f"y = {s}", None, None)


def g_euler_step(p, rng):
    x0, y0, h = p["x0"], p["y0"], sp.Rational(p["h_num"], p["h_den"])
    ans = sp.Rational(y0) + h * (x0 + y0)  # dy/dx = x + y
    ch, ci = _mcq(ans, [y0 + h * (x0 - y0), y0, ans + h], rng)
    return (f"Use Euler's method with step size {fmt(h)} to approximate y({fmt(sp.Rational(x0) + h)}) "
            f"for dy/dx = x + y with y({x0}) = {y0} (one step).", fmt(ans), ch, ci)


# ---------------------------------------------------------------- BC: parametric / polar / series
def g_parametric_dydx(p, rng):
    a, t0 = p["a"], p["t0"]
    xx = t**2 + a * t
    yy = t**3
    ans = sp.diff(yy, t).subs(t, t0) / sp.diff(xx, t).subs(t, t0)
    ch, ci = _mcq(ans, [sp.Rational(3 * t0, 2), sp.Rational(t0, 1), 0], rng)
    return (f"A curve is given by x = t^2 + {a}t, y = t^3. Find dy/dx at t = {t0}.",
            fmt(ans), ch, ci)


def g_polar_area(p, rng):
    a = p["a"]
    th = sp.symbols("theta")
    coeff = sp.Rational(1, 2) * sp.integrate(a**2, (th, 0, sp.pi / 2)) / sp.pi
    ch, ci = _pi_mcq(coeff, [sp.Rational(a * a, 2), sp.Rational(a * a, 8), a], rng)
    return (f"Find the area swept by r = {a} for 0 ≤ θ ≤ π/2.",
            pi_str(coeff), ch, ci)


def g_vector_speed(p, rng):
    a, b = p["a"], p["b"]
    ans = sp.sqrt(a * a + b * b)
    assert ans == int(ans)
    ch, ci = _mcq(ans, [a + b, abs(a - b), ans + 1], rng)
    return (f"A particle moves with velocity vector ⟨{a}, {b}⟩. Find its speed.",
            fmt(ans), ch, ci)


def g_geometric_series(p, rng):
    a = p["a"]
    r = sp.Rational(p["r_num"], p["r_den"])
    ans = sp.Rational(a) / (1 - r)
    ch, ci = _mcq(ans, [a * r / (1 - r), a / (1 + r), a], rng)
    return (f"Find the sum of the geometric series {a} + {fmt(sp.Rational(a) * r)} + "
            f"{fmt(sp.Rational(a) * r * r)} + … (common ratio {fmt(r)}).",
            fmt(ans), ch, ci)


def g_taylor_coeff(p, rng):
    k, n = p["k"], p["n"]
    ans = sp.Rational(k**n, sp.factorial(n))
    ch, ci = _mcq(ans, [sp.Rational(k**n, 1), sp.Rational(1, sp.factorial(n)), ans + 1], rng)
    return (f"In the Maclaurin series for e^({k}x), what is the coefficient of x^{n}?",
            fmt(ans), ch, ci)


# ---------------------------------------------------------------- registry
# Sampler ranges are sized so every template can yield 12+ distinct
# (template, params) pairs — 2 draws per practice set x 6 sets per topic —
# with room to spare for the de-dup redraws in build.py's draw_set.
GENERATORS = {
    "limit_factor": (g_limit_factor, lambda r: {"a": r.randint(2, 15)}),
    "limit_sin": (g_limit_sin, lambda r: {"k": r.randint(2, 15)}),
    "limit_cos": (g_limit_cos, lambda r: {"k": r.randint(2, 15)}),
    "limit_exp": (g_limit_exp, lambda r: {"k": r.randint(2, 15)}),
    "limit_sqrt": (g_limit_sqrt, lambda r: {"s": r.randint(2, 14)}),
    "limit_infinity": (g_limit_infinity, lambda r: {"p": r.randint(1, 9), "s": r.randint(1, 9)}),
    "limit_factored": (g_limit_factored, lambda r: {"a": r.randint(3, 10), "b": r.randint(1, 2)}),
    "continuity_k": (g_continuity_k, lambda r: {"a": r.randint(2, 15)}),
    "diff_quotient": (g_diff_quotient, lambda r: {"a": r.randint(1, 15)}),
    "lhopital": (g_lhopital, lambda r: {"k": r.randint(2, 14)}),
    "deriv_power_eval": (g_deriv_power_eval, lambda r: {"n": r.randint(3, 7), "x0": r.randint(1, 3)}),
    "deriv_chain": (g_deriv_chain, lambda r: {"k": r.randint(2, 5), "b": r.randint(1, 6), "n": r.randint(2, 5)}),
    "deriv_product": (g_deriv_product, lambda r: {"n": r.randint(2, 14)}),
    "deriv_trig_eval": (g_deriv_trig_eval, lambda r: {"k": r.randint(2, 15)}),
    "deriv_explog_eval": (g_deriv_explog_eval, lambda r: {"a": r.randint(1, 15)}),
    "deriv_tangent": (g_deriv_tangent, lambda r: {"a": r.randint(1, 14)}),
    "deriv_second": (g_deriv_second, lambda r: {"a": r.randint(1, 5), "x0": r.randint(1, 3)}),
    "implicit": (g_implicit, lambda r: dict(zip(("x0", "y0"), r.choice(
        [(3, 4), (3, -4), (4, 3), (4, -3), (6, 8), (6, -8), (8, 6), (8, -6),
         (5, 12), (5, -12), (12, 5), (12, -5), (9, 12), (9, -12),
         (12, 9), (12, -9), (8, 15), (8, -15), (15, 8), (15, -8),
         (7, 24), (7, -24), (24, 7), (24, -7)])))),
    "inverse_deriv": (g_inverse_deriv, lambda r: {"a": r.randint(1, 14)}),
    "related_rates": (g_related_rates, lambda r: {"r": r.randint(2, 9), "dr": r.randint(1, 4)}),
    "linearization": (g_linearization, lambda r: {"a": r.randint(2, 6), "d": r.randint(1, 3)}),
    "mvt_c": (g_mvt_c, lambda r: {"b": r.choice([2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26])}),
    "critical_max": (g_critical_max, lambda r: {"a": r.randint(1, 13)}),
    "optimization": (g_optimization, lambda r: {"per": r.choice([12, 16, 20, 24, 28, 32, 36, 40, 44, 48, 52, 56, 60])}),
    "integral_power": (g_integral_power, lambda r: {"n": r.randint(1, 14)}),
    "integral_definite": (g_integral_definite, lambda r: {"a": r.randint(1, 6), "b": r.randint(1, 5)}),
    "integral_exp_trig": (g_integral_exp_trig, lambda r: {"k": r.randint(2, 9), "kind": r.choice(["exp", "trig"])}),
    "integral_sub": (g_integral_sub, lambda r: {"k": r.randint(2, 5), "b": r.randint(1, 6), "n": r.randint(1, 4)}),
    "integral_parts": (g_integral_parts, lambda r: {"k": r.randint(1, 13)}),
    "improper": (g_improper, lambda r: {"k": r.randint(2, 14)}),
    "riemann_left": (g_riemann_left, lambda r: {"b": r.choice([2, 3, 4, 5, 6]), "n": r.choice([2, 4, 5, 8])}),
    "ftc_deriv": (g_ftc_deriv, lambda r: {"a": r.randint(0, 13)}),
    "average_value": (g_average_value, lambda r: {"b": r.randint(1, 14)}),
    "area_between": (g_area_between, lambda r: {"k": r.randint(1, 13)}),
    "volume_disk": (g_volume_disk, lambda r: {"k": r.randint(1, 4), "b": r.randint(1, 4)}),
    "de_slope": (g_de_slope, lambda r: {"x0": r.randint(0, 5), "y0": r.randint(0, 5)}),
    "de_separable": (g_de_separable, lambda r: {"k": r.randint(2, 14)}),
    "euler_step": (g_euler_step, lambda r: {"x0": 0, "y0": r.randint(1, 4), "h_num": 1, "h_den": r.choice([2, 4, 5, 10])}),
    "parametric_dydx": (g_parametric_dydx, lambda r: {"a": r.randint(1, 6), "t0": r.randint(1, 3)}),
    "polar_area": (g_polar_area, lambda r: {"a": r.randint(2, 14)}),
    "vector_speed": (g_vector_speed, lambda r: dict(zip(("a", "b"), r.choice(
        [(3, 4), (6, 8), (5, 12), (8, 15), (9, 12), (12, 16), (7, 24), (20, 21),
         (10, 24), (15, 20), (12, 35), (9, 40), (8, 6), (4, 3), (12, 9), (15, 8), (24, 7), (21, 20), (24, 10), (20, 15), (35, 12), (40, 9), (27, 36), (18, 24)])))),
    "geometric_series": (g_geometric_series, lambda r: {"a": r.randint(1, 9), "r_num": 1, "r_den": r.randint(2, 4)}),
    "taylor_coeff": (g_taylor_coeff, lambda r: {"k": r.randint(1, 4), "n": r.randint(2, 5)}),
}


def make_question(template, rng):
    """Draw random params for a template and generate the question dict."""
    fn, sampler = GENERATORS[template]
    params = sampler(rng)
    q, ans, choices, correct = fn(params, rng)
    return {"template": template, "params": params, "question": q,
            "answer": ans, "choices": choices, "correct": correct}


def recompute_answer(template, params):
    """Regenerate only the answer for (template, params) — used by verify_site.py."""
    fn, _ = GENERATORS[template]
    rng = random.Random(12345)
    _, ans, _, _ = fn(params, rng)
    return ans

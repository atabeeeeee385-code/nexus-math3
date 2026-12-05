# NEXUS MATH-3

Offline desktop studio for Numerical Analysis (Math 3): seven topics in one PyQt6 app with Arabic/English UI, animated plots, iteration tables and CSV export.

Course project for Math 3 (Numerical Analysis), Faculty of Computers and Information, Menoufia National University.

## Screenshots

![Module menu, English UI](shots/14_module_menu_en.png)

![Open Methods module, Plot tab, English UI](shots/15_m3_en.png)

![Open Methods module, Comparison tab, English UI](shots/17_m3_en_comparison.png)

![Numerical Integration module, animation midway, Arabic UI](shots/13_m4_animation_midway.png)

![Linear Systems module, Plot tab, Arabic UI](shots/07_m5_linear_systems_plot.png)

## What it does

- Seven independent modules, one for each topic of the course.
- Every module takes your own input (a function, an interval, points, a matrix). There are no preset examples stored in the code.
- Each module has a plot, an iterations table and a comparison tab. The Open Methods module also has a Steps tab.
- The **ANIMATE** button replays the solution step by step on the plot.
- The whole interface switches between Arabic and English, from the language button or with `Ctrl+L`. All UI text is in `i18n.py`.
- Plot titles, axes and legends are in English in both languages, because matplotlib does not shape Arabic text correctly.
- Everything runs on your machine. No internet and no server.
- Each module exports its results to CSV.
- A splash screen and an About page.

## Modules

| # | Topic | Methods | What the module shows |
|---|-------|---------|-----------------------|
| 1 | Interpolation | Newton Divided Difference vs Lagrange | Editable table of points, the interpolated value at the x you ask for, and both methods compared by value and time in microseconds |
| 2 | Bisection | Bisection | Interval halving step by step. Checks that f(xl)·f(xu) < 0 first. Error is half the interval width |
| 3 | Open Methods | Newton-Raphson vs Secant | Error decay on a log scale, tangent and secant on the curve, f′(x) computed with SymPy, order of convergence, and a Steps tab with each substitution |
| 4 | Numerical Integration | Trapezoidal vs Simpson 1/3 | Shaded area while the panels are added, and the exact value from SymPy for comparison. Simpson needs an even n |
| 5 | Linear Systems | Jacobi vs Gauss-Seidel | Convergence on a log scale, each unknown converging, and whether the matrix is diagonally dominant |
| 6 | LU Decomposition | Doolittle LU with partial pivoting (PA = LU) | L and U, forward then backward substitution for x, and a check of A·x − b |
| 7 | Curve Fitting | Linear vs Exponential (y = a·e^(bx)) | Both fits with R². The exponential fit is done with logarithms and needs every y > 0 |

## Requirements

- Python 3
- PyQt6, NumPy, Matplotlib, SymPy (listed in `requirements.txt`)

## How to run

```bash
pip install -r requirements.txt
python app.py
```

On Windows, use `py` instead of `python` if `python` is not found.

Keyboard shortcuts: `Ctrl+Enter` solves the current module, `Ctrl+L` switches language, `Ctrl+H` opens the home menu, `Ctrl+1` to `Ctrl+7` open a module.

## Verification

```bash
python verify.py
```

`verify.py` checks the engine in `core.py` against 34 known cases and prints PASS or FAIL for each. Some of them:

- Newton-Raphson and Secant on x² − 2 give √2, with convergence order close to 2 and 1.618.
- cos(x) − x gives 0.7390851332 and x³ − 2x − 5 gives 2.0945514815.
- (x − 1)² gives order 1 for both methods (repeated root).
- The 3×3 system [[4,−1,0],[−1,4,−1],[0,−1,3]]x = [15,10,10] gives x = [5,5,5].
- An exponential curve fit on exponential data gets R² above 0.99, higher than the straight line.

`audit_i18n.py` builds the window offscreen and looks for text from the other language leaking into the UI in both languages. `shoot.py` regenerates the screenshots without a display.

## Project structure

```
nexus_math3/
├── app.py              main window: splash, side menu, module pages, About
├── config.py           team, university, course and supervisor names
├── core.py             all algorithms, no GUI
├── base.py             shared module layout: inputs, tabs, ANIMATE, CSV export
├── widgets.py          shared widgets: plot canvas, tables, point editor, number cards
├── theme.py            dark theme
├── i18n.py             Arabic and English texts
├── verify.py           known-case checks
├── audit_i18n.py       language leak audit
├── shoot.py            screenshot generator
├── requirements.txt
├── modules/
│   ├── __init__.py
│   ├── m1_interpolation.py
│   ├── m2_bisection.py
│   ├── m3_open_methods.py
│   ├── m4_integration.py
│   ├── m5_linear_systems.py
│   ├── m6_lu.py
│   └── m7_curve_fitting.py
└── shots/              screenshots
```

## CSV export

Each module has an **EXPORT CSV** button. The file starts with the program name, the module name and the date, followed by every table of that module (iterations, comparison, summary). It is written as UTF-8 with BOM, so Excel opens Arabic text correctly.

## Notes and limits

- Accuracy depends on the number of iterations and on the function you enter.
- Bisection needs a sign change on the interval, f(xl)·f(xu) < 0.
- Newton-Raphson struggles when the derivative is near zero.
- A repeated root drops the convergence order to 1.
- Simpson 1/3 needs an even number of intervals n.
- The exponential fit needs all y values to be positive.

## Team

- Abdallah Mahmoud El-Sayed Mahmoud Badawy (team lead)

## Supervisors

- Eng. Farida Magdy Azab (م. فريدة مجدي عزب)
- Eng. Mohamed Mahmoud (م. محمد محمود)

## AI assistance

This project was built with the help of an AI assistant.

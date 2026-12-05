"""
i18n.py - Arabic / English strings for NEXUS MATH-3.

Every visible piece of text lives here, so the language switch can re-translate
a live window without rebuilding it.
"""

from __future__ import annotations

STRINGS: dict[str, dict[str, str]] = {
    # ---------------- shell ----------------
    "app.name": {"ar": "NEXUS MATH-3", "en": "NEXUS MATH-3"},
    "app.tagline": {
        "ar": "استوديو تفاعلي للتحليل العددي — يعمل أوفلاين بالكامل",
        "en": "An interactive numerical methods studio — fully offline",
    },
    "nav.home": {"ar": "الرئيسية", "en": "Home"},
    "nav.modules": {"ar": "الوحدات البرمجية", "en": "Software Modules"},
    "nav.about": {"ar": "عن المشروع", "en": "About"},
    "nav.team": {"ar": "فريق العمل", "en": "Team"},
    "lang.switch": {"ar": "English", "en": "العربية"},
    "btn.open": {"ar": "افتح الوحدة", "en": "Open module"},
    "btn.back": {"ar": "→ رجوع للوحدات", "en": "← Back to modules"},
    "btn.solve": {"ar": "احسب", "en": "SOLVE"},
    "btn.animate": {"ar": "▶ أنيميشن", "en": "▶ ANIMATE"},
    "btn.stop": {"ar": "■ إيقاف", "en": "■ STOP"},
    "btn.export": {"ar": "⬇ تصدير CSV", "en": "⬇ EXPORT CSV"},
    "btn.reset": {"ar": "تفريغ", "en": "Clear"},
    "btn.add_point": {"ar": "+ نقطة", "en": "+ Point"},
    "btn.del_point": {"ar": "− نقطة", "en": "− Point"},
    "home.title": {"ar": "اختر وحدة برمجية", "en": "Choose a module"},
    "home.sub": {
        "ar": "سبع وحدات مستقلة تغطي كل مواضيع المنهج — كل وحدة بتاخد بياناتك انت وترسمها قدامك",
        "en": "Seven independent modules covering the whole syllabus — each one takes your own data and animates it",
    },
    "module.badge": {"ar": "الوحدة {n}", "en": "MODULE {n}"},
    "status.ready": {
        "ar": "جاهز — اكتب بياناتك وبعدين اضغط احسب",
        "en": "Ready — enter your data, then press SOLVE",
    },
    "status.solving": {"ar": "بيحسب...", "en": "Solving..."},
    "status.solved": {"ar": "تم الحل — عدد الخطوات: {n}. اضغط ▶ أنيميشن تشوفها خطوة بخطوة.", "en": "Solved — {n} steps. Press ▶ ANIMATE to watch them."},
    "status.animating": {"ar": "أنيميشن: خطوة {i} من {n}", "en": "Animating: step {i} of {n}"},
    "status.done_anim": {"ar": "خلص الأنيميشن — البيانات والجداول كاملة تحت.", "en": "Animation finished — tables and export are ready."},
    "status.exported": {"ar": "تم التصدير إلى: {path}", "en": "Exported to: {path}"},
    "status.export_failed": {"ar": "التصدير اتلغى", "en": "Export cancelled"},
    "err.input": {"ar": "خطأ في البيانات: {detail}", "en": "Input problem: {detail}"},
    "err.need_solve": {"ar": "اضغط احسب الأول.", "en": "Press SOLVE first."},
    "export.title": {"ar": "تصدير النتائج CSV", "en": "Export results as CSV"},
    "export.filter": {"ar": "ملف CSV (*.csv)", "en": "CSV file (*.csv)"},
    "input.hint": {"ar": "البيانات اللي بتكتبها هنا هي اللي بتتحسب — مفيش أمثلة جاهزة.", "en": "Only what you type here is computed — nothing is preset."},

    # ---------------- tabs ----------------
    "tab.plot": {"ar": "الرسم البياني", "en": "Plot"},
    "tab.iter": {"ar": "التكرارات", "en": "Iterations"},
    "tab.cmp": {"ar": "المقارنة", "en": "Comparison"},
    "tab.steps": {"ar": "الخطوات", "en": "Steps"},
    "tab.summary": {"ar": "الملخص", "en": "Summary"},

    # ---------------- shared labels ----------------
    "lbl.fx": {"ar": "الدالة f(x)", "en": "Function f(x)"},
    "lbl.tol": {"ar": "التفاوت المسموح", "en": "Tolerance"},
    "lbl.maxiter": {"ar": "أقصى عدد تكرارات", "en": "Max iterations"},
    "lbl.method": {"ar": "الطريقة", "en": "Method"},
    "lbl.value": {"ar": "القيمة", "en": "Value"},
    "lbl.iterations": {"ar": "عدد التكرارات", "en": "Iterations"},
    "lbl.time_us": {"ar": "الزمن (ميكروثانية)", "en": "Time (µs)"},
    "lbl.time_ms": {"ar": "الزمن (مللي ثانية)", "en": "Time (ms)"},
    "lbl.error": {"ar": "الخطأ", "en": "Error"},
    "lbl.root": {"ar": "الجذر", "en": "Root"},
    "lbl.points": {"ar": "النقاط (x , y)", "en": "Data points (x , y)"},
    "lbl.x": {"ar": "x", "en": "x"},
    "lbl.y": {"ar": "y", "en": "y"},
    "lbl.iteration": {"ar": "التكرار", "en": "Iteration"},
    "lbl.note": {"ar": "ملاحظة", "en": "Note"},
    "name.jacobi": {"ar": "جاكوبي", "en": "Jacobi"},
    "name.gs": {"ar": "جاوس-سايدل", "en": "Gauss-Seidel"},

    # ---------------- modules ----------------
    "m1_title": {"ar": "الاستيفاء", "en": "Interpolation"},
    "m1_sub": {"ar": "Newton Divided Difference مقابل Lagrange", "en": "Newton Divided Difference vs Lagrange"},
    "m1_desc": {
        "ar": "من نقاط قياس معلومة، احسب قيمة وسيطة بأدق طريقتين وقارن السرعة بالميكروثانية.",
        "en": "From measured points, evaluate an intermediate value with two methods and compare speed in microseconds.",
    },
    "m2_title": {"ar": "طريقة التنصيف", "en": "Bisection Method"},
    "m2_sub": {"ar": "حل f(x)=0 بتنصيف الفترة خطوة بخطوة", "en": "Solve f(x)=0 by halving the interval, step by step"},
    "m2_desc": {
        "ar": "أدخل f(x) والفترة [xl , xu]، والبرنامج يتأكد من تغيّر الإشارة ويقرّب للجذر.",
        "en": "Enter f(x) and the interval [xl , xu]; the app checks the sign change and closes in on the root.",
    },
    "m3_title": {"ar": "الطرق المفتوحة", "en": "Open Methods"},
    "m3_sub": {"ar": "Newton-Raphson مقابل Secant باشتقاق تلقائي", "en": "Newton-Raphson vs Secant with automatic differentiation"},
    "m3_desc": {
        "ar": "البرنامج بيشتق f(x) بـ SymPy، ويرسم هبوط نسبة الخطأ بمقياس لوغاريتمي.",
        "en": "SymPy differentiates f(x) for you, and the relative error falls on a log scale.",
    },
    "m4_title": {"ar": "التكامل العددي", "en": "Numerical Integration"},
    "m4_sub": {"ar": "Trapezoidal مقابل Simpson 1/3 بمساحة مظللة", "en": "Trapezoidal vs Simpson 1/3 with shaded area"},
    "m4_desc": {
        "ar": "احسب المساحة تحت المنحنى على [a , b] بقاعدتين وقارن الدقة مع التكامل الرمزي.",
        "en": "Compute the area under the curve on [a , b] with two rules and compare against symbolic integration.",
    },
    "m5_title": {"ar": "الأنظمة الخطية", "en": "Linear Systems"},
    "m5_sub": {"ar": "Jacobi مقابل Gauss-Seidel", "en": "Jacobi vs Gauss-Seidel"},
    "m5_desc": {
        "ar": "حل A x = b بطريقتين تكراريتين وشوف مين بيوصل في خطوات أقل.",
        "en": "Solve A x = b with two iterative methods and see which one needs fewer steps.",
    },
    "m6_title": {"ar": "تحليل LU", "en": "LU Decomposition"},
    "m6_sub": {"ar": "A = L·U ثم حل المتجه x", "en": "A = L·U, then solve for x"},
    "m6_desc": {
        "ar": "تفكيك المصفوفة A إلى L و U مع تبديل الصفوف، وحساب الحل والتحقق منه.",
        "en": "Factor A into L and U with row pivoting, then solve and verify the answer.",
    },
    "m7_title": {"ar": "تمهيد المنحنيات", "en": "Curve Fitting"},
    "m7_sub": {"ar": "Linear مقابل Exponential مع معامل التحديد R²", "en": "Linear vs Exponential with R²"},
    "m7_desc": {
        "ar": "اختار أنسب نموذج لبياناتك العملية: خط مستقيم ولا منحنى أسي، بالمقارنة بـ R².",
        "en": "Pick the better model for your data: a straight line or an exponential curve, compared by R².",
    },

    # ---------------- inputs per module ----------------
    "in.x0": {"ar": "نقطة البداية x0", "en": "Starting point x0"},
    "in.x1": {"ar": "النقطة التانية x1", "en": "Second point x1"},
    "in.xl": {"ar": "حد الفترة xl", "en": "Interval start xl"},
    "in.xu": {"ar": "حد الفترة xu", "en": "Interval end xu"},
    "in.a": {"ar": "بداية الفترة a", "en": "Interval start a"},
    "in.b": {"ar": "نهاية الفترة b", "en": "Interval end b"},
    "in.n": {"ar": "عدد الفترات n", "en": "Subintervals n"},
    "in.xq": {"ar": "القيمة المطلوب تقديرها x", "en": "Value to estimate x"},
    "in.matrix": {"ar": "المصفوفة A (كل صف في سطر)", "en": "Matrix A (one row per line)"},
    "in.vector": {"ar": "المتجه b", "en": "Vector b"},
    "in.init": {"ar": "التقريب الابتدائي x0 (اختياري)", "en": "Initial guess x0 (optional)"},

    # ---------------- plots / tables ----------------
    "plot.points": {"ar": "نقاط البيانات", "en": "Data points"},
    "plot.newton": {"ar": "نيوتن", "en": "Newton"},
    "plot.lagrange": {"ar": "لاجرانج", "en": "Lagrange"},
    "plot.curve": {"ar": "المنحنى", "en": "Curve"},
    "plot.estimate": {"ar": "القيمة المقدّرة", "en": "Estimated value"},
    "plot.interval": {"ar": "الفترة الحالية", "en": "Current interval"},
    "plot.root": {"ar": "الجذر", "en": "Root"},
    "plot.error": {"ar": "نسبة الخطأ Ea%", "en": "Relative error Ea%"},
    "plot.fx": {"ar": "الدالة f(x)", "en": "f(x)"},
    "plot.tangent": {"ar": "المماس", "en": "Tangent"},
    "plot.secant": {"ar": "القاطع", "en": "Secant"},
    "plot.trapezoid": {"ar": "شبه المنحرف", "en": "Trapezoidal"},
    "plot.simpson": {"ar": "سيمبسون", "en": "Simpson"},
    "plot.area": {"ar": "المساحة تحت المنحنى", "en": "Area under the curve"},
    "plot.convergence": {"ar": "تقارب الحل", "en": "Convergence"},
    "plot.components": {"ar": "قيم x لكل متغير", "en": "Value of each unknown"},
    "plot.elimination": {"ar": "خطوات الحذف على المصفوفة", "en": "Elimination on the matrix"},
    "plot.fit": {"ar": "المنحنى المناسب", "en": "Fitted curve"},
    "plot.linear_fit": {"ar": "الخط المستقيم", "en": "Linear fit"},
    "plot.exp_fit": {"ar": "المنحنى الأسي", "en": "Exponential fit"},

    "tbl.point": {"ar": "النقطة", "en": "Point"},
    "tbl.xi": {"ar": "xᵢ", "en": "xᵢ"},
    "tbl.yi": {"ar": "yᵢ", "en": "yᵢ"},
    "tbl.c": {"ar": "c (المنتصف)", "en": "c (midpoint)"},
    "tbl.fc": {"ar": "f(c)", "en": "f(c)"},
    "tbl.interval": {"ar": "عرض الفترة", "en": "Interval width"},
    "tbl.ea": {"ar": "Ea %", "en": "Ea %"},
    "tbl.x": {"ar": "x", "en": "x"},
    "tbl.fx": {"ar": "f(x)", "en": "f(x)"},
    "tbl.dfx": {"ar": "f'(x)", "en": "f'(x)"},
    "tbl.xnew": {"ar": "x الجديدة", "en": "new x"},
    "tbl.panel": {"ar": "الفتر", "en": "Panel"},
    "tbl.area": {"ar": "مساحة الفترة", "en": "Panel area"},
    "tbl.total": {"ar": "المجموع التراكمي", "en": "Running total"},
    "tbl.exact": {"ar": "القيمة المضبوطة", "en": "Exact value"},
    "tbl.abs_err": {"ar": "الخطأ المطلق", "en": "Absolute error"},
    "tbl.component": {"ar": "المتغير", "en": "Unknown"},
    "tbl.step": {"ar": "الخطوة", "en": "Step"},
    "tbl.op": {"ar": "العملية", "en": "Operation"},
    "tbl.observ": {"ar": "القراءة", "en": "Observation"},
    "tbl.fitted": {"ar": "القيمة المحسوبة", "en": "Fitted"},
    "tbl.residual": {"ar": "الباقي", "en": "Residual"},
    "tbl.r2": {"ar": "R²", "en": "R²"},
    "tbl.sse": {"ar": "SSE", "en": "SSE"},
    "tbl.rmse": {"ar": "RMSE", "en": "RMSE"},

    # ---------------- module 1 ----------------
    "m1.formula": {"ar": "صيغة نيوتن للفروق المقسومة", "en": "Newton divided-difference form"},
    "m1.lagrange_terms": {"ar": "حدود لاجرانج عند x", "en": "Lagrange terms at x"},
    "m1.basis": {"ar": "Lᵢ(x)", "en": "Lᵢ(x)"},
    "m1.term": {"ar": "yᵢ·Lᵢ(x)", "en": "yᵢ·Lᵢ(x)"},
    "m1.result": {"ar": "القيمة المقدّرة", "en": "Estimated value"},
    "m1.diff": {"ar": "الفرق بين الطريقتين", "en": "Difference between methods"},
    "m1.max_diff": {"ar": "أقصى فرق على المنحنى", "en": "Max difference along the curve"},
    "m1.degree": {"ar": "درجة كثيرة الحدود", "en": "Polynomial degree"},
    "m1.faster": {"ar": "الأسرع", "en": "FASTER METHOD"},
    "m1.table_hint": {"ar": "جدول الفروق المقسومة (الأعمدة = الرتب)", "en": "Divided-difference table (columns = order)"},

    # ---------------- module 2 ----------------
    "m2.sign": {"ar": "الإشارة بتتغير ✔", "en": "Sign change ✔"},
    "m2.no_sign": {"ar": "مفيش تغيّر إشارة في الفترة دي", "en": "No sign change on this interval"},
    "m2.froot": {"ar": "f عند الجذر", "en": "f at the root"},
    "m2.width": {"ar": "عرض الفترة الأخيرة", "en": "Final interval width"},

    # ---------------- module 3 ----------------
    "m3.dexpr": {"ar": "المشتقة f'(x) محسوبة تلقائياً", "en": "Automatic derivative f'(x)"},
    "m3.order": {"ar": "رتبة التقارب", "en": "Order of convergence"},
    "m3.true_err": {"ar": "الخطأ الحقيقي", "en": "True error"},
    "m3.steps": {"ar": "خطوات الحل بالتعويض", "en": "Substitution steps"},
    "m3.newton_step": {"ar": "خطوة نيوتن {i}", "en": "Newton step {i}"},
    "m3.secant_step": {"ar": "خطوة القاطع {i}", "en": "Secant step {i}"},
    "m3.conv_plot": {"ar": "هبوط نسبة الخطأ (مقياس لوغاريتمي)", "en": "Error decay (log scale)"},

    # ---------------- module 4 ----------------
    "m4.exact": {"ar": "التكامل المضبوط", "en": "Exact integral"},
    "m4.panels": {"ar": "عدد الفترات", "en": "Panels"},
    "m4.h": {"ar": "طول الفترة h", "en": "Step h"},
    "m4.need_even": {"ar": "سيمبسون 1/3 محتاج n زوجي", "en": "Simpson 1/3 needs an even n"},

    # ---------------- module 5 ----------------
    "m5.dominant": {"ar": "المصفوفة قطرياً مسيطرة ✔ (التقارب مضمون)", "en": "Diagonally dominant ✔ (convergence guaranteed)"},
    "m5.not_dominant": {"ar": "المصفوفة مش قطرياً مسيطرة — التقارب مش مضمون", "en": "Not diagonally dominant — convergence is not guaranteed"},
    "m5.residual": {"ar": "الباقي |Ax−b|", "en": "Residual |Ax−b|"},
    "m5.final_err": {"ar": "آخر فرق", "en": "Final step size"},
    "m5.solution": {"ar": "الحل x", "en": "Solution x"},
    "m5.faster": {"ar": "الأقل خطوات", "en": "FEWER STEPS"},

    # ---------------- module 6 ----------------
    "m6.L": {"ar": "المصفوفة L", "en": "Matrix L"},
    "m6.U": {"ar": "المصفوفة U", "en": "Matrix U"},
    "m6.P": {"ar": "مصفوفة التبديل P", "en": "Permutation P"},
    "m6.y": {"ar": "الحل الوسيط y", "en": "Intermediate y"},
    "m6.x": {"ar": "الحل النهائي x", "en": "Solution x"},
    "m6.det": {"ar": "المحدد det(A)", "en": "Determinant det(A)"},
    "m6.swaps": {"ar": "عدد تبديلات الصفوف", "en": "Row swaps"},
    "m6.check": {"ar": "التحقق A·x − b", "en": "Check A·x − b"},
    "m6.forward": {"ar": "تعويض أمامي L·y = P·b", "en": "Forward substitution L·y = P·b"},
    "m6.back": {"ar": "تعويض خلفي U·x = y", "en": "Back substitution U·x = y"},

    # ---------------- module 7 ----------------
    "m7.linear": {"ar": "خط مستقيم y = a0 + a1·x", "en": "Linear y = a0 + a1·x"},
    "m7.exp": {"ar": "أسي y = a·e^(b·x)", "en": "Exponential y = a·e^(b·x)"},
    "m7.best": {"ar": "الأفضل", "en": "BEST FIT"},
    "m7.r2": {"ar": "معامل التحديد R²", "en": "Coefficient of determination R²"},
    "m7.exp_needs": {"ar": "المنحنى الأسي محتاج كل قيم y أكبر من صفر", "en": "The exponential fit needs every y > 0"},

    # ---------------- about ----------------
    "about.title": {"ar": "عن المشروع", "en": "About the project"},
    "about.idea": {
        "ar": "NEXUS MATH-3 استوديو تفاعلي بيحوّل مادة التحليل العددي من قوانين ورقية لبرنامج واحد بسبع وحدات، كل وحدة بتاخد بيانات المستخدم وترسم الحل خطوة بخطوة.",
        "en": "NEXUS MATH-3 turns numerical methods from paper formulas into one program with seven modules; each takes the user's own data and draws the solution step by step.",
    },
    "about.offline": {
        "ar": "البرنامج يعمل أوفلاين بالكامل — مش محتاج إنترنت ولا سيرفر.",
        "en": "The program runs fully offline — no internet, no server.",
    },
    "about.tech": {"ar": "التقنيات", "en": "Built with"},
    "about.team": {"ar": "فريق العمل", "en": "Team"},
    "about.super": {"ar": "تحت إشراف", "en": "Supervised by"},
    "about.uni": {"ar": "الجهة", "en": "Institution"},
    "about.course": {"ar": "المادة", "en": "Course"},
    "about.version": {"ar": "الإصدار", "en": "Version"},
    "about.shortcuts": {"ar": "اختصارات", "en": "Shortcuts"},
    "about.shortcuts_body": {
        "ar": "Ctrl+Enter = احسب · Ctrl+L = تبديل اللغة · Ctrl+1..7 = الوحدات",
        "en": "Ctrl+Enter = Solve · Ctrl+L = switch language · Ctrl+1..7 = modules",
    },
    "splash.loading": {"ar": "بيحمّل الوحدات...", "en": "Loading modules..."},
    "splash.enter": {"ar": "اضغط في أي مكان للدخول", "en": "Click anywhere to enter"},
    "splash.super": {"ar": "تحت إشراف:", "en": "Supervised by:"},
    "app.footer": {"ar": "v{v}  ·  أوفلاين", "en": "v{v}  ·  offline"},
    "m3.note": {
        "ar": "{faster} وصل للجذر في تكرارات أقل.  f'(x) = {dexpr}  (محسوبة تلقائيًا — مش مكتوبة).",
        "en": "{faster} converged in fewer iterations.  f'(x) = {dexpr}  (computed, never typed).",
    },
    "m4.note": {
        "ar": "{better} أقرب للقيمة المضبوطة (نسبة الخطأ {ratio}×).",
        "en": "{better} is closer to the exact value (error ratio {ratio}×).",
    },
    "m5.note": {
        "ar": "{faster} احتاج تكرارات أقل.  {dom}",
        "en": "{faster} needed fewer iterations.  {dom}",
    },
    "m6.swap": {"ar": "تبديل الصف {k} مع الصف {p}", "en": "swap row {k} with row {p}"},
}


# ---------------------------------------------------------------------------
# Short labels, table headers, plot text and error details used inside the
# modules.  Keyed by the English source text so the module code stays readable;
# the English interface always shows the key itself, unchanged.
# ---------------------------------------------------------------------------
LABELS: dict[str, str] = {
    # --- table headers
    "Method": "الطريقة",
    "Value": "القيمة",
    "Time (µs)": "الزمن (µs)",
    "Time (ms)": "الزمن (ms)",
    "Iterations": "التكرارات",
    "Final error": "الخطأ النهائي",
    "Order p": "رتبة التقارب p",
    "True error": "الخطأ الحقيقي",
    "Residual": "البواقي",
    "width": "عرض الفترة",
    "Ea %": "الخطأ %",
    "err": "الخطأ",
    "panel": "القطاع",
    "area": "المساحة",
    "total": "المجموع",
    "Rule": "القاعدة",
    "Approximation": "التقريب",
    "Exact": "المضبوط",
    "Absolute error": "الخطأ المطلق",
    "step": "الخطوة",
    "operation": "العملية",
    "value": "القيمة",
    "Observation": "المشاهدة",
    "residual": "الباقي",
    "Model": "الموديل",
    "Equation": "المعادلة",
    "Max error": "أقصى خطأ",
    "Unknown": "المجهول",
    "Jacobi x": "جاكوبي x",
    "Gauss-Seidel x": "جاوس-سايدل x",
    # --- method names
    "Newton": "نيوتن",
    "Lagrange": "لاجرانج",
    "Newton-Raphson": "نيوتن-رافسون",
    "Secant": "القاطع",
    "Jacobi": "جاكوبي",
    "Gauss-Seidel": "جاوس-سايدل",
    "Trapezoidal": "شبه المنحرف",
    "Simpson 1/3": "سيمبسون 1/3",
    "Linear": "خطي",
    "Exponential": "أسي",
    "it.": "تكرار",
    "points": "نقطة",
    "first": "أول",
    # --- plot text
    "Data points": "النقاط",
    "Estimated value": "القيمة المحسوبة",
    "Newton divided difference": "نيوتن — الفروق المقسومة",
    "Interpolation through the data points": "الاستيفاء من خلال النقاط",
    "Current interval": "الفترة الحالية",
    "Midpoint c": "نقطة المنتصف c",
    "Root ≈ ": "الجذر ≈ ",
    "Bisection — iteration ": "التنصيف — التكرار ",
    "interval width": "عرض الفترة",
    "iteration": "التكرار",
    "relative error Ea %  (log)": "الخطأ النسبي % (مقياس لوغاريتمي)",
    "Error decay — log scale": "تناقص الخطأ — مقياس لوغاريتمي",
    "f(x) with tangent and secant": "f(x) مع المماس والقاطع",
    "panels": "قطاع",
    "sum": "المجموع",
    "Convergence — log scale": "التقارب — مقياس لوغاريتمي",
    "max |x(k+1) - x(k)|  (log)": "أقصى فرق |x(k+1) − x(k)| (مقياس لوغاريتمي)",
    "value of each unknown": "قيمة كل مجهول",
    "Each unknown converging": "تقارب كل مجهول",
    "U — after elimination": "U — بعد الحذف",
    "L — multipliers": "L — المضاعفات",
    "Curve fitting — linear vs exponential": "تمهيد المنحنيات — خطي مقابل أسي",
    "Linear  y = ": "خطي  y = ",
    "Exponential  y = ": "أسي  y = ",
    # --- footer / note fragments
    "max difference along the curve = ": "أقصى فرق على المنحنى = ",
    "stopped at max iterations": "وقف عند أقصى عدد تكرارات",
    "(automatic, SymPy)": "(تلقائي بواسطة SymPy)",
    "iterations": "تكرار",
    "Newton root  = ": "جذر نيوتن  = ",
    "Secant root  = ": "جذر القاطع  = ",
    "order p ≈ ": "رتبة التقارب p ≈ ",
    "tangent": "المماس",
    "secant": "القاطع",
    "The exact integral could not be found symbolically; only the approximations are shown.":
        "مش قادر أحسب التكامل المضبوط رمزيًا — بيتم عرض التقريبات فقط.",
    # --- validation messages (core.py / modules / widgets.py)
    "empty": "الحقل فاضي",
    "not a mathematical expression": "مش تعبير رياضي",
    "cannot read the expression: ": "مش قادر أقرأ التعبير: ",
    "unknown symbol(s): ": "رموز غير معروفة: ",
    "x and y must have the same number of points": "لازم يكون نفس عدد قيم x و y",
    "at least two points are needed": "لازم نقطتين على الأقل",
    "duplicate x values": "فيه قيم x مكررة",
    "xu must be greater than xl": "لازم xu تكون أكبر من xl",
    "tolerance must be positive": "التفاوت المسموح لازم يكون أكبر من صفر",
    "f(x) is undefined at one end of the interval": "الدالة غير معرّفة عند أحد طرفي الفترة",
    "no sign change": "مفيش تغيير في الإشارة بين الطرفين",
    "f(x) or f'(x) is undefined at x0": "الدالة أو مشتقتها غير معرّفة عند x0",
    "f'(x) = 0 - Newton-Raphson stops": "المشتقة = صفر — نيوتن-رافسون بيقف",
    "x0 and x1 must differ": "لازم x0 و x1 يكونوا مختلفين",
    "f(x) is undefined at one of the starting points": "الدالة غير معرّفة عند إحدى نقط البداية",
    "f(x1) = f(x0) - the secant line is horizontal": "f(x1) = f(x0) — خط القاطع أفقي",
    "b must be greater than a": "لازم b تكون أكبر من a",
    "n must be at least 2": "لازم n تكون 2 على الأقل",
    "Simpson 1/3 needs an even n": "سيمبسون 1/3 محتاج n زوجي",
    "A must be square": "المصفوفة A لازم تكون مربعة",
    "b must have one entry per row of A": "لازم عدد عناصر b يساوي عدد صفوف A",
    "A and b must be numbers": "قيم A و b لازم تكون أرقام",
    "a diagonal entry of A is zero": "فيه عنصر على القطر في A بصفر",
    "A is singular": "المصفوفة A مفردة (مش قابلة للحل)",
    "exponential fit needs y > 0 for every point": "التمهيد الأسي محتاج كل قيم y أكبر من صفر",
    "every row must have the same number of entries": "كل صف لازم يكون بنفس عدد العناصر",
    "each point needs both x and y": "كل نقطة محتاجة x و y",
    "max iterations must be at least 1": "أقصى عدد تكرارات لازم يكون 1 على الأقل",
}

# suffix rules, for messages built as "<field> <suffix>" in core.py
LABEL_SUFFIXES: dict[str, str] = {
    " must be a number": " لازم تكون رقم",
}


class Translator:
    """Holds the current language and re-translates every registered widget."""

    def __init__(self, lang: str = "ar"):
        self.lang = lang
        self._binds: list[tuple[object, str, str]] = []

    # -- text lookup ------------------------------------------------------
    def t(self, key: str, **kw) -> str:
        entry = STRINGS.get(key)
        if entry is None:
            return key
        text = entry.get(self.lang) or entry.get("en") or key
        if kw:
            try:
                text = text.format(**kw)
            except (KeyError, IndexError):
                pass
        return text

    def label(self, text: str) -> str:
        """Localise a short label, table header, plot text or error detail.

        Keyed by the English source string, so the English interface shows the
        string unchanged and nothing can drift between the two languages.
        """
        if not text or self.lang == "en":
            return text
        hit = LABELS.get(text)
        if hit is not None:
            return hit
        for en, ar in LABELS.items():
            if en.endswith(": ") and text.startswith(en):
                return ar + text[len(en):]
        for en, ar in LABEL_SUFFIXES.items():
            if text.endswith(en):
                return self.label(text[: -len(en)]) + ar
        return text

    def is_ar(self) -> bool:
        return self.lang == "ar"

    # -- registration -----------------------------------------------------
    def bind(self, obj, key: str, method: str = "setText"):
        self._binds.append((obj, key, method))
        self._apply(obj, key, method)

    def bind_tab(self, tabs, index: int, key: str):
        self._binds.append((tabs, key, f"__tab:{index}"))
        tabs.setTabText(index, self.t(key))

    def bind_header(self, table, index: int, key: str):
        """Bind a table's column header to a string key."""
        from PyQt6.QtWidgets import QTableWidgetItem

        self._binds.append((table, key, f"__hdr:{index}"))
        table.setHorizontalHeaderItem(index, QTableWidgetItem(self.t(key)))

    def _apply(self, obj, key, method):
        text = self.t(key)
        if method.startswith("__tab:"):
            obj.setTabText(int(method.split(":")[1]), text)
        elif method.startswith("__hdr:"):
            from PyQt6.QtWidgets import QTableWidgetItem

            obj.setHorizontalHeaderItem(int(method.split(":")[1]), QTableWidgetItem(text))
        elif method == "setPlaceholderText":
            obj.setPlaceholderText(text)
        elif method == "setTitle":
            obj.setTitle(text)
        elif method == "setToolTip":
            obj.setToolTip(text)
        else:
            getattr(obj, method)(text)

    # -- switch -----------------------------------------------------------
    def set_language(self, lang: str):
        self.lang = lang
        for obj, key, method in self._binds:
            self._apply(obj, key, method)

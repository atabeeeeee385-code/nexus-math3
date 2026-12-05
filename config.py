"""
NEXUS MATH-3 - project configuration.

Edit this one file to change the team, university and course names.  Everything the app shows
about the team, the university and the course is read from here.
"""

APP_NAME = "NEXUS MATH-3"
VERSION = "1.0"

UNIVERSITY = {
    "ar": "جامعة المنوفية الأهلية",
    "en": "Menoufia National University",
}
FACULTY = {
    "ar": "كلية الحاسبات والمعلومات",
    "en": "Faculty of Computers and Information",
}
COURSE = {
    "ar": "التحليل العددي — Math 3",
    "en": "Numerical Methods — Math 3",
}
SUPERVISORS = [
    {"ar": "م. فريدة مجدي عزب", "en": "Eng. Farida Magdy Azab"},
    {"ar": "م. محمد محمود", "en": "Eng. Mohamed Mahmoud"},
]

# ---------------------------------------------------------------------------
# Team members shown on the About page.
# ---------------------------------------------------------------------------
TEAM = [
    {
        "ar": "عبدالله محمود السيد محمود بدوي",
        "en": "Abdallah Mahmoud El-Sayed Mahmoud Badawy",
        "role_ar": "قائد الفريق",
        "role_en": "Team leader",
    },
]

# Shown on the About page under each module: which topic it covers.
TOPICS = [
    (1, "interpolation", "m1_title", "m1_sub"),
    (2, "bisection", "m2_title", "m2_sub"),
    (3, "open", "m3_title", "m3_sub"),
    (4, "integration", "m4_title", "m4_sub"),
    (5, "linear", "m5_title", "m5_sub"),
    (6, "lu", "m6_title", "m6_sub"),
    (7, "fitting", "m7_title", "m7_sub"),
]

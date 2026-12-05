"""modules/__init__.py - the seven topic modules in syllabus order."""

from modules.m1_interpolation import InterpolationModule
from modules.m2_bisection import BisectionModule
from modules.m3_open_methods import OpenMethodsModule
from modules.m4_integration import IntegrationModule
from modules.m5_linear_systems import LinearSystemsModule
from modules.m6_lu import LUModule
from modules.m7_curve_fitting import CurveFittingModule

MODULE_CLASSES = [
    InterpolationModule,
    BisectionModule,
    OpenMethodsModule,
    IntegrationModule,
    LinearSystemsModule,
    LUModule,
    CurveFittingModule,
]

"""
MathToolbox-AI : CS301 numerical methods toolkit with text / image / voice input.

Student : Abdullah Salman
ID      : 231100208
Course  : CS 301 - Applied Math for Computing, Jeddah International College
"""
from . import roots, linear, interp, integrate, differentiate, ode, errors
from .expr import make_function, ExpressionError
from .result import Result
from .solver import Exercise, METHODS, solve

__version__ = "1.0.0"
__author__ = "Abdullah Salman (231100208)"

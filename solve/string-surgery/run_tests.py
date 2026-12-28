#!/usr/bin/env python3
"""Run the String Surgery tests (work/string-surgery/scr/test_solve.py).

The solver itself is C++ (solve/string-surgery/solve.cpp); the tests compile and
run it through the Compiler Explorer API and compare with a naive simulation.
"""
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
runpy.run_path(os.path.join(ROOT, "work", "string-surgery", "scr", "test_solve.py"), run_name="__main__")

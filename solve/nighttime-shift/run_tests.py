#!/usr/bin/env python3
"""Run the Nighttime Shift tests (work/nighttime-shift/scr/test_solve.py).

The solver is C++ (solve/nighttime-shift/solve.cpp, plus the heap-fixed copy
solve/nighttime-shift/solve_fixed.cpp); the tests compile and run both through the
Compiler Explorer API and compare against brute force, an SPFA reference and
analytic large instances.
"""
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
runpy.run_path(os.path.join(ROOT, "work", "nighttime-shift", "scr", "test_solve.py"), run_name="__main__")

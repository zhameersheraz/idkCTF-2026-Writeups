#!/usr/bin/env python3
"""Run the No Common ground tests (work/no-common-ground/scr/test_solve.py).

The solver is C++ (solve/no-common-ground/solve.cpp); the tests compile and run it through
the Compiler Explorer API and compare against a dict-per-version Python reference.
"""
import os
import runpy

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
runpy.run_path(os.path.join(ROOT, "work", "no-common-ground", "scr", "test_solve.py"), run_name="__main__")

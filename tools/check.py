#!/usr/bin/env python3
"""Entry point for the checker (bench/check.py), so it runs under python -I (isolated mode, which leaves
the current directory off the import path):  python3 -I tools/check.py submissions/<task>/<slug>.py"""
import pathlib, sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from bench.check import main  # noqa: E402

main()

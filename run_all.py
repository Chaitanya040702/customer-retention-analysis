"""Rebuild everything from the raw data: python run_all.py"""
import subprocess
import sys

for step in ["download", "clean", "run_sql", "model", "charts", "build_excel", "export_powerbi", "build_dashboard"]:
    print(f"\n== {step}")
    subprocess.run([sys.executable, f"src/{step}.py"], check=True)

"""Streamlit Community Cloud entrypoint for the public research demo."""
import os
from pathlib import Path
import runpy

os.environ["MISSUSE_HOSTED_DEMO"] = "1"
runpy.run_path(str(Path(__file__).resolve().parents[1] / "app.py"), run_name="__main__")

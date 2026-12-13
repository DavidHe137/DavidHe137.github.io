"""Deprecated alias (kept one milestone, §21): use anim_build.py."""
import os, runpy
runpy.run_path(os.path.join(os.path.dirname(os.path.abspath(__file__)), "anim_build.py"), run_name="__main__")

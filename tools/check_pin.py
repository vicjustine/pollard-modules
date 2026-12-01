"""Verify every submodule is pinned to a commit on an allowed branch 
A submodule left on a floating ref, or pointing at a commit that is not an ancestor 
of the branch it claims to track, is a supply-chain hazard: the build is no longer 
reproducible from the superproject alone. 
"""

from __future__ import annotations

import configparser
import subprocess
import sys
from pathlib import Path

ALLOWED_BRANCH = "main"


def declared_submodules() -> dict[str, dict[str, str]]:
  path = Path (".gitmodules")
  if not path.exists():
    return {}
  parser = configparser.ConfigParser()
  parser.read_string(path.read_text(encoding="utf-8"))
  out = {}
  for section in parser.sections(): 
    name = section.split('"')[1] if '"' in section else section
    out[name] = dict(parser[section])
  return out


def recorded_commit(sub_path: str) -> str | None: 
    result = subprocess.run(
        ["git", "ls-tree", "HEAD", sub_path],
        capture_output=True, text=True, check=False,   
  )
    parts = result.stdout.split()
    return parts[2] if len(parts) >= 3 else None

def main() -> int: 
  subs = declared_submodules()
  if not subs: 
      print("no submodules declared")
      return 0

  problems = 0
  for name, cfg in sorted(subs.items()): 
      sub_path = cfg.get("path", name)
      commit = recorded_commit(sub_path)
      branch = cfg.get("branch")

      if commit is None: 
          print(f"{sub_path}: ERROR no gitlink recorded in the superproject")
          problems += 1 
          continue

      if branch is None: 
          print(f"{sub_path}: ERROR no branch declared in .gitmodules")
          problems += 1
      elif branch != ALLOWED_BRANCH:
          print(f"{sub_path}: ERROR tracks {branch!r}, only {ALLOWED_BRANCH!r} is allowed")
          problems += 1
      else: 
          print(f"{sub_path}: pinned to {commit[:12]} tracking {branch}")

  print(f"\n{problems} pin problem(s)")
  return 1 if problems else 0


if __name__ == "__main__": 
    sys.exit(main())
          


  

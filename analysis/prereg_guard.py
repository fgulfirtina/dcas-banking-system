#!/usr/bin/env python3
"""
Shared output guard for the four PRE-REGISTRATION generators.

Reviewer round-2, finding 5.1: `analysis/make_predictions.py` wrote straight into
`results/predictions.csv`, which was the committed pre-registration record, and the
`figures:` Makefile target invoked it. Running the documented reproduction command
therefore destroyed the record (the reviewer demonstrated it: 0.61357 -> 0.61079).

The record now lives in `preregistration/` and no generator may write there. This
helper enforces three rules for every generator:

  1. default output goes to `results/generated/<name>` (a derived artefact),
  2. writing anywhere under `preregistration/` is refused unconditionally,
  3. an existing output file is never silently clobbered -- `--force` is required.

Parse the arguments BEFORE doing any work so a bad invocation fails immediately.
"""
import argparse, os, sys


def resolve_out(root, filename, doc=None, argv=None):
    """Return a safe absolute output path for `filename`.

    root     -- repository root (the directory containing results/ and preregistration/)
    filename -- basename of the artefact, e.g. "predictions.csv"
    """
    default_out = os.path.join(root, "results", "generated", filename)
    prereg_dir = os.path.realpath(os.path.join(root, "preregistration"))

    ap = argparse.ArgumentParser(description=doc,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default=default_out,
                    help=f"output CSV (default: results/generated/{filename})")
    ap.add_argument("--force", action="store_true",
                    help="allow overwriting an existing --out file")
    a = ap.parse_args(argv)

    out = os.path.realpath(a.out)
    if out == prereg_dir or out.startswith(prereg_dir + os.sep):
        sys.exit("REFUSING to write inside preregistration/: those files are the "
                 "committed pre-registration record and are never regenerated. "
                 f"(requested: {a.out})")
    if os.path.exists(out) and not a.force:
        sys.exit(f"REFUSING to overwrite existing file: {out}\n"
                 "Pass --force if you really mean to replace it, or give a fresh --out.")
    return out

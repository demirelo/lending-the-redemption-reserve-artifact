"""Run the Python commands of the README again and compare each result with outputs/.

Usage: python3 -I scripts/check_outputs.py

Exits non-zero if a command fails or if its output differs from the saved file by one byte.
Writes nothing to the repository.
"""
import difflib
import os
import subprocess
import sys
import tempfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHECKS = [
    (["scripts/numbers.py"], "outputs/numbers_run.txt"),
    (["scripts/credit_frontier.py"], "outputs/credit_frontier_run.txt"),
    (["scripts/test_model.py", "20000", "300"], "outputs/test_run.txt"),
    (["empirics/analyze.py"], "outputs/empirics_run.txt"),
    (["empirics/rewards.py"], "outputs/rewards_run.txt"),
]


def python(args):
    return subprocess.run([sys.executable, "-I"] + args, cwd=ROOT, text=True,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)


def compare(name, got, saved_path):
    with open(os.path.join(ROOT, saved_path)) as f:
        saved = f.read()
    if got == saved:
        print("ok      ", name, flush=True)
        return True
    print("DIFFERS ", name)
    sys.stdout.writelines(difflib.unified_diff(saved.splitlines(True), got.splitlines(True),
                                               saved_path, "this run", n=0))
    sys.stdout.flush()
    return False


def main():
    ok = True
    for args, saved in CHECKS:
        run = python(args)
        ok &= compare(" ".join(args), run.stdout, saved) and run.returncode == 0
    # the table of the paper must come from the saved test run
    with tempfile.TemporaryDirectory() as tmp:
        dst = os.path.join(tmp, "testnums.tex")
        run = python(["scripts/make_macros.py", "outputs/test_run.txt", dst])
        if run.returncode:
            print("FAILED   scripts/make_macros.py\n" + run.stdout)
            ok = False
        else:
            with open(dst) as f:
                ok &= compare("scripts/make_macros.py", f.read(), "sections/testnums.tex")
    print("RESULT:", "PASS" if ok else "FAIL")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())

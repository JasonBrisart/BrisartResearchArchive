"""
File: tests/test_behaviour.py

Purpose
-------
Verify project/behaviour.py, the reader of what code does: that it finds files read, listed, and
  written, SQLite databases and their tables, network requests, servers and web routes, and code
  notes; that a target is resolved through the caller's arguments, option defaults, and
  constants; that a step guarded by an option is marked with it; that a method called on an
  instance of a project class is followed; that a file named by adding to another name keeps its
  suffix; and that test modules are left out of what the project touches.

Communication / relationships
-----------------------------
Imports tests/support.py (ProjectCase) and project/scan.py (scan_project: ProjectScan.steps and
  ProjectScan.touches run project/behaviour.py trace and touches over the scanned modules).

Settings / parameters
---------------------
CLI is a command-line tool that reads CSV files from a folder, saves them to an SQLite database
  given by an option with a default, and exports JSON only with --export. HOOK is a Flask web
  service with one POST route that posts to a fixed address and appends to a log.

Edge cases
----------
A project with no entry point still has touches, read module by module; a call through a local
  bound to a project class's constructor is followed into the class's method.

Known limitations
-----------------
Checks the facts the reader records, not every call shape it recognises.

Examples
--------
    python -m unittest tests.test_behaviour
"""

import unittest

from support import ProjectCase
from project.scan import scan_project

CLI = '''import argparse, csv, json, sqlite3
from pathlib import Path

DB = "readings.db"

def collect_readings(folder):
    rows = []
    for path in Path(folder).glob("*.csv"):
        with open(path) as handle:
            rows += list(csv.DictReader(handle))
    return rows

def save(rows, db_path):
    con = sqlite3.connect(db_path)
    con.execute("INSERT INTO readings VALUES (?, ?)", (1, 2))

def export(rows, out):
    Path(out).write_text(json.dumps(rows))

def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("folder")
    parser.add_argument("--db", default=DB)
    parser.add_argument("--export", dest="export_path")
    args = parser.parse_args()
    rows = collect_readings(args.folder)
    save(rows, args.db)
    if args.export_path:
        export(rows, args.export_path)
    # TODO: handle duplicate readings

if __name__ == "__main__":
    main()
'''

HOOK = '''from flask import Flask, request
import requests

app = Flask(__name__)

@app.route("/notify", methods=["POST"])
def notify():
    requests.post("https://chat.example.org/api/post", json=request.get_json())
    with open("hook.log", "a") as log:
        log.write("x")
    return "ok"

if __name__ == "__main__":
    app.run(port=8080)
'''


def kinds(scan):
    return {(action.kind, action.target) for action in scan.touches}


class BehaviourTests(ProjectCase):
    def test_steps_follow_the_program_with_resolved_targets(self):
        self.write({"run.py": CLI})
        scan = scan_project(self.root)
        steps = {step.function: step for step in scan.steps}
        self.assertEqual(list(steps)[:3], ["collect_readings", "save", "export"])
        self.assertEqual(steps["export"].when, ("export_path",), "export runs only with --export")
        self.assertEqual(steps["save"].when, ())
        targets = {action.kind: action.target for action in steps["save"].actions}
        self.assertEqual(targets["database"], "@args.db=readings.db", "the option and its default reach the callee")
        self.assertIn(("table", "readings"), {(action.kind, action.target) for action in steps["save"].actions})
        self.assertTrue(any(action.kind == "lists" and action.target == "*.csv" and action.detail.endswith("|@args.folder")
                            for action in steps["collect_readings"].actions))

    def test_code_notes_are_read(self):
        self.write({"run.py": CLI})
        notes = scan_project(self.root).python.modules[0].notes
        self.assertEqual([(kind, text) for _line, kind, text in notes], [("TODO", "handle duplicate readings")])

    def test_web_service_routes_and_requests(self):
        self.write({"app.py": HOOK})
        found = kinds(scan_project(self.root))
        self.assertIn(("route", "/notify"), found)
        self.assertIn(("request", "https://chat.example.org/api/post"), found)
        self.assertIn(("writes", "hook.log"), found, "a write inside a route handler counts")
        self.assertTrue(any(kind == "serves" for kind, _target in found))

    def test_methods_on_project_class_instances_are_followed(self):
        self.write({"pack/__main__.py": "import sys\nfrom pack.store import Packer\n"
                                        "def main():\n    p = Packer(sys.argv[1])\n    p.pack('bundle.zip')\nmain()\n",
                    "pack/store.py": "import zipfile, hashlib\nfrom pathlib import Path\nclass Packer:\n"
                                     "    def __init__(self, folder):\n        self.folder = folder\n"
                                     "    def pack(self, out):\n        with zipfile.ZipFile(out, 'w') as z:\n"
                                     "            z.write('x')\n"
                                     "        Path(out + '.sha256').write_text('h')\n"})
        scan = scan_project(self.root)
        self.assertTrue(any(step.function.endswith("pack") for step in scan.steps), [s.function for s in scan.steps])
        found = kinds(scan)
        self.assertTrue(any(kind == "archive" and target == "bundle.zip" for kind, target in found), found)
        self.assertIn(("writes", "{…}.sha256"), found, "a name built by adding keeps its literal part")

    def test_test_modules_are_not_part_of_what_the_project_touches(self):
        self.write({"lib.py": "def add(a, b):\n    return a + b\n",
                    "tests/test_lib.py": "import urllib.request\ndef test_x():\n    urllib.request.urlopen('http://localhost')\n"})
        self.assertFalse(any(action.kind == "request" for action in scan_project(self.root).touches))


if __name__ == "__main__":
    unittest.main()

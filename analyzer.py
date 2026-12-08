import glob
import os
import subprocess
import json
import sys
import shutil
from pathlib import Path 
from datetime import datetime
import csv

def find_kicad_cli(): # find where kicad_cli is installed
    from_env = os.environ.get("KICAD_CLI")
    if from_env and os.path.exists(from_env):
        return from_env
    
    found = shutil.which("kicad-cli")
    if found:
        return found

    # list of the usual install locations to try next.
    patterns = [
        "/Applications/KiCad/KiCad.app/Contents/MacOS/kicad-cli",  # macOS
        "C:/Program Files/KiCad/*/bin/kicad-cli.exe",  # Windows (a guess; * = version folder)
        "/usr/bin/kicad-cli",  # Linux (a guess)
    ]

    for pattern in patterns:
        matches = glob.glob(pattern)
        if matches:
            return matches[-1]

    sys.exit("kicad-cli not found. Install KiCad, or set KICAD_CLI to its full path.")

def run_drc(board_path, report_path): # run kicad's checker on the board file 
    cmd = [
        find_kicad_cli(), # the program to run 
        "pcb", "drc", # subcommands
        "--format", "json", 
        "--severity-all", # include warning and errors 
        "-o", report_path, # the save location 
        board_path,
        ]

    result = subprocess.run(cmd, capture_output = True, text = True)
    return result.returncode


def count_problems(report_path):
    with open(report_path) as f:
        data = json.load(f)
    return len(data["violations"]), len(data["unconnected_items"])

# board = sys.argv[1]
# report = board + ".drc.json"

# run_drc(board, report)

# violations, unconnected_items = count_problems(report)
# print("Violations: ", violations)
# print("Unconnected items: ", unconnected_items)
# # print(data.keys())

folder = sys.argv[1]
snapshot_list = Path(folder) / "snapshots"
files = sorted(snapshot_list.glob("*.kicad_pcb"))

reports = Path(folder) / "reports"
reports.mkdir(exist_ok=True)

rows = []
# parts = board.stem.rsplit("_", 2)
# text = parts[1] + parts[2]

for board in files:
    report = reports / (board.name + ".json")
    run_drc(board, report)

    parts = board.stem.rsplit("_", 2)
    time = datetime.strptime(parts[1] + "_" + parts[2], "%Y-%m-%d_%H-%M-%S")

    violations, unconnected_items = count_problems(report)
    rows.append((time, violations, unconnected_items))

print(f"{'#':>2}  {'time':<8}  {'violations':>10}  {'unconnected':>11}") # formatting purposes
for i, (when, v, u) in enumerate(rows, start=1):
    print(f"{i:>2}  {when.strftime('%H:%M:%S'):<8}  {v:>10}  {u:>11}")

csv_path = Path(folder) / "results.csv" # save results to a spreadsheet 
with open(csv_path, 'w', newline='') as csvfile:
    results = csv.writer(csvfile)
    results.writerow(["time", "violations", "unconnected"])
    for time, v, u in rows:
        results.writerow([time.isoformat(), v, u])
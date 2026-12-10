# Replay
### A prototype of a PCB design assessment tool. 

Replay scores how a PCB was designed instead of just whether the final board is correct.

Checking a finished design for errors is a solved problem. Replay looks at the history instead: it records a KiCad design session as timestamped snapshots, runs KiCad's design rule check (DRC) on every snapshot, and turns the resulting error counts into a few simple metrics and a score.

This is a prototype built by me as a small experiment rather than a validated assessment tool.

## What it does

1. **Record.** `record.py` watches a KiCad project folder. Every time the board file is saved, it copies the board into a `snapshots/` folder with a timestamp in the name.
2. **Check.** `analyzer.py` runs `kicad-cli pcb drc` on every snapshot, saves each DRC report as JSON, and writes `results.csv` with the number of violations and unconnected items at each save.
3. **Measure.** `metrics.py` reads `results.csv` and computes: number of saves, session length, errors at the end, minutes until zero errors (if it ever got there), setbacks (saves where the error count went up), and a score.
4. **Report.** `report.py` draws an errors-over-time chart for each session and writes a web page comparing two sessions side by side.

## Requirements

- Python 3
- KiCad 10 (the `kicad-cli` tool comes with it)
- Python packages: `watchdog` and `matplotlib`

```
pip install watchdog matplotlib
```

If `kicad-cli` is not on your PATH, the analyzer looks in the usual install location for macOS, Windows, and Linux. You can also point to it directly:

```
export KICAD_CLI="/full/path/to/kicad-cli"
```

## How to run it

Replace the paths with your own KiCad project folders.

```
# 1. Start recording, then design and save in KiCad as usual
python3 record.py "/path/to/your/kicad/project"

# 2. After the session, check every snapshot
python3 analyzer.py "/path/to/your/kicad/project"

# 3. See the numbers for one session
python3 metrics.py "/path/to/your/kicad/project"

# 4. Compare two sessions in a web page (written to Replay/output/report.html)
python3 report.py "/path/to/session_A" "/path/to/session_B"
```

## How the score works

The score is out of 100 and has three parts. "Errors" means DRC violations plus unconnected items.

| Part | Weight | What it measures |
|---|---|---|
| Correctness | 50% | How much the error count dropped between the first save and the last. A session that ends with more errors than it started with gets 0 here. |
| Speed | 25% | How quickly the design reached zero errors. Reaching it at the start earns full points, 60 minutes or more earns none, and never reaching it earns none. |
| Steadiness | 25% | Fewer setbacks is better. 10 or more setbacks earns none. |

The weights (50/25/25) and the cutoffs (60 minutes, 10 setbacks) are my own assumptions. I have not tested them against any outside measure of design skill.

## Example result

Here is an example PCB I designed for the first trial session. It was quite a fascinating process, as I also picked up a bit of knowledge on PCB design.

<img width="662" height="402" alt="Screenshot 2026-12-08 at 01 26 12" src="https://github.com/user-attachments/assets/b080ae2e-b1ae-4a71-97bf-73dd5e0675ed" />

<img width="647" height="400" alt="Screenshot 2026-12-08 at 01 26 47" src="https://github.com/user-attachments/assets/809c60b8-3487-4905-a7e9-c5fe4aea280c" />


I recorded two sessions on a small board with 12 parts.

| | Session A | Session B |
|---|---|---|
| Description | Steady progress | Messy, late fixes (acted out) |
| Saves | 8 | 11 |
| Session length | 53.5 min | 14.2 min |
| Errors at end | 9 | 80 |
| Time to zero errors | never reached | never reached |
| Setbacks | 0 | 4 |
| Score | 62.5 | 15.0 |

Session A is a real session. Session B was acted out on purpose to look messy, so the gap between the scores only shows that the score responds to the difference I created. It says nothing about real designers.

## Current limitations
- The score only counts DRC errors, so deleting the board scores about 100 (reward hacking).
  Planned fix: a completeness term (parts placed vs. parts in the schematic), multiplied into the score.
- Score weights (50/25/25) are untuned guesses; the plan is to learn them from expert-rated sessions.
- Divides by zero if the first snapshot has 0 errors; DRC return codes are not checked yet.
- Very small sample: two sessions, one designer. The score is not shown to predict anything about design skill.
- Session B was acted out, not a real designer's session.
- The score uses the first save as its baseline. A session that starts from an empty board is judged against a low starting error count, so errors can rise as parts are placed. This is a real weakness of the current approach.
- It counts errors only. It does not judge whether a design is good, efficient, or manufacturable.
- Tested on macOS with KiCad 10 only. The recorder and the `kicad-cli` search paths for Windows and Linux are written but not tested.
- Progress is only captured when the user saves. With a single save, the score is meaningless
  (first and final snapshots are the same, and zero errors causes a divide-by-zero), and with
  infrequent saves, mistakes made between saves are invisible, so steadiness is overestimated.
  Planned fix: also take timed snapshots (e.g. every 30 seconds) and mark sessions with fewer
  than a minimum number of snapshots as "insufficient data" instead of scoring them.
- Runs entirely on a local computer. 

## What I'm currently working on
- I have asked some fellow engineers to design more elaborate PCBs and have those sessions recorded. In other words, I am manually collecting training data.
- The next step is to train a small machine learning model on those sessions (one caveat: the current sample is very small)
  
## Possible next steps
- Run the DRC step in the cloud so users only need the recorder installed.
- Skip duplicate snapshots, and test on Windows and Linux.

import csv
import sys
from pathlib import Path
from datetime import datetime

# grading weights
SLOW_MINUTES = 60 # can change: if it takes an hour or more to reach 0 points, this earns no speed points
MAX_SETBACKS = 10 # can change: 10 or more setbacks earns no steadiness points

data = []

def scores(fste, fne, z, stbs):
    correctness = max(0, 1 - fne/fste)
    if z is None:
        speed = 0
    else:
        speed = 1 - min(z/SLOW_MINUTES, 1) 
    steadiness = max(1 - stbs/MAX_SETBACKS, 0) 

    score = (0.5 * correctness + 0.25 * speed + 0.25 * steadiness) * 100 # out of 100 points
    return score

def compute_metrics(folder): # dictionary for reports 
    
    csv_path = Path(folder) / "results.csv"

    with open(csv_path) as f:
        reader = csv.DictReader(f) 
        rows = list(reader)

    # print(rows)

    for row in rows:
        when = datetime.fromisoformat(row["time"])
        v = int(row["violations"])
        u = int(row["unconnected"])
        data.append([when, v, u, v + u]) # error = violations + unconnected

    saves = len(data)
    final_errors = data[-1][3]
    first_errors = data[0][3]

    till_zero = None
    setbacks = 0
    for i in range (len(data)):
        # first time total errors hit zero
        if till_zero is None and data[i][3] == 0:
            till_zero = (data[i][0] - data[0][0]).total_seconds()/60

        # count the number of errors that went up compared with the previous save
        if i > 0 and data[i][3] > data[i-1][3]:
            setbacks += 1

    session_minutes = (data[-1][0] - data[0][0]).total_seconds()/60

    return {
        "times": [item[0] for item in data], # x value: when each save happened
        "totals": [item[3] for item in data], # y value: total errors at each save
        "saves": saves,
        "session_minutes": session_minutes,
        "final_errors": final_errors,
        "minutes_until_zero": till_zero,
        "setbacks": setbacks,
        "score": scores(first_errors, final_errors, till_zero, setbacks),
    }



if __name__ == "__main__":
    folder = sys.argv[1]
    result = compute_metrics(folder)

    print(f"Saves: {result["saves"]}")
    print(f"Session length: {result["session_minutes"]} min")
    print(f"Errors at end: {result["final_errors"]}")
    if result["minutes_until_zero"] is None:
        print("Minutes to zero errors: never reached")
    else:
        print(f"Minutes to zero errors: {result["minutes_until_zero"]}")
    print(f"Setbacks: {result["setbacks"]}")
    print(f"Score: {result["score"]}")


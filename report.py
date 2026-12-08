from metrics import compute_metrics
import matplotlib.pyplot as plt
import numpy as np
import sys


def make_chart(result, title, filename): 

    x = result["times"]
    y = result["totals"]

    plt.title(f"Errors over time, {title}")
    plt.plot(x, y, marker="o")
    plt.xlabel("Time of save")
    plt.ylabel("Total errors (violations + unconnected)")
    plt.savefig(filename)
    plt.show()

    plt.close()

if __name__ == "__main__":
    folder_a = sys.argv[1]
    folder_b = sys.argv[2]
    result_a = compute_metrics(folder_a)
    result_b = compute_metrics(folder_b)
    make_chart(result_a, "Session A", "firstPCB.png")
    make_chart(result_b, "Session B", "secondPCB.png")





import csv

from simulation import Simulation


columns = ("Layout", "Counters", "Served", "Avg wait (min)", "Max wait (min)", "Peak queue")


def compare(people, count):
    rows = []
    for n in range(1, count + 1):
        for layout in ("Single", "Multiple"):
            sim = Simulation(people, n, layout)
            sim.run()
            avg = sum(sim.waits) / sim.served if sim.served else 0
            high = max(sim.waits, default=0)
            rows.append((layout, n, sim.served, f"{avg:.2f}", f"{high:.2f}", sim.peak))
    return rows


def save(path, rows, settings):
    with open(path, "w", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)
        writer.writerow([*columns, "Arrivals/min", "Service/min/counter", "Minutes", "Seed"])
        for row in rows:
            writer.writerow([*row, *settings])

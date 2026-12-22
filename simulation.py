from collections import deque
from math import inf


class Simulation:
    def __init__(self, people, count, layout):
        if count < 1:
            raise ValueError("At least one counter is required")
        if layout not in ("Single", "Multiple"):
            raise ValueError("Choose Single or Multiple")
        self.people = people
        self.count = count
        self.layout = layout
        self.time = 0
        self.arrived = 0
        self.served = 0
        self.waits = []
        self.peak = 0
        self.ends = [inf] * count
        n = 1 if layout == "Single" else count
        self.lines = [deque() for _ in range(n)]

    def join(self):
        i = 0
        if self.layout == "Multiple":
            sizes = [len(line) + (end < inf) for line, end in zip(self.lines, self.ends)]
            i = sizes.index(min(sizes))
        self.lines[i].append(self.people[self.arrived])
        self.arrived += 1

    def start_service(self):
        for i, end in enumerate(self.ends):
            line = self.lines[0] if self.layout == "Single" else self.lines[i]
            if end == inf and line:
                arrival, service = line.popleft()
                self.waits.append(self.time - arrival)
                self.ends[i] = self.time + service
        waiting = self.arrived - len(self.waits)
        self.peak = max(self.peak, waiting)

    def run(self, until=inf):
        if until < self.time:
            return
        while self.served < len(self.people):
            arrival = inf
            if self.arrived < len(self.people):
                arrival = self.people[self.arrived][0]
            end = min(self.ends)
            time = min(arrival, end)
            if time > until:
                self.time = until
                return
            self.time = time
            if end <= arrival:
                i = self.ends.index(end)
                self.ends[i] = inf
                self.served += 1
            else:
                self.join()
            self.start_service()

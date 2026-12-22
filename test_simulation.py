import csv
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import Mock

from customer import customers
from interface import App
from simulation import Simulation
from statistics_report import compare, save


class QueueTests(unittest.TestCase):
    def test_arrivals(self):
        people = customers(4, 1.5, 30, 42)
        self.assertEqual(people, customers(4, 1.5, 30, 42))
        self.assertTrue(people)
        self.assertTrue(all(0 <= t < 30 and s >= 0 for t, s in people))
        self.assertEqual(customers(0, 1, 30, 42), [])
        self.assertEqual(customers(1, 1, 0, 42), [])
        with self.assertRaises(ValueError):
            customers(-1, 1, 30, 42)

    def test_lines(self):
        people = [(0, 10), (1, 2), (2, 1)]
        rows = compare(people, 2)
        self.assertEqual(rows[0][1:], rows[1][1:])
        self.assertEqual(rows[2], ("Single", 2, 3, "0.33", "1.00", 1))
        self.assertEqual(rows[3], ("Multiple", 2, 3, "2.67", "8.00", 1))

    def test_playback(self):
        sim = Simulation([(0, 2), (1, 1), (3, 2)], 1, "Single")
        sim.run(1)
        self.assertEqual((sim.arrived, sim.served, sim.peak), (2, 0, 1))
        sim.run(3)
        self.assertEqual(sim.waits, [0, 1, 0])
        sim.run()
        self.assertEqual((sim.time, sim.served), (5, 3))

    def test_empty_report(self):
        rows = compare([], 8)
        self.assertEqual(len(rows), 16)
        with TemporaryDirectory(dir=".") as folder:
            path = Path(folder) / "report.csv"
            save(path, rows, (0, 1.5, 30, 42))
            with path.open(newline="", encoding="utf-8") as file:
                data = list(csv.reader(file))
        self.assertEqual(len(data), 17)
        self.assertEqual(data[-1], [
            "Multiple", "8", "0", "0.00", "0.00", "0", "0", "1.5", "30", "42"
        ])

    def test_replay_without_selection(self):
        app = Mock()
        app.table.selection.return_value = ()
        App.play(app)
        app.root.after_cancel.assert_not_called()
        app.tick.assert_not_called()

    def test_invalid_settings(self):
        inf = float("inf")
        for args in [(inf, 1, 5), (1, 0, 5), (1, 1, inf), (1, 1, -1),
                     (0, 0, 5), (0, 1, inf)]:
            with self.assertRaises(ValueError):
                customers(*args, 42)
        with self.assertRaises(ValueError):
            Simulation([], 0, "Single")
        with self.assertRaises(ValueError):
            Simulation([], 2, "Unknown")

    def test_earlier_time(self):
        sim = Simulation([(0, 5)], 1, "Single")
        sim.run(3)
        sim.run(1)
        self.assertEqual((sim.time, sim.served), (3, 0))
        sim.run()
        self.assertEqual((sim.time, sim.served), (5, 1))

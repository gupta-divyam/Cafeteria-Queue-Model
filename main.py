import tkinter as tk
from math import inf
from tkinter import filedialog, messagebox, ttk

from customer import customers
from simulation import Simulation
from statistics_report import columns, compare, save


class App:
    def __init__(self, root):
        self.root = root
        root.title("Cafeteria Queue Simulator")
        box = ttk.Frame(root, padding=16)
        box.pack(fill="both", expand=True)
        form = ttk.Frame(box)
        form.pack(fill="x")
        self.inputs = []
        labels = ["Arrivals/min", "Service/min per counter", "Minutes", "Max counters", "Seed"]
        for i, (label, value) in enumerate(zip(labels, [4, 1.5, 30, 4, 42])):
            ttk.Label(form, text=label).grid(row=0, column=i, sticky="w")
            entry = ttk.Entry(form, width=12)
            entry.insert(0, value)
            entry.grid(row=1, column=i, padx=(0, 14), sticky="ew")
            self.inputs.append(entry)
        ttk.Button(form, text="Compare", command=self.compare).grid(row=1, column=5)

        self.title = ttk.Label(box, font=("Helvetica", 15, "bold"))
        self.title.pack(anchor="w", pady=(18, 6))
        self.canvas = tk.Canvas(box, width=740, height=264, bg="#f2f5f7", highlightthickness=0)
        self.canvas.pack(fill="x")
        bar = ttk.Frame(box)
        bar.pack(fill="x", pady=10)
        self.status = ttk.Label(bar)
        self.status.pack(side="left")
        ttk.Button(bar, text="Replay", command=self.play).pack(side="right")
        self.pause = ttk.Button(bar, text="Pause", command=self.toggle)
        self.pause.pack(side="right", padx=6)
        ttk.Label(bar, text="Minutes/sec").pack(side="right", padx=4)
        self.speed = ttk.Combobox(bar, values=[0.25, 1, 5, 20], width=5, state="readonly")
        self.speed.set(1)
        self.speed.pack(side="right")

        results = ttk.Frame(box)
        results.pack(fill="both", expand=True)
        self.table = ttk.Treeview(results, columns=columns, show="headings",
                                  height=8, selectmode="browse")
        scroll = ttk.Scrollbar(results, command=self.table.yview)
        scroll.pack(side="right", fill="y")
        self.table.config(yscrollcommand=scroll.set)
        for name in columns:
            self.table.heading(name, text=name)
            self.table.column(name, width=122, anchor="center")
        self.table.pack(fill="both", expand=True)
        self.table.bind("<<TreeviewSelect>>", self.play)
        foot = ttk.Frame(box)
        foot.pack(fill="x", pady=(10, 0))
        ttk.Label(foot, text="Select a result to watch it. Peak queue counts everyone waiting.").pack(side="left")
        ttk.Button(foot, text="Save CSV", command=self.export).pack(side="right")
        self.timer = None
        self.compare()

    def compare(self):
        try:
            rate = float(self.inputs[0].get())
            speed = float(self.inputs[1].get())
            minutes = int(self.inputs[2].get())
            count = int(self.inputs[3].get())
            seed = int(self.inputs[4].get())
            if not (0 <= rate <= 60 and 0.1 <= speed <= 60 and
                    1 <= minutes <= 120 and 1 <= count <= 8):
                raise ValueError
        except ValueError:
            messagebox.showerror("Check settings", "Use 0–60 arrivals and 0.1–60 services per minute.\n"
                                 "Enter whole numbers for minutes (1–120), counters (1–8) and seed.")
            return
        self.settings = rate, speed, minutes, seed
        self.people = customers(*self.settings)
        self.rows = compare(self.people, count)
        self.table.delete(*self.table.get_children())
        for i, row in enumerate(self.rows):
            self.table.insert("", "end", iid=str(i), values=row)
        key = str(len(self.rows) - 2)
        self.table.selection_set(key)
        self.table.see(key)

    def play(self, event=None):
        selection = self.table.selection()
        if not selection:
            return
        if self.timer is not None:
            self.root.after_cancel(self.timer)
        layout, count = self.rows[int(selection[0])][:2]
        self.sim = Simulation(self.people, count, layout)
        self.title.config(text=f"{layout} line layout   ·   Counters {count}")
        self.pause.config(text="Pause", state="normal")
        self.tick()

    def toggle(self):
        if self.timer is None:
            self.pause.config(text="Pause")
            self.tick()
        else:
            self.root.after_cancel(self.timer)
            self.timer = None
            self.pause.config(text="Resume")

    def tick(self):
        sim = self.sim
        sim.run(sim.time + float(self.speed.get()) / 20)
        self.draw()
        if sim.served == len(self.people):
            self.timer = None
            self.pause.config(text="Done", state="disabled")
        else:
            self.timer = self.root.after(50, self.tick)

    def draw(self):
        sim = self.sim
        canvas = self.canvas
        canvas.delete("all")
        waiting = sum(len(line) for line in sim.lines)
        self.status.config(text=f"{sim.time:.2f} min    Arrived {sim.arrived}    "
                                f"Waiting {waiting}    Served {sim.served}")
        for i, end in enumerate(sim.ends):
            y = (i + 0.5) * 264 / sim.count
            busy = end < inf
            color = "#15745e" if busy else "#526678"
            canvas.create_rectangle(600, y-13, 728, y+13, fill=color, outline="")
            state = "Serving" if busy else "Free"
            canvas.create_text(664, y, text=f"Counter {i+1}   {state}", fill="white")
            if busy:
                canvas.create_oval(570, y-7, 584, y+7, fill=color, outline="")
        for i, line in enumerate(sim.lines):
            y = (i + 0.5) * 264 / len(sim.lines)
            label = f"{len(line)} waiting"
            if len(line) > 25:
                label += " …"
            canvas.create_text(10, y, text=label, anchor="w")
            for j in range(min(25, len(line))):
                x = 540 - 17 * j
                canvas.create_oval(x-6, y-6, x+6, y+6, fill="#3165ab", outline="")

    def export(self):
        path = filedialog.asksaveasfilename(defaultextension=".csv",
                                            filetypes=[("CSV", "*.csv")])
        if path:
            try:
                save(path, self.rows, self.settings)
            except OSError as error:
                messagebox.showerror("Could not save report", str(error))


def main():
    root = tk.Tk()
    App(root)
    root.mainloop()


if __name__ == "__main__":
    main()

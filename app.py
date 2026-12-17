"""habba - a daily habit tracker with a seven-day grid and streaks."""
import datetime as dt
import json
import os
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk

NAME = "habba"


def config_dir():
    if os.name == "nt":
        base = os.environ.get("APPDATA") or os.path.expanduser("~")
    else:
        base = os.path.join(os.path.expanduser("~"), ".config")
    path = os.path.join(base, NAME)
    os.makedirs(path, exist_ok=True)
    return path


def streak(days, today):
    """Consecutive checked days ending today (or yesterday if today is not yet done)."""
    s = set(days)
    d = today
    if d.isoformat() not in s:
        d -= dt.timedelta(days=1)
    n = 0
    while d.isoformat() in s:
        n += 1
        d -= dt.timedelta(days=1)
    return n


def best_streak(days):
    parsed = []
    for x in days:
        try:
            parsed.append(dt.date.fromisoformat(x))
        except ValueError:
            continue
    parsed.sort()
    best = run = 0
    prev = None
    for d in parsed:
        run = run + 1 if prev and (d - prev).days == 1 else 1
        if prev != d:
            best = max(best, run)
        prev = d
    return best


class HabbaApp:
    def __init__(self, root):
        self.root = root
        self.path = os.path.join(config_dir(), "habits.json")
        self.habits = self.load()
        self.today = dt.date.today()
        self.week_start = self.monday(self.today)
        root.title("habba")
        root.minsize(640, 360)
        self.status = tk.StringVar(value="Click a cell to check or uncheck a day.")
        self.selected = None
        self.build()
        self.bind_keys()
        self.render()
        root.protocol("WM_DELETE_WINDOW", self.close)

    @staticmethod
    def monday(d):
        return d - dt.timedelta(days=d.weekday())

    def load(self):
        try:
            with open(self.path, encoding="utf-8") as f:
                data = json.load(f)
            if isinstance(data, list):
                return [h for h in data if isinstance(h, dict) and "name" in h
                        and isinstance(h.get("days", []), list)]
        except (OSError, ValueError):
            pass
        return []

    def save(self):
        try:
            with open(self.path, "w", encoding="utf-8") as f:
                json.dump(self.habits, f, indent=2)
        except OSError:
            self.status.set("Could not write the habits file.")

    def build(self):
        top = ttk.Frame(self.root, padding=(10, 10, 10, 0))
        top.pack(fill="x")
        ttk.Button(top, text="<", width=3, command=lambda: self.shift(-7)).pack(side="left")
        self.title_lbl = ttk.Label(top, font=("TkDefaultFont", 12, "bold"))
        self.title_lbl.pack(side="left", padx=10)
        ttk.Button(top, text=">", width=3, command=lambda: self.shift(7)).pack(side="left")
        ttk.Button(top, text="This week", command=self.go_today).pack(side="left", padx=8)
        ttk.Button(top, text="Add habit", command=self.add).pack(side="right")
        self.grid_frame = ttk.Frame(self.root, padding=10)
        self.grid_frame.pack(fill="both", expand=True)
        bottom = ttk.Frame(self.root, padding=(10, 0, 10, 10))
        bottom.pack(fill="x")
        ttk.Button(bottom, text="Rename", command=self.rename).pack(side="left")
        ttk.Button(bottom, text="Delete", command=self.delete).pack(side="left", padx=6)
        ttk.Label(bottom, textvariable=self.status, foreground="#555").pack(side="right")

    def bind_keys(self):
        r = self.root
        r.bind("<Control-n>", lambda e: self.add())
        r.bind("<Left>", lambda e: self.shift(-7))
        r.bind("<Right>", lambda e: self.shift(7))
        r.bind("<Home>", lambda e: self.go_today())
        r.bind("<Up>", lambda e: self.move_sel(-1))
        r.bind("<Down>", lambda e: self.move_sel(1))
        r.bind("<space>", lambda e: self.toggle_selected_today())
        r.bind("<F2>", lambda e: self.rename())
        r.bind("<Delete>", lambda e: self.delete())
        r.bind("<Control-q>", lambda e: self.close())

    def shift(self, days):
        self.week_start += dt.timedelta(days=days)
        self.render()

    def go_today(self):
        self.week_start = self.monday(dt.date.today())
        self.today = dt.date.today()
        self.render()

    def move_sel(self, step):
        if not self.habits:
            return
        i = 0 if self.selected is None else (self.selected + step) % len(self.habits)
        self.selected = i
        self.render()

    def toggle_selected_today(self):
        if self.selected is not None and self.selected < len(self.habits):
            self.toggle(self.selected, self.today)

    def render(self):
        for w in self.grid_frame.winfo_children():
            w.destroy()
        end = self.week_start + dt.timedelta(days=6)
        self.title_lbl.config(text="%s - %s" % (self.week_start.strftime("%d %b"), end.strftime("%d %b %Y")))
        if not self.habits:
            ttk.Label(self.grid_frame, text="No habits yet. Press Ctrl+N to add your first.").grid(row=0, column=0)
            return
        self.grid_frame.columnconfigure(0, weight=1)
        ttk.Label(self.grid_frame, text="Habit").grid(row=0, column=0, sticky="w")
        for i in range(7):
            d = self.week_start + dt.timedelta(days=i)
            lbl = ttk.Label(self.grid_frame, text=d.strftime("%a\n%d"), anchor="center", justify="center")
            lbl.grid(row=0, column=i + 1, padx=2)
        ttk.Label(self.grid_frame, text="Streak").grid(row=0, column=8, padx=8)
        ttk.Label(self.grid_frame, text="Best").grid(row=0, column=9, padx=4)
        for r, h in enumerate(self.habits, start=1):
            name = ttk.Label(self.grid_frame, text=h["name"], font=("TkDefaultFont", 11, "bold" if r - 1 == self.selected else "normal"))
            name.grid(row=r, column=0, sticky="w", pady=2)
            name.bind("<Button-1>", lambda e, i=r - 1: self.select(i))
            for i in range(7):
                d = self.week_start + dt.timedelta(days=i)
                done = d.isoformat() in h["days"]
                future = d > self.today
                b = tk.Button(self.grid_frame, text="X" if done else "", width=4,
                              bg="#7bc67b" if done else "#eeeeee", relief="groove",
                              state="disabled" if future else "normal",
                              command=lambda i=r - 1, d=d: self.toggle(i, d))
                b.grid(row=r, column=i + 1, padx=2, pady=2)
            ttk.Label(self.grid_frame, text=str(streak(h["days"], self.today))).grid(row=r, column=8)
            ttk.Label(self.grid_frame, text=str(best_streak(h["days"]))).grid(row=r, column=9)

    def select(self, i):
        self.selected = i
        self.render()

    def toggle(self, i, d):
        days = self.habits[i]["days"]
        key = d.isoformat()
        if key in days:
            days.remove(key)
        else:
            days.append(key)
        self.selected = i
        self.save()
        self.render()

    def add(self):
        name = simpledialog.askstring("New habit", "Habit name:", parent=self.root)
        if not name or not name.strip():
            return
        name = name.strip()[:40]
        if any(h["name"].lower() == name.lower() for h in self.habits):
            self.status.set("'%s' already exists." % name)
            return
        self.habits.append({"name": name, "days": []})
        self.selected = len(self.habits) - 1
        self.save()
        self.render()

    def rename(self):
        if self.selected is None:
            self.status.set("Click a habit name first.")
            return
        h = self.habits[self.selected]
        name = simpledialog.askstring("Rename", "New name:", initialvalue=h["name"], parent=self.root)
        if name and name.strip():
            h["name"] = name.strip()[:40]
            self.save()
            self.render()

    def delete(self):
        if self.selected is None:
            self.status.set("Click a habit name first.")
            return
        h = self.habits[self.selected]
        if messagebox.askyesno("Delete", "Delete '%s' and its history?" % h["name"]):
            del self.habits[self.selected]
            self.selected = None
            self.save()
            self.render()

    def close(self):
        self.save()
        self.root.destroy()


def main(_autoclose_ms=None):
    root = tk.Tk()
    HabbaApp(root)
    if _autoclose_ms:
        root.after(_autoclose_ms, root.destroy)
    root.mainloop()


if __name__ == "__main__":
    main()

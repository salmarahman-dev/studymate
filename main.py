"""StudyMate interface: dashboard, weekly planner, tasks, notes, analytics."""

import tkinter as tk
from datetime import date, datetime, timedelta
from tkinter import messagebox
from uuid import uuid4

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure
from matplotlib.ticker import MaxNLocator

from storage import load_data, save_data

BG, PANEL, DARK = "#F5F3F1", "#FFFFFF", "#2C0E10"
INK, MUTED, RED, RED_DARK = "#282122", "#817577", "#A52A3A", "#781C2A"
LINE, PALE = "#EAE3E1", "#F8EAEC"
FONT = "Segoe UI"


class StudyMate(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("StudyMate - Study Planner")
        self.geometry("1200x780")
        self.minsize(900, 620)
        self.configure(bg=BG)
        self.data = load_data()
        self.week_offset = 0
        self.build_shell()
        self.show_page("Dashboard")

    def build_shell(self):
        """Build the persistent navigation and page container."""
        side = tk.Frame(self, bg=DARK, width=220)
        side.pack(side="left", fill="y")
        side.pack_propagate(False)
        tk.Label(side, text="STUDYMATE", bg=DARK, fg="white", font=(FONT, 17, "bold")).pack(anchor="w", padx=22, pady=(30, 3))
        tk.Label(side, text="STUDY WITH INTENTION", bg=DARK, fg="#C49A58", font=(FONT, 8, "bold")).pack(anchor="w", padx=24, pady=(0, 28))
        self.nav = {}
        for name in ("Dashboard", "Weekly calendar", "Study tasks", "Notes", "Analytics"):
            b = tk.Button(side, text=name, anchor="w", command=lambda n=name: self.show_page(n),
                          relief="flat", bd=0, padx=15, pady=12, font=(FONT, 10), cursor="hand2")
            b.pack(fill="x", padx=12, pady=3)
            self.nav[name] = b
        self.content = tk.Frame(self, bg=BG)
        self.content.pack(side="left", fill="both", expand=True)

    def show_page(self, name):
        for key, button in self.nav.items():
            button.configure(bg=RED_DARK if key == name else DARK, fg="white" if key == name else "#D8CECF",
                             activebackground=RED_DARK, activeforeground="white")
        for child in self.content.winfo_children():
            child.destroy()
        {"Dashboard": self.dashboard, "Weekly calendar": self.calendar_page,
         "Study tasks": self.tasks_page, "Notes": self.notes_page,
         "Analytics": self.analytics_page}[name]()

    def heading(self, title, subtitle, add=False):
        top = tk.Frame(self.content, bg=BG)
        top.pack(fill="x", padx=30, pady=(24, 18))
        tk.Label(top, text=title, bg=BG, fg=INK, font=(FONT, 23, "bold")).pack(anchor="w")
        tk.Label(top, text=subtitle, bg=BG, fg=MUTED, font=(FONT, 10)).pack(anchor="w", pady=(4, 0))
        if add:
            self.button(top, "+  Add task", self.task_dialog).pack(side="right", anchor="e")

    def button(self, parent, text, command, color=RED):
        return tk.Button(parent, text=text, command=command, bg=color, fg="white",
                         activebackground=RED_DARK, activeforeground="white", relief="flat",
                         padx=13, pady=9, font=(FONT, 9, "bold"), cursor="hand2")

    def card(self, parent, name, value, detail):
        box = tk.Frame(parent, bg=PANEL, padx=16, pady=14, highlightthickness=1, highlightbackground=LINE)
        tk.Label(box, text=name.upper(), bg=PANEL, fg=MUTED, font=(FONT, 8, "bold")).pack(anchor="w")
        tk.Label(box, text=value, bg=PANEL, fg=RED_DARK, font=(FONT, 22, "bold")).pack(anchor="w", pady=4)
        tk.Label(box, text=detail, bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(anchor="w")
        return box

    def monday(self):
        today = date.today()
        return today - timedelta(days=today.weekday()) + timedelta(weeks=self.week_offset)

    def dashboard(self):
        self.heading("Welcome back", date.today().strftime("%A, %B %d, %Y"), True)
        tasks = self.data["tasks"]
        open_tasks = [t for t in tasks if not t.get("done")]
        today_count = sum(t.get("due") == date.today().isoformat() for t in open_tasks)
        mins = sum(int(t.get("minutes", 0)) for t in tasks if t.get("done"))
        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x", padx=30)
        for args in (("Open tasks", len(open_tasks), "Across all subjects"), ("Due today", today_count, "Today's focus"), ("Study time", f"{mins // 60}h {mins % 60}m", "Completed tasks")):
            self.card(cards, *args).pack(side="left", expand=True, fill="x", padx=(0, 10))
        self.draw_calendar(self.monday(), compact=True)

    def calendar_page(self):
        start = self.monday()
        self.heading("Weekly calendar", f"{start:%B %d} - {(start + timedelta(days=6)):%B %d, %Y}", True)
        self.draw_calendar(start)

    def draw_calendar(self, start, compact=False):
        panel = tk.Frame(self.content, bg=PANEL, padx=14, pady=12, highlightthickness=1, highlightbackground=LINE)
        panel.pack(fill="both", expand=True, padx=30, pady=(18, 24))
        head = tk.Frame(panel, bg=PANEL)
        head.pack(fill="x", pady=(0, 10))
        tk.Label(head, text="THIS WEEK" if compact else "WEEKLY PLANNER", bg=PANEL, fg=INK,
                 font=(FONT, 12, "bold")).pack(side="left")
        if not compact:
            self.button(head, "Next  >", lambda: self.change_week(1), RED_DARK).pack(side="right")
            self.button(head, "<  Previous", lambda: self.change_week(-1), RED_DARK).pack(side="right", padx=5)
        grid = tk.Frame(panel, bg=PANEL)
        grid.pack(fill="both", expand=True)
        for col in range(7):
            grid.grid_columnconfigure(col, weight=1, uniform="day")
        for i in range(7):
            day = start + timedelta(days=i)
            bg = PALE if day == date.today() else "#FAF9F8"
            cell = tk.Frame(grid, bg=bg, highlightthickness=1, highlightbackground=LINE)
            cell.grid(row=0, column=i, sticky="nsew", padx=3)
            tk.Label(cell, text=day.strftime("%a\n%d"), bg=bg, fg=RED if day == date.today() else INK,
                     justify="left", font=(FONT, 10, "bold")).pack(anchor="w", padx=8, pady=8)
            found = [t for t in self.data["tasks"] if t.get("due") == day.isoformat()]
            for task in found[:5]:
                tk.Label(cell, text=task["title"], bg="#E5EFE9" if task.get("done") else PALE,
                         fg=INK, wraplength=105, justify="left", font=(FONT, 8), padx=5, pady=4).pack(fill="x", padx=4, pady=2)
            if not found:
                tk.Label(cell, text="No tasks", bg=bg, fg=MUTED, font=(FONT, 8)).pack(anchor="w", padx=8)
        if compact:
            self.button(panel, "Open weekly calendar", lambda: self.show_page("Weekly calendar"), RED_DARK).pack(anchor="e", pady=(8, 0))

    def change_week(self, amount):
        self.week_offset += amount
        self.show_page("Weekly calendar")

    def tasks_page(self):
        self.heading("Study tasks", "Plan deadlines and study sessions by subject.", True)
        panel = tk.Frame(self.content, bg=PANEL, highlightthickness=1, highlightbackground=LINE)
        panel.pack(fill="both", expand=True, padx=30, pady=(0, 25))
        for task in sorted(self.data["tasks"], key=lambda t: t.get("due", "")):
            row = tk.Frame(panel, bg=PANEL, padx=14, pady=10)
            row.pack(fill="x")
            left = tk.Frame(row, bg=PANEL)
            left.pack(side="left", fill="x", expand=True)
            if task.get("done"):
                title = tk.Canvas(left, height=22, bg=PANEL, highlightthickness=0)
                title.pack(anchor="w", fill="x")
                text_id = title.create_text(0, 11, text=task["title"], anchor="w", fill=RED, font=(FONT, 10, "bold"))
                title.update_idletasks()
                bounds = title.bbox(text_id)
                if bounds:
                    title.create_line(bounds[0], 11, bounds[2], 11, fill=RED, width=2)
            else:
                tk.Label(left, text=task["title"], bg=PANEL, fg=INK, font=(FONT, 10, "bold")).pack(anchor="w")
            tk.Label(left, text=f"{task['subject']}  |  Due {task['due']}  |  {task.get('minutes', 0)} min",
                     bg=PANEL, fg=MUTED, font=(FONT, 8)).pack(anchor="w", pady=(3, 0))
            self.button(row, "Reopen" if task.get("done") else "Complete",
                        lambda t=task: self.toggle_task(t["id"]), "#465F50").pack(side="right", padx=(7, 0))
            self.button(row, "Delete", lambda t=task: self.delete_task(t["id"]), RED_DARK).pack(side="right")
            tk.Frame(panel, bg=LINE, height=1).pack(fill="x", padx=14)
        if not self.data["tasks"]:
            tk.Label(panel, text="No tasks yet. Use Add task to plan your first study session.", bg=PANEL, fg=MUTED).pack(anchor="w", padx=18, pady=20)

    def task_dialog(self):
        win = tk.Toplevel(self)
        win.title("Create study task")
        win.configure(bg=BG)
        win.resizable(False, False)
        win.transient(self)
        win.grab_set()
        tk.Label(win, text="Create a study task", bg=BG, fg=INK, font=(FONT, 17, "bold")).pack(anchor="w", padx=22, pady=(18, 4))
        tk.Label(win, text="Set a deadline and estimated study time.", bg=BG, fg=MUTED, font=(FONT, 9)).pack(anchor="w", padx=22, pady=(0, 10))
        form = tk.Frame(win, bg=PANEL, padx=18, pady=12)
        form.pack(padx=18, fill="x")
        fields = {}
        for label, default in (("Task name", ""), ("Subject", ""), ("Due date (YYYY-MM-DD)", date.today().isoformat()), ("Study minutes", "45")):
            tk.Label(form, text=label, bg=PANEL, fg=INK, font=(FONT, 9, "bold")).pack(anchor="w", pady=(6, 2))
            entry = tk.Entry(form, font=(FONT, 10), width=38)
            entry.insert(0, default)
            entry.pack(fill="x", ipady=5)
            fields[label] = entry

        def submit():
            title, subject = fields["Task name"].get().strip(), fields["Subject"].get().strip()
            due, minutes = fields["Due date (YYYY-MM-DD)"].get().strip(), fields["Study minutes"].get().strip()
            try:
                datetime.strptime(due, "%Y-%m-%d")
                minutes = int(minutes)
                if not title or not subject or minutes < 1:
                    raise ValueError
            except ValueError:
                messagebox.showerror("Check details", "Enter task and subject, a valid YYYY-MM-DD date, and positive study minutes.", parent=win)
                return
            self.data["tasks"].append({"id": uuid4().hex, "title": title, "subject": subject, "due": due, "minutes": minutes, "done": False, "completed_on": None})
            self.persist()
            win.destroy()
            self.show_page("Study tasks")

        self.button(win, "Save task", submit).pack(anchor="e", padx=20, pady=14)

    def toggle_task(self, task_id):
        for task in self.data["tasks"]:
            if task["id"] == task_id:
                task["done"] = not task.get("done", False)
                task["completed_on"] = date.today().isoformat() if task["done"] else None
        self.persist()
        self.show_page("Study tasks")

    def delete_task(self, task_id):
        if messagebox.askyesno("Delete task", "Delete this task? This cannot be undone."):
            self.data["tasks"] = [t for t in self.data["tasks"] if t["id"] != task_id]
            self.persist()
            self.show_page("Study tasks")

    def notes_page(self):
        self.heading("Study notes", "A personal library for the ideas you want to remember.")
        workspace = tk.Frame(self.content, bg=BG)
        workspace.pack(fill="both", expand=True, padx=30, pady=(0, 24))
        library = tk.Frame(workspace, bg=PANEL, width=270, highlightthickness=1, highlightbackground=LINE)
        library.pack(side="left", fill="y", padx=(0, 14))
        library.pack_propagate(False)
        tk.Label(library, text="MY LIBRARY", bg=PANEL, fg=INK, font=(FONT, 10, "bold")).pack(anchor="w", padx=14, pady=(15, 8))
        tk.Label(library, text="Choose a saved note to read or edit it.", bg=PANEL, fg=MUTED,
                 font=(FONT, 8), wraplength=220).pack(anchor="w", padx=14, pady=(0, 8))
        self.note_search = tk.Entry(library, font=(FONT, 9), relief="solid", bd=1)
        self.note_search.pack(fill="x", padx=12, ipady=6)
        self.note_search.bind("<KeyRelease>", lambda _event: self.refresh_notes())
        self.note_search.insert(0, "Search notes...")
        self.note_search.bind("<FocusIn>", self.clear_search_hint)
        self.note_search.bind("<FocusOut>", self.restore_search_hint)
        note_area = tk.Frame(library, bg=PANEL)
        note_area.pack(fill="both", expand=True, padx=7, pady=8)
        self.note_canvas = tk.Canvas(note_area, bg=PANEL, highlightthickness=0)
        scroll = tk.Scrollbar(note_area, orient="vertical", command=self.note_canvas.yview)
        self.note_canvas.configure(yscrollcommand=scroll.set)
        scroll.pack(side="right", fill="y")
        self.note_canvas.pack(side="left", fill="both", expand=True)
        self.note_rows = tk.Frame(self.note_canvas, bg=PANEL)
        self.note_window = self.note_canvas.create_window((0, 0), window=self.note_rows, anchor="nw")
        self.note_rows.bind("<Configure>", lambda _e: self.note_canvas.configure(scrollregion=self.note_canvas.bbox("all")))
        self.note_canvas.bind("<Configure>", lambda e: self.note_canvas.itemconfigure(self.note_window, width=e.width))
        editor = tk.Frame(workspace, bg=PANEL, padx=20, pady=18, highlightthickness=1, highlightbackground=LINE)
        editor.pack(side="left", fill="both", expand=True)
        editor_bar = tk.Frame(editor, bg=PANEL)
        editor_bar.pack(fill="x", pady=(0, 12))
        tk.Label(editor_bar, text="WRITE OR EDIT A NOTE", bg=PANEL, fg=INK,
                 font=(FONT, 10, "bold")).pack(side="left")
        self.save_note_button = self.button(editor_bar, "Save note", self.save_note)
        self.save_note_button.pack(side="right")
        self.delete_note_button = self.button(editor_bar, "Delete note", self.delete_note, "#6C5558")
        self.delete_note_button.pack(side="right", padx=(0, 7))
        self.delete_note_button.configure(state="disabled")
        tk.Label(editor, text="NOTE TITLE", bg=PANEL, fg=MUTED, font=(FONT, 8, "bold")).pack(anchor="w")
        self.note_title = tk.Entry(editor, font=(FONT, 15, "bold"), relief="flat", fg=INK)
        self.note_title.pack(fill="x", ipady=8, pady=(3, 5))
        self.note_date = tk.Label(editor, text="New note", bg=PANEL, fg=MUTED, font=(FONT, 8))
        self.note_date.pack(anchor="w", pady=(0, 12))
        tk.Frame(editor, bg=LINE, height=1).pack(fill="x", pady=(0, 12))
        self.note_body = tk.Text(editor, wrap="word", font=(FONT, 10), bg="#FCFBFA", fg=INK,
                                 padx=12, pady=12, relief="flat", undo=True, spacing1=3, spacing3=5)
        self.note_body.pack(fill="both", expand=True)
        actions = tk.Frame(editor, bg=PANEL)
        actions.pack(fill="x", pady=(12, 0))
        self.button(actions, "New note", self.new_note, RED_DARK).pack(side="left")
        tk.Label(actions, text="New note starts blank. Select a saved note to edit it.",
                 bg=PANEL, fg=MUTED, font=(FONT, 8)).pack(side="left", padx=10)
        self.current_note = None
        self.refresh_notes()

    def refresh_notes(self):
        if not hasattr(self, "note_rows"):
            return
        query = self.note_search.get().strip().lower()
        if query == "search notes...":
            query = ""
        for child in self.note_rows.winfo_children():
            child.destroy()
        self.visible_notes = [note for note in self.data["notes"]
                              if query in note.get("title", "").lower() or query in note.get("body", "").lower()]
        for note in self.visible_notes:
            row = tk.Frame(self.note_rows, bg=PALE if note is self.current_note else PANEL,
                           highlightthickness=1, highlightbackground=LINE, padx=8, pady=7)
            row.pack(fill="x", padx=3, pady=4)
            title = tk.Label(row, text=note.get("title", "Untitled"), bg=row["bg"], fg=INK,
                             font=(FONT, 9, "bold"), anchor="w", wraplength=205, justify="left", cursor="hand2")
            title.pack(fill="x")
            meta = tk.Label(row, text=note.get("updated", ""), bg=row["bg"], fg=MUTED,
                            font=(FONT, 8), anchor="w", cursor="hand2")
            meta.pack(fill="x", pady=(3, 6))
            for widget in (row, title, meta):
                widget.bind("<Button-1>", lambda _event, item=note: self.select_note(item))
        if not self.visible_notes:
            tk.Label(self.note_rows, text="No notes yet. Choose New note to begin.", bg=PANEL,
                     fg=MUTED, font=(FONT, 9), wraplength=220).pack(anchor="w", padx=10, pady=12)

    def clear_search_hint(self, _event):
        if self.note_search.get() == "Search notes...":
            self.note_search.delete(0, "end")

    def restore_search_hint(self, _event):
        if not self.note_search.get().strip():
            self.note_search.insert(0, "Search notes...")
        self.refresh_notes()

    def save_note(self):
        title, body = self.note_title.get().strip(), self.note_body.get("1.0", "end-1c").strip()
        if not title or not body:
            messagebox.showinfo("Incomplete note", "Add both a title and some note text before saving.")
            return
        is_new = self.current_note is None
        if is_new:
            self.current_note = {"title": title, "body": body, "updated": date.today().isoformat()}
            self.data["notes"].insert(0, self.current_note)
        else:
            self.current_note.update(title=title, body=body, updated=date.today().isoformat())
        self.persist()
        # Clear any active search so a newly saved note is immediately visible.
        if is_new:
            self.note_search.delete(0, "end")
        self.refresh_notes()
        # Saving finishes this note and prepares a clean editor for the next one.
        self.current_note = None
        self.note_title.delete(0, "end")
        self.note_body.delete("1.0", "end")
        self.note_date.configure(text=f"Saved {date.today().strftime('%b %d, %Y')} - ready for a new note")
        self.save_note_button.configure(text="Save note")
        self.note_title.focus_set()

    def select_note(self, note):
        self.current_note = note
        self.note_title.delete(0, "end")
        self.note_title.insert(0, note.get("title", ""))
        self.note_body.delete("1.0", "end")
        self.note_body.insert("1.0", note.get("body", ""))
        self.note_date.configure(text=f"Editing note from {note.get('updated', '')}")
        self.save_note_button.configure(text="Save changes")
        self.delete_note_button.configure(state="normal")
        self.refresh_notes()

    def new_note(self):
        self.current_note = None
        self.note_search.delete(0, "end")
        self.note_title.delete(0, "end")
        self.note_body.delete("1.0", "end")
        self.note_date.configure(text="New note")
        self.save_note_button.configure(text="Save note")
        self.delete_note_button.configure(state="disabled")

    def delete_note(self):
        note = self.current_note
        if note is None:
            return
        if messagebox.askyesno("Delete note", "Delete this note? This cannot be undone."):
            self.data["notes"].remove(note)
            self.persist()
            if self.current_note is note:
                self.new_note()
            self.refresh_notes()

    def analytics_page(self):
        done = [t for t in self.data["tasks"] if t.get("done")]
        minutes = sum(int(t.get("minutes", 0)) for t in done)
        self.heading("Study analytics", "A clear view of your plan and the progress you make.")
        cards = tk.Frame(self.content, bg=BG)
        cards.pack(fill="x", padx=30)
        for item in (("Completed", len(done), "Tasks finished"), ("Study hours", f"{minutes / 60:.1f}", "Estimated time"), ("Notes", len(self.data["notes"]), "Saved notes")):
            self.card(cards, *item).pack(side="left", expand=True, fill="x", padx=(0, 10))
        panel = tk.Frame(self.content, bg=PANEL, padx=18, pady=16, highlightthickness=1, highlightbackground=LINE)
        panel.pack(fill="both", expand=True, padx=30, pady=22)
        chart_head = tk.Frame(panel, bg=PANEL)
        chart_head.pack(fill="x")
        tk.Label(chart_head, text="Weekly activity", bg=PANEL, fg=INK, font=(FONT, 13, "bold")).pack(side="left")
        legend = tk.Frame(chart_head, bg=PANEL)
        legend.pack(side="right")
        for label, color in (("Planned", "#D9D0CE"), ("Completed", RED)):
            tk.Label(legend, text=f"■ {label}", bg=PANEL, fg=color, font=(FONT, 9, "bold")).pack(side="left", padx=7)
        tk.Label(panel, text="Each day's tasks are grouped by due date and current status.", bg=PANEL, fg=MUTED, font=(FONT, 9)).pack(anchor="w", pady=(4, 8))
        start = self.monday()
        planned, finished = [], []
        for i in range(7):
            key = (start + timedelta(days=i)).isoformat()
            # A task belongs to exactly one series for its due date: planned or completed.
            day_tasks = [task for task in self.data["tasks"] if task.get("due") == key]
            planned.append(sum(not task.get("done", False) for task in day_tasks))
            finished.append(sum(bool(task.get("done", False)) for task in day_tasks))
        labels = [(start + timedelta(days=i)).strftime("%a\n%d") for i in range(7)]

        # Matplotlib creates a crisp, resizable grouped bar chart embedded in Tkinter.
        figure = Figure(figsize=(8, 3.5), dpi=100, facecolor=PANEL)
        figure.set_tight_layout(True)
        axis = figure.add_subplot(111)
        axis.set_facecolor(PANEL)
        axis.title.set_fontfamily(FONT)
        positions = list(range(7))
        bar_width = 0.34
        axis.bar([p - bar_width / 2 for p in positions], planned, bar_width,
                 label="Planned", color="#D9D0CE", edgecolor="none")
        axis.bar([p + bar_width / 2 for p in positions], finished, bar_width,
                 label="Completed", color=RED, edgecolor="none")
        axis.set_xticks(positions, labels)
        axis.set_ylim(bottom=0)
        axis.set_ylabel("Number of tasks", color=MUTED, fontsize=9)
        axis.yaxis.set_major_locator(MaxNLocator(integer=True))
        axis.set_axisbelow(True)
        axis.grid(axis="y", color=LINE, linewidth=0.8)
        axis.spines["top"].set_visible(False)
        axis.spines["right"].set_visible(False)
        axis.spines["left"].set_color(LINE)
        axis.spines["bottom"].set_color(LINE)
        axis.tick_params(colors=MUTED, labelsize=9, length=0, pad=8)
        axis.legend(frameon=False, loc="upper left", ncols=2, fontsize=9)
        for label in axis.get_legend().get_texts():
            label.set_fontfamily(FONT)
        for label in [axis.xaxis.label, axis.yaxis.label, *axis.get_xticklabels(), *axis.get_yticklabels()]:
            label.set_fontfamily(FONT)
        for bars in axis.containers:
            axis.bar_label(bars, padding=3, fontsize=8, color=INK, fontfamily=FONT)
        if not any(planned) and not any(finished):
            axis.text(0.5, 0.48, "No activity this week yet", transform=axis.transAxes,
                      ha="center", va="center", color=MUTED, fontsize=11)
            axis.text(0.5, 0.39, "Add tasks or complete a task to see your progress",
                      transform=axis.transAxes, ha="center", va="center", color=MUTED, fontsize=9)
        chart = FigureCanvasTkAgg(figure, master=panel)
        chart_widget = chart.get_tk_widget()
        chart_widget.configure(bg=PANEL, highlightthickness=0)
        chart_widget.pack(fill="both", expand=True)
        chart.draw()

    def persist(self):
        try:
            save_data(self.data)
        except OSError as exc:
            messagebox.showerror("Save failed", f"Could not save your data.\n{exc}")


# Entry point: run this file to launch StudyMate.
if __name__ == "__main__":
    StudyMate().mainloop()

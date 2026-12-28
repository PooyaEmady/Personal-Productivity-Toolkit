import customtkinter as ctk
from tkinter import messagebox
from datetime import date, datetime
from storage import load_tasks, save_tasks

ctk.set_appearance_mode('dark')
ACCENT = '#87364e'

class StudyPlanner(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title('StudyPlanner')
        self.geometry('850x690')
        self.minsize(650, 600)
        self.configure(fg_color='#151419')
        self.tasks = load_tasks()
        self.remaining = 50 * 60
        self.running = False
        self.timer_job = None
        ctk.CTkLabel(self, text='StudyPlanner', font=('Segoe UI', 30, 'bold')).pack(pady=(20, 0))
        ctk.CTkLabel(self, text='Plan your day, one session at a time.', text_color='#aaa3af').pack(pady=(0, 12))
        form = ctk.CTkFrame(self)
        form.pack(fill='x', padx=24, pady=8)
        self.day = ctk.CTkEntry(form, placeholder_text='YYYY-MM-DD')
        self.day.insert(0, date.today().isoformat())
        self.day.grid(row=0, column=0, padx=8, pady=8, sticky='ew')
        self.kind = ctk.CTkOptionMenu(form, values=['Study', 'Project', 'Class', 'Power outage'], fg_color=ACCENT)
        self.kind.grid(row=0, column=1, padx=8, pady=8, sticky='ew')
        self.name = ctk.CTkEntry(form, placeholder_text='Task name')
        self.name.grid(row=1, column=0, columnspan=2, padx=8, pady=8, sticky='ew')
        self.start = ctk.CTkEntry(form, placeholder_text='Start HH:MM')
        self.start.grid(row=2, column=0, padx=8, pady=8, sticky='ew')
        self.end = ctk.CTkEntry(form, placeholder_text='End HH:MM')
        self.end.grid(row=2, column=1, padx=8, pady=8, sticky='ew')
        for i in range(2): form.grid_columnconfigure(i, weight=1)
        ctk.CTkButton(form, text='Add task', command=self.add, fg_color=ACCENT).grid(row=3, column=0, padx=8, pady=8, sticky='ew')
        ctk.CTkButton(form, text='Show selected date', command=self.refresh).grid(row=3, column=1, padx=8, pady=8, sticky='ew')
        self.summary = ctk.CTkLabel(self, text='')
        self.summary.pack()
        self.progress = ctk.CTkProgressBar(self, progress_color=ACCENT)
        self.progress.pack(fill='x', padx=30, pady=5)
        self.items = ctk.CTkScrollableFrame(self)
        self.items.pack(fill='both', expand=True, padx=24, pady=8)
        timer = ctk.CTkFrame(self)
        timer.pack(fill='x', padx=24, pady=(5, 20))
        self.clock = ctk.CTkLabel(timer, text='50:00', font=('Segoe UI', 32, 'bold'))
        self.clock.pack(pady=5)
        buttons = ctk.CTkFrame(timer, fg_color='transparent')
        buttons.pack(pady=8)
        for label, action in [('Start', self.run_timer), ('Pause', self.pause), ('Reset', self.reset)]:
            ctk.CTkButton(buttons, text=label, width=90, command=action, fg_color=ACCENT).pack(side='left', padx=5)
        self.refresh()

    def add(self):
        try:
            day = date.fromisoformat(self.day.get()).isoformat()
            start = datetime.strptime(self.start.get(), '%H:%M').strftime('%H:%M')
            end = datetime.strptime(self.end.get(), '%H:%M').strftime('%H:%M')
            if end <= start or not self.name.get().strip(): raise ValueError
        except ValueError:
            messagebox.showerror('Invalid input', 'Enter a valid date, task name and time range.')
            return
        self.tasks.append(dict(day=day, name=self.name.get().strip(), kind=self.kind.get(), start=start, end=end, done=False))
        save_tasks(self.tasks)
        self.name.delete(0, 'end')
        self.refresh()

    def refresh(self):
        for widget in self.items.winfo_children(): widget.destroy()
        selected = [t for t in self.tasks if t['day'] == self.day.get()]
        selected.sort(key=lambda t: t['start'])
        work = [t for t in selected if t['kind'] != 'Power outage']
        done = sum(t['done'] for t in work)
        self.summary.configure(text=f'{done} / {len(work)} tasks completed')
        self.progress.set(done / len(work) if work else 0)
        if not selected: ctk.CTkLabel(self.items, text='No tasks for this date.').pack(pady=20)
        for task in selected:
            row = ctk.CTkFrame(self.items)
            row.pack(fill='x', pady=4)
            label = f"{task['start']}–{task['end']}  |  {task['kind']}  |  {task['name']}"
            check = ctk.CTkCheckBox(row, text=label, command=lambda t=task: self.toggle(t), fg_color=ACCENT)
            check.pack(side='left', padx=8, pady=10)
            if task['done']: check.select()
            if task['kind'] == 'Power outage': check.configure(state='disabled')
            ctk.CTkButton(row, text='Delete', width=60, fg_color='#45343b', command=lambda t=task: self.delete(t)).pack(side='right', padx=8)

    def toggle(self, task):
        task['done'] = not task['done']
        save_tasks(self.tasks)
        self.refresh()

    def delete(self, task):
        if messagebox.askyesno('Delete task', 'Remove this task?'):
            self.tasks.remove(task)
            save_tasks(self.tasks)
            self.refresh()

    def run_timer(self):
        if not self.running and self.remaining > 0:
            self.running = True
            self.timer_job = self.after(1000, self.tick)

    def tick(self):
        self.timer_job = None
        if not self.running: return
        self.remaining -= 1
        self.update_clock()
        if self.remaining == 0:
            self.running = False
            messagebox.showinfo('StudyPlanner', 'Session completed!')
        else:
            self.timer_job = self.after(1000, self.tick)

    def pause(self):
        self.running = False
        if self.timer_job is not None:
            self.after_cancel(self.timer_job)
            self.timer_job = None

    def reset(self):
        self.pause()
        self.remaining = 3000
        self.update_clock()

    def update_clock(self):
        minutes, seconds = divmod(self.remaining, 60)
        self.clock.configure(text=f'{minutes:02}:{seconds:02}')

if __name__ == '__main__':
    StudyPlanner().mainloop()

# StudyPlanner

A small desktop app for planning study sessions, classes, projects and power outages. It includes daily task tracking and a 50-minute focus timer.

## Run

```bash
pip install -r requirements.txt
python main.py
```

Enter a date (YYYY-MM-DD), task name and start/end times (24-hour format). Select a date to see its tasks. Mark finished tasks or delete them. Power outages are displayed as schedule blocks and do not count toward progress. Tasks are saved locally in `.studyplanner.json` in your home directory. The timer can be started, paused and reset independently of tasks.

Version 0.1 uses manual scheduling; it does not automatically resolve overlapping tasks.

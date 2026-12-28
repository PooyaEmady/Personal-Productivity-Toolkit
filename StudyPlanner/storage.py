import json
from pathlib import Path

FILE = Path.home() / '.studyplanner.json'

def load_tasks():
    if not FILE.exists():
        return []
    return json.loads(FILE.read_text(encoding='utf-8'))

def save_tasks(tasks):
    temp = FILE.with_suffix('.tmp')
    temp.write_text(json.dumps(tasks, ensure_ascii=False, indent=2), encoding='utf-8')
    temp.replace(FILE)

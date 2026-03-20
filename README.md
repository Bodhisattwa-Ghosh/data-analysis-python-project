# Tkinter + SQLite Data Analytics Demo

Small desktop app that stores transactions in SQLite, shows them in a table, and renders quick analytics using only the Python standard library (no external dependencies).

## Features
- Add transactions (date, category, amount, note) to SQLite.
- View records in a scrollable table.
- Live stats: count, total, average.
- Visualize totals by category (bars) and by month (line) drawn with Tk canvases.
- Seed the database with 10 sample rows to explore instantly.

## Run it
```bash
python app.py
```

Optionally use a virtual environment (not required because there are no extra packages):
```bash
python -m venv .venv
.venv\Scripts\activate
python app.py
```

## Notes
- Database lives at `data/app.db` and is created automatically.
- The UI is pure Tkinter; no matplotlib or third-party installs needed.

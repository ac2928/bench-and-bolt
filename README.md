# Bench & Bolt Repair Queue

A small staff app for a fictional bike-repair shop. The coordinator enters a walk-in repair request, sees all requests in one queue (oldest first), accepts, declines or completes them, and can flag a pending request as **Needs follow-up**. Requests are saved in SQLite, so they survive a restart.

All customer names and data are fictional practice data.

## Run it

You need **Python 3.12+**.

**Mac / Linux**
```sh
git clone https://github.com/ac2928/bench-and-bolt
cd bench-and-bolt
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m flask --app app run --port 8000
```

**Windows (PowerShell)**
```powershell
git clone https://github.com/ac2928/bench-and-bolt
cd bench-and-bolt
py -m venv .venv
.venv\Scripts\python -m pip install -r requirements.txt
.venv\Scripts\python -m flask --app app run --port 8000
```

Open **http://127.0.0.1:8000/queue**. Press **Ctrl+C** in the terminal to stop.

## Try it

1. Click **+ New repair request**. Enter Rider 20, city, "Brakes squeak". It is saved as **Pending review**.
2. On the request page, click **Mark needs follow-up**. The queue shows it too.
3. Click **Mark Accepted**. The follow-up flag is now locked but still visible.
4. Click **Mark Completed**.
5. Stop the app and start it again. The request is still there with the same status.
6. Try a blank problem or a problem over 240 characters. Nothing is saved and you see an error.

## Status rules

```
Pending review ──► Accepted ──► Completed (final)
       │
       └────────► Declined (final)
```
Pending review → Completed is rejected. Accepted means the shop will take the job; it does not book a time or charge anything.

## Run the checks

```sh
.venv/bin/python -m pip install black pylint
.venv/bin/python -m pytest
.venv/bin/python -m black --check app tests
.venv/bin/python -m pylint app tests
```
Windows: use `.venv\Scripts\python` instead of `.venv/bin/python`.

## Limits

- Local staff-only prototype. There is no login, so it must not be put on the public internet as is.
- No real names, phone numbers, prices, payments or appointment booking.

## Where to look

- `app/validation.py`: checks a new request
- `app/status.py`: allowed status changes and the follow-up rule
- `app/db.py`: SQLite saving and loading
- `app/intake.py`, `app/queue.py`: pages and routes
- `tests/`: automated checks
- [SPEC.md](SPEC.md): plan, checks and who built what
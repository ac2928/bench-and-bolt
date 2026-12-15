# Bench & Bolt Repair Queue: Project Record

## Project & status

- **Team:** Aarav Chopra (ac2928), Nandish (Denandis)
- **Repo:** https://github.com/ac2928/bench-and-bolt
- **Customer (simulated):** Maya Chen, Bench & Bolt bike repair, from `customer-kit/scenarios/repair-shop.md`
- **Customer agreement:** [customer-kit/CUSTOMER-NOTES.md](customer-kit/CUSTOMER-NOTES.md)
- **Status:** Review 4 (Improve and hand off). Workflow, follow-up flag, README setup and simulated customer acceptance done. Waiting on a classmate's issue for the final fix and retest.
- All customer names, data and quotes are fictional. All records are synthetic.

---

## 1 Plan

### Customer need
Repair requests arrive on scraps of paper and in messages. Maya needs one queue so staff can review a request and give an honest status.

### Two scope options compared
| | A · Staff intake | B · Rider intake |
|---|---|---|
| Who enters requests | Shop coordinator | Riders, through a public form |
| What's built | Intake form + queue + status updates | Public form + rider receipt + coordinator queue |
| Extra risk | Small | Needs a permission boundary so riders can't change status |

**Chosen: A, Staff intake.** Reason: better if staff handle entry, to avoid customer confusion; staff catch mistakes at the counter.
**Tradeoff:** riders can't submit or check status online yet.

### Stories and checks
| # | Story | Success check | Failure check |
|---|---|---|---|
| 1 | **Enter a request.** As the coordinator, I enter a walk-in request. | A valid request is saved with status Pending review. | Blank problem, bike type not city/road/other, or overlong text creates **no** record and shows a clear error. Preferred day is never shown as "confirmed." |
| 2 | **See the queue.** As the coordinator, I see all requests, oldest first. | Queue shows the exact values entered. | After the app is restarted, the requests are still there. |
| 3 | **Make a decision.** As the coordinator, I accept, decline or complete a request. | Allowed moves work and the queue updates. | Completing a Pending request is rejected. Changing a Completed or Declined request is rejected. |
| 4 | **Give an honest answer.** As the coordinator, I open one request to tell a rider where it stands. | Detail page shows the same status as the queue and a clear next step. | Page never says "booked" or "paid." |

### Data
| Field | Rule |
|---|---|
| id | Generated automatically |
| rider_label | Synthetic label only, e.g. "Rider 12" |
| bike_type | `city`, `road` or `other` |
| problem | Required, 1–240 non-blank characters |
| preferred_day | Optional, ≤ 40 characters; a wish, not a booking |
| status | See status rules |
| created_order | Used to sort oldest first |

### Status rules
```
Pending review ──► Accepted ──► Completed (final)
       │
       └────────► Declined (final)
```
- Pending review → Completed is **rejected**.
- Accepted means "we'll take the job." It does **not** book a time or charge money.

### Out of scope (deferred)
Public rider form (Option B), real names/phones/emails/addresses, prices/quotes/payments, appointment booking, parts inventory, messaging.

### Architecture sketch
```
Browser (coordinator)
   │
Flask app (app.py: routes / pages)
   │
validation.py: checks a new request (Aarav)
status.py: allowed status changes (Nandish)
db.py: saves and loads requests (Nandish)
   │
SQLite database (requests table), so data survives restart
```
Stack: Python 3.12, Flask, SQLite, pytest, Playwright for browser checks. Same tools as the course labs. Each member works in separate files to avoid merge conflicts.

### Who does what
| | Aarav (Member A) | Nandish (Member B) |
|---|---|---|
| Design | Intake form page and error messages | Queue page and request detail page |
| Development | Project setup, form route, `validation.py` (Story 1) | `db.py`, `status.py`, queue + detail + status routes (Stories 2–4) |
| QA | `tests/test_validation.py`: valid and invalid input | `tests/test_status.py` + restart persistence test |
| Cross-review | Reviews Nandish's pull requests | Reviews Aarav's pull requests |

### Task checklist: First slice (due Thu Nov 19)

**Aarav (Member A)**
- [ ] Set up the project: `app.py`, `requirements.txt`, `tests/` folder, GitHub Actions running pytest
- [ ] Branch `aarav/intake`
- [ ] `validation.py`: reject blank problem, problem over 240 characters, bike type not city/road/other, preferred day over 40 characters
- [ ] Intake form page `/new` that shows clear errors and saves nothing when input is invalid
- [ ] `tests/test_validation.py`: one passing test and one failing-input test per rule
- [ ] Open a pull request and ask Nandish to review
- [ ] Review Nandish's pull request

**Nandish (Member B)**
- [ ] Accept the GitHub collaborator invite and clone the repo
- [ ] Read this SPEC and `customer-kit/CUSTOMER-NOTES.md`, then comment "approved" (or suggest changes) on the plan issue
- [ ] Branch `nandish/queue`
- [ ] `db.py`: create the SQLite `requests` table with the fields above; functions to save one request and list all requests oldest first
- [ ] `status.py`: one function that says whether a status change is allowed (Pending review → Accepted/Declined, Accepted → Completed; everything else rejected)
- [ ] Queue page `/queue` showing all requests oldest first
- [ ] Detail page `/requests/<id>` showing status and next step (never "booked" or "paid")
- [ ] Accept / Decline / Complete buttons that use `status.py` and reject illegal changes
- [ ] `tests/test_status.py`: every allowed and rejected change; a test that data is still there after restarting the app
- [ ] Open a pull request and ask Aarav to review
- [ ] Review Aarav's pull request

### Help received
- Customer kit and scenario from the instructor.
- AI (Claude) role-played the simulated customer and helped draft this plan. Simulated customer agreement is **not** peer review.
- Plan drafted by Aarav with Nandish's agreement (he was at work); Nandish to confirm on GitHub.

---

## 2 First slice

**Status:** Working. A request is saved, shows in the queue, and changes status by the agreed rules. Merged in PR #2 and PR #3.

### Who built what
| Part | Built and checked by | Where |
|---|---|---|
| Project setup, CI (Black, Pylint, pytest), intake form `/new`, `validation.py`, tests | Aarav (Member A) | PR #2 |
| `status.py`, `db.py` (SQLite), queue `/queue`, request page `/requests/<id>`, status buttons, tests | Aarav (built Member B's planned part, since it was not in the repo in time for the first slice) | PR #3 |
| Queue dashboard mockup (used in the design experiment below) | Nandish | Shared with the team, not in the repo |
| Review of PR #3 | Nandish | Requested, pending |

### Checks
Automated: 39 tests pass (`tests/`), Black clean, Pylint 10/10, GitHub Actions passing on PR #3.

| Check | Expected | Actual |
|---|---|---|
| Valid request (Rider 12, city, "Flat rear tire") | Saved as Pending review, shown in queue with exact values | Pass |
| Blank problem, unsupported bike type, problem over 240 characters | No record saved, clear error | Pass |
| Two requests entered | Queue shows oldest first | Pass |
| Pending review → Completed | Rejected, status unchanged | Pass (400) |
| Change a Declined or Completed request | Rejected | Pass |
| Restart the app (new app, same database) | Requests still there | Pass |
| Request page | Same status as queue, clear next step, never "booked" or "paid" | Pass |
| Browser: saved 3 requests, moved them to Accepted, Completed and Declined, restarted the app | All still there with the same status | Pass |

### Design experiment
We compared two queue designs:
1. A plain table showing only the agreed fields (built).
2. Nandish's styled dashboard mockup.

We kept the plain table for the first slice, because the mockup used fields outside the agreed data (rider name, phone, bike make/model, color), and the customer agreement says no real contact details. Styling ideas from the mockup can be added later using only the agreed fields.

### Help received
- AI (Claude) helped explain steps and draft code and tests. Aarav ran and checked everything himself.
- The simulated customer agreement is not peer review.

**Next:** Review 3, the customer's change request (Needs follow-up flag).

## 3 Integrated

**Status:** The whole workflow works, and the customer's one change (Needs follow-up flag) is built in PR #4.

### Customer change request
Maya asked: "Could I mark a pending inquiry **Needs follow-up**, so I can find the questions I still need to ask?"
- **Decision:** Make it now. It is small and does not change the status rules.
- **Impact estimate:** Data: one new yes/no column (default No; older databases get it automatically). Interface: one column in the queue, one line and one button on the request page. Checks: 8 new tests.
- **Agreed rules:** Not a new status. Starts as No. Can be set or cleared only while Pending review; after that it stays visible but locked. Survives restart. Queue and request page match. Status rules unchanged.

### Whole workflow check (browser, Dec 4)
| Step | Expected | Actual |
|---|---|---|
| Create Rider 14, city, "Gear skip on hills", Tuesday | Saved as #4, Pending review, shown in queue | Pass |
| Mark needs follow-up, clear it, mark it again | Queue and request page both show the same value | Pass |
| Mark Accepted | Next step says no time reserved and nothing charged; follow-up locked, still Yes | Pass |
| Mark Completed | Completed in queue and request page | Pass |
| Restart the app | #4 still Completed with Needs follow-up | Pass |
| Rejected: send Pending → Completed for #5 directly | 400 "That status change is not allowed."; #5 stays Pending review | Pass |
| Rejected: change the flag on Completed #4 directly | 400 "Follow-up can only be changed while Pending review."; flag unchanged | Pass |
| Handoff: request page | Same status as queue, clear next step, never "booked" or "paid" | Pass |

Automated: 47 tests pass (`tests/test_follow_up.py` adds 8), Black clean, Pylint 10/10, GitHub Actions passing on PR #4.

### Who built and checked what
| Part | Who | Where |
|---|---|---|
| Follow-up flag code, tests, browser checks | Aarav | PR #4 |
| Teammate check of PR #4 | Nandish | Requested, pending |

### Real peer observations
Pending. A classmate will try the app, and their notes go here, kept separate from the simulated customer and AI help.

### Help received
- AI (Claude) helped draft code, tests and this record. Aarav ran every check himself.
- The change request comes from the instructor's customer kit. Simulated customer agreement is not peer review.

**Next:** Review 4, a real peer issue, a change, a retest and the handoff.

## 4 Improve and hand off

**Selected revision:** `main` (after PR #4) · **Setup and task:** [README.md](README.md) (Mac and Windows steps, plus a "Try it" task)
**Task given to classmates (Dec 5, class review post):** make a repair request, flag it for follow-up, accept it, complete it, then open an issue with what you tried, anything confusing, and one thing to change.

### Real peer review
- **Issue:** Pending. Waiting on a classmate.
- **Fix:** Pending.
- **Retest:** Pending.

### Simulated customer acceptance (AI role-play, not a real review)
On Dec 6 I showed the simulated customer (Maya, from the customer kit) my evidence for each story:
| Story | What I showed | Customer's response |
|---|---|---|
| Intake + decision | Rider 14 city bike: Pending review → Accepted → Completed | Met |
| Rejected action | Pending → Completed for #5 rejected (400), status unchanged | Met |
| Restart | Requests and statuses kept after restarting the app | Met |
| Follow-up flag | Set, cleared, locked after Accepted, kept after restart | Met |
| Handoff | Request page shows the next step, never "booked" or "paid" | Met |

**Result:** conditional acceptance. Still unverified: an outside person running it from the README, the teammate's check, and no login (local staff use only). Recorded in [CUSTOMER-NOTES.md](customer-kit/CUSTOMER-NOTES.md).

### Tests
47 automated tests pass (`tests/`), Black clean, Pylint 10/10, GitHub Actions passing on `main`.

### Who built and checked what
| Part | Built by | Checked by |
|---|---|---|
| Plan, customer conversation, repo setup, CI | Aarav | Simulated customer (plan only) |
| Intake form and validation (PR #2) | Aarav | Tests + browser (Aarav) |
| Saving, queue, status rules (PR #3) | Aarav | Tests + browser (Aarav); Nandish's review requested |
| Follow-up flag (PR #4) | Aarav | Tests + browser + rejected-action checks (Aarav); Nandish's check requested |
| Queue dashboard mockup | Nandish | Compared in the section 2 design experiment |
| README setup and try-it task | Aarav | Classmate retest pending |

### Still needs work
- No login, so it is safe only as a local staff tool, not on the public internet.
- A real classmate's run from the README, the fix and the retest are pending.
- Nandish's checks of PR #3 and PR #4 are pending.

### Help received
- AI (Claude) helped draft code, tests and these records, and role-played the simulated customer. Aarav ran every check himself.
- Customer kit and scenario from the instructor.

## Final polish (Dec 14, after Review 4)

- Redesigned the pages before the Dec 16 demo: top bar, count cards for each status, color-coded status labels, highlighted follow-up flags, and cleaner forms and buttons.
- Only the page templates changed (app/templates). Saving, status rules and routes are the same, and all 47 tests still pass.
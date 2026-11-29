# GreenCredit AI: Responsible Lending for SDG 12

10Alytics Global Hackathon 2026, Finance track.

A tool that helps lenders in Africa and South Asia assess small projects: repayment risk +
resource efficiency = GreenCredit Score (0-100), plus waste detection in bills and purchases.

**This repo is a skeleton.** Every file says who owns it and what to build. Search for `TODO`.

## Team and folders
| Who | Role | Branch | Owns | Start here |
|---|---|---|---|---|
| Hanan | AI & Data Analyst | `ml`, `data` | `src/` (except shared files), `data/`, `notebooks/`, `tests/test_ml.py` | `src/README.md`, then `data/README.md` |
| Difi | Software Engineer | `app` | `app/`, `tests/test_app.py` | `app/README.md` |
| Stella | Pitch and Demo | `pitch` | `docs/pitch.md`, `docs/demo.md` | `docs/pitch.md` |

Shared files (`src/contract.py`, `src/mock.py`, `docs/contract.md`, `requirements.txt`,
`README.md`) change only after the team agrees. Details: `docs/contract.md`.

## Setup (everyone, once). Needs Python 3.10+ and Git
    git clone <repo-url>
    cd greencredit-ai
    git checkout <your-branch>          # ml, data, app or pitch
    python -m venv .venv
    .venv\Scripts\activate              # macOS/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python scripts/get_data.py          # downloads the loan data
    python -m unittest discover tests   # contract tests pass, unfinished work is skipped

## Daily work
    git add .
    git commit -m "short description"
    git push

Merge into `main` with a pull request. To get others' merged work: `git pull origin main`.

## Timeline (Cairo time, UTC+2)
| When | Goal |
|---|---|
| 29 Nov 13:00 | Agree on plan and contract |
| 29 Nov 18:00 | First version of each part |
| 29 Nov 22:00 | Integration on `main` |
| 30 Nov 12:00 | Feature freeze; test; finish pitch and record demo |
| 30 Nov 18:00 | Submit (our target: confirm the official deadline) |

## Data
[Zimbabwe Loan Default Prediction Dataset](https://github.com/ShannonT20/Zim_Loan_Default_Dataset)
by Shannon Tafadzwa Sikadi, CC BY 4.0. **Synthetic, Zimbabwe only.** Say so in the app and pitch.
It has no environmental fields, so do not claim that green loans default less.

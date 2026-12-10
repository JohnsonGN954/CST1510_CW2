<div align="center">

# COVID-19 Country Data App

**A Streamlit web app where registered users explore COVID-19 statistics for every country and ask an AI assistant questions about them.**

[![Python](https://img.shields.io/badge/python-3.11+-blue.svg)](https://www.python.org/)
[![Streamlit](https://img.shields.io/badge/built%20with-Streamlit-ff4b4b.svg)](https://streamlit.io/)

[Demo Video](https://TODO-paste-your-video-link)

<img src="docs/screenshot-dashboard.png" alt="Dashboard screenshot" width="800">

</div>

---

## About

This app lets a student or analyst browse COVID-19 figures for 229 countries, compare continents and keep the data tidy without writing code. Users register and log in, then use four pages: Data, Dashboard, Manage and Ask AI. The data set is the Health option from the module: the free [disease.sh](https://disease.sh/v3/covid-19/countries) COVID-19 API, which returns one record per country and needs no key.

## Features

- **Secure login** – registration and sign-in with bcrypt-hashed passwords
- **SQLite database** – full CRUD using parameterised queries
- **Data page** – search any column and sort the table
- **Dashboard page** – totals, fatality rate, deaths by continent and the top 10 countries, built with my `HealthSummary` class, plus an explorer for any column
- **Manage page** – add, edit and delete records
- **AI chat page** – ask questions about the data using *Groq* (through the `openai` library)
- **External data** – fetched from the *disease.sh API* by `fetch_data.py` and loaded into the database
- **Automated tests** – 56 pytest tests that need no internet and no API key

## Tech Stack

| Area | Tools |
|---|---|
| Language | Python 3.11+ |
| Web app | Streamlit |
| Database | SQLite |
| Security | bcrypt, Streamlit secrets |
| Data | pandas, requests |
| AI | Groq API (model `openai/gpt-oss-120b`) through the `openai` library |
| Testing | pytest |

## Getting Started

**Prerequisites:** Python 3.11+ and Git.

```bash
git clone https://github.com/JohnsonGN954/CST1510_CW2.git
cd CST1510_CW2
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python fetch_data.py               # download the data (optional: DATA/raw.csv is already in the repo)
python load_data.py                # load it into the database (the app also does this on first run)
python -m streamlit run main.py
```

Open the address shown in the terminal (normally http://localhost:8501).

`load_data.py` replaces the `records` table, so edits made on the Manage page are lost if you run it again.

To run the tests (no internet or API key needed):

```bash
python -m pytest -v
```

56 tests are collected: 55 pass and one is an expected failure that documents a known bcrypt limit (passwords over 72 bytes).

### Configuration

Only the Ask AI page needs an API key; every other page works without one. Get a free key at [console.groq.com](https://console.groq.com), copy `.streamlit/secrets.toml.example` to `.streamlit/secrets.toml`, and put your key in it. **Never commit this file.**

```toml
AI_API_KEY = "your-key-here"
```

The key is read with `st.secrets` (or an `AI_API_KEY` environment variable) and is never written in the code. If you see *model not found*, Groq has retired the model: pick a current name from [console.groq.com/docs/models](https://console.groq.com/docs/models) and change `AI_SETTINGS` in `app_model/ai.py`.

## Usage

1. **Register** a new account and **log in**.
2. Open the **Data** page to search a column and sort the table.
3. Open the **Dashboard** to compare continents (deaths and fatality rate) or explore any column.
4. Open the **Manage** page to add, edit or delete records.
5. Open the **Ask AI** page to ask questions about the data.

<img src="docs/screenshot-login.png" alt="Login page" width="400"> <img src="docs/screenshot-chat.png" alt="Ask AI page" width="400">

## Project Structure

```text
CST1510_CW2/
├── main.py              # Streamlit entry point (register / log in)
├── pages/
│   ├── 1_Data.py        # Search and sort the data
│   ├── 2_Dashboard.py   # Metrics and charts
│   ├── 3_Manage.py      # Add, edit and delete records
│   └── 4_Ask_AI.py      # AI chat assistant
├── app_model/
│   ├── db.py            # Database connection
│   ├── schema.py        # Table definitions
│   ├── users.py         # Hashing, registration and login
│   ├── records.py       # CRUD functions for records
│   ├── session.py       # Login state and the require_login() page guard
│   ├── setup.py         # Builds the database on a fresh clone
│   ├── summary.py       # HealthSummary class (totals, fatality rate, continents)
│   └── ai.py            # Builds a data summary and asks the AI
├── tests/               # pytest tests
├── docs/                # Screenshots used in this README
├── DATA/                # raw.csv (committed); app.db is created here (not committed)
├── fetch_data.py        # Downloads data from the source
├── load_data.py         # Loads the data into SQLite
├── .streamlit/
│   ├── secrets.toml.example   # Copy to secrets.toml and add your key
│   └── secrets.toml           # API key (not committed)
├── pytest.ini
├── requirements.txt
├── .gitignore
└── README.md
```

## Security

- Passwords are hashed and salted with **bcrypt**; plain-text passwords are never stored.
- All SQL values use **parameterised queries** (`?` placeholders) to prevent SQL injection, and column names are checked against the table's real columns.
- `UPDATE` and `DELETE` always have a `WHERE`, and a login error never says whether the username or the password was wrong.
- API keys are kept in `.streamlit/secrets.toml`, which is listed in `.gitignore`, and a test checks that no key is written in the source files.
- Protected pages call `require_login()`: a logged-out visitor sees only a warning and no data, because the page stops (`st.stop()`) before any database code runs.

## Known limitations

- Any logged-in user can edit or delete records (roles are stored but not yet enforced), and there is no lock-out after repeated failed logins.
- On Streamlit Community Cloud the SQLite file is reset when the app restarts, so registered users and edits do not last.
- The figures may be a snapshot rather than live data, and totals are raw counts that are not adjusted for population.

## Author

**Goodluck Johnson** · M01115427 · [GitHub](https://github.com/JohnsonGN954)
Built for **CST1510**, Middlesex University.

## Acknowledgements

- **Data:** [disease.sh COVID-19 API](https://disease.sh/), retrieved on TODO-date.
- **Libraries:** [requests](https://docs.python-requests.org/en/latest/index.html), [Streamlit](https://docs.streamlit.io/), [bcrypt](https://pypi.org/project/bcrypt/), [pandas](https://pandas.pydata.org/), [openai](https://pypi.org/project/openai/), [pytest](https://docs.pytest.org/)
- **Generative AI:** I used Claude, an AI assistant made by Anthropic, while building this project. it wrote the pytest tests/also tested my code. It also found two problems in my data and code, helped me plan my work(buy creating a timetable which i followed to get the work done), suggested clearer code comments.
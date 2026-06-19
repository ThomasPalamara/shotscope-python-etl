# shotscope-extractor

A personal ETL pipeline that parses Shot Scope round data from a CSV export and loads it into a Supabase database.

> **Note:** This tool is built specifically for my own setup (Harrogate GC, my club mapping, my Supabase schema). It is not designed to be a general-purpose tool.

## What it does

1. **Extract** — parses a CSV file containing Shot Scope shot data (one column per hole)
2. **Transform** — maps shots to the database schema, derives scores per hole, handles penalties and missing distances
3. **Load** — inserts rounds, shots, and scores into Supabase

## Setup

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Create a `.env` file at the project root:

```env
SUPABASE_URL=your_url_here
SUPABASE_KEY=your_service_role_key_here
USER_ID=your_user_id_here
```

## Usage

Export your Shot Scope round data as a CSV (one hole per column) and place it in the `csvs/` folder at the project root.

Then run:

```bash
python main.py extract
```

You'll be prompted for:

- Round file — select from the CSVs in the `csvs/` folder
- Course ID — press Enter to use the default (Harrogate GC)
- Tee colour (`yellow`, `red`, `white`, `blue`, `black`)
- Date (YYYY-MM-DD) — press Enter to use today's date

## Project structure

```text
extract.py      # CSV parser
transform.py    # Data transformation and scoring logic
load.py         # Supabase queries and inserts
main.py         # CLI entry point
```

# TidyFiles-CLI
# TidyFiles CLI

A lightweight, installable Python CLI that organizes messy `Downloads` (or any target folder) by file type and date, detects exact duplicates via **SHA-256 hashing**, never overwrites existing files, and keeps an **undo log** so every run is safely reversible.

## Features
- **Smart Categorization:** Automatically groups files into `Screenshots`, `Images`, `Documents`, `Spreadsheets`, `Code`, `Archives`, `Videos`, and more.
- **Date Subfolders:** Optionally nests files inside `YYYY-MM` folders based on modification time.
- **Duplicate Detection:** Uses chunked SHA-256 hashing to isolate exact duplicate files into a `Duplicates/` folder.
- **Zero Overwrites:** Automatically appends `_1`, `_2`, etc. on name collisions.
- **Full Undo Support:** Records every move in `.tidyfiles_undo.json` so you can revert your last run in one command.
- **Dry-Run Mode:** Preview counts before moving a single file.

## Installation

```bash
git clone [https://github.com/](https://github.com/)<your-username>/tidyfiles-cli.git
cd tidyfiles-cli
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -e .

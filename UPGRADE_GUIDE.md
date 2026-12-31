# Applying this upgrade to your GitHub repository

1. Download and extract this upgrade package.
2. Back up your current repository folder.
3. Copy the replacement `analysis.py`, `generate_data.py`, `requirements.txt`, and `README.md` into the repository.
4. Add the `sql/` and `tests/` folders.
5. Keep your existing `sales_raw.csv` if you want to preserve the current dataset. Run `python generate_data.py` only if you want to regenerate it.
6. Run `pip install -r requirements.txt`, `python analysis.py`, and `pytest -q`.
7. Review `output/REPORT.md` and the charts before committing.
8. Commit and push the changes from your own GitHub account.

The package does not push to GitHub or modify the remote repository automatically.

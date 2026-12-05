# Problem A - Company Record Reconciliation

## Environment
- Linux x86_64
- Python 3.14.4 (tested)
- Dependencies listed in requirements.txt
- No internet required at runtime or for dependency installation when wheelhouse is provided.

## Offline installation

Create a virtual environment:

python3 -m venv .venv
source .venv/bin/activate

Install dependencies from the included wheelhouse:

python -m pip install --no-index --find-links=wheelhouse -r requirements.txt

## Run

chmod +x run.sh

./run.sh register_a.csv register_b.csv matches.csv

The output contains two columns without a header:
a_record_id,b_record_id

## Validation

python check_format.py matches.csv

## Performance

Tested with 50,000 records in each register.
Observed Linux execution time: approximately 35.8 seconds.

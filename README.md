# Problem A – Company Record Reconciliation

## Overview

This project focuses on identifying and matching company records across two separate CSV datasets. The challenge is to recognize when two records refer to the same company, even when their names, addresses, or other details are not written in exactly the same way.

The solution was designed to handle approximately 50,000 records in each dataset while meeting the assessment requirements of running offline, using a single CPU core, and completing execution within 90 seconds.

## Approach

Rather than relying only on exact text comparisons, the matching process considers similarities across the available company information.

The implementation follows these main steps:

1. **Data loading:** Reads both CSV files and prepares the company records for comparison.
2. **Text normalization:** Standardizes text fields to reduce differences caused by formatting, capitalization, and inconsistent text.
3. **Candidate identification:** Narrows down potential matches so that every record does not need to be compared against the entire second dataset.
4. **Similarity evaluation:** Uses fuzzy matching techniques to evaluate how closely candidate company records correspond.
5. **Match selection:** Applies matching thresholds and a confidence-margin check to avoid accepting weak or ambiguous matches.
6. **Output generation:** Writes the accepted record pairs to a CSV file containing exactly two columns, without a header.

The objective is to balance matching accuracy with the ability to identify as many genuine matches as possible.

## Technologies Used

- Python
- Pandas
- NumPy
- RapidFuzz
- Scikit-learn

## Project Structure

```text
Problem_A/
├── src/
│   └── matcher.py
├── data/
│   ├── register_a.csv
│   └── register_b.csv
├── output/
│   └── matches.csv
├── wheelhouse/
├── run_matching.py
├── run.sh
├── check_format.py
├── evaluate_sample.py
├── diagnose_candidates.py
├── requirements.txt
├── linux-requirements.txt
├── claims.json
└── SETUP.md
```

## How to Run

The solution is intended to run on Linux with Python installed.

Create and activate a virtual environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Install dependencies using the included offline packages:

```bash
python -m pip install --no-index --find-links=wheelhouse -r requirements.txt
```

Run the matching process:

```bash
chmod +x run.sh
./run.sh register_a.csv register_b.csv matches.csv
```

The command accepts three arguments:

- First argument: Register A CSV file
- Second argument: Register B CSV file
- Third argument: Output CSV file

## Validation and Testing

The output format can be checked using:

```bash
python check_format.py matches.csv
```

The implementation was tested using the supplied datasets containing 50,000 records each.

The current Linux test completed in approximately **35.8 seconds**, within the 90-second execution limit.

The supplied sample key was also used to estimate precision, recall, and F1-score. These measurements are documented in `claims.json`. Since the sample key covers only part of the dataset, the reported metrics are estimates rather than guaranteed results on unseen evaluation data.

## Offline Execution

The project includes a `wheelhouse/` directory containing the required Python dependency packages. This allows dependencies to be installed without accessing the internet, provided the environment is compatible with the included wheels.

The matching process itself does not require an internet connection.

## Notes

The implementation prioritizes practical matching accuracy, execution efficiency, and reproducibility. The matching thresholds are configurable in `run.sh`, making it possible to adjust the balance between precision and recall when evaluating different datasets.



# Problem B – Geopolitical and Treaty Claim Verification

## Overview

This project focuses on evaluating 30 claims related to international treaties, geopolitical developments, and institutional membership records.

The main objective is to determine whether each claim is supported by reliable evidence, contradicted by official information, or cannot be verified using publicly available sources.

Since claims involving international agreements can depend on specific dates, legal provisions, and official membership records, the research process gives priority to authoritative primary sources.

## Approach

Each claim was reviewed individually rather than being classified based on general assumptions or secondary summaries.

The verification process follows these steps:

1. **Claim review:** Read each statement carefully and identify the specific fact that needs to be checked.
2. **Source identification:** Identify the relevant official organization or treaty authority responsible for the information.
3. **Evidence collection:** Refer to primary sources such as United Nations treaty records, official treaty documents, WTO publications, and NATO records where relevant.
4. **Fact comparison:** Compare the claim against the information available in the official source, paying attention to dates, membership status, and treaty provisions.
5. **Verdict assignment:** Classify each claim using one of the three permitted verdicts.
6. **Confidence assessment:** Assign a confidence value based on the strength and availability of the supporting evidence.
7. **Output generation:** Prepare the final results in the required JSON structure.

## Verdict Categories

| Verdict | Meaning |
|---|---|
| `supported` | The available evidence agrees with the claim. |
| `contradicted` | Reliable evidence conflicts with the claim. |
| `unverifiable` | The claim cannot be established using the available public evidence. |

An unverifiable claim is not automatically considered false. It means that sufficient public evidence was not available to confirm or disprove it.

## Sources and Research

The research prioritizes official and primary information sources, including:

- United Nations Treaty Collection
- United Nations treaty and depositary documents
- World Trade Organization (WTO)
- North Atlantic Treaty Organization (NATO)
- Official treaty and agreement documentation
- Relevant government and international organization publications

The source URLs and brief explanations are included with the individual claim results in `answers.json`.

## Technologies Used

- Python
- CSV for research tracking
- JSON for structured output
- Official online treaty and institutional records for research

## Project Structure

```text
Problem_B/
├── data/
│   └── claims.json
├── src/
│   ├── make_research_template.py
│   └── build_answers.py
├── output/
│   ├── research_tracker.csv
│   ├── answers.json
│   └── claims_check.json
└── check_format.py
```

## How to Run

Generate the research template if required:

```bash
python src/make_research_template.py
```

After completing the research tracker, generate the final answers:

```bash
python src/build_answers.py
```

Validate the JSON output using the supplied checker:

```bash
python check_format.py output/answers.json data/claims.json
```

The generated `answers.json` contains 30 claim records with the required fields:

- `claim_id`
- `verdict`
- `confidence`
- `primary_source`
- `reasoning`

## Results Summary

The current classification of the 30 claims is:

| Verdict | Number of claims |
|---|---:|
| Supported | 13 |
| Contradicted | 11 |
| Unverifiable | 6 |
| **Total** | **30** |

The output was checked using the provided format checker, which confirmed that all 30 answers follow the required JSON structure.

## Confidence and Evaluation

Confidence values represent the estimated likelihood that the assigned verdict is correct.

The expected performance estimates are documented separately in `claims_check.json`, using the assessment's expected-correct and Brier-score requirements.

These values are estimates based on the assigned confidence levels. They should not be interpreted as independently confirmed evaluation results.

## Notes

The goal of this exercise was not simply to label claims as true or false. It was to evaluate each statement against the strongest available evidence, distinguish factual contradictions from missing information, and provide a clear explanation for every verdict.

Particular care was taken with treaty dates, accession and ratification status, membership counts, and provisions specifying when international agreements enter into force.
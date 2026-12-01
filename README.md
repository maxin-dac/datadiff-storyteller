# 📁 DataDiff Storyteller

French version: [README.fr.md](README.fr.md)

Compare two versions of a dataset and explain what changed in a clear, business-readable narrative. Instead of returning only a technical diff, the tool produces structured findings, severity scoring, visual diagnostics, and an exportable report.

![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?style=flat&logo=python&logoColor=white)
![Streamlit](https://img.shields.io/badge/Streamlit-1.49%2B-FF4B4B?style=flat&logo=streamlit&logoColor=white)
![pandas](https://img.shields.io/badge/pandas-2.2%2B-150458?style=flat&logo=pandas&logoColor=white)
![NumPy](https://img.shields.io/badge/NumPy-1.26%2B-013243?style=flat&logo=numpy&logoColor=white)
![Plotly](https://img.shields.io/badge/Plotly-5.22%2B-636AFD?style=flat&logo=plotly&logoColor=white)
![DuckDB](https://img.shields.io/badge/DuckDB-1.0%2B-FFC000?style=flat&logo=duckdb&logoColor=black)
![Jinja2](https://img.shields.io/badge/Jinja2-3.1%2B-B41717?style=flat&logo=jinja&logoColor=white)
![python--dateutil](https://img.shields.io/badge/python--dateutil-2.9%2B-3776AB?style=flat&logo=python&logoColor=white)
![pytest](https://img.shields.io/badge/pytest-8%2B-0A9EDC?style=flat&logo=pytest&logoColor=white)
![Bilingual](https://img.shields.io/badge/Bilingual-FR_%7C_EN-008080?style=flat&logo=translate&logoColor=white)
![CI](https://img.shields.io/badge/CI-GitHub_Actions-2088FF?style=flat&logo=githubactions&logoColor=white)
![License](https://img.shields.io/badge/License-MIT-yellow?style=flat&logo=opensourceinitiative&logoColor=white)

![overview](assets/screenshots/overview.jpeg)

Table of contents

- [Purpose of the application](#purpose-of-the-application)
- [What the tool analyzes](#what-the-tool-analyzes)
- [Three reading modes](#three-reading-modes)
- [Input data](#input-data)
- [Methodological principles](#methodological-principles)
- [Assumed limitations](#assumed-limitations)
- [Local installation](#local-installation)
- [Project structure](#project-structure)
- [Author](#author)
- [License](#license)

## Purpose of the application

DataDiff Storyteller is designed for data teams that receive two versions of the same extract and need to understand quickly what changed, what is risky, and what should be investigated first.

Typical use cases:

- Comparing a customer file from one year to the next;
- Validating an export before loading it into a data warehouse;
- Reviewing a migration between two pipeline versions;
- Detecting quality degradation after an upstream change;
- Producing a readable change report for business stakeholders.

The application does not only answer "what is different?". It answers "what does this difference mean?".

Example of the intended output style:

    The phone_number column lost reliability: missing values moved from 12% to 30%.
    The age column now contains values above 120, probably caused by entry errors or encoding issues.
    The subscription_tier distribution introduced a new premium category representing 6% of customers.

## What the tool analyzes

| Dimension | What it detects |
| --- | --- |
| Schema | Added columns, removed columns, probable renames, type changes |
| Volume | Row count evolution, absolute and relative variation |
| Missing values | Null rate increases or decreases per column |
| Distributions | Numeric shifts using PSI and descriptive statistics, categorical changes, new or disappeared categories |
| Outliers | New extreme values compared with baseline bounds |
| Duplicates | Full-row duplicates and duplicate candidates on key-like columns |
| Quality | Columns becoming all-null, constant, or losing cardinality |
| Business rules | Simple documented rules for age, email format, and negative amounts when column names match known keywords |

Each detected change is stored as a structured finding with:

- A stable identifier;
- A category;
- A severity level;
- A title;
- A narrative sentence;
- Affected columns;
- Technical metrics;
- An optional recommendation;
- Optional evidence samples.

## Three reading modes

### Overview

The overview page provides the executive summary:

- Health score;
- Critical, high, and medium finding counts;
- Row volume evolution;
- Column count evolution;
- Missing-rate comparison;
- Top prioritized findings.

This mode is intended for quick triage.

### Diagnostic pages

The diagnostic pages split the analysis into focused views:

- Schema: column mapping, additions, removals, renames, type changes;
- Quality: missing values, duplicates, all-null columns, constant columns;
- Distributions: numeric and categorical comparisons with Plotly charts;
- Anomalies: outliers and business-rule violations with sample values.

This mode is intended for data engineers and analysts who need to investigate root causes.

### Report export

The report page generates a narrative summary and exports the full analysis in three formats:

- Markdown for documentation and pull requests;
- JSON for automation and CI/CD integration;
- HTML for business sharing.

This mode is intended for formal restitution.

## Input data

The MVP accepts delimited text files, mainly CSV.

Supported options in the import page:

- Automatic or manual separator detection;
- Comma, semicolon, tab, pipe;
- Automatic or manual encoding;
- UTF-8, UTF-8 with BOM, Latin-1, CP1252;
- Maximum row limit to protect memory.

Data handling in the MVP:

- Uploaded files are parsed in application memory;
- Analysis results are stored in the Streamlit session state;
- No permanent database storage is implemented;
- No external LLM call is required for the deterministic narrative engine.

## Methodological principles

The application follows strict traceability rules:

- Numerical facts are computed first;
- Narrative sentences are generated from structured findings;
- No number is invented by the reporting layer;
- Missing values are not imputed;
- Every signal mentions the affected column and the metric that triggered it;
- Every recommendation is tied to a detected change;
- Statistical checks are generic and do not depend on a demo dataset;
- Business-rule checks are documented and currently keyword-based.

## Assumed limitations

These limitations are assumed in the current MVP:

- The public input format is CSV;
- Parquet, SQL tables, and dbt integration are roadmap items;
- Business rules currently rely on column-name keywords such as age, email, amount, value, price, revenue, montant, or lifetime;
- Rename detection is heuristic and exposes a confidence score;
- Very large files may exceed memory limits even with row sampling options;
- DuckDB profiling is available as an experimental path, while the detailed diff engine still relies on pandas;
- Statistical thresholds are implemented in code but not yet fully exposed in the UI;
- The tool explains changes, it does not repair data automatically.

## Local installation

Clone the repository:

    git clone https://github.com/maxin-dac/datadiff-storyteller.git
    cd datadiff-storyteller

Create a virtual environment:

    python -m venv .venv

Activate it.

On Linux or macOS:

    source .venv/bin/activate

On Windows cmd:

    .venv\Scripts\activate.bat

On Windows PowerShell:

    .venv\Scripts\Activate.ps1

If PowerShell blocks script execution, either allow current-user scripts:

    Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope CurrentUser

or bypass activation and run the environment Python directly:

    .venv\Scripts\python.exe -m streamlit run app.py

Install dependencies:

    pip install -r requirements.txt

Start the application:

    streamlit run app.py

Open:

    http://localhost:8501

## Live Demo

Try DataDiff Storyteller online:

<p align="left">
  <a href="https://datadiff.streamlit.app/" target="_blank">
    <img src="https://img.shields.io/badge/Open_Streamlit_Cloud-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white" alt="Open Streamlit Cloud" />
  </a>
</p>

Public demos may cold-start after inactivity. If a link is slow, reload once.

## Project structure

    datadiff-storyteller/
    ├── app.py
    ├── views/
    ├── core/
    ├── i18n/
    ├── models/
    │   └── schemas.py
    ├── ui/
    │   ├── charts.py
    │   ├── components.py
    │   ├── icons.py
    │   ├── nav.py
    │   └── theme.py
    ├── assets/
    │   ├── screenshots/
    │   ├── logo.svg
    │   ├── report.css
    │   ├── styles.css
    │   └── suite.css
    ├── templates/
    │   └── report.html
    ├── scripts/
    │   ├── bump_version.py
    │   └── export_icons.py
    ├── data/
    │   └── .gitkeep
    ├── .github/
    │   └── workflows/
    │       └── version.yml
    ├── .streamlit/
    │   └── config.toml
    ├── .gitignore
    ├── CHANGELOG.md
    ├── Dockerfile
    ├── LICENSE
    ├── README.md
    ├── README.fr.md
    ├── requirements.txt
    └── VERSION

## Author

Maxime NDACLEU - Data Analyst & BI

![GitHub](https://img.shields.io/badge/GitHub-maxin--dac-181717?style=flat&logo=github&logoColor=white)
![LinkedIn](https://img.shields.io/badge/LinkedIn-maximendacleu-0A66C2?style=flat&logo=linkedin&logoColor=white)

## License

MIT. See the LICENSE file.

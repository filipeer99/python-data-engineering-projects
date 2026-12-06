# Python Data Engineering Projects

Hands-on data engineering projects built with Python: extracting data from
real sources, transforming it, and loading it into files and databases.

Each project lives in its own folder, with its own `requirements.txt`,
virtual environment and README.

## Projects

| Project | Description | Stack |
|---|---|---|
| [worlds-largest-banks](./worlds-largest-banks) | ETL pipeline that scrapes the world's largest banks by market capitalization, converts values to GBP, EUR and INR, and loads the result into CSV and SQLite. | requests, BeautifulSoup, pandas, SQLite |

## Running a project

```bash
cd <project-folder>
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Then follow the instructions in the project's own README.

## License

[MIT](./LICENSE)

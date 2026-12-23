# GitHub Profile Data Processor

A small Python command-line program that reads public GitHub profile statistics and saves a concise JSON summary.

## Setup

Python 3.10 or newer is recommended. Install the only third-party dependency:

```powershell
python -m pip install -r requirements.txt
```

## Run

```powershell
python api_processor.py octocat
```

The program prints the username, follower count, and public repository count, then saves the same fields to `output.json`.

Choose a different output file or timeout:

```powershell
python api_processor.py octocat --output reports/octocat.json --timeout 5
```

Network requests have a finite timeout. Request and file errors are reported without a traceback. The API is public and no GitHub token is needed for this example.

## Run tests

```powershell
python -m unittest discover -s tests -v
```

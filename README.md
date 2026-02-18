# Annual Reports Sync Script

`sync_annual_reports.py` is a script to sync Australian Victorian government schools' annual reports.

## Requirements

```shell
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

1. Download https://discover.data.vic.gov.au/dataset/school-locations-2025 into `sources/school-locations.csv`.
1. Run `python3 sync_annual_reports.py`.

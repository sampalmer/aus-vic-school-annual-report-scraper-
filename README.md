# Aus Vic School Data

This repository provides tools to synchronize, extract, and merge structured performance data from the Annual Reports of Australian Victorian government schools. 

It downloads the public annual reports (DOCX format) for schools listed in the Victorian school locations dataset, parses the performance summary data from those reports, and merges the extracted metrics back into a unified CSV dataset.

## Project Structure

- `sync_annual_reports.py`: Downloads the annual reports for schools listed in the source CSV.
- `merge_reports.py`: Parses the downloaded `.docx` annual reports and merges the extracted performance metrics with the base school data.
- `annual_report_parser/`: A Python package containing the `DocxExtractor` logic and data models for parsing the structured tables within Victorian school annual reports.

## Requirements

- Python 3.8+

To set up the environment, it is recommended to use a virtual environment:

```shell
# Create and activate a virtual environment
python3 -m venv .venv
source .venv/bin/activate  # On Windows, use `.venv\Scripts\activate`

# Install dependencies
pip install -r requirements.txt
```

## Usage

### 1. Prepare Source Data

Download the [Victorian School Locations](https://discover.data.vic.gov.au/dataset/school-locations-2025) dataset and save it as:
`sources/school-locations.csv`

### 2. Synchronize Annual Reports

Run the sync script to download the annual reports for all schools in the dataset:

```shell
python3 sync_annual_reports.py
```
This will download the `.docx` report files into the `./annual-reports/` directory.

### 3. Merge Data

After downloading the reports, extract their data and merge it with the original school locations dataset:

```shell
python3 merge_reports.py --csv sources/school-locations.csv --reports annual-reports --output combined_school_data.csv
```
This will generate a `combined_school_data.csv` file, which contains all the original school location columns alongside the newly extracted performance summary metrics from the `.docx` reports.

## Running Tests

To verify the extraction and merging logic, run the unit test suite:

```shell
python3 -m unittest discover
```

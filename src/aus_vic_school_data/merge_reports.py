import csv
import os
import glob
import argparse
from dataclasses import asdict
from .annual_report_parser.parser import DocxExtractor

def extract_school_data(report_path):
    extractor = DocxExtractor(report_path)
    data = extractor.extract_performance_summary_data()
    flat_data = {}
    for section_name, section_obj in data.items():
        if section_obj is None:
            continue
        try:
            section_dict = asdict(section_obj)
            for k, v in section_dict.items():
                flat_data[f"{section_name}_{k}"] = v if v is not None else ''
        except Exception as e:
            # Fallback if section_obj is not a dataclass
            pass
    return flat_data

def process_reports(csv_path, reports_dir, output_path):
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f"Input CSV not found: {csv_path}")
        
    print(f"Reading base school data from {csv_path}...")
    with open(csv_path, 'r', newline='', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        csv_fieldnames = list(reader.fieldnames)
        schools = list(reader)

    print(f"Scanning for DOCX reports in {reports_dir}...")
    reports_data = {}
    report_files = glob.glob(os.path.join(reports_dir, '*.docx'))
    
    all_extracted_keys = set()
    
    for count, report_file in enumerate(report_files, 1):
        try:
            filename = os.path.basename(report_file)
            school_no = os.path.splitext(filename)[0]
            
            data = extract_school_data(report_file)
            reports_data[school_no] = data
            all_extracted_keys.update(data.keys())
            
            if count % 100 == 0:
                print(f"Parsed {count} reports...")
                
        except Exception as e:
            print(f"Error parsing {report_file}: {e}")
            
    extracted_fieldnames = sorted(list(all_extracted_keys))
    
    print(f"Extracted {len(extracted_fieldnames)} distinct fields from reports.")
    print("Merging data...")
    
    merged_schools = []
    for school in schools:
        school_no = school.get('School_No')
        entity_type = school.get('Entity_Type')
        merged_school = school.copy()
        
        # We left-join the reports: if not found, we keep the original data but empty columns
        # Only public schools (Entity_Type == '1') have these reports, preventing mismatches with Catholic/Independent schools that share the same School_No
        if entity_type == '1':
            report_data = reports_data.get(school_no, {})
        else:
            report_data = {}
            
        for key in extracted_fieldnames:
            merged_school[key] = report_data.get(key, '')
                
        merged_schools.append(merged_school)

    out_fieldnames = csv_fieldnames + extracted_fieldnames
    with open(output_path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=out_fieldnames)
        writer.writeheader()
        writer.writerows(merged_schools)
        
    print(f"Successfully merged {len(reports_data)} reports with {len(schools)} schools.")
    print(f"Output saved to {output_path}")

def main():
    parser = argparse.ArgumentParser(description="Merge extracted annual report data with school locations CSV")
    parser.add_argument("--csv", default="data/raw/school_locations.csv", help="Path to the source CSV file")
    parser.add_argument("--reports", default="data/raw/annual_reports", help="Directory containing the DOCX reports")
    parser.add_argument("--output", default="data/processed/combined_school_data.csv", help="Output combined CSV file path")
    args = parser.parse_args()
    
    process_reports(args.csv, args.reports, args.output)

if __name__ == '__main__':
    main()

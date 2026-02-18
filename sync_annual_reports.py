#!/usr/bin/env python3

import csv
import os
import time
import random
import requests
import sys

# Configuration
CSV_FILE = 'sources/school-locations.csv'
OUTPUT_DIR = 'annual-reports'
BASE_URL = 'https://www.vrqa.vic.gov.au/StateRegister/Provider.aspx/GetFile'

# Ensure output directory exists
if not os.path.exists(OUTPUT_DIR):
    os.makedirs(OUTPUT_DIR)

def sync_reports():
    if not os.path.exists(CSV_FILE):
        print(f"Error: {CSV_FILE} not found.")
        return

    print(f"Reading schools from {CSV_FILE}...")
    
    with open(CSV_FILE, mode='r', encoding='utf-8-sig') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            school_no = row.get('School_No')
            school_status = row.get('School_Status')
            entity_type = row.get('Entity_Type')
            school_type = row.get('School_Type')
            
            # 3. Skips school if School_Status == C (closed)
            if school_status == 'C':
                print(f'Skipping {school_no}: School is closed.')
                continue
                
            # 4. Skips school if Entity_Type == 2 (independent)
            if entity_type == '2':
                print(f'Skipping {school_no}: School is independent.')
                continue
            
            # Skip if School_Type is not one of the allowed types
            if school_type not in ['Pri/Sec', 'Primary', 'Secondary']:
                print(f'Skipping {school_no}: School type {school_type} not supported.')
                continue
            
            if not school_no:
                continue

            output_filename = os.path.join(OUTPUT_DIR, f'{school_no}.docx')
            
            # 5. Skips school if annual-reports/<schoolno>.docx already exists
            if os.path.exists(output_filename):
                print(f'Skipping {school_no}: Report already exists.')
                continue
            
            # 6. Downloads the school's annual report
            params = {
                'Type': 'AnnualReport',
                'EntityID': '1',
                'SchoolNumber': school_no,
                'requestFileType': 'Doc'
            }
            
            print(f'Downloading report for school {school_no}...')
            
            try:
                # Add headers to mimic a browser to avoid blocking
                headers = {
                    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
                    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
                    'Accept-Language': 'en-US,en;q=0.5',
                    'Connection': 'keep-alive',
                }
                
                response = requests.get(BASE_URL, params=params, headers=headers, stream=True, timeout=30)
                
                if response.status_code == 200:
                    # Check if content is actually a file (sometimes they return HTML error pages with 200 OK)
                    content_type = response.headers.get('Content-Type', '')
                    if 'text/html' in content_type:
                         print(f'Failed to download {school_no}: Response was HTML (likely no file found).')
                         print('Aborting to prevent blocking.')
                         sys.exit(1)
                    else:
                        with open(output_filename, 'wb') as out_file:
                            for chunk in response.iter_content(chunk_size=8192):
                                out_file.write(chunk)
                        print(f'Successfully downloaded {school_no}.')
                        
                        # Rate limiting: Random delay between 5 and 15 seconds to be safe
                        # This helps minimize the chance of being blocked
                        sleep_time = random.uniform(5, 15)
                        time.sleep(sleep_time)
                else:
                    print(f'Failed to download {school_no}: Status {response.status_code}')
                    print('Aborting to prevent blocking.')
                    sys.exit(1)
                    
            except Exception as e:
                print(f'Error downloading {school_no}: {e}')
                print('Aborting to prevent blocking.')
                sys.exit(1)
            
            # Small delay even on failure to avoid hammering
            time.sleep(1)

if __name__ == '__main__':
    sync_reports()

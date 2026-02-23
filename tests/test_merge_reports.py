import unittest
import os
import csv
import tempfile
import shutil
from aus_vic_school_data.merge_reports import process_reports

class TestMergeReports(unittest.TestCase):
    def setUp(self):
        # Create a temporary directory for our test files
        self.test_dir = tempfile.mkdtemp()
        
        # Create a mock source CSV
        self.csv_path = os.path.join(self.test_dir, 'school-locations.csv')
        self.mock_schools = [
            {'School_No': '1', 'School_Name': 'School One', 'Region': 'North'},
            {'School_No': '1886', 'School_Name': 'Abbotsford Primary School', 'Region': 'South'}, # Matches a sample
            {'School_No': '9999', 'School_Name': 'Missing School', 'Region': 'West'},
        ]
        with open(self.csv_path, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=['School_No', 'School_Name', 'Region'])
            writer.writeheader()
            writer.writerows(self.mock_schools)
            
        # We will use the actual sample-reports folder for testing the extraction logic 
        # since it's hard to mock real .docx files and we want to ensure integration works
        # The '1886' school number corresponds to primary-sample-report.docx if we rename it
        
        self.reports_dir = os.path.join(self.test_dir, 'reports')
        os.makedirs(self.reports_dir)
        
        # Copy the sample report and name it 1886.docx to match our mock CSV
        sample_report = 'sample-reports/primary-sample-report.docx'
        if os.path.exists(sample_report):
            shutil.copy(sample_report, os.path.join(self.reports_dir, '1886.docx'))
            
        self.output_path = os.path.join(self.test_dir, 'output.csv')

    def tearDown(self):
        # Clean up temporary directory
        shutil.rmtree(self.test_dir)

    def test_process_reports_left_join(self):
        # Run the merge process
        process_reports(self.csv_path, self.reports_dir, self.output_path)
        
        # Verify the output
        self.assertTrue(os.path.exists(self.output_path))
        
        with open(self.output_path, 'r', newline='', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            fieldnames = reader.fieldnames
            rows = list(reader)
            
        # Check we have all schools (left join)
        self.assertEqual(len(rows), 3)
        
        # Check columns
        self.assertIn('School_No', fieldnames)
        self.assertIn('School_Name', fieldnames)
        self.assertIn('profile_school_name', fieldnames)
        self.assertIn('learning_naplan_year3_reading', fieldnames)
        
        # Map rows by School_No for easy checking
        row_map = {row['School_No']: row for row in rows}
        
        # School 1 (No report)
        school_1 = row_map['1']
        self.assertEqual(school_1['School_Name'], 'School One')
        self.assertEqual(school_1['profile_school_name'], '')
        
        # School 1886 (Has report)
        school_1886 = row_map['1886']
        self.assertEqual(school_1886['School_Name'], 'Abbotsford Primary School')
        self.assertEqual(school_1886['profile_school_name'], 'Abbotsford Primary School (1886)') # From the sample report
        self.assertEqual(school_1886['profile_total_students'], '168')
        
        # School 9999 (No report)
        school_9999 = row_map['9999']
        self.assertEqual(school_9999['School_Name'], 'Missing School')
        self.assertEqual(school_9999['profile_school_name'], '')

if __name__ == '__main__':
    unittest.main()

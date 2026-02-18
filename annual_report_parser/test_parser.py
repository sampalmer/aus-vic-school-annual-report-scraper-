import unittest
from annual_report_parser.parser import DocxExtractor

class TestDocxExtractor(unittest.TestCase):
    def test_extract_performance_summary_data_secondary(self):
        extractor = DocxExtractor('sample-reports/secondary-sample-report.docx')
        data = extractor.extract_performance_summary_data()
        self.assertEqual(data.get('total_students'), 621)
        self.assertEqual(data.get('female_students'), 292)
        self.assertEqual(data.get('male_students'), 326)
        self.assertEqual(data.get('sfoe_band'), 'Medium')
        self.assertEqual(data.get('eal_percentage'), '4')
        self.assertEqual(data.get('aboriginal_percentage'), '4')
        self.assertEqual(data.get('parent_satisfaction_school_percentage'), '41.2%')
        self.assertEqual(data.get('school_climate_school_percentage'), '39.7%')
        
        # Verify tables
        self.assertIn('tables', data)
        self.assertTrue(len(data['tables']) > 0)
        # Check first table content (School Profile / Context usually) or just check headers of known tables
        # Based on sample report inspection:
        # Secondary: Table 2 is Parent Satisfaction? No, use the headers we saw in inspection if possible.
        # But for now, just ensure we got tables.
        
        # In secondary-sample-report.docx, we saw tables:
        # Table 0: ['', '']
        # Table 1: ['School context']
        # ...
        first_table = data['tables'][0]
        self.assertTrue(len(first_table) > 0)


    def test_extract_performance_summary_data_pri_sec(self):
        extractor = DocxExtractor('sample-reports/pri-sec-sample-report.docx')
        data = extractor.extract_performance_summary_data()
        self.assertEqual(data.get('total_students'), 116)
        self.assertEqual(data.get('female_students'), 56)
        self.assertEqual(data.get('male_students'), 60)
        self.assertEqual(data.get('sfoe_band'), 'Low - Medium')
        self.assertEqual(data.get('eal_percentage'), 'NDP')
        self.assertEqual(data.get('aboriginal_percentage'), 'NDP')
        self.assertEqual(data.get('parent_satisfaction_school_percentage'), '76.5%')
        self.assertEqual(data.get('school_climate_school_percentage'), '67.9%')

        # Verify tables
        self.assertIn('tables', data)
        self.assertTrue(len(data['tables']) > 0)

    def test_extract_performance_summary_data(self):
        extractor = DocxExtractor('sample-reports/primary-sample-report.docx')
        data = extractor.extract_performance_summary_data()
        self.assertEqual(data.get('total_students'), 168)
        self.assertEqual(data.get('female_students'), 82)
        self.assertEqual(data.get('male_students'), 86)
        self.assertEqual(data.get('sfoe_band'), 'Low')
        self.assertEqual(data.get('eal_percentage'), '25')
        self.assertEqual(data.get('aboriginal_percentage'), '0')
        self.assertEqual(data.get('parent_satisfaction_school_percentage'), '78.6%')
        self.assertEqual(data.get('parent_satisfaction_state_average'), '81.6%')
        self.assertEqual(data.get('school_climate_school_percentage'), '82.6%')
        self.assertEqual(data.get('school_climate_state_average'), '77.7%')

        # Verify tables key exists, even if empty for this report type due to structure
        self.assertIn('tables', data)


if __name__ == '__main__':
    unittest.main()

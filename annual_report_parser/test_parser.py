import unittest
from annual_report_parser.parser import DocxExtractor

class TestDocxExtractor(unittest.TestCase):
    def test_extract_performance_summary_data_secondary(self):
        extractor = DocxExtractor('sample-reports/secondary-sample-report.docx')
        data = extractor.extract_performance_summary_data()
        
        # Verify access via profile object
        self.assertEqual(data['profile'].total_students, 621)
        self.assertEqual(data['profile'].female_students, 292)
        self.assertEqual(data['profile'].male_students, 326)
        self.assertEqual(data['profile'].sfoe_band, 'Medium')
        self.assertEqual(data['profile'].eal_percentage, '4')
        self.assertEqual(data['profile'].aboriginal_percentage, '4')
        self.assertEqual(data['profile'].parent_satisfaction_school_percentage, '41.2%')
        self.assertEqual(data['profile'].school_climate_school_percentage, '39.7%')
        
        # Verify specific structured data
        # Learning
        self.assertEqual(data['learning'].teacher_judgement_english_7_10_percentage, '75.2%')
        self.assertEqual(data['learning'].teacher_judgement_math_7_10_percentage, '59.6%')
        self.assertEqual(data['learning'].naplan_year7_reading, '58.7%')
        self.assertEqual(data['learning'].naplan_year9_numeracy, '48.9%')
        self.assertEqual(data['learning'].vce_completion_rate, '97%')
        self.assertEqual(data['learning'].vce_mean_study_score, '24.6')
        
        # Wellbeing
        self.assertEqual(data['wellbeing'].sense_of_connectedness_7_12_percentage, '45.1%')
        self.assertEqual(data['wellbeing'].management_of_bullying_7_12_percentage, '45.7%')
        
        # Engagement
        self.assertEqual(data['engagement'].average_absence_days_7_12, '29.3')
        self.assertEqual(data['engagement'].student_retention_percentage, '63.3%')
        self.assertEqual(data['engagement'].student_exits_percentage, '84.6%')


    def test_extract_performance_summary_data_pri_sec(self):
        extractor = DocxExtractor('sample-reports/pri-sec-sample-report.docx')
        data = extractor.extract_performance_summary_data()
        self.assertEqual(data['profile'].total_students, 116)
        
        # Verify specific structured data (Combined)
        # Should detect specific fields from tables
        self.assertTrue(data['learning'].teacher_judgement_english_p_6_percentage is not None, "English P-6 missing")
        self.assertTrue(data['learning'].teacher_judgement_english_7_10_percentage is not None, "English 7-10 missing")


    def test_extract_performance_summary_data(self):
        extractor = DocxExtractor('sample-reports/primary-sample-report.docx')
        data = extractor.extract_performance_summary_data()
        self.assertEqual(data['profile'].total_students, 168)
        self.assertEqual(data['profile'].female_students, 82)
        self.assertEqual(data['profile'].male_students, 86)
        self.assertEqual(data['profile'].sfoe_band, 'Low')
        self.assertEqual(data['profile'].eal_percentage, '25')
        self.assertEqual(data['profile'].aboriginal_percentage, '0')
        self.assertEqual(data['profile'].parent_satisfaction_school_percentage, '78.6%')
        self.assertEqual(data['profile'].parent_satisfaction_state_average, '81.6%')
        self.assertEqual(data['profile'].school_climate_school_percentage, '82.6%')
        self.assertEqual(data['profile'].school_climate_state_average, '77.7%')
        
        # Verify specific structured data (Primary - Text Extraction)
        # Learning
        self.assertEqual(data['learning'].teacher_judgement_english_p_6_percentage, '89.7%')
        self.assertEqual(data['learning'].teacher_judgement_math_p_6_percentage, '91.5%')
        self.assertEqual(data['learning'].naplan_year3_reading, '87.5%')
        self.assertEqual(data['learning'].naplan_year3_numeracy, '87.5%')
        self.assertEqual(data['learning'].naplan_year5_reading, '82.4%')
        self.assertEqual(data['learning'].naplan_year5_numeracy, '88.2%')
        
        # Wellbeing
        self.assertEqual(data['wellbeing'].sense_of_connectedness_4_6_percentage, '85.4%')
        self.assertEqual(data['wellbeing'].management_of_bullying_4_6_percentage, '86.9%')
        
        # Engagement
        self.assertEqual(data['engagement'].average_absence_days_p_6, '17.4')

if __name__ == '__main__':
    unittest.main()

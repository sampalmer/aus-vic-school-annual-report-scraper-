import unittest
from annual_report_parser.parser import DocxExtractor

class TestDocxExtractor(unittest.TestCase):
    def test_extract_performance_summary_data_secondary(self):
        extractor = DocxExtractor('sample-reports/secondary-sample-report.docx')
        data = extractor.extract_performance_summary_data()
        
        # Profile
        self.assertEqual(data['profile'].school_name, 'Mount Erin Secondary College (7028)')
        self.assertEqual(data['profile'].total_students, 621)
        self.assertEqual(data['profile'].sfoe_band, 'Medium')
        self.assertEqual(data['profile'].female_students, 292)
        self.assertEqual(data['profile'].male_students, 326)
        self.assertEqual(data['profile'].eal_percentage, '4')
        self.assertEqual(data['profile'].aboriginal_percentage, '4')
        self.assertEqual(data['profile'].parent_satisfaction_school_percentage, '41.2%')
        self.assertEqual(data['profile'].parent_satisfaction_state_average, '71.6%')
        self.assertEqual(data['profile'].school_climate_school_percentage, '39.7%')
        self.assertEqual(data['profile'].school_climate_state_average, '58.5%')

        # Learning
        self.assertIsNone(data['learning'].teacher_judgement_english_p_6_percentage)
        self.assertEqual(data['learning'].teacher_judgement_english_7_10_percentage, '58.9%')
        self.assertIsNone(data['learning'].teacher_judgement_math_p_6_percentage)
        self.assertEqual(data['learning'].teacher_judgement_math_7_10_percentage, '67.2%')
        self.assertIsNone(data['learning'].naplan_year3_reading)
        self.assertIsNone(data['learning'].naplan_year3_numeracy)
        self.assertIsNone(data['learning'].naplan_year5_reading)
        self.assertIsNone(data['learning'].naplan_year5_numeracy)
        self.assertEqual(data['learning'].naplan_year7_reading, '59.7%')
        self.assertEqual(data['learning'].naplan_year7_numeracy, '62.3%')
        self.assertEqual(data['learning'].naplan_year9_reading, '62.2%')
        self.assertEqual(data['learning'].naplan_year9_numeracy, '54.3%')
        self.assertEqual(data['learning'].vce_completion_rate, '96.7%')
        self.assertEqual(data['learning'].vce_mean_study_score, '24.6')
        
        # Wellbeing
        self.assertIsNone(data['wellbeing'].sense_of_connectedness_4_6_percentage)
        self.assertEqual(data['wellbeing'].sense_of_connectedness_7_12_percentage, '21.7%')
        self.assertIsNone(data['wellbeing'].management_of_bullying_4_6_percentage)
        self.assertEqual(data['wellbeing'].management_of_bullying_7_12_percentage, '26.6%')
        
        # Engagement
        self.assertIsNone(data['engagement'].average_absence_days_p_6)
        self.assertEqual(data['engagement'].average_absence_days_7_12, '39.8')
        self.assertEqual(data['engagement'].student_retention_percentage, '61.8%')
        self.assertEqual(data['engagement'].student_exits_percentage, '95.2%')


    def test_extract_performance_summary_data_pri_sec(self):
        extractor = DocxExtractor('sample-reports/pri-sec-sample-report.docx')
        data = extractor.extract_performance_summary_data()

        # Profile
        self.assertEqual(data['profile'].school_name, 'Mallacoota P-12 College (3515)')
        self.assertEqual(data['profile'].total_students, 116)
        self.assertEqual(data['profile'].sfoe_band, 'Low - Medium')
        self.assertEqual(data['profile'].female_students, 56)
        self.assertEqual(data['profile'].male_students, 60)
        self.assertEqual(data['profile'].eal_percentage, 'NDP')
        self.assertEqual(data['profile'].aboriginal_percentage, 'NDP')
        self.assertEqual(data['profile'].parent_satisfaction_school_percentage, '76.5%')
        self.assertEqual(data['profile'].parent_satisfaction_state_average, '69.2%')
        self.assertEqual(data['profile'].school_climate_school_percentage, '67.9%')
        self.assertEqual(data['profile'].school_climate_state_average, '60.6%')

        # Learning
        self.assertEqual(data['learning'].teacher_judgement_english_p_6_percentage, '80.6%')
        self.assertEqual(data['learning'].teacher_judgement_english_7_10_percentage, '80.4%')
        self.assertEqual(data['learning'].teacher_judgement_math_p_6_percentage, '84.6%')
        self.assertEqual(data['learning'].teacher_judgement_math_7_10_percentage, '71.2%')
        self.assertEqual(data['learning'].naplan_year3_reading, '50.0%')
        self.assertEqual(data['learning'].naplan_year3_numeracy, '100.0%')
        self.assertEqual(data['learning'].naplan_year5_reading, '66.7%')
        self.assertEqual(data['learning'].naplan_year5_numeracy, '66.7%')
        self.assertEqual(data['learning'].naplan_year7_reading, '85.7%')
        self.assertEqual(data['learning'].naplan_year7_numeracy, '57.1%')
        self.assertEqual(data['learning'].naplan_year9_reading, '85.7%')
        self.assertEqual(data['learning'].naplan_year9_numeracy, '83.3%')
        self.assertEqual(data['learning'].vce_completion_rate, '100.0%')
        self.assertEqual(data['learning'].vce_mean_study_score, '32.2')

        # Wellbeing
        self.assertEqual(data['wellbeing'].sense_of_connectedness_4_6_percentage, '77.0%')
        self.assertEqual(data['wellbeing'].sense_of_connectedness_7_12_percentage, '59.4%')
        self.assertEqual(data['wellbeing'].management_of_bullying_4_6_percentage, '75.9%')
        self.assertEqual(data['wellbeing'].management_of_bullying_7_12_percentage, '68.7%')
        
        # Engagement
        self.assertEqual(data['engagement'].average_absence_days_p_6, '27.9')
        self.assertEqual(data['engagement'].average_absence_days_7_12, '42.5')
        self.assertEqual(data['engagement'].student_retention_percentage, '77.8%' )
        self.assertEqual(data['engagement'].student_exits_percentage, '60.0%')


    def test_extract_performance_summary_data(self):
        extractor = DocxExtractor('sample-reports/primary-sample-report.docx')
        data = extractor.extract_performance_summary_data()
        
        # Profile
        self.assertEqual(data['profile'].school_name, 'Abbotsford Primary School (1886)')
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
        
        # Learning
        self.assertEqual(data['learning'].teacher_judgement_english_p_6_percentage, '89.7%')
        self.assertIsNone(data['learning'].teacher_judgement_english_7_10_percentage)
        self.assertEqual(data['learning'].teacher_judgement_math_p_6_percentage, '91.5%')
        self.assertIsNone(data['learning'].teacher_judgement_math_7_10_percentage)
        self.assertEqual(data['learning'].naplan_year3_reading, '87.5%')
        self.assertEqual(data['learning'].naplan_year3_numeracy, '87.5%')
        self.assertEqual(data['learning'].naplan_year5_reading, '82.4%')
        self.assertEqual(data['learning'].naplan_year5_numeracy, '88.2%')
        self.assertIsNone(data['learning'].naplan_year7_reading)
        self.assertIsNone(data['learning'].naplan_year7_numeracy)
        self.assertIsNone(data['learning'].naplan_year9_reading)
        self.assertIsNone(data['learning'].naplan_year9_numeracy)
        self.assertIsNone(data['learning'].vce_completion_rate)
        self.assertIsNone(data['learning'].vce_mean_study_score)
        
        # Wellbeing
        self.assertEqual(data['wellbeing'].sense_of_connectedness_4_6_percentage, '79.0%')
        self.assertIsNone(data['wellbeing'].sense_of_connectedness_7_12_percentage)
        self.assertEqual(data['wellbeing'].management_of_bullying_4_6_percentage, '77.3%')
        self.assertIsNone(data['wellbeing'].management_of_bullying_7_12_percentage)
        
        # Engagement
        self.assertEqual(data['engagement'].average_absence_days_p_6, '17.4')
        self.assertIsNone(data['engagement'].average_absence_days_7_12)
        self.assertIsNone(data['engagement'].student_retention_percentage)
        self.assertIsNone(data['engagement'].student_exits_percentage)

if __name__ == '__main__':
    unittest.main()

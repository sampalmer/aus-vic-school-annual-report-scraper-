import unittest
from aus_vic_school_data.annual_report_parser.parser import DocxExtractor

class TestDocxExtractor(unittest.TestCase):
    def test_extract_performance_summary_data_secondary(self):
        extractor = DocxExtractor('data/sample/secondary-sample-report.docx')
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
        # Teacher Judgement
        self.assertIsNone(data['learning'].teacher_judgement_english_p_6_percentage)
        self.assertEqual(data['learning'].teacher_judgement_english_7_10_percentage, '58.9%')
        self.assertEqual(data['learning'].teacher_judgement_english_7_10_similar_schools, '69.6%')
        
        self.assertIsNone(data['learning'].teacher_judgement_math_p_6_percentage)
        self.assertEqual(data['learning'].teacher_judgement_math_7_10_percentage, '67.2%')
        self.assertEqual(data['learning'].teacher_judgement_math_7_10_similar_schools, '62.3%')

        # NAPLAN
        self.assertIsNone(data['learning'].naplan_year3_reading)
        self.assertIsNone(data['learning'].naplan_year3_numeracy)
        self.assertIsNone(data['learning'].naplan_year5_reading)
        self.assertIsNone(data['learning'].naplan_year5_numeracy)
        
        self.assertEqual(data['learning'].naplan_year7_reading, '59.7%')
        self.assertEqual(data['learning'].naplan_year7_reading_similar_schools, '62.6%')
        
        self.assertEqual(data['learning'].naplan_year7_numeracy, '62.3%')
        self.assertEqual(data['learning'].naplan_year7_numeracy_similar_schools, '57.2%')
        
        self.assertEqual(data['learning'].naplan_year9_reading, '62.2%')
        self.assertEqual(data['learning'].naplan_year9_reading_similar_schools, '58.0%')
        
        self.assertEqual(data['learning'].naplan_year9_numeracy, '54.3%')
        self.assertEqual(data['learning'].naplan_year9_numeracy_similar_schools, '53.9%')

        # VCE
        self.assertEqual(data['learning'].vce_completion_rate, '96.7%')
        self.assertEqual(data['learning'].vce_completion_rate_similar_schools, '96.5%')
        self.assertEqual(data['learning'].vce_mean_study_score, '24.6')
        
        # Wellbeing
        # Sense of Connectedness
        self.assertIsNone(data['wellbeing'].sense_of_connectedness_4_6_percentage)
        self.assertEqual(data['wellbeing'].sense_of_connectedness_7_12_percentage, '21.7%')
        self.assertEqual(data['wellbeing'].sense_of_connectedness_7_12_similar_schools, '42.4%')
        
        # Management of Bullying
        self.assertIsNone(data['wellbeing'].management_of_bullying_4_6_percentage)
        self.assertEqual(data['wellbeing'].management_of_bullying_7_12_percentage, '26.6%')
        self.assertEqual(data['wellbeing'].management_of_bullying_7_12_similar_schools, '44.1%')
        
        # Engagement
        # Student Absence
        self.assertIsNone(data['engagement'].average_absence_days_p_6)
        self.assertEqual(data['engagement'].average_absence_days_7_12, '39.8')
        self.assertEqual(data['engagement'].average_absence_days_7_12_similar_schools, '35.0')
        
        # Student Retention
        self.assertEqual(data['engagement'].student_retention_percentage, '61.8%')
        self.assertEqual(data['engagement'].student_retention_percentage_similar_schools, '70.2%')
        
        # Student Exits
        self.assertEqual(data['engagement'].student_exits_percentage, '95.2%')
        self.assertEqual(data['engagement'].student_exits_percentage_similar_schools, '83.8%')


    def test_extract_performance_summary_data_pri_sec(self):
        extractor = DocxExtractor('data/sample/pri-sec-sample-report.docx')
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
        # Teacher Judgement
        self.assertEqual(data['learning'].teacher_judgement_english_p_6_percentage, '80.6%')
        self.assertEqual(data['learning'].teacher_judgement_english_p_6_similar_schools, '83.5%')
        
        self.assertEqual(data['learning'].teacher_judgement_english_7_10_percentage, '80.4%')
        self.assertEqual(data['learning'].teacher_judgement_english_7_10_similar_schools, '69.6%')
        
        self.assertEqual(data['learning'].teacher_judgement_math_p_6_percentage, '84.6%')
        self.assertEqual(data['learning'].teacher_judgement_math_p_6_similar_schools, '85.0%')
        
        self.assertEqual(data['learning'].teacher_judgement_math_7_10_percentage, '71.2%')
        self.assertEqual(data['learning'].teacher_judgement_math_7_10_similar_schools, '63.5%')

        # NAPLAN
        self.assertEqual(data['learning'].naplan_year3_reading, '50.0%')
        self.assertEqual(data['learning'].naplan_year3_reading_similar_schools, '56.2%')
        
        self.assertEqual(data['learning'].naplan_year3_numeracy, '100.0%')
        self.assertEqual(data['learning'].naplan_year3_numeracy_similar_schools, '65.6%')
        
        self.assertEqual(data['learning'].naplan_year5_reading, '66.7%')
        self.assertEqual(data['learning'].naplan_year5_reading_similar_schools, '68.2%')
        
        self.assertEqual(data['learning'].naplan_year5_numeracy, '66.7%')
        self.assertEqual(data['learning'].naplan_year5_numeracy_similar_schools, '63.1%')
        
        self.assertEqual(data['learning'].naplan_year7_reading, '85.7%')
        self.assertEqual(data['learning'].naplan_year7_reading_similar_schools, '62.7%')
        
        self.assertEqual(data['learning'].naplan_year7_numeracy, '57.1%')
        self.assertEqual(data['learning'].naplan_year7_numeracy_similar_schools, '57.9%')
        
        self.assertEqual(data['learning'].naplan_year9_reading, '85.7%')
        self.assertEqual(data['learning'].naplan_year9_reading_similar_schools, '60.4%')
        
        self.assertEqual(data['learning'].naplan_year9_numeracy, '83.3%')
        self.assertEqual(data['learning'].naplan_year9_numeracy_similar_schools, '58.4%')

        # VCE
        self.assertEqual(data['learning'].vce_completion_rate, '100.0%')
        self.assertEqual(data['learning'].vce_completion_rate_similar_schools, '96.7%')
        self.assertEqual(data['learning'].vce_mean_study_score, '32.2')

        # Wellbeing
        # Sense of Connectedness
        self.assertEqual(data['wellbeing'].sense_of_connectedness_4_6_percentage, '77.0%')
        self.assertEqual(data['wellbeing'].sense_of_connectedness_4_6_similar_schools, '71.6%')
        
        self.assertEqual(data['wellbeing'].sense_of_connectedness_7_12_percentage, '59.4%')
        self.assertEqual(data['wellbeing'].sense_of_connectedness_7_12_similar_schools, '45.6%')
        
        # Management of Bullying
        self.assertEqual(data['wellbeing'].management_of_bullying_4_6_percentage, '75.9%')
        self.assertEqual(data['wellbeing'].management_of_bullying_4_6_similar_schools, '75.9%')
        
        self.assertEqual(data['wellbeing'].management_of_bullying_7_12_percentage, '68.7%')
        self.assertEqual(data['wellbeing'].management_of_bullying_7_12_similar_schools, '54.1%')
        
        # Engagement
        # Student Absence
        self.assertEqual(data['engagement'].average_absence_days_p_6, '27.9')
        self.assertEqual(data['engagement'].average_absence_days_p_6_similar_schools, '22.7') # Added assertion
        
        self.assertEqual(data['engagement'].average_absence_days_7_12, '42.5')
        self.assertEqual(data['engagement'].average_absence_days_7_12_similar_schools, '32.1') # Added assertion
        
        # Student Retention
        self.assertEqual(data['engagement'].student_retention_percentage, '77.8%' )
        self.assertEqual(data['engagement'].student_retention_percentage_similar_schools, '68.0%')
        
        # Student Exits
        self.assertEqual(data['engagement'].student_exits_percentage, '60.0%')
        self.assertEqual(data['engagement'].student_exits_percentage_similar_schools, '85.2%')


    def test_extract_performance_summary_data(self):
        extractor = DocxExtractor('data/sample/primary-sample-report.docx')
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
        # Teacher Judgement
        self.assertEqual(data['learning'].teacher_judgement_english_p_6_percentage, '89.7%')
        self.assertEqual(data['learning'].teacher_judgement_english_p_6_similar_schools, '91.1%')
        
        self.assertIsNone(data['learning'].teacher_judgement_english_7_10_percentage)
        
        self.assertEqual(data['learning'].teacher_judgement_math_p_6_percentage, '91.5%')
        self.assertEqual(data['learning'].teacher_judgement_math_p_6_similar_schools, '90.8%')
        
        self.assertIsNone(data['learning'].teacher_judgement_math_7_10_percentage)
        
        self.assertEqual(data['learning'].naplan_year3_reading, '87.5%')
        self.assertEqual(data['learning'].naplan_year3_reading_similar_schools, '79.5%')
        
        self.assertEqual(data['learning'].naplan_year3_numeracy, '87.5%')
        self.assertEqual(data['learning'].naplan_year3_numeracy_similar_schools, '76.5%')
        
        self.assertEqual(data['learning'].naplan_year5_reading, '82.4%')
        self.assertEqual(data['learning'].naplan_year5_reading_similar_schools, '86.3%')
        
        self.assertEqual(data['learning'].naplan_year5_numeracy, '88.2%')
        self.assertEqual(data['learning'].naplan_year5_numeracy_similar_schools, '78.3%') 
        
        self.assertIsNone(data['learning'].naplan_year7_reading)
        self.assertIsNone(data['learning'].naplan_year7_numeracy)
        self.assertIsNone(data['learning'].naplan_year9_reading)
        self.assertIsNone(data['learning'].naplan_year9_numeracy)
        self.assertIsNone(data['learning'].vce_completion_rate)
        self.assertIsNone(data['learning'].vce_mean_study_score)
        
        # Wellbeing
        # Sense of Connectedness
        self.assertEqual(data['wellbeing'].sense_of_connectedness_4_6_percentage, '79.0%')
        self.assertEqual(data['wellbeing'].sense_of_connectedness_4_6_similar_schools, '77.5%')
        
        self.assertIsNone(data['wellbeing'].sense_of_connectedness_7_12_percentage)
        
        # Management of Bullying
        self.assertEqual(data['wellbeing'].management_of_bullying_4_6_percentage, '77.3%')
        self.assertEqual(data['wellbeing'].management_of_bullying_4_6_similar_schools, '76.2%')
        
        self.assertIsNone(data['wellbeing'].management_of_bullying_7_12_percentage)
        
        # Engagement
        # Student Absence
        self.assertEqual(data['engagement'].average_absence_days_p_6, '17.4')
        self.assertEqual(data['engagement'].average_absence_days_p_6_similar_schools, '19.2')
        
        self.assertIsNone(data['engagement'].average_absence_days_7_12)
        self.assertIsNone(data['engagement'].student_retention_percentage)
        self.assertIsNone(data['engagement'].student_exits_percentage)

    def test_extract_nda_ndp(self):
        # We can pass any dummy valid docx to initialize the class
        from aus_vic_school_data.annual_report_parser.models import Learning, Wellbeing, Engagement
        extractor = DocxExtractor('data/sample/primary-sample-report.docx')
        
        # Test Learning
        learning = Learning()
        tables = [
            [
                ["Mathematics Years Prep to 6", "Latest year"],
                ["School percent", "NDA"],
                ["Similar Schools average:", "NDP"]
            ],
            [
                ["English Years 7 to 10", "Latest year"],
                ["School percent", "NDP"],
                ["Similar Schools average:", "NDA"]
            ],
            [
                ["Victorian Senior Secondary Certificate", "Latest year"],
                ["School percent", "NDA"],
                ["Similar Schools average:", "NDP"]
            ]
        ]
        extractor._extract_learning_metrics(learning, [], tables)
        self.assertEqual(learning.teacher_judgement_math_p_6_percentage, "NDA")
        self.assertEqual(learning.teacher_judgement_math_p_6_similar_schools, "NDP")
        self.assertEqual(learning.teacher_judgement_english_7_10_percentage, "NDP")
        self.assertEqual(learning.teacher_judgement_english_7_10_similar_schools, "NDA")
        self.assertEqual(learning.vce_completion_rate, "NDA")
        self.assertEqual(learning.vce_completion_rate_similar_schools, "NDP")

        # Test Learning Text Fallback
        learning_text = Learning()
        metrics = [
            "Mathematics Years Prep to 6",
            "Latest year",
            "School average:",
            "NDA",
            "Similar Schools average",
            "NDP",
            "English Years Prep to 6",
            "Latest year",
            "School percent",
            "NDP",
            "Similar Schools check",
            "NDA"
        ]
        extractor._extract_learning_metrics(learning_text, metrics, [])
        self.assertEqual(learning_text.teacher_judgement_math_p_6_percentage, "NDA")
        self.assertEqual(learning_text.teacher_judgement_math_p_6_similar_schools, "NDP")
        self.assertEqual(learning_text.teacher_judgement_english_p_6_percentage, "NDP")
        self.assertEqual(learning_text.teacher_judgement_english_p_6_similar_schools, "NDA")

        # Test Wellbeing
        wellbeing = Wellbeing()
        tables = [
             [
                 ["Sense of Connectedness Years 4 to 6", "Latest year"],
                 ["School percent", "NDA"],
                 ["Similar Schools average:", "NDP"]
             ]
        ]
        extractor._extract_wellbeing_metrics(wellbeing, [], tables)
        self.assertEqual(wellbeing.sense_of_connectedness_4_6_percentage, "NDA")
        self.assertEqual(wellbeing.sense_of_connectedness_4_6_similar_schools, "NDP")

        # Test Wellbeing Text Fallback
        wellbeing_text = Wellbeing()
        metrics = [
            "Sense of Connectedness", "Years 4", "to", "6",
            "School percentage", "NDA",
            "Similar Schools average", "NDP"
        ]
        extractor._extract_wellbeing_metrics(wellbeing_text, metrics, [])
        self.assertEqual(wellbeing_text.sense_of_connectedness_4_6_percentage, "NDA")
        self.assertEqual(wellbeing_text.sense_of_connectedness_4_6_similar_schools, "NDP")

        # Test Engagement
        engagement = Engagement()
        tables = [
             [
                 ["Average Number of Student Absence Days Years Prep to 6", "Latest year"],
                 ["School percent", "NDA"],
                 ["Similar Schools average:", "NDP"]
             ]
        ]
        extractor._extract_engagement_metrics(engagement, [], tables)
        self.assertEqual(engagement.average_absence_days_p_6, "NDA")
        self.assertEqual(engagement.average_absence_days_p_6_similar_schools, "NDP")

if __name__ == '__main__':
    unittest.main()

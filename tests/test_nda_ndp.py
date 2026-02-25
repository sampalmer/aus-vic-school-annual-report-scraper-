import unittest
from aus_vic_school_data.annual_report_parser.parser import DocxExtractor
from aus_vic_school_data.annual_report_parser.models import Learning, Wellbeing, Engagement

class TestNDP(unittest.TestCase):
    def test_nda_ndp_extraction(self):
        extractor = DocxExtractor('dummy.docx')
        
        # Test Learning
        learning = Learning()
        tables = [
            [
                ["Years Prep to 6", "School percent", "Similar Schools"],
                ["Mathematics", "NDA", "NDP"]
            ],
            [
                ["Years 7 to 10", "School percent", "Similar Schools"],
                ["English", "NDP", "NDA"]
            ],
            [
                ["Victorian Senior Secondary Certificate", "Latest year", "Similar Schools"],
                ["VCE completion rate", "NDA", "NDP"]
            ]
        ]
        extractor._extract_learning_metrics(learning, [], tables)
        self.assertEqual(learning.teacher_judgement_math_p_6_percentage, "NDA")
        self.assertEqual(learning.teacher_judgement_math_p_6_similar_schools, "NDP")
        self.assertEqual(learning.teacher_judgement_english_7_10_percentage, "NDP")
        self.assertEqual(learning.teacher_judgement_english_7_10_similar_schools, "NDA")
        self.assertEqual(learning.vce_completion_rate, "NDA")
        self.assertEqual(learning.vce_completion_rate_similar_schools, "NDP")

        # Test Wellbeing
        wellbeing = Wellbeing()
        tables = [
             [
                 ["Years 4 to 6", "Latest year percent", "Similar Schools average"],
                 ["Sense of Connectedness", "NDA", "NDP"]
             ]
        ]
        extractor._extract_wellbeing_metrics(wellbeing, [], tables)
        self.assertEqual(wellbeing.sense_of_connectedness_4_6_percentage, "NDA")
        self.assertEqual(wellbeing.sense_of_connectedness_4_6_similar_schools, "NDP")

        # Test Engagement
        engagement = Engagement()
        tables = [
             [
                 ["Years Prep to 6", "Latest year", "Similar Schools average"],
                 ["Average Number of Student Absence Days", "NDA", "NDP"]
             ]
        ]
        extractor._extract_engagement_metrics(engagement, [], tables)
        self.assertEqual(engagement.average_absence_days_p_6, "NDA")
        self.assertEqual(engagement.average_absence_days_p_6_similar_schools, "NDP")

if __name__ == '__main__':
    unittest.main()

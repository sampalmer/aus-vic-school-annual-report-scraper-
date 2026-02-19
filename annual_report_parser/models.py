from dataclasses import dataclass, field
from typing import List, Optional, Any, Dict

@dataclass
class Learning:
    # Teacher Judgement
    teacher_judgement_english_p_6_percentage: Optional[str] = None
    teacher_judgement_english_p_6_similar_schools: Optional[str] = None
    teacher_judgement_english_7_10_percentage: Optional[str] = None
    teacher_judgement_english_7_10_similar_schools: Optional[str] = None
    teacher_judgement_math_p_6_percentage: Optional[str] = None
    teacher_judgement_math_p_6_similar_schools: Optional[str] = None
    teacher_judgement_math_7_10_percentage: Optional[str] = None
    teacher_judgement_math_7_10_similar_schools: Optional[str] = None
    
    # NAPLAN
    naplan_year3_reading: Optional[str] = None
    naplan_year3_reading_similar_schools: Optional[str] = None
    naplan_year3_numeracy: Optional[str] = None
    naplan_year3_numeracy_similar_schools: Optional[str] = None
    naplan_year5_reading: Optional[str] = None
    naplan_year5_reading_similar_schools: Optional[str] = None
    naplan_year5_numeracy: Optional[str] = None
    naplan_year5_numeracy_similar_schools: Optional[str] = None
    naplan_year7_reading: Optional[str] = None
    naplan_year7_reading_similar_schools: Optional[str] = None
    naplan_year7_numeracy: Optional[str] = None
    naplan_year7_numeracy_similar_schools: Optional[str] = None
    naplan_year9_reading: Optional[str] = None
    naplan_year9_reading_similar_schools: Optional[str] = None
    naplan_year9_numeracy: Optional[str] = None
    naplan_year9_numeracy_similar_schools: Optional[str] = None
    
    # VCE
    vce_completion_rate: Optional[str] = None
    vce_completion_rate_similar_schools: Optional[str] = None
    vce_mean_study_score: Optional[str] = None
    vce_mean_study_score_similar_schools: Optional[str] = None

@dataclass
class Wellbeing:
    sense_of_connectedness_4_6_percentage: Optional[str] = None
    sense_of_connectedness_4_6_similar_schools: Optional[str] = None
    sense_of_connectedness_7_12_percentage: Optional[str] = None
    sense_of_connectedness_7_12_similar_schools: Optional[str] = None
    management_of_bullying_4_6_percentage: Optional[str] = None
    management_of_bullying_4_6_similar_schools: Optional[str] = None
    management_of_bullying_7_12_percentage: Optional[str] = None
    management_of_bullying_7_12_similar_schools: Optional[str] = None

@dataclass
class Engagement:
    average_absence_days_p_6: Optional[str] = None
    average_absence_days_p_6_similar_schools: Optional[str] = None
    average_absence_days_7_12: Optional[str] = None
    average_absence_days_7_12_similar_schools: Optional[str] = None
    student_retention_percentage: Optional[str] = None
    student_retention_percentage_similar_schools: Optional[str] = None
    student_exits_percentage: Optional[str] = None
    student_exits_percentage_similar_schools: Optional[str] = None

@dataclass
class SchoolProfile:
    school_name: Optional[str] = None
    total_students: Optional[int] = None
    sfoe_band: Optional[str] = None
    female_students: Optional[int] = None
    male_students: Optional[int] = None
    eal_percentage: Optional[str] = None
    aboriginal_percentage: Optional[str] = None
    parent_satisfaction_school_percentage: Optional[str] = None
    parent_satisfaction_similar_schools: Optional[str] = None
    parent_satisfaction_state_average: Optional[str] = None
    school_climate_school_percentage: Optional[str] = None
    school_climate_similar_schools: Optional[str] = None
    school_climate_state_average: Optional[str] = None

@dataclass
class School:
    profile: SchoolProfile = field(default_factory=SchoolProfile)
    learning: Learning = field(default_factory=Learning)
    wellbeing: Wellbeing = field(default_factory=Wellbeing)
    engagement: Engagement = field(default_factory=Engagement)
from dataclasses import dataclass, field
from typing import List, Optional, Any

@dataclass
class School:
    school_name: str
    total_students: int
    sfoe_band: str
    female_students: Optional[int] = None
    male_students: Optional[int] = None
    eal_percentage: Optional[str] = None
    aboriginal_percentage: Optional[str] = None
    parent_satisfaction_school_percentage: Optional[str] = None
    parent_satisfaction_state_average: Optional[str] = None
    school_climate_school_percentage: Optional[str] = None
    school_climate_state_average: Optional[str] = None
    tables: List[List[List[str]]] = field(default_factory=list)
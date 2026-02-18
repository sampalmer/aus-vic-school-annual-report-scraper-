import re
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph
from .models import Learning, Wellbeing, Engagement, SchoolProfile

class DocxExtractor:
    def __init__(self, document_path):
        self.document = Document(document_path)

    def extract_performance_summary_data(self):
        data = {}
        
        # Initialize structured data objects
        data['profile'] = SchoolProfile()
        data['learning'] = Learning()
        data['wellbeing'] = Wellbeing()
        data['engagement'] = Engagement()
        
        # Local lists to hold raw data for processing
        raw_metrics = {'learning': [], 'wellbeing': [], 'engagement': []}
        raw_tables = {'learning': [], 'wellbeing': [], 'engagement': []}
        all_tables = []
        
        # State machine variables
        in_performance_summary = False
        performance_summary_text = []
        current_section = None # 'learning', 'wellbeing', 'engagement' or None
        
        section_map = {
            'LEARNING': 'learning',
            'WELLBEING': 'wellbeing',
            'ENGAGEMENT': 'engagement'
        }

        # Iterate through all elements in the document body
        for element in self.document.element.body.iterchildren():
            if element.tag.endswith('p'):
                para = Paragraph(element, self.document._body)
                para_text = para.text.strip()
                if not para_text:
                    continue
                
                if "School Name:" in para_text and data['profile'].school_name is None:
                    match = re.search(r"School Name: (.*)", para_text)
                    if match:
                        data['profile'].school_name = match.group(1).strip()

                if para_text == 'Performance Summary':
                    in_performance_summary = True
                    continue
                
                if in_performance_summary and ('Financial Performance' in para_text or 
                                               'Financial Performance and Position' in para_text):
                    in_performance_summary = False
                    break
                
                if in_performance_summary:
                    performance_summary_text.append(para_text)
                    
                    for key, val in section_map.items():
                        if para_text == key:
                            current_section = val
                            break
                    
                    if current_section:
                        raw_metrics[current_section].append(para_text)


            elif element.tag.endswith('tbl'):
                if in_performance_summary:
                    for table in self.document.tables:
                        if table._tbl is element:
                            table_data = []
                            for row in table.rows:
                                row_data = [cell.text.strip() for cell in row.cells]
                                table_data.append(row_data)
                            
                            all_tables.append(table_data)
                            
                            if current_section:
                                raw_tables[current_section].append(table_data)
                            break

        # Join all text for regex processing (legacy/specific fields)
        full_text = "\n".join(performance_summary_text)
        self._extract_text_fields(full_text, data['profile'], all_tables)
        
        # Process structured data using locally collected raw data
        self._process_structured_data(data, raw_metrics, raw_tables)
        
        return data

    def _process_structured_data(self, data, raw_metrics, raw_tables):
        self._extract_learning_metrics(data['learning'], raw_metrics['learning'], raw_tables['learning'])
        self._extract_wellbeing_metrics(data['wellbeing'], raw_metrics['wellbeing'], raw_tables['wellbeing'])
        self._extract_engagement_metrics(data['engagement'], raw_metrics['engagement'], raw_tables['engagement'])

    def _extract_learning_metrics(self, learning, metrics, tables):
        # 1. Table Extraction (Prioritize structured data)
        for table in tables:
            if not table: continue
            header_row = table[0]
            header_text = " ".join(header_row).replace('\n', ' ')
            
            # Determine column index for "Latest year"
            val_col_idx = -1
            for k, h in enumerate(header_row):
                if "Latest year" in h:
                    val_col_idx = k
                    break
            
            if val_col_idx == -1:
                val_col_idx = len(header_row) - 1 # Fallback

            def get_val(tbl, row_start=1):
                if len(tbl) > row_start:
                     row = tbl[row_start]
                     # First try specific column if valid and in range
                     if 0 <= val_col_idx < len(row):
                         val = row[val_col_idx]
                         match = re.search(r"(\d+\.?\d*)%", val)
                         if match: return match.group(0)
                         
                     # Fallback: Search generic percentage in the row (First one found)
                     for cell in row:
                         match = re.search(r"(\d+\.?\d*)%", cell)
                         if match: return match.group(0)
                return None

            # Teacher Judgement
            if "English" in header_text:
                if "Years Prep" in header_text and learning.teacher_judgement_english_p_6_percentage is None:
                    if len(table) > 1: learning.teacher_judgement_english_p_6_percentage = get_val(table)
                if "Years 7" in header_text and learning.teacher_judgement_english_7_10_percentage is None:
                    if len(table) > 1: learning.teacher_judgement_english_7_10_percentage = get_val(table)
            
            if "Mathematics" in header_text:
                if "Years Prep" in header_text and learning.teacher_judgement_math_p_6_percentage is None:
                    learning.teacher_judgement_math_p_6_percentage = get_val(table)
                if "Years 7" in header_text and learning.teacher_judgement_math_7_10_percentage is None:
                    learning.teacher_judgement_math_7_10_percentage = get_val(table)

            # NAPLAN
            if "Reading" in header_text:
                 val = get_val(table)
                 if "Year 3" in header_text and learning.naplan_year3_reading is None: learning.naplan_year3_reading = val
                 if "Year 5" in header_text and learning.naplan_year5_reading is None: learning.naplan_year5_reading = val
                 if "Year 7" in header_text and learning.naplan_year7_reading is None: learning.naplan_year7_reading = val
                 if "Year 9" in header_text and learning.naplan_year9_reading is None: learning.naplan_year9_reading = val
            
            if "Numeracy" in header_text:
                 val = get_val(table)
                 if "Year 3" in header_text and learning.naplan_year3_numeracy is None: learning.naplan_year3_numeracy = val
                 if "Year 5" in header_text and learning.naplan_year5_numeracy is None: learning.naplan_year5_numeracy = val
                 if "Year 7" in header_text and learning.naplan_year7_numeracy is None: learning.naplan_year7_numeracy = val
                 if "Year 9" in header_text and learning.naplan_year9_numeracy is None: learning.naplan_year9_numeracy = val

            # VCE
            if "Victorian Senior Secondary Certificate" in header_text:
                 if learning.vce_completion_rate is None: learning.vce_completion_rate = get_val(table)
            
            if "Mean study score" in header_text:
                 for cell in header_row:
                      match = re.match(r"^(\d+\.?\d*)$", cell.strip())
                      if match and learning.vce_mean_study_score is None: 
                          learning.vce_mean_study_score = match.group(0)

        # 2. Text Extraction (Fallback and for Primary)
        for i, text in enumerate(metrics):
            # Teacher Judgement - English
            if "English" in text:
                is_prep = "Years Prep" in text or (i+1 < len(metrics) and "Years Prep" in metrics[i+1])
                if is_prep and learning.teacher_judgement_english_p_6_percentage is None:
                    for j in range(i+1, min(i+10, len(metrics))):
                        if "%" in metrics[j]:
                             learning.teacher_judgement_english_p_6_percentage = metrics[j]
                             break
            
            # Teacher Judgement - Math
            if "Mathematics" in text:
                is_prep = "Years Prep" in text or (i+1 < len(metrics) and "Years Prep" in metrics[i+1])
                if is_prep and learning.teacher_judgement_math_p_6_percentage is None:
                    for j in range(i+1, min(i+10, len(metrics))):
                        if "%" in metrics[j]:
                             learning.teacher_judgement_math_p_6_percentage = metrics[j]
                             break
            
            # NAPLAN
            for year in ['3', '5', '7', '9']:
                if "Reading" in text and f"Year {year}" in metrics[i+1]:
                    for j in range(i+1, min(i+15, len(metrics))):
                        current_val = getattr(learning, f'naplan_year{year}_reading')
                        if "%" in metrics[j] and current_val is None:
                            setattr(learning, f'naplan_year{year}_reading', metrics[j])
                            break
                if "Numeracy" in text and f"Year {year}" in metrics[i+1]:
                     for j in range(i+1, min(i+15, len(metrics))):
                        current_val = getattr(learning, f'naplan_year{year}_numeracy')
                        if "%" in metrics[j] and current_val is None:
                             setattr(learning, f'naplan_year{year}_numeracy', metrics[j])
                             break


    def _extract_wellbeing_metrics(self, wellbeing, metrics, tables):
        # 1. Tables
        for table in tables:
            header = " ".join(table[0]).replace('\n', ' ')
            
            val_col_idx = -1
            for k, h in enumerate(table[0]):
                if "Latest year" in h:
                    val_col_idx = k
                    break
            if val_col_idx == -1: val_col_idx = len(table[0]) - 1

            def get_val(tbl):
                 if len(tbl) > 1 and len(tbl[1]) > val_col_idx:
                     match = re.search(r"(\d+\.?\d*)%", tbl[1][val_col_idx])
                     if match: return match.group(0)
                 return None

            if "Sense of Connectedness" in header:
                val = get_val(table)
                if "Years 4" in header and wellbeing.sense_of_connectedness_4_6_percentage is None: 
                    wellbeing.sense_of_connectedness_4_6_percentage = val
                if "Years 7" in header and wellbeing.sense_of_connectedness_7_12_percentage is None: 
                    wellbeing.sense_of_connectedness_7_12_percentage = val

            if "Management of Bullying" in header:
                val = get_val(table)
                if "Years 4" in header and wellbeing.management_of_bullying_4_6_percentage is None: 
                    wellbeing.management_of_bullying_4_6_percentage = val
                if "Years 7" in header and wellbeing.management_of_bullying_7_12_percentage is None: 
                    wellbeing.management_of_bullying_7_12_percentage = val

        # 2. Text
        for i, text in enumerate(metrics):
            if "Sense of Connectedness" in text:
                 for j in range(i+1, min(i+10, len(metrics))):
                    if "%" in metrics[j]:
                         if wellbeing.sense_of_connectedness_4_6_percentage is None:
                             wellbeing.sense_of_connectedness_4_6_percentage = metrics[j]
                         break
            if "Management of Bullying" in text:
                 for j in range(i+1, min(i+10, len(metrics))):
                    if "%" in metrics[j]:
                         if wellbeing.management_of_bullying_4_6_percentage is None:
                             wellbeing.management_of_bullying_4_6_percentage = metrics[j]
                         break

    def _extract_engagement_metrics(self, engagement, metrics, tables):
        # 1. Tables
        for table in tables:
            header = " ".join(table[0]).replace('\n', ' ')
            
            val_col_idx = -1
            for k, h in enumerate(table[0]):
                if "Latest year" in h:
                    val_col_idx = k
                    break
            if val_col_idx == -1: val_col_idx = len(table[0]) - 1

            def get_val_txt(tbl):
                 if len(tbl) > 1:
                     # Check columns
                     if len(tbl[1]) > val_col_idx:
                         return tbl[1][val_col_idx]
                 return None
            
            if "Student Absence" in header:
                 val = get_val_txt(table)
                 # Clean value
                 if val:
                     match = re.match(r"^\d+\.?\d*$", val)
                     if match: val = match.group(0)
                 
                 if "Years Prep" in header and engagement.average_absence_days_p_6 is None: 
                     engagement.average_absence_days_p_6 = val
                 if "Years 7" in header and engagement.average_absence_days_7_12 is None: 
                     engagement.average_absence_days_7_12 = val

            if "Student Retention" in header:
                 val = get_val_txt(table)
                 if val:
                      match = re.search(r"(\d+\.?\d*)%", val)
                      if match and engagement.student_retention_percentage is None: 
                          engagement.student_retention_percentage = match.group(0)

            if "Student Exits" in header:
                 val = get_val_txt(table)
                 if val:
                      match = re.search(r"(\d+\.?\d*)%", val)
                      if match and engagement.student_exits_percentage is None: 
                          engagement.student_exits_percentage = match.group(0)

        # 2. Text
        for i, text in enumerate(metrics):
            if "School average number of absence days" in text:
                 for j in range(i+1, min(i+5, len(metrics))):
                    if re.match(r"^\d+\.?\d*$", metrics[j]):
                         if engagement.average_absence_days_p_6 is None:
                            engagement.average_absence_days_p_6 = metrics[j] 
                         break

    def _extract_val_from_table(self, table, row_trigger):
        # Deprecated helper, using inline logic now
        pass

    def _extract_text_fields(self, text, profile, tables):
        # School Name
        match = re.search(r"School Name: (.*)", text)
        if match:
            profile.school_name = match.group(1).strip()
            
        # Number of students
        match = re.search(r"A total of (\d+) students were enrolled", text)
        if match:
            profile.total_students = int(match.group(1))
            
        match = re.search(r"(\d+) female", text)
        if match:
            profile.female_students = int(match.group(1))

        match = re.search(r"(\d+) male", text)
        if match:
            profile.male_students = int(match.group(1))
            
        # EAL percentage
        match = re.search(r"(\d+|NDP)\s+percent of students had English as an additional language", text)
        if match:
            profile.eal_percentage = match.group(1)
            
        # Aboriginal percentage
        match = re.search(r"and\s+(\d+|NDP)\s+percent were Aboriginal or Torres Strait Islander", text)
        if match:
            profile.aboriginal_percentage = match.group(1)
            
        # SFOE band value
        for line in text.split('\n'):
            if "This school’s SFOE band value is:" in line:
                profile.sfoe_band = line.replace("This school’s SFOE band value is:", "").strip()
                break
            
        # Parent Satisfaction and School Climate
        # Extract from tables
        for table in tables:
            if not table:
                continue
            
            # Check headers (first row)
            headers = [h.replace('\n', ' ') for h in table[0]]
            header_text = " ".join(headers)
            
            if "Parent Satisfaction" in header_text:
                for row in table:
                    if not row: continue
                    row_text = " ".join(row)
                    if "School percentage endorsement" in row_text:
                        match = re.search(r"(\d+\.?\d*)%", row_text)
                        if match and profile.parent_satisfaction_school_percentage is None:
                            profile.parent_satisfaction_school_percentage = match.group(0)
                    
                    if "State average" in row_text:
                        match = re.search(r"(\d+\.?\d*)%", row_text)
                        if match and profile.parent_satisfaction_state_average is None:
                             profile.parent_satisfaction_state_average = match.group(0)

            if "School Climate" in header_text:
                for row in table:
                    if not row: continue
                    row_text = " ".join(row)
                    if "School percentage endorsement" in row_text:
                         match = re.search(r"(\d+\.?\d*)%", row_text)
                         if match and profile.school_climate_school_percentage is None:
                            profile.school_climate_school_percentage = match.group(0)
                    
                    if "State average" in row_text:
                        match = re.search(r"(\d+\.?\d*)%", row_text)
                        if match and profile.school_climate_state_average is None:
                             profile.school_climate_state_average = match.group(0)

        # Fallback: Extract from text
        lines = text.splitlines()
        for i, line in enumerate(lines):
            clean_line = line.strip()
            
            if clean_line == "Parent Satisfaction":
                for j in range(i + 1, min(i + 10, len(lines))):
                    sub_line = lines[j].strip()
                    if "School percentage endorsement:" in sub_line:
                        if j + 1 < len(lines):
                            val = lines[j+1].strip()
                            if '%' in val and profile.parent_satisfaction_school_percentage is None:
                                profile.parent_satisfaction_school_percentage = val
                    if "State average" in sub_line and "primary schools" in sub_line: 
                        if j + 1 < len(lines):
                             val = lines[j+1].strip()
                             if '%' in val and profile.parent_satisfaction_state_average is None:
                                profile.parent_satisfaction_state_average = val

            if clean_line == "School Climate":
                 for j in range(i + 1, min(i + 10, len(lines))):
                    sub_line = lines[j].strip()
                    if "School percentage endorsement:" in sub_line:
                        if j + 1 < len(lines):
                            val = lines[j+1].strip()
                            if '%' in val and profile.school_climate_school_percentage is None:
                                profile.school_climate_school_percentage = val
                    if "State average" in sub_line and "primary schools" in sub_line:
                        if j + 1 < len(lines):
                             val = lines[j+1].strip()
                             if '%' in val and profile.school_climate_state_average is None:
                                profile.school_climate_state_average = val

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
                         match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", val)
                         if match: return match.group(0)
                         
                     # Fallback: Search generic percentage in the row (First one found)
                     for cell in row:
                         match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", cell)
                         if match: return match.group(0)
                return None

            def get_similar_val(tbl):
                for r_idx, row in enumerate(tbl):
                    row_text = " ".join(row)
                    # Relaxed matching
                    if "Similar Schools" in row_text:
                        # Use the SAME column index as the main value
                        if 0 <= val_col_idx < len(row):
                             val = row[val_col_idx]
                             match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", val)
                             if match: return match.group(0)
                        # Fallback
                        for cell in row:
                             match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", cell)
                             if match: return match.group(0)
                return None

            # Teacher Judgement
            if "English" in header_text:
                if "Years Prep" in header_text:
                     if learning.teacher_judgement_english_p_6_percentage is None:
                         if len(table) > 1: learning.teacher_judgement_english_p_6_percentage = get_val(table)
                     if learning.teacher_judgement_english_p_6_similar_schools is None:
                         learning.teacher_judgement_english_p_6_similar_schools = get_similar_val(table)
                         
                if "Years 7" in header_text:
                     if learning.teacher_judgement_english_7_10_percentage is None:
                         if len(table) > 1: learning.teacher_judgement_english_7_10_percentage = get_val(table)
                     if learning.teacher_judgement_english_7_10_similar_schools is None:
                         learning.teacher_judgement_english_7_10_similar_schools = get_similar_val(table)

            if "Mathematics" in header_text:
                if "Years Prep" in header_text:
                     if learning.teacher_judgement_math_p_6_percentage is None:
                        learning.teacher_judgement_math_p_6_percentage = get_val(table)
                     if learning.teacher_judgement_math_p_6_similar_schools is None:
                        learning.teacher_judgement_math_p_6_similar_schools = get_similar_val(table)

                if "Years 7" in header_text:
                     if learning.teacher_judgement_math_7_10_percentage is None:
                        learning.teacher_judgement_math_7_10_percentage = get_val(table)
                     if learning.teacher_judgement_math_7_10_similar_schools is None:
                        learning.teacher_judgement_math_7_10_similar_schools = get_similar_val(table)

            # NAPLAN
            if "Reading" in header_text:
                 val = get_val(table)
                 sim_val = get_similar_val(table)
                 if "Year 3" in header_text: 
                     if learning.naplan_year3_reading is None: learning.naplan_year3_reading = val
                     if learning.naplan_year3_reading_similar_schools is None: learning.naplan_year3_reading_similar_schools = sim_val
                 if "Year 5" in header_text: 
                     if learning.naplan_year5_reading is None: learning.naplan_year5_reading = val
                     if learning.naplan_year5_reading_similar_schools is None: learning.naplan_year5_reading_similar_schools = sim_val
                 if "Year 7" in header_text: 
                     if learning.naplan_year7_reading is None: learning.naplan_year7_reading = val
                     if learning.naplan_year7_reading_similar_schools is None: learning.naplan_year7_reading_similar_schools = sim_val
                 if "Year 9" in header_text: 
                     if learning.naplan_year9_reading is None: learning.naplan_year9_reading = val
                     if learning.naplan_year9_reading_similar_schools is None: learning.naplan_year9_reading_similar_schools = sim_val
            
            if "Numeracy" in header_text:
                 val = get_val(table)
                 sim_val = get_similar_val(table)
                 if "Year 3" in header_text: 
                     if learning.naplan_year3_numeracy is None: learning.naplan_year3_numeracy = val
                     if learning.naplan_year3_numeracy_similar_schools is None: learning.naplan_year3_numeracy_similar_schools = sim_val
                 if "Year 5" in header_text: 
                     if learning.naplan_year5_numeracy is None: learning.naplan_year5_numeracy = val
                     if learning.naplan_year5_numeracy_similar_schools is None: learning.naplan_year5_numeracy_similar_schools = sim_val
                 if "Year 7" in header_text: 
                     if learning.naplan_year7_numeracy is None: learning.naplan_year7_numeracy = val
                     if learning.naplan_year7_numeracy_similar_schools is None: learning.naplan_year7_numeracy_similar_schools = sim_val
                 if "Year 9" in header_text: 
                     if learning.naplan_year9_numeracy is None: learning.naplan_year9_numeracy = val
                     if learning.naplan_year9_numeracy_similar_schools is None: learning.naplan_year9_numeracy_similar_schools = sim_val

             # VCE
            if "Victorian Senior Secondary Certificate" in header_text:
                 if learning.vce_completion_rate is None: learning.vce_completion_rate = get_val(table)
                 if learning.vce_completion_rate_similar_schools is None: learning.vce_completion_rate_similar_schools = get_similar_val(table)
            
            if "Mean study score" in header_text:
                 def get_val_num(tbl, row_start=0):
                    # Iterate rows from row_start
                    for r_i in range(row_start, len(tbl)):
                         row = tbl[r_i]
                         # Try specific column first
                         if 0 <= val_col_idx < len(row):
                             val = row[val_col_idx]
                             match = re.search(r"(NDA|NDP|\d{1,2}\.\d{1,2})", val)
                             if match:
                                 if match.group(0) in ["NDA", "NDP"]: return match.group(0)
                                 if float(match.group(0)) <= 50: return match.group(0)
                         # Fallback: search row for decimal number (score)
                         for cell in row:
                             match = re.search(r"(NDA|NDP|\d{1,2}\.\d{1,2})", cell)
                             if match:
                                 if match.group(0) in ["NDA", "NDP"]: return match.group(0)
                                 if float(match.group(0)) <= 50: return match.group(0)
                    return None
                 
                 if learning.vce_mean_study_score is None: learning.vce_mean_study_score = get_val_num(table)

        # 2. Text Extraction (Fallback and for Primary)
        for i, text in enumerate(metrics):
            
            # Helper to find similar schools in text
            def get_text_similar(start_idx):
                for k in range(start_idx, min(start_idx+10, len(metrics))):
                     if "Similar Schools" in metrics[k]: # Relaxed match
                         # Look for % in next few lines
                         for m in range(k+1, min(k+5, len(metrics))):
                             val = metrics[m].strip()
                             if "%" in val or val in ["NDA", "NDP"]: return val
                return None

            # Teacher Judgement - English
            if "English" in text:
                is_prep = "Years Prep" in text or (i+1 < len(metrics) and "Years Prep" in metrics[i+1])
                if is_prep:
                    if learning.teacher_judgement_english_p_6_percentage is None:
                        # Scan forward for School Percentage
                        found_school_val = False
                        for j in range(i+1, min(i+10, len(metrics))):
                            val = metrics[j].strip()
                            if ("%" in val or val in ["NDA", "NDP"]) and not found_school_val:
                                 learning.teacher_judgement_english_p_6_percentage = val
                                 found_school_val = True
                                 continue
                            
                            # After finding school val, look for Similar Schools
                            if found_school_val:
                                if "Similar Schools average" in metrics[j] or "Similar Schools" in metrics[j]:
                                     for m in range(j+1, min(j+5, len(metrics))):
                                         sim_val = metrics[m].strip()
                                         if "%" in sim_val or sim_val in ["NDA", "NDP"]:
                                             if learning.teacher_judgement_english_p_6_similar_schools is None:
                                                 learning.teacher_judgement_english_p_6_similar_schools = sim_val
                                             break
            
            # Teacher Judgement - Math
            if "Mathematics" in text:
                is_prep = "Years Prep" in text or (i+1 < len(metrics) and "Years Prep" in metrics[i+1])
                if is_prep:
                    if learning.teacher_judgement_math_p_6_percentage is None:
                        for j in range(i+1, min(i+10, len(metrics))):
                            val = metrics[j].strip()
                            if "%" in val or val in ["NDA", "NDP"]:
                                 learning.teacher_judgement_math_p_6_percentage = val
                                 if learning.teacher_judgement_math_p_6_similar_schools is None:
                                     learning.teacher_judgement_math_p_6_similar_schools = get_text_similar(j)
                                 break
            
            # NAPLAN
            for year in ['3', '5', '7', '9']:
                if "Reading" in text and f"Year {year}" in metrics[i+1]:
                    for j in range(i+1, min(i+15, len(metrics))):
                        current_val = getattr(learning, f'naplan_year{year}_reading')
                        val = metrics[j].strip()
                        if ("%" in val or val in ["NDA", "NDP"]) and current_val is None:
                            setattr(learning, f'naplan_year{year}_reading', val)
                            if getattr(learning, f'naplan_year{year}_reading_similar_schools') is None:
                                setattr(learning, f'naplan_year{year}_reading_similar_schools', get_text_similar(j))
                            break
                if "Numeracy" in text and f"Year {year}" in metrics[i+1]:
                     for j in range(i+1, min(i+15, len(metrics))):
                        current_val = getattr(learning, f'naplan_year{year}_numeracy')
                        val = metrics[j].strip()
                        if ("%" in val or val in ["NDA", "NDP"]) and current_val is None:
                             setattr(learning, f'naplan_year{year}_numeracy', val)
                             if getattr(learning, f'naplan_year{year}_numeracy_similar_schools') is None:
                                setattr(learning, f'naplan_year{year}_numeracy_similar_schools', get_text_similar(j))
                             break


    def _extract_wellbeing_metrics(self, wellbeing, metrics, tables):
        # 1. Tables
        for table in tables:
            header_row = table[0]
            header_text = " ".join(header_row).replace('\n', ' ')
            
            val_col_idx = -1
            for k, h in enumerate(header_row):
                if "Latest year" in h:
                    val_col_idx = k
                    break
            if val_col_idx == -1: val_col_idx = len(header_row) - 1

            def get_val(tbl, row_start=1):
                if len(tbl) > row_start:
                     row = tbl[row_start]
                     if 0 <= val_col_idx < len(row):
                         val = row[val_col_idx]
                         match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", val)
                         if match: return match.group(0)
                     for cell in row:
                         match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", cell)
                         if match: return match.group(0)
                return None

            def get_similar_val(tbl):
                for r_idx, row in enumerate(tbl):
                    row_text = " ".join(row)
                    if "Similar Schools average" in row_text:
                        if 0 <= val_col_idx < len(row):
                             val = row[val_col_idx]
                             match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", val)
                             if match: return match.group(0)
                        for cell in row:
                             match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", cell)
                             if match: return match.group(0)
                return None

            if "Sense of Connectedness" in header_text:
                val = get_val(table)
                sim_val = get_similar_val(table)
                if "Years 4" in header_text: 
                    if wellbeing.sense_of_connectedness_4_6_percentage is None: wellbeing.sense_of_connectedness_4_6_percentage = val
                    if wellbeing.sense_of_connectedness_4_6_similar_schools is None: wellbeing.sense_of_connectedness_4_6_similar_schools = sim_val
                if "Years 7" in header_text: 
                    if wellbeing.sense_of_connectedness_7_12_percentage is None: wellbeing.sense_of_connectedness_7_12_percentage = val
                    if wellbeing.sense_of_connectedness_7_12_similar_schools is None: wellbeing.sense_of_connectedness_7_12_similar_schools = sim_val

            if "Management of Bullying" in header_text:
                val = get_val(table)
                sim_val = get_similar_val(table)
                if "Years 4" in header_text: 
                    if wellbeing.management_of_bullying_4_6_percentage is None: wellbeing.management_of_bullying_4_6_percentage = val
                    if wellbeing.management_of_bullying_4_6_similar_schools is None: wellbeing.management_of_bullying_4_6_similar_schools = sim_val
                if "Years 7" in header_text: 
                    if wellbeing.management_of_bullying_7_12_percentage is None: wellbeing.management_of_bullying_7_12_percentage = val
                    if wellbeing.management_of_bullying_7_12_similar_schools is None: wellbeing.management_of_bullying_7_12_similar_schools = sim_val

        # 2. Text Extraction
        for i, text in enumerate(metrics):
            def get_text_similar(start_idx):
                for k in range(start_idx, min(start_idx+10, len(metrics))):
                     if "Similar Schools average" in metrics[k]:
                         for m in range(k+1, min(k+5, len(metrics))):
                             val = metrics[m].strip()
                             if "%" in val or val in ["NDA", "NDP"]: return val
                return None

            if "Sense of Connectedness" in text and ("Years 4" in text or (i+1 < len(metrics) and "Years 4" in metrics[i+1])):
                 if wellbeing.sense_of_connectedness_4_6_percentage is None:
                     for j in range(i+1, min(i+10, len(metrics))):
                         val = metrics[j].strip()
                         if "%" in val or val in ["NDA", "NDP"]:
                             wellbeing.sense_of_connectedness_4_6_percentage = val
                             if wellbeing.sense_of_connectedness_4_6_similar_schools is None:
                                 wellbeing.sense_of_connectedness_4_6_similar_schools = get_text_similar(j)
                             break
            
            if "Management of Bullying" in text and ("Years 4" in text or (i+1 < len(metrics) and "Years 4" in metrics[i+1])):
                 if wellbeing.management_of_bullying_4_6_percentage is None:
                     for j in range(i+1, min(i+10, len(metrics))):
                         val = metrics[j].strip()
                         if "%" in val or val in ["NDA", "NDP"]:
                             wellbeing.management_of_bullying_4_6_percentage = val
                             if wellbeing.management_of_bullying_4_6_similar_schools is None:
                                 wellbeing.management_of_bullying_4_6_similar_schools = get_text_similar(j)
                             break

    def _extract_engagement_metrics(self, engagement, metrics, tables):
        # 1. Tables
        for table in tables:
            header_row = table[0]
            header_text = " ".join(header_row).replace('\n', ' ')
            
            val_col_idx = -1
            for k, h in enumerate(header_row):
                if "Latest year" in h:
                    val_col_idx = k
                    break
            if val_col_idx == -1: val_col_idx = len(header_row) - 1

            def get_val(tbl, row_start=1):
                if len(tbl) > row_start:
                     row = tbl[row_start]
                     if 0 <= val_col_idx < len(row):
                         val = row[val_col_idx]
                         # Supports numbers (absence), percentages, and NDA/NDP
                         match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", val) 
                         if match: return match.group(0)
                     for cell in row:
                         match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", cell)
                         if match: return match.group(0)
                return None
            
            def get_similar_val(tbl):
                 for r_idx, row in enumerate(tbl):
                    row_text = " ".join(row)
                    if "Similar Schools average" in row_text:
                        if 0 <= val_col_idx < len(row):
                             val = row[val_col_idx]
                             match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", val)
                             if match: return match.group(0)
                        for cell in row:
                             match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", cell)
                             if match: return match.group(0)
                 return None

            if "Average Number of Student Absence Days" in header_text or "Student Absence" in header_text:
                val = get_val(table)
                sim_val = get_similar_val(table)
                # Check for "Years Prep" or "Years 7" in header OR row 0
                if "Years Prep" in header_text or "Years Prep" in " ".join(table[0]):
                    if engagement.average_absence_days_p_6 is None: engagement.average_absence_days_p_6 = val
                    if engagement.average_absence_days_p_6_similar_schools is None: engagement.average_absence_days_p_6_similar_schools = sim_val
                if "Years 7" in header_text or "Years 7" in " ".join(table[0]):
                    if engagement.average_absence_days_7_12 is None: engagement.average_absence_days_7_12 = val
                    if engagement.average_absence_days_7_12_similar_schools is None: engagement.average_absence_days_7_12_similar_schools = sim_val
            
            if "Student Retention" in header_text:
                 if engagement.student_retention_percentage is None: engagement.student_retention_percentage = get_val(table)
                 if engagement.student_retention_percentage_similar_schools is None: engagement.student_retention_percentage_similar_schools = get_similar_val(table)

            if "Student Exits" in header_text:
                 if engagement.student_exits_percentage is None: engagement.student_exits_percentage = get_val(table)
                 if engagement.student_exits_percentage_similar_schools is None: engagement.student_exits_percentage_similar_schools = get_similar_val(table)

        # 2. Text Extraction
        for i, text in enumerate(metrics):
            def get_text_similar(start_idx):
                for k in range(start_idx, min(start_idx+10, len(metrics))):
                     if "Similar Schools average" in metrics[k]:
                         for m in range(k+1, min(k+5, len(metrics))):
                             # Number or percentage
                             match = re.search(r"(NDA|NDP|\d+\.?\d*%?)", metrics[m])
                             if match: return match.group(0)
                return None

            if "School average number of absence days" in text or "Average Number of Student Absence Days" in text:
                 # Assume P-6 if not specified, or checks later
                 is_p6 = True
                 if "Years 7" in text: is_p6 = False
                 
                 if is_p6:
                     if engagement.average_absence_days_p_6 is None or engagement.average_absence_days_p_6_similar_schools is None:
                         for j in range(i+1, min(i+10, len(metrics))):
                             # Strict number match to avoid text like "Latest year"
                             if re.match(r"^\s*(NDA|NDP|\d+\.?\d*)\s*$", metrics[j]):
                                 if engagement.average_absence_days_p_6 is None:
                                     engagement.average_absence_days_p_6 = metrics[j].strip()
                                 if engagement.average_absence_days_p_6_similar_schools is None:
                                     engagement.average_absence_days_p_6_similar_schools = get_text_similar(j)
                                 break
                 else:
                     # Years 7-12
                     if engagement.average_absence_days_7_12 is None or engagement.average_absence_days_7_12_similar_schools is None:
                         for j in range(i+1, min(i+10, len(metrics))):
                             if re.match(r"^\s*(NDA|NDP|\d+\.?\d*)\s*$", metrics[j]):
                                 if engagement.average_absence_days_7_12 is None:
                                     engagement.average_absence_days_7_12 = metrics[j].strip()
                                 if engagement.average_absence_days_7_12_similar_schools is None:
                                     engagement.average_absence_days_7_12_similar_schools = get_text_similar(j)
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
        match = re.search(r"A total of (NDA|NDP|\d+) students were enrolled", text)
        if match:
            val = match.group(1)
            profile.total_students = val if val in ["NDA", "NDP"] else int(val)
            
        match = re.search(r"(NDA|NDP|\d+) female", text)
        if match:
            val = match.group(1)
            profile.female_students = val if val in ["NDA", "NDP"] else int(val)

        match = re.search(r"(NDA|NDP|\d+) male", text)
        if match:
            val = match.group(1)
            profile.male_students = val if val in ["NDA", "NDP"] else int(val)
            
        # EAL percentage
        match = re.search(r"(NDA|NDP|\d+)\s+percent of students had English as an additional language", text)
        if match:
            profile.eal_percentage = match.group(1)
            
        # Aboriginal percentage
        match = re.search(r"and\s+(NDA|NDP|\d+)\s+percent were Aboriginal or Torres Strait Islander", text)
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
                        match = re.search(r"(NDA|NDP|\d+\.?\d*%)", row_text)
                        if match and profile.parent_satisfaction_school_percentage is None:
                            profile.parent_satisfaction_school_percentage = match.group(0)
                    
                    if "State average" in row_text:
                        match = re.search(r"(NDA|NDP|\d+\.?\d*%)", row_text)
                        if match and profile.parent_satisfaction_state_average is None:
                             profile.parent_satisfaction_state_average = match.group(0)

            if "School Climate" in header_text:
                for row in table:
                    if not row: continue
                    row_text = " ".join(row)
                    if "School percentage endorsement" in row_text:
                         match = re.search(r"(NDA|NDP|\d+\.?\d*%)", row_text)
                         if match and profile.school_climate_school_percentage is None:
                            profile.school_climate_school_percentage = match.group(0)
                    
                    if "State average" in row_text:
                        match = re.search(r"(NDA|NDP|\d+\.?\d*%)", row_text)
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
                            if ('%' in val or val in ["NDA", "NDP"]) and profile.parent_satisfaction_school_percentage is None:
                                profile.parent_satisfaction_school_percentage = val
                    if "State average" in sub_line and "primary schools" in sub_line: 
                        if j + 1 < len(lines):
                             val = lines[j+1].strip()
                             if ('%' in val or val in ["NDA", "NDP"]) and profile.parent_satisfaction_state_average is None:
                                profile.parent_satisfaction_state_average = val

            if clean_line == "School Climate":
                 for j in range(i + 1, min(i + 10, len(lines))):
                    sub_line = lines[j].strip()
                    if "School percentage endorsement:" in sub_line:
                        if j + 1 < len(lines):
                            val = lines[j+1].strip()
                            if ('%' in val or val in ["NDA", "NDP"]) and profile.school_climate_school_percentage is None:
                                profile.school_climate_school_percentage = val
                    if "State average" in sub_line and "primary schools" in sub_line:
                        if j + 1 < len(lines):
                             val = lines[j+1].strip()
                             if ('%' in val or val in ["NDA", "NDP"]) and profile.school_climate_state_average is None:
                                profile.school_climate_state_average = val

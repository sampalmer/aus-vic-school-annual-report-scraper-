import re
from docx import Document
from docx.table import Table
from docx.text.paragraph import Paragraph

class DocxExtractor:
    def __init__(self, document_path):
        self.document = Document(document_path)

    def extract_performance_summary_data(self):
        data = {}
        data['tables'] = []
        
        # State machine variables
        in_performance_summary = False
        performance_summary_text = []

        # Iterate through all elements in the document body
        for element in self.document.element.body.iterchildren():
            if element.tag.endswith('p'):
                # It's a paragraph
                # Wrap in Paragraph to get text efficiently
                para = Paragraph(element, self.document._body)
                para_text = para.text
                if not para_text:
                    continue
                
                # Check for section boundaries
                if para_text.strip() == 'Performance Summary':
                    in_performance_summary = True
                    continue # Skip the header itself
                
                # Stop if we hit the next section
                # Note: The specific stop phrase might vary, but "Financial Performance" seems consistent in samples
                if in_performance_summary and ('Financial Performance' in para_text or 
                                               'Financial Performance and Position' in para_text):
                    in_performance_summary = False
                    break
                
                if in_performance_summary:
                    performance_summary_text.append(para_text)

            elif element.tag.endswith('tbl'):
                # It's a table
                if in_performance_summary:
                    # Find the corresponding Table object in document.tables
                    # This is inefficient (O(N*M)) but safe and avoids using internal constructors
                    for table in self.document.tables:
                        if table._tbl is element:
                            table_data = []
                            for row in table.rows:
                                row_data = [cell.text.strip() for cell in row.cells]
                                table_data.append(row_data)
                            data['tables'].append(table_data)
                            break

        # Join all text for regex processing
        full_text = "\n".join(performance_summary_text)
        
        # Extract fields using regex from the accumulated text
        self._extract_text_fields(full_text, data)
        
        return data

    def _extract_text_fields(self, text, data):
        # Number of students
        match = re.search(r"A total of (\d+) students were enrolled", text)
        if match:
            data['total_students'] = int(match.group(1))

        # Number of male and female students
        match = re.search(r"(\d+)\s+female\s+and\s+(\d+)\s+male", text)
        if match:
            data['female_students'] = int(match.group(1))
            data['male_students'] = int(match.group(2))

        # EAL percentage
        match = re.search(r"(\d+|NDP)\s+percent of students had English as an additional language", text)
        if match:
            data['eal_percentage'] = match.group(1)

        # Aboriginal percentage
        match = re.search(r"and\s+(\d+|NDP)\s+percent were Aboriginal or Torres Strait Islander", text)
        if match:
            data['aboriginal_percentage'] = match.group(1)

        # SFOE band value
        # Look for the specific line
        for line in text.split('\n'):
            if "This school’s SFOE band value is:" in line:
                data['sfoe_band'] = line.replace("This school’s SFOE band value is:", "").strip()
                break

        # Parent Satisfaction and School Climate
        # Extract from tables
        for table in data['tables']:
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
                        # Extract first percentage
                        match = re.search(r"(\d+\.?\d*)%", row_text)
                        if match:
                            data['parent_satisfaction_school_percentage'] = match.group(0) # Keep full string with %
                    
                    if "State average" in row_text:
                        match = re.search(r"(\d+\.?\d*)%", row_text)
                        if match:
                             data['parent_satisfaction_state_average'] = match.group(0)

            if "School Climate" in header_text:
                for row in table:
                    if not row: continue
                    row_text = " ".join(row)
                    if "School percentage endorsement" in row_text:
                         match = re.search(r"(\d+\.?\d*)%", row_text)
                         if match:
                            data['school_climate_school_percentage'] = match.group(0)
                    
                    if "State average" in row_text:
                        match = re.search(r"(\d+\.?\d*)%", row_text)
                        if match:
                             data['school_climate_state_average'] = match.group(0)

        # Fallback: Extract from text if not matches found in tables (concerns Primary reports)
        # Iterate over the lines captured
        lines = text.splitlines()
        for i, line in enumerate(lines):
            clean_line = line.strip()
            
            # Parent Satisfaction
            if clean_line == "Parent Satisfaction":
                # Look ahead for data
                for j in range(i + 1, min(i + 10, len(lines))):
                    sub_line = lines[j].strip()
                    if "School percentage endorsement:" in sub_line:
                        if j + 1 < len(lines):
                            val = lines[j+1].strip()
                            if '%' in val:
                                data['parent_satisfaction_school_percentage'] = val
                    if "State average" in sub_line and "primary schools" in sub_line: # Specific to primary text pattern check
                        if j + 1 < len(lines):
                             val = lines[j+1].strip()
                             if '%' in val:
                                data['parent_satisfaction_state_average'] = val

            # School Climate
            if clean_line == "School Climate":
                 for j in range(i + 1, min(i + 10, len(lines))):
                    sub_line = lines[j].strip()
                    if "School percentage endorsement:" in sub_line:
                        if j + 1 < len(lines):
                            val = lines[j+1].strip()
                            if '%' in val:
                                data['school_climate_school_percentage'] = val
                    if "State average" in sub_line and "primary schools" in sub_line:
                        if j + 1 < len(lines):
                             val = lines[j+1].strip()
                             if '%' in val:
                                data['school_climate_state_average'] = val


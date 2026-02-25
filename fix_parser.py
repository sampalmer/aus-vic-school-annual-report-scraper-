import re

with open('src/aus_vic_school_data/annual_report_parser/parser.py', 'r') as f:
    content = f.read()

# 1. Update Profile extraction metrics
content = content.replace(r're.search(r"A total of (\d+) students were enrolled"', r're.search(r"A total of (NDA|NDP|\d+) students were enrolled"')
content = content.replace(r're.search(r"(\d+) female"', r're.search(r"(NDA|NDP|\d+) female"')
content = content.replace(r're.search(r"(\d+) male"', r're.search(r"(NDA|NDP|\d+) male"')
content = content.replace(r're.search(r"(\d+|NDP)\s+percent of students had English', r're.search(r"(NDA|NDP|\d+)\s+percent of students had English')
content = content.replace(r're.search(r"and\s+(\d+|NDP)\s+percent were Aboriginal', r're.search(r"and\s+(NDA|NDP|\d+)\s+percent were Aboriginal')

# Profile table metrics parent satisfaction & climate
content = content.replace(r're.search(r"(\d+\.?\d*)%", row_text)', r're.search(r"(NDA|NDP|\d+\.?\d*%?)", row_text)')

# 2. Update all percent-based regexes to handle optional % because they might be NDA or NDP or unformatted
content = content.replace(r're.search(r"(NDA|NDP|\d+\.?\d*%)"', r're.search(r"(NDA|NDP|\d+\.?\d*%?)"')

# 3. Text Extraction for Similar Schools in engagement
content = content.replace(r're.search(r"(\d+\.?\d*%?)", metrics[m])', r're.search(r"(NDA|NDP|\d+\.?\d*%?)", metrics[m])')

# 4. Text Extraction for Absence Days
content = content.replace(r're.match(r"^\s*\d+\.?\d*\s*$", metrics[j])', r're.match(r"^\s*(NDA|NDP|\d+\.?\d*)\s*$", metrics[j])')


with open('src/aus_vic_school_data/annual_report_parser/parser.py', 'w') as f:
    f.write(content)

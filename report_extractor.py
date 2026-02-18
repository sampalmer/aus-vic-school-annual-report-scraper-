import docx
from docx.document import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import _Cell, Table
from docx.text.paragraph import Paragraph
import os

def iter_block_items(parent):
    """
    Yield each paragraph and table child within *parent*, in document order.
    Each returned value is an instance of either Table or Paragraph. *parent*
    would most commonly be a reference to a main Document object, but
    also works for a _Cell object, which itself can contain paragraphs and tables.
    """
    if isinstance(parent, Document):
        parent_elm = parent.element.body
    elif isinstance(parent, _Cell):
        parent_elm = parent._tc
    else:
        raise ValueError("Parent must be a Document or _Cell")

    for child in parent_elm.iterchildren():
        if isinstance(child, CT_P):
            yield Paragraph(child, parent)
        elif isinstance(child, CT_Tbl):
            yield Table(child, parent)

def extract_table_data(table):
    """
    Extracts data from a docx table.
    Assumes the first row is the header.
    Returns a list of dictionaries.
    """
    data = []
    if not table.rows:
        return data

    # Handle tables with merged cells or complex structures gracefully
    # For now, we assume a simple grid. 
    # If cells are merged, text might be repeated or empty in some cells depending on how python-docx handles it.
    
    keys = None
    
    for i, row in enumerate(table.rows):
        # Extract text from each cell, stripping whitespace
        row_text = [cell.text.strip() for cell in row.cells]
        
        if i == 0:
            keys = row_text
            # Ensure keys are unique to avoid overwriting in dict
            # If keys are missing, we might need to generate them
            final_keys = []
            seen = set()
            for k in keys:
                if not k:
                    k = "Column"
                if k in seen:
                    j = 1
                    while f"{k}_{j}" in seen:
                        j += 1
                    k = f"{k}_{j}"
                seen.add(k)
                final_keys.append(k)
            keys = final_keys
            continue
        
        # Create a dictionary for the row
        # Handle case where row length differs from keys length
        row_dict = {}
        for k_idx, key in enumerate(keys):
            if k_idx < len(row_text):
                val = row_text[k_idx]
                # We keep placeholders as is, as requested.
                row_dict[key] = val
            else:
                row_dict[key] = ""
        data.append(row_dict)
        
    return data

def extract_performance_summary(docx_path):
    """
    Extracts the 'Performance Summary' section from a DOCX file.
    Returns a dictionary where keys are subsection titles (or 'General' if none)
    and values are lists of table data (list of dicts).
    """
    if not os.path.exists(docx_path):
        raise FileNotFoundError(f"File not found: {docx_path}")

    doc = docx.Document(docx_path)
    
    performance_summary_data = {}
    in_performance_summary = False
    current_subsection = "General"
    
    # Iterate through the document content
    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            text = block.text.strip()
            if not text:
                continue
            
            # Check for section start
            if "Performance Summary" in text and len(text) < 50:
                in_performance_summary = True
                continue
            
            if in_performance_summary:
                # Check for section end
                # Heuristic: If we hit another major heading.
                # We assume major headings are short and maybe have a specific style.
                # For now, let's assume any short text that looks like a title might be a new section
                # if it doesn't look like a normal sentence.
                # But "Performance Summary" contains subsections like "Learning", "Wellbeing".
                # We want to capture those as keys.
                
                # If the style is a Heading style, it might be a subsection or a new section.
                style_name = block.style.name
                
                # Adjust this logic based on actual document structure
                # Assuming "Performance Summary" is a top level heading (e.g. Heading 1)
                # Subsections might be Heading 2.
                # Next main section would be Heading 1.
                
                if style_name.startswith('Heading'):
                    # If it's a high level heading (like Heading 1) and not Performance Summary, we might be done.
                    # But we don't know the exact levels.
                    # Let's assume if we see "Financial Performance" or similar, we stop.
                    if "Financial" in text or "Future" in text or "School Profile" in text:
                         # Likely moved to next section
                         break
                    
                    # Otherwise, treat it as a subsection title
                    current_subsection = text
                else:
                    # It's a normal paragraph. It might be a subsection title if it's bold or short?
                    # For safety, if it's short and not a sentence, treat as subsection candidate
                    # if we are about to read a table.
                    # But simpler: just update current_subsection if it looks like a header.
                    if len(text) < 100 and not text.endswith('.'):
                         current_subsection = text

        elif isinstance(block, Table):
            if in_performance_summary:
                table_data = extract_table_data(block)
                if table_data:
                    if current_subsection not in performance_summary_data:
                        performance_summary_data[current_subsection] = []
                    
                    # We append the table data. 
                    # If there are multiple tables under one subsection, we might want to merge them or keep list of tables.
                    # The prompt asks to "extract all data".
                    # Let's store it as a list of tables for that subsection, or just extend the list if the structure is identical?
                    # Safest is to store list of tables, or list of rows if we assume one table per subsection.
                    # Let's assume one table per subsection for now, or append rows.
                    
                    # If we already have data for this subsection, it might be a second table.
                    # Let's just append the rows to the existing list for that subsection key.
                    performance_summary_data[current_subsection].extend(table_data)

    return performance_summary_data

if __name__ == "__main__":
    # Simple test run on sample files
    sample_files = [
        "sample-reports/primary-sample-report.docx",
        "sample-reports/secondary-sample-report.docx",
        "sample-reports/pri-sec-sample-report.docx"
    ]
    
    for f in sample_files:
        print(f"\n--- Extracting from {f} ---")
        try:
            data = extract_performance_summary(f)
            import json
            print(json.dumps(data, indent=2))
        except Exception as e:
            print(f"Error: {e}")

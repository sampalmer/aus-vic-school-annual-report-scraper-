import docx
from docx.document import Document
from docx.text.paragraph import Paragraph
from docx.table import Table

def check_order(file_path):
    print(f"--- Checking {file_path} ---")
    doc = docx.Document(file_path)
    
    # Try iter_inner_content on document body
    try:
        print("Trying iter_inner_content()...")
        count = 0
        for element in doc.element.body.iter_tct_inner_content(): # This might not be the right method name, checking what's available
             pass
    except AttributeError:
        print("method not found on body element")

    # The standard way in python-docx to iterate in order is usually accessing the XML children
    print("Iterating over doc.element.body.iterchildren()...")
    found_perf = False
    found_financial = False
    
    for child in doc.element.body.iterchildren():
        if child.tag.endswith('p'):
            # It's a paragraph
            # We need to wrap it to read text easily, or just check xml text
            # But let's just see if we can identify it
            if 'Performance Summary' in child.text: 
                print("Found Performance Summary (paragraph)")
                found_perf = True
            if 'Financial Performance' in child.text:
                print("Found Financial Performance (paragraph)")
                found_financial = True
                
        elif child.tag.endswith('tbl'):
            # It's a table
            if found_perf and not found_financial:
                 print("Found a Table inside the section!")

if __name__ == "__main__":
    check_order('sample-reports/primary-sample-report.docx')

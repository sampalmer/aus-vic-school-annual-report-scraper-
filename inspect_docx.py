import docx
import sys
from docx.document import Document
from docx.oxml.table import CT_Tbl
from docx.oxml.text.paragraph import CT_P
from docx.table import _Cell, Table
from docx.text.paragraph import Paragraph

def iter_block_items(parent):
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

def inspect(filename):
    print(f"--- Inspecting {filename} ---")
    doc = docx.Document(filename)
    
    for block in iter_block_items(doc):
        if isinstance(block, Paragraph):
            if block.text.strip():
                print(f"P: {block.text[:100]}")
        elif isinstance(block, Table):
            print("TABLE:")
            for r_idx, row in enumerate(block.rows):
                row_text = [cell.text.strip() for cell in row.cells]
                print(f"  Row {r_idx}: {row_text}")

if __name__ == "__main__":
    files = [
        "sample-reports/primary-sample-report.docx",
        "sample-reports/secondary-sample-report.docx",
        "sample-reports/pri-sec-sample-report.docx"
    ]
    for f in files:
        try:
            inspect(f)
        except Exception as e:
            print(f"Error reading {f}: {e}")

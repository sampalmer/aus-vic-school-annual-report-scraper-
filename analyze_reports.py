#!/usr/bin/env python3
"""Temporary analysis script to understand the structure of sample reports."""
import docx
from docx.oxml.ns import qn


def get_elem_text(elem):
    return ''.join(t.text or '' for t in elem.iter(qn('w:t')))


def analyze_report(filename):
    print(f'\n=== {filename} ===')
    doc = docx.Document(f'sample-reports/{filename}')
    body = doc.element.body
    children = list(body)

    # Find the 'Performance Summary' title paragraph
    perf_start = None
    for i, child in enumerate(children):
        if child.tag == qn('w:p'):
            text = get_elem_text(child).strip()
            if text == 'Performance Summary':
                perf_start = i
                print(f'  Found "Performance Summary" at body index {i}')
                break

    if perf_start is None:
        print('  Performance Summary not found!')
        return

    # Print all paragraphs and tables after Performance Summary
    table_count = 0
    for i, child in enumerate(children[perf_start:], start=perf_start):
        if child.tag == qn('w:p'):
            text = get_elem_text(child).strip()
            if text:
                print(f'  PARA: {repr(text[:120])}')
        elif child.tag == qn('w:tbl'):
            table_count += 1
            print(f'\n  TABLE {table_count}:')
            for tbl in doc.tables:
                if tbl._tbl is child:
                    for row in tbl.rows:
                        row_texts = [cell.text.strip()[:60] for cell in row.cells]
                        if any(row_texts):
                            print(f'    {row_texts}')
                    break


for f in ['primary-sample-report.docx', 'secondary-sample-report.docx', 'pri-sec-sample-report.docx']:
    analyze_report(f)

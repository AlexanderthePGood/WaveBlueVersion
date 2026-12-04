#!/usr/bin/env python3
"""Snapshot the Alexandrite design workbooks into CSVs under docs/alexandrite/data.

The CSVs are what apply_changes.py reads, so the repo records exactly which
sheet values went into the build.

usage: export_sheets.py MASTER_SHEET.xlsx MOVEPOOLS.xlsx
"""
import csv
import os
import sys

import openpyxl

OUT = os.path.join(os.path.dirname(__file__), '..', '..', 'docs', 'alexandrite', 'data')


def dump(ws, path, header_row=1):
    rows = list(ws.iter_rows(min_row=header_row, values_only=True))
    with open(path, 'w', newline='', encoding='utf-8') as f:
        w = csv.writer(f)
        for r in rows:
            if any(c is not None for c in r):
                w.writerow(['' if c is None else c for c in r])


def main():
    master, movepools = sys.argv[1], sys.argv[2]
    os.makedirs(OUT, exist_ok=True)
    wb = openpyxl.load_workbook(master, data_only=True)
    dump(wb['Changes'], os.path.join(OUT, 'species_changes.csv'))
    dump(wb['Data'], os.path.join(OUT, 'species_vanilla.csv'))
    dump(wb['Retypes'], os.path.join(OUT, 'retypes.csv'))
    dump(wb['Type Chart Changes'], os.path.join(OUT, 'type_chart_changes.csv'))
    dump(wb['Change Log'], os.path.join(OUT, 'change_log.csv'))
    wb = openpyxl.load_workbook(movepools, data_only=True)
    dump(wb['Retyped Gen 9'], os.path.join(OUT, 'retyped_gen9.csv'))
    dump(wb['Gen 9 Holes & Fixes'], os.path.join(OUT, 'move_fixes.csv'))
    dump(wb['Learnable Overrides'], os.path.join(OUT, 'learnable_overrides.csv'))
    dump(wb['Fairy TMs'], os.path.join(OUT, 'pending_fairy_tms.csv'), header_row=2)


if __name__ == '__main__':
    main()

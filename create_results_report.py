#!/usr/bin/env python3
"""
Create a formatted Excel report from matching results
"""
import pandas as pd
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows
from datetime import datetime

def create_excel_report(results_csv, output_file):
    """Create a nicely formatted Excel report from results CSV"""
    
    # Read the results
    df = pd.read_csv(results_csv)
    
    # Create a new workbook
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Assignments"
    
    # Add title
    ws['A1'] = 'MIT McCormick GRA Housing Assignments 2026'
    ws['A1'].font = Font(size=16, bold=True, color='FFFFFF')
    ws['A1'].fill = PatternFill(start_color='8B0000', end_color='8B0000', fill_type='solid')
    ws['A1'].alignment = Alignment(horizontal='center', vertical='center')
    ws.merge_cells('A1:E1')
    ws.row_dimensions[1].height = 25
    
    # Add timestamp
    ws['A2'] = f'Generated: {datetime.now().strftime("%Y-%m-%d %H:%M:%S")}'
    ws['A2'].font = Font(size=10, italic=True)
    ws.merge_cells('A2:E2')
    
    # Add summary statistics
    total_assignments = len(df)
    row = 4
    ws[f'A{row}'] = 'Summary Statistics'
    ws[f'A{row}'].font = Font(size=12, bold=True)
    ws[f'A{row}'].fill = PatternFill(start_color='E0E0E0', end_color='E0E0E0', fill_type='solid')
    ws.merge_cells(f'A{row}:B{row}')
    
    row += 1
    ws[f'A{row}'] = 'Total Assignments:'
    ws[f'B{row}'] = total_assignments
    ws[f'B{row}'].font = Font(bold=True)
    
    row += 1
    avg_house_rank = df['Rank House-Candidate'].mean()
    ws[f'A{row}'] = 'Avg House Rank:'
    ws[f'B{row}'] = f'{avg_house_rank:.2f}'
    
    row += 1
    avg_candidate_rank = df['Rank Candidate-House'].mean()
    ws[f'A{row}'] = 'Avg Candidate Rank:'
    ws[f'B{row}'] = f'{avg_candidate_rank:.2f}'
    
    row += 1
    tier1 = len(df[df['Tier'] == 1])
    tier2 = len(df[df['Tier'] == 2])
    tier3 = len(df[df['Tier'] == 3])
    ws[f'A{row}'] = 'By Tier:'
    ws[f'B{row}'] = f'T1={tier1}, T2={tier2}, T3={tier3}'
    
    # Add main data table
    row += 2
    header_row = row
    
    # Write headers
    headers = ['House', 'Candidate', 'Tier', 'House Rank', 'Candidate Rank']
    for col_idx, header in enumerate(headers, start=1):
        cell = ws.cell(row=header_row, column=col_idx, value=header)
        cell.font = Font(bold=True, color='FFFFFF')
        cell.fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = Border(
            left=Side(style='thin'),
            right=Side(style='thin'),
            top=Side(style='thin'),
            bottom=Side(style='thin')
        )
    
    # Write data rows
    for idx, row_data in df.iterrows():
        row += 1
        ws.cell(row=row, column=1, value=row_data['House'])
        ws.cell(row=row, column=2, value=row_data['Candidate'])
        ws.cell(row=row, column=3, value=row_data['Tier'])
        ws.cell(row=row, column=4, value=row_data['Rank House-Candidate'])
        ws.cell(row=row, column=5, value=row_data['Rank Candidate-House'])
        
        # Color code by tier
        if row_data['Tier'] == 1:
            fill_color = 'C6E0B4'  # Light green
        elif row_data['Tier'] == 2:
            fill_color = 'FFE699'  # Light yellow
        else:
            fill_color = 'F4B084'  # Light orange
        
        for col in range(1, 6):
            cell = ws.cell(row=row, column=col)
            cell.fill = PatternFill(start_color=fill_color, end_color=fill_color, fill_type='solid')
            cell.alignment = Alignment(horizontal='left' if col <= 2 else 'center', vertical='center')
            cell.border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 25
    ws.column_dimensions['B'].width = 30
    ws.column_dimensions['C'].width = 10
    ws.column_dimensions['D'].width = 12
    ws.column_dimensions['E'].width = 15
    
    # Add a second sheet with unassigned info
    ws2 = wb.create_sheet(title="Unassigned")
    
    # Read the original data to find unassigned
    houses_df = pd.read_csv('data/a_house_pref.csv')
    candidates_df = pd.read_csv('data/a_candidate_pref.csv')
    
    assigned_houses = set(df['House'].values)
    assigned_candidates = set(df['Candidate'].values)
    
    all_houses = set(houses_df.columns[1:])
    all_candidates = set(candidates_df.columns[1:])
    
    unassigned_houses = sorted(all_houses - assigned_houses)
    unassigned_candidates = sorted(all_candidates - assigned_candidates)
    
    # Format unassigned sheet
    ws2['A1'] = 'Unassigned Houses and Candidates'
    ws2['A1'].font = Font(size=14, bold=True, color='FFFFFF')
    ws2['A1'].fill = PatternFill(start_color='C00000', end_color='C00000', fill_type='solid')
    ws2.merge_cells('A1:B1')
    
    row = 3
    ws2[f'A{row}'] = 'Unassigned Houses'
    ws2[f'A{row}'].font = Font(bold=True)
    ws2[f'A{row}'].fill = PatternFill(start_color='FFD966', end_color='FFD966', fill_type='solid')
    
    for house in unassigned_houses:
        row += 1
        ws2[f'A{row}'] = house
        ws2[f'A{row}'].fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
    
    row += 2
    ws2[f'B{row}'] = 'Unassigned Candidates'
    ws2[f'B{row}'].font = Font(bold=True)
    ws2[f'B{row}'].fill = PatternFill(start_color='FFD966', end_color='FFD966', fill_type='solid')
    
    for candidate in unassigned_candidates:
        row += 1
        ws2[f'B{row}'] = candidate
        ws2[f'B{row}'].fill = PatternFill(start_color='FFF2CC', end_color='FFF2CC', fill_type='solid')
    
    ws2.column_dimensions['A'].width = 25
    ws2.column_dimensions['B'].width = 30
    
    # Save the workbook
    wb.save(output_file)
    print(f"Excel report created: {output_file}")
    print(f"  - {total_assignments} assignments")
    print(f"  - {len(unassigned_houses)} unassigned houses")
    print(f"  - {len(unassigned_candidates)} unassigned candidates")

if __name__ == '__main__':
    create_excel_report('result_pulp.csv', 'GRA_Assignments_2026.xlsx')

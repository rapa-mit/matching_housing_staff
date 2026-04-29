#!/usr/bin/env python3
"""
Create a nicely formatted Excel report of matching results
Color-codes cells by satisfaction level (rank) for both candidates and houses
Includes unassigned candidates and vacant positions with reasons
"""

import pandas as pd
import sys
import os
try:
    from openpyxl import Workbook
    from openpyxl.styles import PatternFill, Font, Alignment, Border, Side
    from openpyxl.utils import get_column_letter
except ImportError:
    print("ERROR: openpyxl is required. Install with: pip install openpyxl")
    sys.exit(1)

def get_satisfaction_color(rank):
    """
    Get cell color based on satisfaction level (ranking)
    1 = green (best)
    2 = light blue
    3 = yellow
    4 = orange
    5+ = red (worst)
    """
    if rank == 1:
        return PatternFill(start_color='90EE90', end_color='90EE90', fill_type='solid')  # Light green
    elif rank == 2:
        return PatternFill(start_color='ADD8E6', end_color='ADD8E6', fill_type='solid')  # Light blue
    elif rank == 3:
        return PatternFill(start_color='FFFF99', end_color='FFFF99', fill_type='solid')  # Light yellow
    elif rank == 4:
        return PatternFill(start_color='FFB366', end_color='FFB366', fill_type='solid')  # Light orange
    else:
        return PatternFill(start_color='FF6B6B', end_color='FF6B6B', fill_type='solid')  # Light red

def get_unassigned_candidates(df_results, candidate_file):
    """Find candidates who were not assigned"""
    if not os.path.exists(candidate_file):
        return []
    
    candidates_df = pd.read_csv(candidate_file)
    assigned_candidates = set(df_results['Candidate'].tolist())
    all_candidates = set(candidates_df['Name'].tolist())
    unassigned = sorted(list(all_candidates - assigned_candidates))
    
    # For each unassigned candidate, determine reason
    unassigned_info = []
    for cand_name in unassigned:
        cand_row = candidates_df[candidates_df['Name'] == cand_name]
        if len(cand_row) == 0:
            continue
        
        # Check their preferences - count how many houses they ranked < 5
        prefs = cand_row.iloc[0, 2:].values  # Skip Name and idx columns
        acceptable_choices = (prefs < 5).sum()
        
        if acceptable_choices == 0:
            reason = "Did not rank any houses acceptably (all ranks ≥5)"
        else:
            reason = f"Ranked {acceptable_choices} houses, but all positions filled or mutual mismatch"
        
        unassigned_info.append((cand_name, reason))
    
    return unassigned_info

def get_vacant_positions(df_results, house_file):
    """Find positions that were not filled"""
    if not os.path.exists(house_file):
        return []
    
    houses_df = pd.read_csv(house_file)
    
    # Count how many positions each house has vs how many were filled
    filled_positions = df_results['House'].value_counts().to_dict()
    
    vacant_info = []
    for _, house_row in houses_df.iterrows():
        house_name = house_row['house']
        tier = house_row['tier']
        filled = filled_positions.get(house_name, 0)
        
        # Each row is one position, so if this position's house appears less times than
        # the number of rows for that house, it's vacant
        total_positions = (houses_df['house'] == house_name).sum()
        
        if filled < total_positions:
            # Check if house ranked any candidates
            cand_cols = [c for c in houses_df.columns if c.startswith('cand_')]
            ranked_candidates = house_row[cand_cols].values
            ranked_count = (ranked_candidates > 0).sum()
            
            if ranked_count == 0:
                reason = "House did not rank any candidates"
            else:
                reason = f"House ranked {ranked_count} candidates, but all were better matched elsewhere"
            
            # Only add once per house
            if house_name not in [v[0] for v in vacant_info]:
                vacant_info.append((house_name, tier, total_positions - filled, reason))
    
    return vacant_info

def create_excel_report(input_csv, output_xlsx, candidate_file='data/a_candidate_pref.csv', house_file='data/a_house_pref.csv'):
    """Create formatted Excel report from CSV results"""
    
    # Read the results
    df = pd.read_csv(input_csv)
    
    # Sort by house name
    df = df.sort_values('House')
    
    # Get unassigned and vacant info
    unassigned = get_unassigned_candidates(df, candidate_file)
    vacant = get_vacant_positions(df, house_file)
    
    # Create workbook
    wb = Workbook()
    ws = wb.active
    ws.title = "Assignments"
    
    # Define styles
    header_fill = PatternFill(start_color='4472C4', end_color='4472C4', fill_type='solid')
    header_font = Font(color='FFFFFF', bold=True, size=12)
    border = Border(
        left=Side(style='thin'),
        right=Side(style='thin'),
        top=Side(style='thin'),
        bottom=Side(style='thin')
    )
    
    # Write headers
    headers = ['House', 'Candidate', 'Tier', 'House Rank of Candidate', 'Candidate Rank of House']
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.fill = header_fill
        cell.font = header_font
        cell.alignment = Alignment(horizontal='center', vertical='center')
        cell.border = border
    
    # Write data
    for row_idx, (_, row) in enumerate(df.iterrows(), 2):
        # House
        cell = ws.cell(row=row_idx, column=1, value=row['House'])
        cell.border = border
        cell.alignment = Alignment(horizontal='left', vertical='center')
        
        # Candidate
        cell = ws.cell(row=row_idx, column=2, value=row['Candidate'])
        cell.border = border
        cell.alignment = Alignment(horizontal='left', vertical='center')
        
        # Tier
        cell = ws.cell(row=row_idx, column=3, value=row['Tier'])
        cell.border = border
        cell.alignment = Alignment(horizontal='center', vertical='center')
        
        # House Rank of Candidate (COLOR by house satisfaction)
        house_rank = row['Rank House-Candidate']
        cell = ws.cell(row=row_idx, column=4, value=house_rank if house_rank != 'Unranked' else 'Unranked')
        cell.border = border
        cell.alignment = Alignment(horizontal='center', vertical='center')
        # Apply color based on house satisfaction
        if house_rank != 'Unranked':
            cell.fill = get_satisfaction_color(int(house_rank))
        
        # Candidate Rank of House (COLOR by candidate satisfaction)
        cand_rank = row['Rank Candidate-House']
        cell = ws.cell(row=row_idx, column=5, value=cand_rank if cand_rank != 'Unranked' else 'Unranked')
        cell.border = border
        cell.alignment = Alignment(horizontal='center', vertical='center')
        # Apply color based on candidate satisfaction
        if cand_rank != 'Unranked':
            cell.fill = get_satisfaction_color(int(cand_rank))
    
    # Adjust column widths
    ws.column_dimensions['A'].width = 25  # House
    ws.column_dimensions['B'].width = 30  # Candidate
    ws.column_dimensions['C'].width = 8   # Tier
    ws.column_dimensions['D'].width = 25  # House Rank
    ws.column_dimensions['E'].width = 25  # Candidate Rank
    
    # Freeze top row
    ws.freeze_panes = 'A2'
    
    # Add summary statistics
    summary_row = len(df) + 3
    ws.cell(row=summary_row, column=1, value='Summary Statistics:').font = Font(bold=True, size=12, underline='single')
    
    summary_row += 1
    ws.cell(row=summary_row, column=1, value=f'Total Assignments: {len(df)}')
    
    # Candidate satisfaction summary
    valid_cand_ranks = df[df['Rank Candidate-House'] != 'Unranked']['Rank Candidate-House']
    if len(valid_cand_ranks) > 0:
        summary_row += 2
        ws.cell(row=summary_row, column=1, value='Candidate Satisfaction:').font = Font(bold=True)
        
        summary_row += 1
        ws.cell(row=summary_row, column=1, value=f'  Average rank: {valid_cand_ranks.mean():.2f}')
        
        for rank in range(1, 6):
            count = (valid_cand_ranks == rank).sum()
            pct = 100 * count / len(valid_cand_ranks)
            if count > 0:
                summary_row += 1
                cell = ws.cell(row=summary_row, column=1, value=f'  Rank {rank}: {count} ({pct:.1f}%)')
                cell.fill = get_satisfaction_color(rank)
    
    # House satisfaction summary
    valid_house_ranks = df[df['Rank House-Candidate'] != 'Unranked']['Rank House-Candidate']
    if len(valid_house_ranks) > 0:
        summary_row += 2
        ws.cell(row=summary_row, column=1, value='House Satisfaction:').font = Font(bold=True)
        
        summary_row += 1
        ws.cell(row=summary_row, column=1, value=f'  Average rank: {valid_house_ranks.mean():.2f}')
        
        for rank in range(1, 6):
            count = (valid_house_ranks == rank).sum()
            pct = 100 * count / len(valid_house_ranks)
            if count > 0:
                summary_row += 1
                cell = ws.cell(row=summary_row, column=1, value=f'  Rank {rank}: {count} ({pct:.1f}%)')
                cell.fill = get_satisfaction_color(rank)
    
    # Add unassigned candidates section
    if unassigned:
        summary_row += 3
        cell = ws.cell(row=summary_row, column=1, value=f'Unassigned Candidates ({len(unassigned)}):')
        cell.font = Font(bold=True, size=12, underline='single')
        
        summary_row += 1
        cell = ws.cell(row=summary_row, column=1, value='Candidate')
        cell.font = Font(bold=True)
        cell.border = border
        cell = ws.cell(row=summary_row, column=2, value='Reason')
        cell.font = Font(bold=True)
        cell.border = border
        
        for cand_name, reason in unassigned:
            summary_row += 1
            cell = ws.cell(row=summary_row, column=1, value=cand_name)
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center')
            
            cell = ws.cell(row=summary_row, column=2, value=reason)
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        
        ws.column_dimensions['B'].width = 60  # Wider for reason text
    
    # Add vacant positions section
    if vacant:
        summary_row += 3
        cell = ws.cell(row=summary_row, column=1, value=f'Vacant Positions ({sum(v[2] for v in vacant)} total):')
        cell.font = Font(bold=True, size=12, underline='single')
        
        summary_row += 1
        cell = ws.cell(row=summary_row, column=1, value='House')
        cell.font = Font(bold=True)
        cell.border = border
        cell = ws.cell(row=summary_row, column=2, value='Tier')
        cell.font = Font(bold=True)
        cell.border = border
        cell = ws.cell(row=summary_row, column=3, value='Vacancies')
        cell.font = Font(bold=True)
        cell.border = border
        cell = ws.cell(row=summary_row, column=4, value='Reason')
        cell.font = Font(bold=True)
        cell.border = border
        
        for house_name, tier, num_vacant, reason in vacant:
            summary_row += 1
            cell = ws.cell(row=summary_row, column=1, value=house_name)
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center')
            
            cell = ws.cell(row=summary_row, column=2, value=tier)
            cell.border = border
            cell.alignment = Alignment(horizontal='center', vertical='center')
            
            cell = ws.cell(row=summary_row, column=3, value=num_vacant)
            cell.border = border
            cell.alignment = Alignment(horizontal='center', vertical='center')
            
            cell = ws.cell(row=summary_row, column=4, value=reason)
            cell.border = border
            cell.alignment = Alignment(horizontal='left', vertical='center', wrap_text=True)
        
        ws.column_dimensions['D'].width = 60  # Wider for reason text
    
    # Add legend
    legend_row = summary_row + 3
    ws.cell(row=legend_row, column=1, value='Color Legend:').font = Font(bold=True, size=12, underline='single')
    
    legend_row += 1
    ws.cell(row=legend_row, column=1, value='(Applied to both House and Candidate ranking columns)')
    
    legend_items = [
        (1, 'Rank 1 (Top Choice)'),
        (2, 'Rank 2'),
        (3, 'Rank 3'),
        (4, 'Rank 4'),
        (5, 'Rank 5+')
    ]
    
    for i, (rank, label) in enumerate(legend_items, 1):
        legend_row += 1
        cell = ws.cell(row=legend_row, column=1, value=label)
        cell.fill = get_satisfaction_color(rank)
        cell.border = border
    
    # Save
    wb.save(output_xlsx)
    print(f"✓ Excel report created: {output_xlsx}")
    print(f"  - {len(df)} assignments")
    print(f"  - {len(unassigned)} unassigned candidates")
    print(f"  - {sum(v[2] for v in vacant)} vacant positions")

def main():
    import argparse
    
    parser = argparse.ArgumentParser(
        description='Create a formatted Excel report from a matching result CSV.')
    parser.add_argument('input_csv', nargs='?', default=None,
                        help='Input result CSV (default: result_pulp.csv or result.csv).')
    parser.add_argument('output_xlsx', nargs='?', default=None,
                        help='Output XLSX path (default: derived from input).')
    parser.add_argument('--candidate-file', type=str,
                        default='data/a_candidate_pref.csv',
                        help='Candidate preferences CSV used for unassigned-list '
                             '(default: data/a_candidate_pref.csv).')
    parser.add_argument('--house-file', type=str,
                        default='data/a_house_pref.csv',
                        help='House preferences CSV used for vacant-list '
                             '(default: data/a_house_pref.csv).')
    parser.add_argument('--data-dir', type=str, default=None,
                        help='Convenience: sets candidate-file and house-file '
                             'to {data-dir}/a_candidate_pref.csv and '
                             '{data-dir}/a_house_pref.csv.')
    
    args = parser.parse_args()
    
    if args.data_dir:
        args.candidate_file = os.path.join(args.data_dir, 'a_candidate_pref.csv')
        args.house_file = os.path.join(args.data_dir, 'a_house_pref.csv')
    
    # Resolve input/output
    if args.input_csv is None:
        if os.path.exists('result_pulp.csv'):
            input_csv = 'result_pulp.csv'
            output_xlsx = 'GRA_Assignments_2026.xlsx'
        elif os.path.exists('result.csv'):
            input_csv = 'result.csv'
            output_xlsx = 'GRA_Assignments_2026.xlsx'
        else:
            print("Usage: create_excel_report.py [input_csv] [output_xlsx]")
            print("No result CSV files found.")
            return 1
    else:
        input_csv = args.input_csv
        output_xlsx = args.output_xlsx or input_csv.replace('.csv', '.xlsx')
    
    print("=" * 70)
    print("Creating Excel Report")
    print("=" * 70)
    print(f"Input:      {input_csv}")
    print(f"Output:     {output_xlsx}")
    print(f"Candidates: {args.candidate_file}")
    print(f"Houses:     {args.house_file}")
    print()
    
    create_excel_report(input_csv, output_xlsx,
                        candidate_file=args.candidate_file,
                        house_file=args.house_file)
    
    print("\n" + "=" * 70)
    print("Report created successfully!")
    print("=" * 70)
    
    return 0

if __name__ == '__main__':
    sys.exit(main())

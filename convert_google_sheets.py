#!/usr/bin/env python3
"""
Script to convert Google Sheets data to housing matching format

Instructions:
1. Open your Google Sheet
2. Download as CSV: File → Download → Comma Separated Values (.csv)
3. Run this script: python3 convert_google_sheets.py input.csv

This will create:
  - a_house_pref.csv (house preferences)
  - a_candidate_pref.csv (candidate preferences)
"""

import pandas as pd
import sys

def convert_sheets_to_format(input_file):
    """
    Convert Google Sheets format to housing matching format.
    
    Adjust this function based on your actual sheet structure.
    """
    
    print(f"Reading {input_file}...")
    df = pd.read_csv(input_file)
    
    print(f"Found {len(df)} rows and {len(df.columns)} columns")
    print(f"Columns: {list(df.columns)}")
    print("\nFirst few rows:")
    print(df.head())
    
    print("\nPlease tell me:")
    print("1. Which columns contain house preferences?")
    print("2. Which columns contain candidate preferences?")
    print("3. What's the structure of your data?")
    
    # Example transformation (adjust based on your data):
    # house_prefs = df[['house', 'tier', 'house_id', 'idx', 'pref1', 'pref2', ...]]
    # candidate_prefs = df[['Name', 'idx', 'house1', 'house2', ...]]
    
    return df

if __name__ == '__main__':
    if len(sys.argv) != 2:
        print("Usage: python3 convert_google_sheets.py input.csv")
        sys.exit(1)
    
    input_file = sys.argv[1]
    df = convert_sheets_to_format(input_file)
    
    print("\n" + "="*60)
    print("Next steps:")
    print("1. Review the data structure above")
    print("2. Tell me how to map it to our format")
    print("3. I'll update this script to do the conversion")
    print("="*60)

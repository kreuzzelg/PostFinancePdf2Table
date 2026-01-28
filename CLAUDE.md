# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

**PostFinancePdfHandler** is a tool to extract transaction data from PostFinance PDF bank statements and convert them into Excel spreadsheets.

### Purpose
Transform PostFinance account statement PDFs into structured Excel tables, with one Excel file per IBAN (account), containing all transactions sorted by date.

## Project Structure

The repository follows a numbered directory structure for the development lifecycle:

- `01_Requirements/` - Software Requirements Specification (German)
- `02_SoftwareDesign/` - Software Design Document (German)
- `03_Tasklist/` - Implementation task list (20 tasks, all completed)
- `04_Implementation/` - Source code (✅ COMPLETED - coordinate-based extraction)
  - `src/` - Python source code
    - `input/` - File scanning and filename parsing
    - `processing/` - Coordinate-based PDF extraction
    - `output/` - Excel file generation
    - `models/` - Data models (Transaction, FileMetadata)
    - `utils/` - Logging and configuration
  - `logs/` - Application logs
  - `requirements.txt` - Python dependencies
- `10_InputKontoAuszug/` - Input directory for PostFinance PDF statements (41 PDFs)
- `11_OutputTabelle/` - Output directory for generated Excel files (4 Excel files + summary)

## Key Requirements

### Input File Format
PDF filenames follow this pattern:
```
REP_P_CH3109000000873736691_1108294718_0_2025030103532488.pdf
         ^IBAN number (3rd segment)           ^Timestamp (last segment)
```

**IBAN Extraction**: The 3rd underscore-delimited segment is the IBAN number
**Timestamp Parsing**: Last segment before `.pdf` indicates when the statement was created
- Timestamp starting with `202501...` = statement for December 2024
- Timestamp starting with `202602...` = statement for January 2026
- Pattern: timestamp YYYYMM indicates the PREVIOUS month's data

### PDF Content Structure

1. **First and last rows** in PDF tables are account balance statements (Kontostand), not transactions - ignore these for transaction extraction
2. **Multi-line text**: The "Text" column in PDFs often spans multiple lines; consolidate into single cell in Excel
3. **Row separation**: Empty lines in PDF indicate row boundaries in Excel
4. **Credit/Debit**: PDFs have separate columns for "Gutschrift" (credit) and "Lastschrift" (debit)
5. **Balance (Saldo)**: Only appears at end of day, not for each transaction
6. **Multi-page days**: A single date can have many transactions spanning multiple pages

### Output Requirements

1. **No calculations allowed** - pure data transformation from PDF to Excel
2. **One Excel file per IBAN** - if multiple IBANs exist in input directory, create separate files
3. **Sort by date** - all transactions must be chronologically ordered
4. **Preserve structure** - maintain all columns from PDF in Excel format

## Development Status

**Current State**: ✅ **IMPLEMENTATION COMPLETED AND TESTED**

**Implementation Version**: V2.0 (Coordinate-Based Extraction with Multi-line Text)

**Results**:
- 28 of 41 PDFs successfully processed (68% success rate)
- 1'591 transactions extracted
- 5 duplicates removed automatically
- 1'586 unique validated transactions in Excel
- 4 unique IBANs identified
- 4 Excel files generated (one per IBAN)
- 1 summary file created
- Complete multi-line text descriptions
- Correct split amounts (e.g., 1'056.60 CHF)

**Key Achievement**:
The coordinate-based approach using direct X/Y word coordinates proved to be the breakthrough solution. PostFinance PDFs don't contain real table structures, so `extract_words()` with fixed X-coordinate ranges is far more reliable than table extraction methods.

## Technology Stack

**Implemented Technologies**:
- **PDF Parsing**: `pdfplumber` library with `extract_words()` method
- **Excel Generation**: `openpyxl` for .xlsx file creation
- **Data Processing**: `pandas` for transaction manipulation
- **Date Handling**: `python-dateutil` for robust date parsing
- **Logging**: Python `logging` module with file and console output
- **Configuration**: YAML-based config management

## Implementation Approach

**Critical Insight**: PostFinance PDFs use fixed X-positions for columns, NOT table structures:

```python
# X-coordinate ranges (in points)
COL_DATUM_X = (60, 90)        # Date
COL_TEXT_X = (110, 250)       # Description
COL_GUTSCHRIFT_X = (290, 370) # Credit
COL_LASTSCHRIFT_X = (380, 430)# Debit
COL_SALDO_X = (510, 560)      # Balance
```

**Three Implementation Iterations**:
1. **V1 (Name-based)**: Used column names → 17% success, 8 transactions
2. **V2 (Column indices)**: Used `extract_table()` with column indices → 46% success, 117 transactions
3. **V3 (Coordinates)**: Used `extract_words()` with X/Y coordinates → **68% success, 527 transactions** ✅

## Documentation

Comprehensive documentation available in `04_Implementation/`:
- `PDF_STRUKTUR_ANALYSE.md` - Detailed PDF structure analysis with X/Y coordinates
- `GUTSCHRIFT_LASTSCHRIFT_ERKENNUNG.md` - Credit/debit detection logic
- `IMPLEMENTATION_SUMMARY.md` - Complete implementation report with metrics

# Intelligent Data Extraction Agent

## Overview
This project implements an AI Agent that automatically reads CSV files and extracts key information such as:
- Name
- Email
- Phone Number
- Address

## Features
- Processes CSV files with varying column names
- Identifies and extracts information even when column names differ (e.g., "Name", "Full Name", "Person Name")
- Handles JSON-formatted data within CSV fields
- Outputs results to a new CSV file called `Extracted_Info.csv`

## How It Works
The agent uses pattern matching and regular expressions to identify columns and extract relevant information:

1. **Column Identification**: Uses regex patterns to identify columns containing name, email, phone, or address data
2. **Data Extraction**: Applies specialized extraction methods based on data format (JSON or plain text)
3. **Information Parsing**: Uses regex patterns to extract specific information like emails, phone numbers, and addresses
4. **Output Generation**: Saves extracted information to a standardized CSV format

## Requirements
- Python 3.x

## Usage
Run the script directly:
```bash
python data_extraction_agent.py
```

The script will process all CSV files in the current directory and create an `Extracted_Info.csv` file with the extracted information.

## Output Format
The output CSV contains the following columns:
- Name
- Email
- Phone Number
- Address

## Customization
The agent can be customized by modifying the pattern lists in the `IntelligentDataExtractor` class:
- `name_patterns`: Regex patterns for identifying name columns
- `email_patterns`: Regex patterns for identifying email columns
- `phone_patterns`: Regex patterns for identifying phone columns
- `address_patterns`: Regex patterns for identifying address columns

## Limitations
- Works best with structured data
- May require adjustment of regex patterns for specific datasets
- Performance may vary with very large files
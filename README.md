# DataBase Cleaner

The DataBase Cleaner is a simple semi-auto tool to clean and sort messy data base, but be warned, this is not final version. How does it work? Well, first of all, Your role is to point out the file you want to edit and then see how things will happen. My algorithm checks the CSV file and translates data to the right type, if it's possible. Next, the CSV file is read by Pandas library and then magically cleaned from what remaind after first step cleaning. All faulty rows are dropped from original Data Frame and saved in file called `faulty_rows.csv`. This file is used to edit eventual errors MANUALLY and merge corrected rows to the cleaned Data Frame. The new Data Frame, free of issues will be saved in `databases` folder. 

## Features

* Automatic Data Type Detection: Intelligently converts data to appropriate types (integers, floats, dates, etc.)
* Interactive CSV Selection: Browse and select CSV files from multiple locations
* Data Validation: Identifies and reports structural issues in CSV files
* Faulty Row Isolation: Separates problematic rows for manual review and correction
* Auto-Sorting: Automatically sorts cleaned data for better organization
* Manual Error Correction: Provides tools to manually fix and merge corrected data
* Progress Tracking: Visual feedback during processing operations
* Multi-location Support: Searches for CSV files in root directory and databases folder

## Prerequisites

* Python 3.7 or higher
* pip package manager

## Required Libraries
Install all required dependencies using pip:

````
pip install -r requirements.txt
````
## Usage

### Basic Usage

1. **Run the program**:
   ```bash
   python3  src/main.py
   ```

2. **Select a CSV file** from the interactive menu

3. **Review any structural errors** found in the file

4. **Choose your processing option**:
   - Continue despite errors
   - Select a different file

5. **Handle faulty rows** (if any are found):
   - View sample of problematic data
   - Save faulty rows for manual editing
   - Choose to process corrected data later

import os
import csv

from colorama.initialise import reset_all
from InquirerPy import inquirer
from dotenv import load_dotenv
import pandas as pd
import re
from datetime import datetime
from colorama import Fore, Style


# Kompilowane regex-y dla lepszej wydajności
regex_patterns = {
    'date': re.compile(r"data|date|czas|time|rok|year|miesiąc|month|dzień|day|dostawy", re.IGNORECASE),
    'id': re.compile(r"id|identyfikator|ident|nr|number", re.IGNORECASE),
    'amount': re.compile(r"ilosc|ilość|amount|qty|quantity|count|number|magazyn", re.IGNORECASE),
    'price': re.compile(r"cena|price|cost|kwota|amount|value", re.IGNORECASE)
}


def is_valid_value(value, value_type):
    """Sprawdza czy wartość jest poprawna dla danego typu"""
    if pd.isna(value) or value == '' or value is None:
        return False
    
    try:
        value_str = str(value).strip()
        
        # Sprawdź czy wartość nie jest pustym stringiem po strip()
        if not value_str:
            return False
            
        if value_type == 'date':
            if isinstance(value, str):
                # Sprawdź różne formaty dat
                if re.match(r'^\d{4}-\d{2}-\d{2}$', value_str):  # YYYY-MM-DD
                    # Sprawdź czy data jest logiczna
                    year, month, day = map(int, value_str.split('-'))
                    if month > 12 or month < 1 or day > 31 or day < 1:
                        return False
                    return True
                elif re.match(r'^\d{4}/\d{2}/\d{2}$', value_str):  # YYYY/MM/DD
                    return True
                elif re.match(r'^\d{2}-\d{2}-\d{4}$', value_str):  # MM-DD-YYYY
                    return True
                elif re.match(r'^\d{8}$', value_str):  # YYYYMMDD
                    return True
                elif re.match(r'^\d{2}/\d{2}/\d{4}$', value_str):  # DD/MM/YYYY
                    return True
                else:
                    return False
            return True
        elif value_type == 'id':
            if isinstance(value, float) and value.is_integer():
                return value > 0
            try:
                id_val = int(str(value).strip())
                return id_val > 0
            except:
                return False
        elif value_type == 'amount':
            try:
                amount = int(str(value).strip())
                return amount >= 0  # Zmienione z > na >= żeby zaakceptować 0
            except:
                return False
        elif value_type == 'price':
            try:
                price_str = str(value).strip().replace(',', '.')
                price = float(price_str)
                return price > 0
            except:
                return False
        return True
    except Exception as e:
        print(f"Error validating value '{value}' of type '{value_type}': {e}")
        return False


def repair_value(value, value_type):
    """Naprawia wartość na podstawie typu"""
    if pd.isna(value) or value == '' or value is None:
        return pd.NA if value_type != 'date' else pd.NaT
    
    value_str = str(value).strip()
    
    if not value_str:
        return pd.NA if value_type != 'date' else pd.NaT
    
    try:
        if value_type == 'date':
            return repair_date_simple(value_str)
        elif value_type == 'id':
            if value_str.lower() in ['n/a', 'nan', 'none', 'null', '']:
                return pd.NA
            if value_str.endswith('.0'):
                value_str = value_str[:-2]
            id_val = int(value_str)
            return id_val if id_val > 0 else pd.NA
        elif value_type == 'amount':
            if 'szt' in value_str.lower():
                number_match = re.search(r'(\d+)', value_str)
                if number_match:
                    return int(number_match.group(1))
            try:
                amount = int(value_str)
                return amount if amount >= 0 else pd.NA  # Zmienione z > na >=
            except:
                return pd.NA
        elif value_type == 'price':
            value_str = value_str.strip('"').replace(',', '.').replace(' ', '')
            try:
                price = float(value_str)
                return price if price > 0 else pd.NA
            except:
                return pd.NA
        else:
            return value_str
    except Exception as e:
        print(f"Error repairing value '{value}' of type '{value_type}': {e}")
        return pd.NA if value_type != 'date' else pd.NaT


def repair_date_simple(date_str):
    """Prosta i niezawodna naprawa dat"""
    # Znane nieprawidłowe daty
    if date_str in ['2025-02-30', '2025-13-01', '2024-13-40', 'abcd-ef-gh', 'INVALID_DATE']:
        return pd.NaT
    
    # Format: YYYY-MM-DD (poprawny)
    if re.match(r'^\d{4}-\d{2}-\d{2}$', date_str):
        try:
            # Sprawdź czy miesiąc i dzień są w prawidłowym zakresie
            year, month, day = map(int, date_str.split('-'))
            if month > 12 or month < 1 or day > 31 or day < 1:
                return pd.NaT
            return pd.to_datetime(date_str, format='%Y-%m-%d')
        except:
            return pd.NaT
    
    # Format: YYYY/MM/DD
    elif re.match(r'^\d{4}/\d{2}/\d{2}$', date_str):
        try:
            return pd.to_datetime(date_str, format='%Y/%m/%d')
        except:
            return pd.NaT
    
    # Format: MM-DD-YYYY
    elif re.match(r'^\d{2}-\d{2}-\d{4}$', date_str):
        try:
            return pd.to_datetime(date_str, format='%m-%d-%Y')
        except:
            return pd.NaT
    
    # Format: YYYYMMDD
    elif re.match(r'^\d{8}$', date_str):
        try:
            return pd.to_datetime(date_str, format='%Y%m%d')
        except:
            return pd.NaT
    
    # Format: DD/MM/YYYY
    elif re.match(r'^\d{2}/\d{2}/\d{4}$', date_str):
        try:
            return pd.to_datetime(date_str, format='%d/%m/%Y')
        except:
            return pd.NaT
    
    # Inne formaty - spróbuj automatycznie
    try:
        return pd.to_datetime(date_str, errors='coerce')
    except:
        return pd.NaT


def detect_problems(df):
    """Wykrywa problematyczne wiersze"""
    problematic_rows = []
    
    for idx, row in df.iterrows():
        row_has_problem = False
        for col in df.columns:
            col_lower = col.lower()
            value = row[col]
            
            # Określ typ kolumny
            if regex_patterns['date'].search(col_lower):
                value_type = 'date'
            elif regex_patterns['id'].search(col_lower):
                value_type = 'id'
            elif regex_patterns['amount'].search(col_lower):
                value_type = 'amount'
            elif regex_patterns['price'].search(col_lower):
                value_type = 'price'
            else:
                continue
            
            if not is_valid_value(value, value_type):
                row_has_problem = True
                break
        
        if row_has_problem:
            problematic_rows.append(row.to_dict())
    
    return pd.DataFrame(problematic_rows) if problematic_rows else pd.DataFrame()


def repair_data(df):
    """Naprawia dane w DataFrame i konwertuje na odpowiednie typy"""
    df_repaired = df.copy()
    
    for col in df_repaired.columns:
        col_lower = col.lower()
        
        # Określ typ kolumny
        if regex_patterns['date'].search(col_lower):
            value_type = 'date'
        elif regex_patterns['id'].search(col_lower):
            value_type = 'id'
        elif regex_patterns['amount'].search(col_lower):
            value_type = 'amount'
        elif regex_patterns['price'].search(col_lower):
            value_type = 'price'
        else:
            continue
        
        # Napraw dane
        df_repaired[col] = df_repaired[col].apply(lambda x: repair_value(x, value_type))
        
        # Konwertuj na odpowiedni typ po naprawie
        df_repaired[col] = convert_to_proper_type(df_repaired[col], value_type)
    
    return df_repaired


def convert_to_proper_type(series, value_type):
    """Konwertuje serię na odpowiedni typ danych"""
    try:
        if value_type == 'date':
            return pd.to_datetime(series, errors='coerce')
        elif value_type == 'id':
            return pd.to_numeric(series, errors='coerce').astype('Int64')
        elif value_type == 'amount':
            return pd.to_numeric(series, errors='coerce').astype('Int64')
        elif value_type == 'price':
            return pd.to_numeric(series, errors='coerce').astype('float64')
        else:
            return series.astype('string')
    except Exception as e:
        print(f"Error converting series to type {value_type}: {e}")
        return series


##### CLASSES #####

class DFToolKit:
    def __init__(self, **kwargs):
        for key, value in kwargs.items():
            setattr(self, key, value)
    
    def check_csv(self, file, delimiter=','):
        """Sprawdza spójność struktury pliku CSV"""
        print(f"Checking CSV file: {file}")
        print(f"Using delimiter: '{delimiter}'")
        
        # Sprawdź czy plik istnieje
        if not os.path.exists(file):
            print(f"ERROR: File '{file}' does not exist!")
            return 0, []
            
        try:
            with open(file, 'r', newline="", encoding="utf-8") as input_file:
                # Najpierw przeczytaj pierwszą linię żeby zobaczyć co tam jest
                first_line = input_file.readline().strip()
                print(f"First line of file: '{first_line}'")
                
                # Sprawdź różne delimitery
                possible_delimiters = [',', ';', '\t', '|']
                best_delimiter = delimiter
                max_cols = 0
                
                for test_delim in possible_delimiters:
                    cols = len(first_line.split(test_delim))
                    print(f"With delimiter '{test_delim}': {cols} columns")
                    if cols > max_cols:
                        max_cols = cols
                        best_delimiter = test_delim
                
                if best_delimiter != delimiter:
                    print(f"Detected better delimiter: '{best_delimiter}' (gives {max_cols} columns)")
                    delimiter = best_delimiter
                
                # Teraz przeczytaj plik od początku z właściwym delimiterem
                input_file.seek(0)
                reader = csv.reader(input_file, delimiter=delimiter)
                
                try:
                    header = next(reader)
                    print(f"Header: {header}")
                    expected_len = len(header)
                    
                    if expected_len == 0:
                        print("WARNING: Header is empty!")
                        return 0, []
                        
                except StopIteration:
                    print("ERROR: File is empty or has no header!")
                    return 0, []
                
                errors = []
                row_count = 0
                
                for i, row in enumerate(reader, start=2):
                    row_count += 1
                    if len(row) != expected_len:
                        errors.append((i, len(row)))
                        if len(errors) <= 5:  # Pokaż tylko pierwsze 5 błędów
                            print(Fore.RED,f"Row {i} has {len(row)} columns instead of {expected_len}: {row}", Style.RESET_ALL)
                
                print(f"Database ought to have {expected_len} cols")
                print(f"Total rows processed: {row_count}")
                print(Fore.RED,f"FAULTY ROWS: {len(errors)}",Style.RESET_ALL)
                
                if errors and len(errors) > 5:
                    print("... (showing only first 5 faulty rows)")
                
                return errors
                
        except UnicodeDecodeError:
            print("Encoding error - trying different encodings...")
            for encoding in ['cp1250', 'iso-8859-2', 'latin1']:
                try:
                    with open(file, 'r', newline="", encoding=encoding) as input_file:
                        first_line = input_file.readline().strip()
                        print(f"With encoding {encoding}: '{first_line}'")
                        # Tu można kontynuować z właściwym kodowaniem
                        break
                except:
                    continue
            return 0, []
        except Exception as e:
            print(f"Error checking CSV: {e}")
            print(f"Error type: {type(e)}")
            import traceback
            traceback.print_exc()
            return 0, []
    
    def auto_sort(self, df, sort_priority=None, ascending=None):
        """Sortuje DataFrame automatycznie wykrywając kolumny przez regex"""
        if sort_priority is None:
            sort_columns = self._detect_sort_columns(df)
        else:
            sort_columns = [col for col in sort_priority if col in df.columns]
        
        if not sort_columns:
            print("No columns detected for sorting")
            return df
        
        if ascending is None:
            ascending = [True] * len(sort_columns)  # Domyślnie rosnąco
        
        try:
            df_sorted = df.sort_values(by=sort_columns, ascending=ascending, na_position='last')
            
            print(f"Auto-sorted by: {sort_columns}")
            print(f"Sort direction: {ascending}")
            print(f"DataFrame shape: {df_sorted.shape}")
            print("First 5 rows:")
            print(df_sorted.head())
            
            return df_sorted
        except Exception as e:
            print(f"Error sorting DataFrame: {e}")
            return df
    
    def _detect_sort_columns(self, df):
        """Automatycznie wykrywa kolumny do sortowania przez regex"""
        sort_columns = []
        priority_order = ['date', 'id', 'amount']
        
        for priority in priority_order:
            cols = [col for col in df.columns if regex_patterns[priority].search(str(col).lower())]
            sort_columns.extend(cols)
        
        # Usuń duplikaty zachowując kolejność
        seen = set()
        unique_columns = []
        for col in sort_columns:
            if col not in seen:
                seen.add(col)
                unique_columns.append(col)
        
        return unique_columns

    def clean_df(self, df, strategy='repair'):
        """Czyści DataFrame naprawiając dane zamiast je usuwać"""
        print(f"Cleaning DataFrame: {df.shape}")
        print(f"Strategy: {strategy}")
        
        # KROK 1: Wykryj problemy z danymi
        print("Detecting all data problems...")
        all_problems = detect_problems(df)
        print("TEST TEST FAULTY ROWS", all_problems.head())
        
        if not all_problems.empty:
            print(f"Found {len(all_problems)} problematic rows")
            try:
                all_problems.to_csv("faulty_rows.csv", index=False)
                print("All problematic data saved to 'faulty_rows.csv'")
            except Exception as e:
                print(f"Error saving faulty data: {e}")
        else:
            print("No data problems detected")
        
        if strategy == 'repair':
            # KROK 2-4: Napraw, usuń puste, usuń duplikaty
            print("Repairing data...")
            df_repaired = repair_data(df)
            
            print("Removing rows with empty cells...")
            df_cleaned = df_repaired.dropna(how='any').drop_duplicates()
            
            print(f"Data repaired and cleaned. New shape: {df_cleaned.shape}")
            print(f"Rows removed: {len(df_repaired) - len(df_cleaned)}") 

            print("Sample of cleaned data:")
            print(df_cleaned.head())
            print("\nData types:")
            print(df_cleaned.dtypes)

            return all_problems, df_cleaned
            
        elif strategy == 'moderate':
            critical_cols = [col for col in df.columns if regex_patterns['date'].search(str(col).lower()) or regex_patterns['id'].search(str(col).lower())]
            df_cleaned = df.dropna(subset=critical_cols).drop_duplicates()

            print("Sample of cleaned data:")
            print(df_cleaned.head())
            print("\nData types:")
            print(df_cleaned.dtypes)

            return df_cleaned
            
        else:  # aggressive
            df_cleaned = df.dropna().drop_duplicates()

            print("Sample of cleaned data:")
            print(df_cleaned.head())
            print("\nData types:")
            print(df_cleaned.dtypes)

            return df_cleaned
       
    
    def fish_faulty_rows(self, df):
        """Znajduje wiersze z nieprawidłowymi wartościami"""
        try:
            amount_cols = [col for col in df.columns if regex_patterns['amount'].search(str(col).lower())]
            
            if not amount_cols:
                print("No amount columns found")
                return pd.DataFrame()
            
            print(f"Found amount columns: {amount_cols}")
            
            # Zainicjuj maskę z właściwym indeksem DataFrame
            faulty_mask = pd.Series([False] * len(df), index=df.index)
            
            for col in amount_cols:
                print(f"Checking column: {col}")
                # Konwertuj do numerycznych wartości
                numeric_values = pd.to_numeric(df[col], errors='coerce')
                
                # Znajdź wartości < 0 lub NaN
                col_mask = (numeric_values < 0) | pd.isna(numeric_values)
                
                # Upewnij się, że indeksy się zgadzają
                col_mask.index = df.index
                
                # Użyj operatora OR
                faulty_mask = faulty_mask | col_mask
                
                print(f"Column {col}: found {col_mask.sum()} problematic values")
            
            # Filtruj DataFrame używając maski
            faulty_rows = df[faulty_mask]
            
            if not faulty_rows.empty:
                try:
                    faulty_rows.to_csv("faulty_rows.csv", index=False)
                    print(f"Found {len(faulty_rows)} faulty rows")
                    print("Sample of faulty rows:")
                    print(faulty_rows.head())
                except Exception as e:
                    print(f"Error saving faulty rows: {e}")
            else:
                print("No faulty rows found")
            
            return faulty_rows
        except Exception as e:
            print(f"Error finding faulty rows: {e}")
            import traceback
            traceback.print_exc()
            return pd.DataFrame()
    
    def save_csv(self, df, title, output_folder=None):
        """Zapisuje DataFrame do pliku CSV"""
        try:
            if output_folder:
                os.makedirs(output_folder, exist_ok=True)
                filename = os.path.join(output_folder, f"{title}.csv")
            else:
                filename = f"{title}.csv"
            
            df.to_csv(filename, index=False)
            print(f"DataFrame saved to {filename}")
            return filename
        except Exception as e:
            print(f"Error saving CSV: {e}")
            return None
    
    def merge_with_faulty_rows(self, clean_df, faulty_df, output_folder, base_name):
        """Łączy wyczyszczony DataFrame z naprawionymi problematycznymi wierszami"""
        print(f"\n🔧 Merging clean DataFrame with repaired faulty rows...")
        
        if faulty_df.empty:
            print("✅ No faulty rows to merge")
            return clean_df
        
        # Sprawdź czy faulty_rows są już naprawione
        print("Checking if faulty rows are clean...")
        still_problematic = detect_problems(faulty_df)
        
        if not still_problematic.empty:
            print(f"⚠️ Found {len(still_problematic)} still problematic rows:")
            print(still_problematic.head())
            print("These rows cannot be merged until fixed!")
            return clean_df
        
        # Napraw faulty_rows jeśli są problematyczne
        print("Repairing faulty rows...")
        repaired_faulty = repair_data(faulty_df)
        
        # Usuń wiersze z pustymi komórkami z repaired_faulty
        clean_faulty = repaired_faulty.dropna(how='any')
        
        if clean_faulty.empty:
            print("⚠️ All faulty rows became empty after repair - cannot merge")
            return clean_df
        
        # Merge: dodaj naprawione wiersze do czystego DataFrame
        merged_df = pd.concat([clean_df, clean_faulty], ignore_index=True)
        
        print(f"✅ Successfully merged:")
        print(f"   Clean DataFrame: {len(clean_df)} rows")
        print(f"   Repaired faulty rows: {len(clean_faulty)} rows")
        print(f"   Merged result: {len(merged_df)} rows")
        
        # Zapisz wszystkie pliki w odpowiednim folderze
        self.save_csv(clean_df, f"clean_{base_name}", output_folder)
        self.save_csv(clean_faulty, f"faulty_rows_{base_name}", output_folder)
        self.save_csv(merged_df, f"merged_{base_name}", output_folder)
        
        return merged_df
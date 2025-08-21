# 📚 ŚCIĄGA - Projekt Sprzedaż

## 🐍 Python - Metody i funkcje

### **Operacje na plikach**
- `open(file, mode, encoding)` - otwiera plik
- `os.getenv(key)` - pobiera zmienną środowiskową
- `os.path.exists(path)` - sprawdza czy plik istnieje

### **Obsługa błędów**
- `try/except` - obsługa wyjątków
- `Exception as e` - przechwytywanie błędów

### **Funkcje pomocnicze**
- `len(sequence)` - długość sekwencji
- `str(value)` - konwersja na string
- `int(value)` - konwersja na integer
- `float(value)` - konwersja na float
- `isinstance(obj, type)` - sprawdza typ obiektu
- `enumerate(iterable, start)` - numeruje elementy

### **List comprehensions**
- `[x for x in iterable if condition]` - filtrowanie listy
- `[f(x) for x in iterable]` - transformacja listy

### **Lambda functions**
- `lambda x: expression` - funkcje anonimowe

## 📊 Pandas - Metody i funkcje

### **Wczytywanie i zapisywanie**
- `pd.read_csv(file, header, delimiter)` - wczytuje CSV
- `df.to_csv(filename, index)` - zapisuje CSV
- `df.rename(columns=func)` - zmienia nazwy kolumn

### **Informacje o DataFrame**
- `df.shape` - wymiary (wiersze, kolumny)
- `df.columns` - nazwy kolumn
- `df.dtypes` - typy danych kolumn
- `df.head(n)` - pierwsze n wierszy
- `df.tail(n)` - ostatnie n wiersze

### **Operacje na danych**
- `df.copy()` - kopiuje DataFrame
- `df.dropna(how, subset)` - usuwa wiersze z NaN
- `df.drop_duplicates()` - usuwa duplikaty
- `df.apply(func, axis)` - aplikuje funkcję do wierszy/kolumn
- `df.astype(type)` - zmienia typ danych
- `df.loc[index]` - dostęp do wiersza po indeksie
- `df.iloc[index]` - dostęp do wiersza po pozycji

### **Filtrowanie i sortowanie**
- `df[condition]` - filtrowanie po warunku
- `df.sort_values(by, ascending, na_position)` - sortowanie
- `df.isin(values)` - sprawdza czy wartości są w liście

### **Konwersje typów**
- `pd.to_datetime(series, format, errors)` - konwersja na datę
- `pd.to_numeric(series, errors)` - konwersja na liczby
- `pd.NA` - brakująca wartość dla integerów
- `pd.NaT` - brakująca wartość dla dat

### **Operacje na stringach**
- `series.str.contains(pattern)` - sprawdza czy zawiera wzorzec
- `series.str.replace(old, new)` - zamienia tekst
- `series.str.strip()` - usuwa białe znaki

### **Sprawdzanie wartości**
- `pd.isna(value)` - sprawdza czy to NaN
- `pd.notna(value)` - sprawdza czy to nie NaN

## 🔍 Regular Expressions (re)

### **Kompilowanie wzorców**
- `re.compile(pattern, flags)` - kompiluje wzorzec regex
- `re.IGNORECASE` - ignoruje wielkość liter

### **Dopasowywanie**
- `re.match(pattern, string)` - dopasowuje na początku
- `re.search(pattern, string)` - szuka wzorca w tekście
- `re.match(r'^\d{4}-\d{2}-\d{2}$', value)` - format daty YYYY-MM-DD

## 📁 CSV Module

### **Czytanie CSV**
- `csv.reader(file, delimiter)` - czyta plik CSV
- `next(reader)` - pobiera następny wiersz (nagłówek)

## 🎯 InquirerPy

### **Interaktywne menu**
- `inquirer.select(message, choices, default)` - wybór z listy
- `.execute()` - wykonuje wybór

## 🏗️ Klasy i obiekty

### **Inicjalizacja**
- `__init__(self, **kwargs)` - konstruktor klasy
- `setattr(self, key, value)` - ustawia atrybut

### **Metody klasy**
- `self.method_name()` - wywołanie metody na obiekcie
- `@staticmethod` - metoda statyczna (nie wymaga self)

---

## 🔧 DFToolKit - Metody klasy

### **`check_csv(file, delimiter)`**
- **Co robi**: Sprawdza spójność struktury pliku CSV
- **Zwraca**: `(expected_len, errors)` - oczekiwana liczba kolumn i lista błędów
- **Użycie**: `dftk.check_csv("sprzedaz.csv", ",")`

### **`auto_sort(df, sort_priority, ascending)`**
- **Co robi**: Automatycznie sortuje DataFrame wykrywając kolumny przez regex
- **Zwraca**: Posortowany DataFrame
- **Użycie**: `dftk.auto_sort(df_cleaned)`

### **`clean_df(df, strategy)`**
- **Co robi**: Czyści DataFrame naprawiając dane zamiast je usuwać
- **Strategie**: `'repair'` (domyślnie), `'moderate'`, `'aggressive'`
- **Zwraca**: Wyczyszczony DataFrame
- **Użycie**: `dftk.clean_df(df_raw, strategy='repair')`

### **`fish_faulty_rows(df)`**
- **Co robi**: Znajduje wiersze z nieprawidłowymi wartościami (≤0)
- **Zwraca**: DataFrame z problematycznymi wierszami
- **Użycie**: `dftk.fish_faulty_rows(df_sorted)`

### **`save_csv(df, title)`**
- **Co robi**: Zapisuje DataFrame do pliku CSV
- **Zwraca**: Nazwa zapisanego pliku
- **Użycie**: `dftk.save_csv(df, "new_sprzedaz")`

---

## 🛠️ Funkcje pomocnicze (poza klasą)

### **`is_valid_value(value, value_type)`**
- **Co robi**: Sprawdza czy wartość jest poprawna dla danego typu
- **Typy**: `'date'`, `'id'`, `'amount'`, `'price'`
- **Zwraca**: `True/False`

### **`repair_value(value, value_type)`**
- **Co robi**: Naprawia wartość na podstawie typu
- **Zwraca**: Naprawiona wartość lub `pd.NA`/`pd.NaT`

### **`repair_date_simple(date_str)`**
- **Co robi**: Naprawia różne formaty dat
- **Formaty**: YYYY-MM-DD, YYYY/MM/DD, MM-DD-YYYY, YYYYMMDD, DD/MM/YYYY
- **Zwraca**: Datetime lub `pd.NaT`

### **`detect_problems(df)`**
- **Co robi**: Wykrywa problematyczne wiersze w całym DataFrame
- **Zwraca**: DataFrame z problematycznymi wierszami

### **`repair_data(df)`**
- **Co robi**: Naprawia dane w DataFrame i konwertuje na odpowiednie typy
- **Zwraca**: Naprawiony DataFrame

### **`convert_to_proper_type(series, value_type)`**
- **Co robi**: Konwertuje serię na odpowiedni typ danych
- **Typy**: `datetime64[ns]`, `Int64`, `float64`, `string`

---

## 📋 Regex Patterns (regex_patterns)

### **Wzorce do wykrywania typów kolumn**
- `'date'`: `data|date|czas|time|rok|year|miesiąc|month|dzień|day`
- `'id'`: `id|identyfikator|ident|nr|number`
- `'amount'`: `ilosc|ilość|amount|qty|quantity|count|number`
- `'price'`: `cena|price|cost|kwota|amount|value`

---

## 🚀 Przykłady użycia

### **Sprawdzenie CSV**
```python
expected_len, file_errors = dftk.check_csv("sprzedaz.csv", ",")
if file_errors:
    print(f"Błędy w {len(file_errors)} wierszach")
```

### **Czyszczenie danych**
```python
df_cleaned = dftk.clean_df(df_raw, strategy='repair')
df_sorted = dftk.auto_sort(df_cleaned)
```

### **Zapisywanie wyników**
```python
dftk.save_csv(df_sorted, "sprzedaz_wyczyszczona")
```

---

## 💡 Przydatne wskazówki

1. **Zawsze używaj `dftk.`** przed wywołaniem metod klasy
2. **Strategia `'repair'`** jest najbezpieczniejsza - naprawia dane zamiast usuwać
3. **`pd.NA`** dla integerów, **`pd.NaT`** dla dat
4. **Regex patterns** automatycznie wykrywają typy kolumn
5. **`dropna(how='any')`** usuwa wiersze z JAKĄKOLWIEK pustą komórką 
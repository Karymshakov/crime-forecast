import pandas as pd
from datetime import datetime

def clean_data(df):
    # Обработка дат
    if 'Date Rptd' in df.columns:
        if df['Date Rptd'].dtype == 'object':
            df['Date Rptd'] = pd.to_datetime(df['Date Rptd'].str.split().str[0], errors='coerce')
        else:
            df['Date Rptd'] = pd.to_datetime(df['Date Rptd'], errors='coerce')
    
    if 'DATE OCC' in df.columns:
        if df['DATE OCC'].dtype == 'object':
            df['DATE OCC'] = pd.to_datetime(df['DATE OCC'].str.split().str[0], errors='coerce')
        else:
            df['DATE OCC'] = pd.to_datetime(df['DATE OCC'], errors='coerce')

    # Обработка долготы (LON)
    if 'LON' in df.columns:
        if df['LON'].dtype == 'object':
            df['LON'] = df['LON'].astype(str).str.replace(r'\.(?=.*\.)', '', regex=True)
        df['LON'] = pd.to_numeric(df['LON'], errors='coerce')
        # Исправляем координаты, если они в неправильном формате
        df['LON'] = df['LON'].apply(lambda x: x / 10 if pd.notna(x) and abs(x) > 200 else x)
    else:
        # Если колонки нет, создаем пустую
        df['LON'] = None

    # Обработка широты (LAT)
    if 'LAT' in df.columns:
        df['LAT'] = pd.to_numeric(df['LAT'], errors='coerce')
        # Исправляем координаты, если они в неправильном формате
        df['LAT'] = df['LAT'].apply(lambda x: x / 10 if pd.notna(x) and abs(x) > 100 else x)
    else:
        # Если колонки нет, создаем пустую
        df['LAT'] = None

    def convert_military_time_to_time(time_str):
        try:
            time_str = f"{time_str[:2]}:{time_str[2:]}"
            return datetime.strptime(time_str, '%H:%M').time()
        except ValueError:
            return None

    df['TIME OCC'] = df['TIME OCC'].apply(lambda x: convert_military_time_to_time(str(x).zfill(4)))

    # Заполняем пропущенные значения
    columns_to_fill = ['Weapon Used Cd', 'Weapon Desc', 'Premis Desc', 'Cross Street', 'Mocodes']
    for col in columns_to_fill:
        if col in df.columns:
            df[col] = df[col].fillna('Unknown')

    # Заполняем Crm Cd 1
    if 'Crm Cd 1' in df.columns:
        if df['Crm Cd 1'].notna().any():
            most_frequent_value = df['Crm Cd 1'].mode()[0] if len(df['Crm Cd 1'].mode()) > 0 else df['Crm Cd 1'].iloc[0]
            df['Crm Cd 1'] = df['Crm Cd 1'].fillna(most_frequent_value)

    # Удаляем колонки, если они существуют
    cols_to_drop = ['Crm Cd 2', 'Crm Cd 3', 'Crm Cd 4']
    existing_cols_to_drop = [col for col in cols_to_drop if col in df.columns]
    if existing_cols_to_drop:
        df = df.drop(columns=existing_cols_to_drop)

    duplicates = df.duplicated()
    num_duplicates = duplicates.sum()
    print(f"Number of duplicate rows: {num_duplicates}")

    return df

def clean():
    
    df = pd.read_pickle("pickle_files/loaded_data.pkl")
    df_cleaned = clean_data(df)
    
    df_cleaned.to_pickle("pickle_files/cleaned_data.pkl")


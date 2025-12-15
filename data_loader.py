import pandas as pd
import numpy as np
from datetime import datetime, timedelta
import os

def generate_kyrgyzstan_data():
    """Генерирует синтетические данные о преступлениях для Кыргызстана"""
    print("Генерация данных о преступлениях в Кыргызстане...")
    
    # Создаем необходимые директории
    os.makedirs('pickle_files', exist_ok=True)
    os.makedirs('eda_results', exist_ok=True)
    os.makedirs('data', exist_ok=True)
    
    # Города Кыргызстана
    cities = ['Бишкек', 'Ош', 'Джалал-Абад', 'Каракол', 'Токмок', 'Кара-Балта', 
              'Нарын', 'Балыкчы', 'Кызыл-Кия', 'Таш-Кумыр', 'Кант', 'Кара-Суу']
    
    # Типы преступлений
    crime_types = {
        'THEFT': 'КРАЖА',
        'ROBBERY': 'ГРАБЕЖ', 
        'ASSAULT': 'НАСИЛИЕ',
        'MURDER': 'УБИЙСТВО',
        'RAPE': 'ИЗНАСИЛОВАНИЕ',
        'BURGLARY': 'КРАЖА СО ВЗЛОМОМ',
        'FRAUD': 'МОШЕННИЧЕСТВО',
        'DRUGS': 'НАРКОТИКИ',
        'VANDALISM': 'ВАНДАЛИЗМ',
        'AUTO THEFT': 'УГОН'
    }
    
    victim_sex = ['M', 'F']
    victim_descent = ['K', 'R', 'U', 'T', 'O']  # K-Кыргыз, R-Русский, U-Узбек, T-Татар, O-Другое
    premises = ['Улица', 'Квартира', 'Магазин', 'Транспорт', 'Офис', 'Школа', 'Больница', 'Другое']
    weapons = ['Нет оружия', 'Нож', 'Пистолет', 'Другое', 'Неизвестно']
    
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2023, 12, 31)
    dates = pd.date_range(start_date, end_date, freq='D')
    
    n_records = 50000
    np.random.seed(42)
    
    city_coords = {
        'Бишкек': (42.87, 74.59),
        'Ош': (40.53, 72.80),
        'Джалал-Абад': (40.94, 72.98),
        'Каракол': (42.49, 78.39),
        'Токмок': (42.83, 75.29),
        'Кара-Балта': (42.80, 73.85),
        'Нарын': (41.43, 76.00),
        'Балыкчы': (42.46, 76.18),
        'Кызыл-Кия': (39.73, 69.52),
        'Таш-Кумыр': (41.35, 72.22),
        'Кант': (42.89, 74.85),
        'Кара-Суу': (40.70, 72.87)
    }
    
    data = []
    for i in range(n_records):
        date_occ = pd.Timestamp(np.random.choice(dates))
        date_rptd = date_occ + timedelta(days=np.random.randint(0, 8))
        time_occ = f"{np.random.randint(0, 24):02d}{np.random.randint(0, 60):02d}"
        
        area_name = np.random.choice(cities)
        area_code = cities.index(area_name) + 1
        
        crime_desc_en = np.random.choice(list(crime_types.keys()))
        crime_code = np.random.randint(100, 900)
        
        sex = np.random.choice(victim_sex)
        age = np.random.randint(18, 80)
        descent = np.random.choice(victim_descent)
        premis_desc = np.random.choice(premises)
        premis_cd = np.random.randint(100, 999)
        weapon_desc = np.random.choice(weapons)
        weapon_cd = np.random.randint(100, 999) if weapon_desc != 'Неизвестно' else None
        
        base_lat, base_lon = city_coords[area_name]
        lat = base_lat + np.random.uniform(-0.1, 0.1)
        lon = base_lon + np.random.uniform(-0.1, 0.1)
        
        status = np.random.choice(['IC', 'AO', 'JA'])
        status_desc = {'IC': 'Invest Cont', 'AO': 'Adult Other', 'JA': 'Juv Arrest'}[status]
        part_1_2 = 1 if crime_code < 500 else 2
        dr_no = f"{area_code}{np.random.randint(100000, 999999)}"
        location = f"{np.random.randint(100, 9999)} {np.random.choice(['ул.', 'пр.', 'пер.'])} {np.random.choice(['Ленина', 'Чуй', 'Советская', 'Мира', 'Победы'])}"
        cross_street = np.random.choice(['ул. Ленина', 'пр. Чуй', 'ул. Советская', 'Неизвестно'])
        mocodes = f"{np.random.randint(1000, 9999)} {np.random.randint(1000, 9999)}"
        
        data.append({
            'DR_NO': dr_no,
            'Date Rptd': date_rptd.strftime('%Y-%m-%d %H:%M:%S'),
            'DATE OCC': date_occ.strftime('%Y-%m-%d %H:%M:%S'),
            'TIME OCC': time_occ,
            'AREA': area_code,
            'AREA NAME': area_name,
            'Rpt Dist No': np.random.randint(1, 20),
            'Part 1-2': part_1_2,
            'Crm Cd': crime_code,
            'Crm Cd Desc': crime_desc_en,
            'Mocodes': mocodes,
            'Vict Age': age,
            'Vict Sex': sex,
            'Vict Descent': descent,
            'Premis Cd': premis_cd,
            'Premis Desc': premis_desc,
            'Weapon Used Cd': weapon_cd,
            'Weapon Desc': weapon_desc,
            'Status': status,
            'Status Desc': status_desc,
            'Crm Cd 1': crime_code,
            'Crm Cd 2': None,
            'Crm Cd 3': None,
            'Crm Cd 4': None,
            'LOCATION': location,
            'Cross Street': cross_street,
            'LAT': lat,
            'LON': lon
        })
    
    df = pd.DataFrame(data)
    return df

def load_data(file_path):
    df = pd.read_csv(file_path, encoding="utf-8", delimiter=';')
    return df

def load():
    file_path = './data/Crime_Data_Kyrgyzstan_2020_2023.csv'
    
    # Если файл не существует, генерируем данные
    if not os.path.exists(file_path):
        df = generate_kyrgyzstan_data()
        df.to_csv(file_path, index=False, sep=';', encoding='utf-8')
        print(f"Создано {len(df)} записей о преступлениях в Кыргызстане")
    else:
        df = load_data(file_path)
        print(f"Загружено {len(df)} записей из файла")
    
    df.to_pickle("pickle_files/loaded_data.pkl")
    print("Данные сохранены в pickle_files/loaded_data.pkl")


import os
import sys

# Переходим в директорию скрипта для корректной работы с путями
try:
    script_dir = os.path.dirname(os.path.abspath(__file__))
except NameError:
    # Если __file__ не определен, используем текущую директорию
    script_dir = os.getcwd()
    
# Проверяем, что мы в правильной директории (есть файлы проекта)
if not os.path.exists('data_loader.py'):
    # Пытаемся найти правильную директорию
    current = os.getcwd()
    for root, dirs, files in os.walk(current):
        if 'data_loader.py' in files and 'run_project.py' in files:
            script_dir = root
            break
    
os.chdir(script_dir)

from data_loader import load
from data_cleaning import clean
from data_preprocessing import preprocess
from eda_analysis import eda
from ml_analysis import ml_analysis

# Проект адаптирован для анализа преступности в Кыргызстане
# Запуск: python run_project.py

def main():
    print('Running project...')
    print("loading")
    load()
    print("Data loaded successfully.")
    
    print("cleaning")    
    clean()
    print("Data cleaned successfully.")
    
    print("preprocessing")
    preprocess()
    print("Data preprocessed successfully.")
    
    print("eda")
    eda()
    print("EDA completed successfully.")
    
    print("ml analysis")
    ml_analysis()
    print("ML analysis completed successfully.")

if __name__ == '__main__':
    main()



## Для запуска дашбордов: 
# python -m streamlit run crime_dashboard.py
# python -m streamlit run propability_dashboard.py
  
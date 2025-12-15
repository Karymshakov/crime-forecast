#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Скрипт запуска проекта анализа преступности в Кыргызстане
Работает из любой директории
"""
import os
import sys
import glob

def find_project_dir():
    """Находит директорию проекта"""
    # Сначала проверяем текущую директорию
    if os.path.exists('run_project.py') and os.path.exists('data_loader.py'):
        return os.getcwd()
    
    # Ищем в родительских директориях
    current = os.getcwd()
    for _ in range(5):  # Проверяем до 5 уровней вверх
        if os.path.exists(os.path.join(current, 'run_project.py')):
            if os.path.exists(os.path.join(current, 'data_loader.py')):
                return current
        current = os.path.dirname(current)
    
    # Ищем через glob с правильной кодировкой
    try:
        home = os.path.expanduser('~')
        # Используем относительный поиск от текущей директории
        for root, dirs, files_list in os.walk(os.getcwd()):
            if 'run_project.py' in files_list and 'data_loader.py' in files_list:
                return root
        # Если не нашли, ищем в OneDrive
        onedrive_path = os.path.join(home, 'OneDrive')
        if os.path.exists(onedrive_path):
            for root, dirs, files_list in os.walk(onedrive_path):
                if 'run_project.py' in files_list and 'data_loader.py' in files_list:
                    return root
    except Exception as e:
        print(f"Предупреждение при поиске: {e}")
    
    return None

def main():
    project_dir = find_project_dir()
    if not project_dir:
        print("Ошибка: Не удалось найти директорию проекта!")
        print("Убедитесь, что вы находитесь в директории проекта или")
        print("что файлы run_project.py и data_loader.py существуют.")
        sys.exit(1)
    
    print(f"Найдена директория проекта: {project_dir}")
    os.chdir(project_dir)
    
    # Запускаем основной скрипт
    try:
        sys.path.insert(0, project_dir)
        from run_project import main as run_main
        run_main()
    except Exception as e:
        print(f"Ошибка при запуске проекта: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == '__main__':
    main()


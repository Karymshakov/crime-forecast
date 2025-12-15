#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
Универсальный скрипт запуска проекта анализа преступности в Кыргызстане
Работает из любой директории
"""
import os
import sys

def find_and_run():
    """Находит директорию проекта и запускает его"""
    # Получаем домашнюю директорию
    home = os.path.expanduser('~')
    
    # Пробуем найти проект в OneDrive
    possible_paths = [
        os.path.join(home, 'OneDrive', 'Рабочий стол', 'cw10', 'CrimeAnalytics_LA_ML'),
        os.path.join(home, 'OneDrive', 'Desktop', 'cw10', 'CrimeAnalytics_LA_ML'),
        os.path.join(home, 'Desktop', 'cw10', 'CrimeAnalytics_LA_ML'),
    ]
    
    # Также проверяем текущую директорию и родительские
    current = os.getcwd()
    for _ in range(5):
        possible_paths.insert(0, current)
        current = os.path.dirname(current)
    
    # Ищем директорию с файлами проекта
    project_dir = None
    for path in possible_paths:
        if os.path.exists(path):
            run_file = os.path.join(path, 'run_project.py')
            loader_file = os.path.join(path, 'data_loader.py')
            if os.path.exists(run_file) and os.path.exists(loader_file):
                project_dir = path
                break
    
    if not project_dir:
        print("ОШИБКА: Не найдена директория проекта!")
        print("Искал в следующих местах:")
        for path in possible_paths[:5]:
            print(f"  - {path}")
        print("\nУбедитесь, что вы находитесь в директории проекта или")
        print("что проект находится в одном из указанных выше путей.")
        input("\nНажмите Enter для выхода...")
        sys.exit(1)
    
    print(f"[OK] Найдена директория проекта: {project_dir}")
    print("Переход в директорию проекта...")
    os.chdir(project_dir)
    sys.path.insert(0, project_dir)
    
    print("Запуск проекта...\n")
    try:
        # Импортируем и запускаем
        from run_project import main
        main()
        print("\n[OK] Проект успешно выполнен!")
    except Exception as e:
        print(f"\n[ERROR] ОШИБКА при выполнении проекта: {e}")
        import traceback
        traceback.print_exc()
        input("\nНажмите Enter для выхода...")
        sys.exit(1)

if __name__ == '__main__':
    find_and_run()


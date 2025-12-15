# -*- coding: utf-8 -*-
"""Простой запуск проекта - работает из любой директории"""
import os
import sys

# Находим директорию проекта
def find_project():
    # Проверяем текущую директорию
    if os.path.isfile('run_project.py'):
        return os.getcwd()
    
    # Ищем в поддиректориях
    for root, dirs, files in os.walk('.'):
        if 'run_project.py' in files and 'data_loader.py' in files:
            return os.path.abspath(root)
    
    # Ищем от домашней директории
    home = os.path.expanduser('~')
    for root, dirs, files in os.walk(home):
        if 'run_project.py' in files and 'data_loader.py' in files:
            return root
        # Ограничиваем глубину поиска
        depth = root[len(home):].count(os.sep)
        if depth > 5:
            dirs[:] = []  # Не идем глубже
    
    return None

if __name__ == '__main__':
    project_dir = find_project()
    if project_dir:
        print(f"Найдена директория проекта: {project_dir}")
        os.chdir(project_dir)
        sys.path.insert(0, project_dir)
        exec(open('run_project.py', encoding='utf-8').read())
    else:
        print("Ошибка: Не найдена директория проекта!")
        print("Убедитесь, что файлы run_project.py и data_loader.py существуют.")
        input("Нажмите Enter для выхода...")






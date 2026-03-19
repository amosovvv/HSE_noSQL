#!/usr/bin/env python3

import random
import string
from datetime import datetime, timedelta
from db_client import (
    add_course, add_group, add_student, add_grade,
    clear_all, get_courses, get_groups
)

first_names = ['Иван', 'Петр', 'Сидор', 'Алексей', 'Дмитрий', 'Михаил', 'Андрей', 'Николай', 'Владимир', 'Сергей',
               'Анна', 'Мария', 'Елена', 'Ольга', 'Татьяна', 'Наталья', 'Ирина', 'Екатерина', 'Ксения', 'Дарья']
last_names = ['Иванов', 'Петров', 'Сидоров', 'Алексеев', 'Дмитриев', 'Михайлов', 'Андреев', 'Николаев', 'Владимиров', 'Сергеев',
              'Иванова', 'Петрова', 'Сидорова', 'Алексеева', 'Дмитриева', 'Михайлова', 'Андреева', 'Николаева', 'Владимирова', 'Сергеева']
domains = ['university.ru', 'student.ru', 'mail.ru', 'yandex.ru']

def random_date(start, end):
    """Генерирует случайную дату между start и end."""
    delta = end - start
    random_days = random.randrange(delta.days)
    return start + timedelta(days=random_days)

def generate_email(first, last):
    """Генерирует email на основе имени и фамилии."""
    return f"{first.lower()}.{last.lower()}@{random.choice(domains)}"

def main():
    print("=== Генератор тестовых данных для университета ===\n")
    
    try:
        num_courses = int(input("Количество курсов: "))
        num_groups = int(input("Количество групп: "))
        num_students_per_group = int(input("Количество студентов в каждой группе: "))
    except ValueError:
        print("Ошибка: введите целые числа.")
        return
    
    answer = input("Очистить базу данных перед заполнением? (y/n): ").lower()
    if answer == 'y':
        print("Очистка...")
        clear_all()
        print("Очистка завершена.")
    
    print(f"\nСоздаём {num_courses} курсов...")
    course_ids = []
    for i in range(1, num_courses + 1):
        course_data = {
            'name': f"Курс {i}",
            'credits': random.randint(1, 6),
            'teacher': f"Преподаватель {i}"
        }
        cid = add_course(course_data)
        course_ids.append(str(cid))
        if i % 10 == 0:
            print(f"  Создано {i} курсов")
    print(f"Создано {num_courses} курсов.")
    
    print(f"\nСоздаём {num_groups} групп...")
    group_ids = []
    for i in range(1, num_groups + 1):
        group_data = {
            'name': f"Группа {i:03d}",
            'faculty': random.choice(['ФИВТ', 'ФРТК', 'ФУПМ', 'ФАКИ', 'ФБМФ'])
        }
        gid = add_group(group_data)
        group_ids.append(str(gid))
    print(f"Создано {num_groups} групп.")
    
    total_students = num_groups * num_students_per_group
    print(f"\nСоздаём {total_students} студентов (по {num_students_per_group} в группе)...")
    
    start_date = datetime.now() - timedelta(days=365*3)  # 3 года назад
    end_date = datetime.now()
    
    student_counter = 0
    for gid in group_ids:
        for s in range(1, num_students_per_group + 1):
            first = random.choice(first_names)
            last = random.choice(last_names)
            email = generate_email(first, last)
            student_data = {
                'first_name': first,
                'last_name': last,
                'birth_date': random_date(datetime(1990, 1, 1), datetime(2005, 1, 1)),
                'email': email,
                'group_id': gid,
                'grades': []
            }
            sid = add_student(student_data)
            
            num_grades = random.randint(3, min(10, num_courses))
            selected_courses = random.sample(course_ids, num_grades)
            for cid in selected_courses:
                grade = random.randint(60, 100)
                date = random_date(start_date, end_date)
                add_grade(sid, cid, grade, date)
            
            student_counter += 1
            if student_counter % 100 == 0:
                print(f"  Создано {student_counter} студентов...")
    
    print(f"\nГенерация завершена! Создано:")
    print(f"  Курсов: {num_courses}")
    print(f"  Групп: {num_groups}")
    print(f"  Студентов: {total_students}")
    print(f"  Оценок: примерно {total_students * 5} (случайно)")

if __name__ == "__main__":
    main()

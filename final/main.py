#!/usr/bin/env python3

import sys
from bson.objectid import ObjectId
from db_client import (
    add_student, get_student, get_all_students, add_grade,
    add_group, get_groups, add_course, get_courses
)

def print_student(student):
    if not student:
        print("Студент не найден")
        return
    print(f"ID: {student['_id']}")
    print(f"Имя: {student['first_name']} {student['last_name']}")
    print(f"Email: {student.get('email', '')}")
    print(f"Группа: {student.get('group_id', '')}")
    print("Оценки:")
    for g in student.get('grades', []):
        print(f"  Курс {g['course_id']}: {g['grade']} ({g.get('date', '')})")

def main():
    while True:
        print("\n--- Меню ---")
        print("1. Добавить студента")
        print("2. Найти студента по ID")
        print("3. Показать всех студентов")
        print("4. Добавить оценку студенту")
        print("5. Добавить группу")
        print("6. Добавить курс")
        print("7. Показать все группы")
        print("8. Показать все курсы")
        print("0. Выйти")
        choice = input("Выберите действие: ")

        if choice == '1':
            first = input("Имя: ")
            last = input("Фамилия: ")
            email = input("Email: ")
            group_id = input("ID группы (оставьте пустым): ")
            student_data = {
                'first_name': first,
                'last_name': last,
                'email': email,
                'grades': []
            }
            if group_id:
                student_data['group_id'] = group_id
            student_id = add_student(student_data)
            print(f"Студент добавлен с ID: {student_id}")

        elif choice == '2':
            sid = input("Введите ID студента: ")
            student = get_student(sid)
            print_student(student)

        elif choice == '3':
            students = get_all_students()
            print(f"Найдено студентов: {len(students)}")
            for s in students:
                print_student(s)
                print("-" * 20)

        elif choice == '4':
            sid = input("ID студента: ")
            cid = input("ID курса: ")
            try:
                grade = int(input("Оценка: "))
            except:
                print("Оценка должна быть числом")
                continue
            if add_grade(sid, cid, grade):
                print("Оценка добавлена")
            else:
                print("Не удалось добавить оценку (возможно, студент не найден)")

        elif choice == '5':
            name = input("Название группы: ")
            faculty = input("Факультет: ")
            group_data = {'name': name, 'faculty': faculty}
            gid = add_group(group_data)
            print(f"Группа добавлена с ID: {gid}")

        elif choice == '6':
            name = input("Название курса: ")
            try:
                credits = int(input("Количество кредитов: "))
            except:
                print("Кредиты должны быть числом")
                continue
            teacher = input("Преподаватель: ")
            course_data = {'name': name, 'credits': credits, 'teacher': teacher}
            cid = add_course(course_data)
            print(f"Курс добавлен с ID: {cid}")

        elif choice == '7':
            groups = get_groups()
            print("Группы:")
            for g in groups:
                print(f"{g['_id']}: {g['name']} ({g['faculty']})")

        elif choice == '8':
            courses = get_courses()
            print("Курсы:")
            for c in courses:
                print(f"{c['_id']}: {c['name']} (кредиты: {c['credits']}, преподаватель: {c['teacher']})")

        elif choice == '0':
            print("Выход.")
            break
        else:
            print("Неверный ввод")

if __name__ == "__main__":
    main()
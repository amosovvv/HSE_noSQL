from pymongo import MongoClient
from config import SHARDS, DB_NAME, MASTER_SHARD
import hashlib

def get_shard_id(student_id: str) -> int:
    """
    Определяет номер шарда для студента по его ID.
    Используем хэш-функцию для равномерного распределения.
    """
    hash_val = int(hashlib.md5(student_id.encode()).hexdigest(), 16)
    return hash_val % len(__import__('config').SHARDS)

def _get_client(shard_index):
    shard = SHARDS[shard_index]
    return MongoClient(host=shard['host'], port=shard['port'])

def _get_db(shard_index):
    return _get_client(shard_index)[DB_NAME]

def add_student(student_data):
    student_id = student_data.get('_id')
    if not student_id:
        from bson.objectid import ObjectId
        student_id = str(ObjectId())
        student_data['_id'] = student_id
    shard = get_shard_id(student_id)
    db = _get_db(shard)
    collection = db['students']
    collection.insert_one(student_data)
    print(f"Студент добавлен на шард {shard} с ID {student_id}")
    return student_id

def get_student(student_id):
    shard = get_shard_id(student_id)
    db = _get_db(shard)
    student = db['students'].find_one({'_id': student_id})
    return student

def get_all_students():
    students = []
    for i in range(len(SHARDS)):
        db = _get_db(i)
        cursor = db['students'].find({})
        for doc in cursor:
            students.append(doc)
    return students

def add_grade(student_id, course_id, grade, date=None):
    """
    Добавляет оценку студенту. Оценка добавляется в массив grades документа студента.
    """
    from datetime import datetime
    if date is None:
        date = datetime.now()
    shard = get_shard_id(student_id)
    db = _get_db(shard)
    result = db['students'].update_one(
        {'_id': student_id},
        {'$push': {'grades': {'course_id': course_id, 'grade': grade, 'date': date}}}
    )
    return result.modified_count > 0

def add_group(group_data):
    db = _get_db(MASTER_SHARD)
    collection = db['groups']
    result = collection.insert_one(group_data)
    return result.inserted_id

def get_groups():
    db = _get_db(MASTER_SHARD)
    return list(db['groups'].find({}))

def get_group(group_id):
    db = _get_db(MASTER_SHARD)
    return db['groups'].find_one({'_id': group_id})

def add_course(course_data):
    db = _get_db(MASTER_SHARD)
    collection = db['courses']
    result = collection.insert_one(course_data)
    return result.inserted_id

def get_courses():
    db = _get_db(MASTER_SHARD)
    return list(db['courses'].find({}))

def get_course(course_id):
    db = _get_db(MASTER_SHARD)
    return db['courses'].find_one({'_id': course_id})

def delete_all_students():
    """Удаляет всех студентов со всех шардов."""
    for i in range(len(SHARDS)):
        db = _get_db(i)
        result = db['students'].delete_many({})
        print(f"Шард {i}: удалено {result.deleted_count} студентов")

def delete_all_groups():
    """Удаляет все группы с мастер-шарда."""
    db = _get_db(MASTER_SHARD)
    result = db['groups'].delete_many({})
    print(f"Мастер-шард: удалено {result.deleted_count} групп")

def delete_all_courses():
    """Удаляет все курсы с мастер-шарда."""
    db = _get_db(MASTER_SHARD)
    result = db['courses'].delete_many({})
    print(f"Мастер-шард: удалено {result.deleted_count} курсов")

def clear_all():
    """Полная очистка всех коллекций на всех шардах."""
    delete_all_students()
    delete_all_groups()
    delete_all_courses()
#!/usr/bin/env python3

import time
import random
import statistics
import matplotlib.pyplot as plt
import numpy as np
import importlib

import config
import shard_manager
import db_client

PRELOAD_COUNT = 1000      # количество студентов для предзагрузки
TEST_OPS = 2000           # количество операций в каждом тесте

def generate_student():
    """Генерирует случайного студента."""
    return {
        'first_name': random.choice(['Иван', 'Петр', 'Сидор']),
        'last_name': random.choice(['Иванов', 'Петров', 'Сидоров']),
        'email': f"{random.randint(1,100000)}@test.ru",
        'group_id': None,
        'grades': []
    }

def preload_students(n):
    """Создаёт n студентов и возвращает список их ID."""
    ids = []
    for i in range(n):
        student = generate_student()
        sid = db_client.add_student(student)
        ids.append(sid)
        if (i+1) % 100 == 0:
            print(f"  Предзагружено {i+1} студентов...")
    return ids

def test_write(n):
    """Тест только на вставку."""
    times = []
    for i in range(n):
        student = generate_student()
        start = time.perf_counter()
        db_client.add_student(student)
        end = time.perf_counter()
        times.append(end - start)
    return times

def test_read(n, student_ids):
    """Тест только на чтение случайных студентов."""
    times = []
    for i in range(n):
        sid = random.choice(student_ids)
        start = time.perf_counter()
        db_client.get_student(sid)
        end = time.perf_counter()
        times.append(end - start)
    return times

def test_mixed(n, student_ids):
    """Смешанный тест: 50% вставок, 50% чтений."""
    times = []
    for i in range(n):
        if random.random() < 0.5:
            student = generate_student()
            start = time.perf_counter()
            db_client.add_student(student)
            end = time.perf_counter()
        else:
            sid = random.choice(student_ids)
            start = time.perf_counter()
            db_client.get_student(sid)
            end = time.perf_counter()
        times.append(end - start)
    return times

def run_benchmark(label):
    """Запускает полный набор тестов и возвращает результаты."""
    print(f"\n=== Запуск тестов в режиме: {label} ===")
    db_client.clear_all()
    print(f"Предзагружаем {PRELOAD_COUNT} студентов...")
    student_ids = preload_students(PRELOAD_COUNT)
    print(f"Предзагружено {len(student_ids)} студентов.")

    print(f"Тест Write-heavy ({TEST_OPS} вставок)...")
    tw = test_write(TEST_OPS)
    print(f"Тест Read-heavy ({TEST_OPS} чтений)...")
    tr = test_read(TEST_OPS, student_ids)
    print(f"Тест Mixed ({TEST_OPS} операций)...")
    tm = test_mixed(TEST_OPS, student_ids)

    def stats(t, name):
        avg = statistics.mean(t) * 1000
        max_t = max(t) * 1000
        total = sum(t)
        rps = len(t) / total
        print(f"  {name}: avg={avg:.2f} мс, max={max_t:.2f} мс, RPS={rps:.1f}")
        return {'avg_ms': avg, 'max_ms': max_t, 'rps': rps}

    res = {
        'label': label,
        'write': stats(tw, 'Write'),
        'read': stats(tr, 'Read'),
        'mixed': stats(tm, 'Mixed')
    }
    return res

def plot_comparison(res_shard, res_noshard):
    """Строит сравнительные графики."""
    labels = ['Write', 'Read', 'Mixed']
    x = np.arange(len(labels))
    width = 0.35

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(14, 5))

    avg_shard = [res_shard['write']['avg_ms'], res_shard['read']['avg_ms'], res_shard['mixed']['avg_ms']]
    avg_noshard = [res_noshard['write']['avg_ms'], res_noshard['read']['avg_ms'], res_noshard['mixed']['avg_ms']]

    bars1 = ax1.bar(x - width/2, avg_shard, width, label='С шардингом', color='skyblue')
    bars2 = ax1.bar(x + width/2, avg_noshard, width, label='Без шардинга', color='lightcoral')
    ax1.set_xlabel('Тип нагрузки')
    ax1.set_ylabel('Среднее время (мс)')
    ax1.set_title('Сравнение среднего времени операции')
    ax1.set_xticks(x)
    ax1.set_xticklabels(labels)
    ax1.legend()
    ax1.bar_label(bars1, fmt='%.1f')
    ax1.bar_label(bars2, fmt='%.1f')

    rps_shard = [res_shard['write']['rps'], res_shard['read']['rps'], res_shard['mixed']['rps']]
    rps_noshard = [res_noshard['write']['rps'], res_noshard['read']['rps'], res_noshard['mixed']['rps']]

    bars3 = ax2.bar(x - width/2, rps_shard, width, label='С шардингом', color='skyblue')
    bars4 = ax2.bar(x + width/2, rps_noshard, width, label='Без шардинга', color='lightcoral')
    ax2.set_xlabel('Тип нагрузки')
    ax2.set_ylabel('Операций в секунду')
    ax2.set_title('Сравнение пропускной способности')
    ax2.set_xticks(x)
    ax2.set_xticklabels(labels)
    ax2.legend()
    ax2.bar_label(bars3, fmt='%.1f')
    ax2.bar_label(bars4, fmt='%.1f')

    plt.tight_layout()
    plt.savefig('sharding_comparison.png')
    plt.show()
    print("Графики сохранены в sharding_comparison.png")

def main():
    print("=== Сравнение производительности: шардинг vs нешардинг ===\n")

    # Режим с шардингом
    config.USE_SHARDING = True
    importlib.reload(config)
    importlib.reload(shard_manager)
    importlib.reload(db_client)
    results_shard = run_benchmark("С шардингом")

    # Режим без шардинга
    config.USE_SHARDING = False
    importlib.reload(config)
    importlib.reload(shard_manager)
    importlib.reload(db_client)
    results_noshard = run_benchmark("Без шардинга")

    plot_comparison(results_shard, results_noshard)

if __name__ == "__main__":
    main()
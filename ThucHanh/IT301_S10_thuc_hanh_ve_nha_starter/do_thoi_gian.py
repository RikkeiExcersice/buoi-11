"""Đo thời gian thực thi của move_all_to_backup bằng timeit (Phần C, Session 10).

Chạy: python do_thoi_gian.py
"""
import timeit

from ai_phong_thi import move_all_to_backup
from phong_thi import ExamRoom


def make_room(n):
    room = ExamRoom(capacity=30, log_size=5)
    for i in range(n):
        room.waiting.append(f"HV{i:06d}")
    return room


def measure(n, repeats=3):
    times = []
    for _ in range(repeats):
        room = make_room(n)
        t = timeit.timeit(lambda: move_all_to_backup(room), number=1)
        times.append(t * 1000)  # đổi sang ms
    return min(times)


def main():
    sizes = [25_000, 50_000, 100_000]
    print(f"{'n':>10} | {'Thời gian (ms)':>15} | {'Tỉ lệ':>8}")
    print("-" * 40)
    prev = None
    for n in sizes:
        ms = measure(n)
        ratio = f"{ms / prev:.2f}x" if prev is not None and prev > 0 else "-"
        print(f"{n:>10,} | {ms:>15.2f} | {ratio:>8}")
        prev = ms


if __name__ == "__main__":
    main()

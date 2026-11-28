import atexit
import math
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path
import plotext as plt

from terminal import (
    BG,
    FG,
    NEON_GREEN,
    paint,
    dim,
    NEON_RED,
    show_cursor,
    hide_cursor,
    center_plain,
    put,
)

from stats import average, peak, smooth_data

PROGRAMS = ("busy_loop", "delayed_loop")

CLK_TCK = os.sysconf("SC_CLK_TCK")
DURATION = float(sys.argv[1]) if len(sys.argv) > 1 else 10.0

INTERVAL = 0.2
FRAME_DT = 0.05
BUILD = Path(__file__).resolve().parent.parent / "build"

COLORS = {"busy_loop": NEON_RED, "delayed_loop": NEON_GREEN}

SUMMARY_ROWS = 6

RING_POINTS = 12
RING_TRAIL = 7
RING_RY = 3
RING_RX = RING_RY * 2
RING_H = 2 * RING_RY + 1
RING_W = 2 * RING_RX + 1
MSG_W = 44

RING = [
    (
        round(
            RING_RY + RING_RY * math.sin(2 * math.pi * k / RING_POINTS - math.pi / 2)
        ),
        round(
            RING_RX + RING_RX * math.cos(2 * math.pi * k / RING_POINTS - math.pi / 2)
        ),
    )
    for k in range(RING_POINTS)
]

_last_size = None


def reset_screen():
    global _last_size
    _last_size = None


def get_spinner_layout():
    global _last_size

    cols, rows = shutil.get_terminal_size()

    if (cols, rows) != _last_size:
        sys.stdout.write("\033[2J")
        _last_size = (cols, rows)

    block_h = RING_H + 1 + 3

    return (
        max(1, (rows - block_h) // 2 + 1),
        max(1, (cols - RING_W) // 2 + 1),
        max(1, (cols - MSG_W) // 2 + 1),
    )


def draw_ring(frame, top, left, color):
    head = frame % RING_POINTS
    cells = {}

    for k, (r, c) in enumerate(RING):
        age = (head - k) % RING_POINTS

        if age < RING_TRAIL:
            cells[(r, c)] = paint(
                "●", dim(color, 1 - 0.85 * age / RING_TRAIL), bold=age == 0
            )
            continue

        cells[(r, c)] = paint("·", dim(color, 0.25))

    for r in range(RING_H):
        line = "".join(cells.get((r, c), " ") for c in range(RING_W))
        put(top + r, left, line)


def draw_progress_bar(elapsed, left, top, color):
    bar_w = 30
    frac = min(elapsed / DURATION, 1.0)
    filled = int(frac * bar_w)

    tail = f" {elapsed:4.1f}s / {DURATION:.0f}s"
    plain_len = bar_w + len(tail)
    pad = (MSG_W - plain_len) // 2

    bar = paint("█" * filled, color) + paint("░" * (bar_w - filled), dim(color, 0.3))

    put(
        top,
        left,
        " " * pad + bar + paint(tail, FG) + " " * (MSG_W - pad - plain_len),
    )


def draw_status(name, cpu, idx, total, left, top, color):
    title = f"Running {name}  [{idx}/{total}]"

    put(top, left, paint(center_plain(title, MSG_W), color, bold=True))
    put(
        top + 2,
        left,
        paint(center_plain(f"CPU now: {cpu:6.1f}%", MSG_W), FG, bold=True),
    )


def draw_spinner(frame, name, color, elapsed, cpu, idx, total):
    top, ring_left, msg_left = get_spinner_layout()

    draw_ring(frame, top, ring_left, color)

    base = top + RING_H + 1

    draw_status(name, cpu, idx, total, msg_left, base, color)
    draw_progress_bar(elapsed, msg_left, base + 1, color)

    sys.stdout.flush()


def cpu_seconds(pid: int) -> float:
    with open(f"/proc/{pid}/stat") as f:
        fields = f.read().rsplit(")", 1)[1].split()
    return (int(fields[11]) + int(fields[12])) / CLK_TCK


def draw_frames(frame, exe_name, color, start, usage, idx, total):
    tick_end = time.perf_counter() + INTERVAL

    while time.perf_counter() < tick_end:
        now = time.perf_counter()

        draw_spinner(
            frame,
            exe_name,
            color,
            now - start,
            usage[-1] if usage else 0.0,
            idx,
            total,
        )

        frame += 1
        time.sleep(FRAME_DT)

    return frame


def collect_metrics(proc, start, prev_t, prev_cpu, times, usage):
    now = time.perf_counter()

    try:
        cpu = cpu_seconds(proc.pid)
    except FileNotFoundError:
        return None

    usage.append((cpu - prev_cpu) / (now - prev_t) * 100)
    times.append(now - start)

    return now, cpu


def run(exe: Path, idx: int, total: int):
    proc = subprocess.Popen([str(exe)], stdout=subprocess.DEVNULL)
    color = COLORS[exe.name]

    times, usage = [], []
    start = prev_t = time.perf_counter()
    prev_cpu = cpu_seconds(proc.pid)
    frame = 0

    reset_screen()

    try:
        while time.perf_counter() - start < DURATION:
            frame = draw_frames(frame, exe.name, color, start, usage, idx, total)

            metrics = collect_metrics(proc, start, prev_t, prev_cpu, times, usage)

            if metrics is None:
                break

            prev_t, prev_cpu = metrics

    finally:
        proc.kill()
        proc.wait()

    return times, usage


def get_results():
    results = {}

    hide_cursor()
    try:
        for i, name in enumerate(PROGRAMS, start=1):
            results[name] = run(BUILD / name, i, len(PROGRAMS))
    finally:
        show_cursor()

    return results


def setup_layout():
    global cols, rows

    cols, rows = shutil.get_terminal_size()

    os.system("clear")
    plt.clf()
    plt.subplots(1, 2)
    plt.plot_size(cols, max(12, rows - SUMMARY_ROWS - 1))


def plot_cpu_usage(results, colors):
    plt.subplot(1, 1)
    plt.canvas_color(BG)
    plt.axes_color(BG)
    plt.ticks_color(FG)

    for name, (t, u) in results.items():
        t_s, u_s = smooth_data(t, u, window=5)
        plt.plot(t_s, u_s, label=name, marker="braille", color=colors[name])

    plt.title("CPU OVER TIME")
    plt.xlabel("Elapsed time (s)")
    plt.ylabel("CPU usage (%)")
    plt.ylim(0, 110)
    plt.grid(True, True)


def plot_cpu_average(names, avgs, colors):
    plt.subplot(1, 2)
    plt.canvas_color(BG)
    plt.axes_color(BG)
    plt.ticks_color(FG)

    for i, name in enumerate(names):
        plt.bar([i], [avgs[name]], color=colors[name], label=name)

    plt.xticks(list(range(len(names))), names)
    plt.xlim(-0.6, len(names) - 0.4)
    plt.title("AVERAGE CPU (%)")
    plt.ylim(0, 110)
    plt.grid(False, True)


def print_summary(names, avgs, peaks):
    line = "═" * cols
    print(paint(line, (0, 229, 255), bold=True))

    for n in names:
        c = COLORS[n]
        print(
            f"  {paint('▶ ' + n.ljust(13), c, bold=True)}"
            f"avg {paint(f'{avgs[n]:6.2f}%', c, bold=True)}   "
            f"peak {paint(f'{peaks[n]:6.2f}%', c, bold=True)}"
        )

    print(paint(line, (0, 229, 255), bold=True))


def show_plots():
    plt.show()


def main():
    atexit.register(show_cursor)
    hide_cursor()

    results = get_results()
    names = list(results)

    avgs = {n: average(u) for n, (_, u) in results.items()}
    peaks = {n: peak(u) for n, (_, u) in results.items()}

    setup_layout()
    plot_cpu_usage(results, COLORS)
    plot_cpu_average(names, avgs, COLORS)
    show_plots()
    print_summary(names, avgs, peaks)


if __name__ == "__main__":
    main()

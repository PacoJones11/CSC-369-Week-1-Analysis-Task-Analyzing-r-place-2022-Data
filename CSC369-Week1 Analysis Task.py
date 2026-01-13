import gzip
import sys
import time
from datetime import datetime
import os


def parse_hour(arg: str):
    return datetime.strptime(arg, "%Y-%m-%d %H")


def parse_timestamp(ts_field: str):
    ts_field = ts_field.strip()
    if ts_field.endswith(" UTC"):
        ts_field = ts_field[:-4]

    ts_no_frac = ts_field.split(".", 1)[0]
    return datetime.strptime(ts_no_frac, "%Y-%m-%d %H:%M:%S")


def main():
    print("Script started")
    if len(sys.argv) != 3:
        print('Usage: python CSC369-Week1 Analysis Task.py "YYYY-MM-DD HH" "YYYY-MM-DD HH"')
        return 1

    try:
        start = parse_hour(sys.argv[1])
        end = parse_hour(sys.argv[2])
    except ValueError:
        print('Error: arguments must be in format "YYYY-MM-DD HH" (e.g., "2022-04-01 12").')
        return 1

    if end <= start:
        print("Error: end hour must be after start hour.")
        return 1


    path = "2022_place_canvas_history.csv.gzip"

    color_counts: dict[str, int] = {}
    pixel_counts: dict[tuple[str, str], int] = {}

    t0 = time.perf_counter_ns()

    try:
        with gzip.open(path, "rt", encoding="utf-8", errors="ignore", newline="") as f:
            header_line = f.readline()
            if not header_line:
                print("Error: file appears empty.")
                return 1

            header = [h.strip() for h in header_line.strip().split(",")]

            try:
                ts_i = header.index("timestamp")
                color_i = header.index("pixel_color")
                coord_i = header.index("coordinate")
            except ValueError:
                print("Error: expected columns timestamp, pixel_color, coordinate not found.")
                print("Header seen:", header)
                return 1

            for line in f:
                line = line.strip()
                if not line:
                    continue

                parts = line.split(",", 3)
                if len(parts) != 4:
                    continue

                ts_field = parts[ts_i]
                color = parts[color_i]

                coord_field = parts[coord_i].strip().strip('"')

                try:
                    ts = parse_timestamp(ts_field)
                except ValueError:
                    continue

                if not (start <= ts < end):
                    continue

                if "," not in coord_field:
                    continue
                x, y = coord_field.split(",", 1)
                pixel = (x, y)

                color_counts[color] = color_counts.get(color, 0) + 1
                pixel_counts[pixel] = pixel_counts.get(pixel, 0) + 1



    except FileNotFoundError:
        print(f"Error: file not found: {path}")
        return 1

    elapsed_ms = (time.perf_counter_ns() - t0) / 1000000

    if not color_counts or not pixel_counts:
        print("No placements found in the given timeframe.")
        print(f"Execution time: {elapsed_ms:.2f} ms")
        return 0

    most_color = max(color_counts, key=color_counts.get)
    most_pixel = max(pixel_counts, key=pixel_counts.get)

    print("Most placed color:", most_color)
    print("Most placed pixel location:", most_pixel)
    print(f"Execution time: {elapsed_ms:.2f} ms")

    print("Finished scanning file")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

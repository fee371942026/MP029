import random
import csv
import datetime as dt

all_bay_ids = ['B01', 'B02', 'B03', 'B04', 'B05']
def generate_csv(
    filename : str,
    seed: int = 2026,
    days: int = 7,
    events_per_bay : int = 8):
    random.seed(seed)

    active_bays = [bay for bay in all_bay_ids if bay != 'B03']
    start_dt = dt.datetime(2026, 11, 1, 0, 0, 0)
    end_dt : dt.datetime = start_dt + dt.timedelta(days=days)
    dt_format = '%Y-%m-%d %H:%M'

    rows = []

    for bay in active_bays:
        mark_dt = start_dt
        for event in range(events_per_bay):
            ar_gap = random.randint(5,90)
            arrival_dt = mark_dt + dt.timedelta(minutes=ar_gap)
            if arrival_dt >= end_dt:
                break
            stay_min = random.randint(15,240)
            dep_dt = arrival_dt + dt.timedelta(minutes=stay_min)
            if dep_dt > (end_dt + dt.timedelta(minutes=60)):
                dep_dt = end_dt + dt.timedelta(minutes=60)

            rows.append({
                'bay ID': bay,
                'time': arrival_dt.strftime(dt_format),
                'occupancy': 1
            })
            rows.append({
                'bay ID': bay,
                'time': dep_dt.strftime(dt_format),
                'occupancy': 0
            })
            mark_dt = dep_dt
    rows.sort(key=lambda x: x['time'])

    with open(f'{filename}.csv', 'w', newline='') as csvfile:
        fieldnames = ['bay ID', 'time', 'occupancy']
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    generate_csv('events',2026,7,50)
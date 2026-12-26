import datetime as dt
import csv
import matplotlib.pyplot as plt
from pathlib import Path
from csv_generator import all_bay_ids

dt_format = '%Y-%m-%d %H:%M'
seed=2026

# Detection of impossible events and seperation
def detect_imp(filecsv: 'str'):
    valid_events = []
    invalid_events = []
    with open(filecsv, newline='') as csvfile:
        reader = csv.DictReader(csvfile)
        if reader.fieldnames != ['bay ID', 'time', 'occupancy']:
            raise ValueError(f'Invalid headers {reader.fieldnames}, match header to {['bay ID', 'time', 'occupancy']}')

        for row_no, row in enumerate(reader, start=2):
            bay_id =  (row.get('bay ID','')).strip()
            time_str = (row.get('time','')).strip()
            occupancy = (str(row.get('occupancy',''))).strip()

            if not bay_id or not time_str or not occupancy:
                invalid_events.append(f'Missing data for row {row_no}')
                continue
            try:
                time_dt = dt.datetime.strptime(time_str, dt_format)
            except ValueError:
                invalid_events.append(f'Invalid date/time format for row {row_no}')
                continue
            if occupancy not in ['1', '0']:
                invalid_events.append(f'Invalid occupancy for row {row_no}, input is either 0 or 1')
                continue

            valid_events.append({'bay ID': bay_id, 'time': time_dt, 'occupancy': occupancy})

    events_by_bay = {}
    for event in valid_events:
        bay = event['bay ID']
        if bay not in events_by_bay:
            events_by_bay[bay] = []
        events_by_bay[bay].append(event)

    repeat_event = []
    for bay, events in events_by_bay.items():
        events.sort(key=lambda event: event['time'])
        previous_occupancy = ''
        for event in events:
            if event['occupancy'] == previous_occupancy and previous_occupancy != '':
                repeat_event.append(f'{bay} has repeated occupancy at {event['time']}')
            previous_occupancy = event['occupancy']

    return valid_events, invalid_events, repeat_event, events_by_bay

#Grouping events by bays, identifying full stays and unpaired events with stay analysis
def analyse_stays(events_by_bay):
    stays = []
    unpaired_arrivals = []
    unpaired_departures = []
    event_dates= set()

    for bay, events in events_by_bay.items():
        events.sort(key=lambda event: event['time'])
        arrival_time = None

        for event in events:
            event_dates.add(event['time'].date())
            t = event['time']
            occupancy = event['occupancy']
            if occupancy == '1':
                if arrival_time is not None:
                    unpaired_arrivals.append((bay, arrival_time))
                arrival_time = t
            elif occupancy == '0':
                if arrival_time is None:
                    unpaired_departures.append((bay, t))
                else:
                    stay_duration = (t - arrival_time).total_seconds() / 3600
                    stays.append({
                        'bay ID': bay,
                        'arrival_time': arrival_time,
                        'departure_time': t,
                        'stay_duration_hrs': stay_duration,
                    })
                    arrival_time = None
        if arrival_time is not None:
            unpaired_arrivals.append((bay, arrival_time))

    return stays, unpaired_arrivals, unpaired_departures, event_dates

# Summarising stays by bay with total, average and longest stay durations
def summarise_stays(stays):
    durations_by_bay = {}
    for stay in stays:
        bay = stay['bay ID']
        duration = stay['stay_duration_hrs']
        durations_by_bay.setdefault(bay, []).append(duration)

    summary = {}
    for bay, durations in durations_by_bay.items():
        summary[bay] = {
            'full_stays' : len(durations),
            'total_duration' : sum(durations),
            'average_stay' : sum(durations) / len(durations),
            'longest_stay' : max(durations),
        }

    return summary

# Calculating hourly occupancy percentages and identifying the busiest hour throughout the period
def hourly_occupancy(stays, event_dates):
    if not event_dates:
        print('No valid event dates')
        return {}, {}, None

    occupied_by_hour = {hour: 0 for hour in range(24)}
    for stay in stays:
        cursor = stay['arrival_time']
        end = stay['departure_time']

        while cursor < end:
            next_hour = cursor.replace(minute=0, second=0, microsecond=0) + dt.timedelta(hours=1)
            segment_end = min(next_hour, end)
            occupied_by_hour[cursor.hour] += (segment_end - cursor).total_seconds()
            cursor = segment_end

    busiest_hour = max(occupied_by_hour, key=lambda hour: occupied_by_hour[hour])

    days = (max(event_dates) - min(event_dates)).days + 1
    max_seconds = days * 3600 * len(all_bay_ids)

    pctg_hourly_occ = {hour : (actual_seconds/max_seconds)*100 for hour, actual_seconds in occupied_by_hour.items()}

    return occupied_by_hour, pctg_hourly_occ, busiest_hour

# Graphing the hourly occupancy percentages
def graph_occupancy(pctg_hourly_occ):
    if not pctg_hourly_occ:
        print('No occupancy data to plot')
        return

    hours = list(range(24))
    percentages = [pctg_hourly_occ.get(hour, 0) for hour in hours]

    plt.figure(figsize=(11, 5))
    plt.bar(hours, percentages, width=0.7)

    plt.xlabel('Hour of day')
    plt.xticks(range(0, 24, 2), [f'{h:02d}:00' for h in range(0, 24, 2)])

    plt.ylabel('Occupancy (%)')
    plt.yticks(range(0, 101, 20))
    plt.ylim(0, 100)

    plt.grid(axis='y', linestyle='--', alpha=0.5)
    plt.gca().set_axisbelow(True)
    plt.title('Average Occupancy (%) by hour of day')

    plt.tight_layout()
    plt.savefig('hourly occupancy.png', dpi=150)
    plt.show()
    plt.close()

#Calling defined functions and printing results to python terminal
def main(csv_path='events.csv'):
    path = Path(csv_path)
    if not path.is_file():
        print(f"Error: CSV file not found at {path}")
    else:
        valid_events, invalid_events, repeat_event, events_by_bay = detect_imp(csv_path)
        stays, unpaired_arrivals, unpaired_departures, event_dates = analyse_stays(events_by_bay)
        summary = summarise_stays(stays)
        occupied_by_hour, pctg_hourly_occ, busiest_hour = hourly_occupancy(stays, event_dates)
        unused_bays = set(all_bay_ids) - set(events_by_bay.keys())
        if not summary:
            print('No stay data available')
        else:
            print('\nSUMMARY PER BAY')
            print('-' * 65)
            print(f'{"Bay":<10} {"Stays":<10} {"Total (hrs)":<15} {"Average (hrs)":<15} {"Longest (hrs)":<15}')

            for bay, stats in summary.items():
                print(
                    f'{bay:<10} {stats["full_stays"]:<10} '
                    f'{stats["total_duration"]:<15.2f} '
                    f'{stats["average_stay"]:<15.2f} '
                    f'{stats["longest_stay"]:<15.2f}'
                )

        print(
            f'\n\nValid events: {len(valid_events)} '
            f'\nInvalid events: {len(invalid_events)}'
            f'\nRepeat events: {len(repeat_event)}'
            f'\n\nStays: {len(stays)}'
            f'\nUnpaired arrivals: {len(unpaired_arrivals)}'
            f'\nUnpaired departures: {len(unpaired_departures)}'
        )

        if unused_bays:
            print(f'Unused bays: {unused_bays}')
        else:
            print('All bays used')

        if busiest_hour is None:
            print('Hourly occupancy analysis unavailable.')
        else:
            print(
                f'\n\nBusiest hour: {busiest_hour:02d}:00-{(busiest_hour + 1) % 24:02d}:00'
                f'\nOccupancy during busiest hour: {pctg_hourly_occ[busiest_hour]:.2f}%'
            )

        if pctg_hourly_occ:
            graph_occupancy(pctg_hourly_occ)

if __name__ == '__main__':
    main('events.csv')
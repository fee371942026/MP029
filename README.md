**MP029**

The project aims to provide a detailed analysis for parking events. It takes a raw csv of parking events and provides summarised data from them.


**Features**

A csv generator. Generates a pseudo-random table of parking events as per the seed, events, days and file name arguments provided. The defaults can be changed freely.
Various validations such as csv file existence; valid and invalid events; impossible sequences; repeat events and unpaired stays.
A summarised table of provided events per bay and a bar graph with average occupancies.

**Requirements**

python version 3.14 (not tested for other versions, may crash)
matplotlib.pyplot from external library matplotlib for graphing functionality

**Files**

csv_generator.py - generates events.csv with seed:2026, 7 days, 50 stays(100 events per bay) and filename: events by default unless different arguments are passed
main.py - handles the main analysis of the files
events.csv - generated with csv_generator.py
hourly occupancy.png - plotted graph of average occupancy(%) against hour of day from running main.py with events.csv


**How to Run**

Run main.py
If error 'CSV file not found at events.csv', run csv_generator.py to get events.csv

Check the terminal for errors and correct as per the error message


**Input format**

Expected csv headers are: bay ID, time and occupancy
occupancy format is either 1 for occupied or 0 for free
date-time format is Y-M-d H:M eg. 2026-11-24 18:16
Sample table:
bay ID,time,occupancy
B01,2026-11-01 00:20,1
B02,2026-11-01 00:20,1
B04,2026-11-01 00:33,1
B05,2026-11-01 01:08,1


**Output example**

SUMMARY PER BAY

-----------------------------------------------------------------
Bay        Stays      Total (hrs)     Average (hrs)   Longest (hrs)  
B01        50         119.47          2.39            3.98           
B02        50         109.12          2.18            4.00           
B04        50         103.43          2.07            3.98           
B05        50         109.57          2.19            3.93           


Valid events: 400 
Invalid events: 0
Repeat events: 0

Stays: 200
Unpaired arrivals: 0
Unpaired departures: 0
Unused bays: {'B03'}


Busiest hour: 07:00-08:00
Occupancy during busiest hour: 62.52%

hourly occupancy.png is also generated with plotted bars

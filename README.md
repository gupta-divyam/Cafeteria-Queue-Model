# Cafeteria Queue Simulator

Compare waiting times and congestion as you change the number of serving counters.

## Features

- Set the average arrivals per minute, service rate per counter, arrival period and random seed.
- Watch one shared line or separate lines. Customers choose the shortest line, counting the person being served, and stay there.
- Compare average wait, longest wait and peak number waiting across all counters. Save the results as CSV.

## Run

With Python 3 and Tkinter installed, run `python3 main.py` from this folder.

Choose settings and click **Compare**. Select a result to play it. Blue dots show up to 25 waiting customers per line. Green dots show customers in service.

Every result uses the same randomly generated arrivals and service times, both based on exponential distributions. Service continues after arrivals stop until everyone finishes. Waiting time excludes service.

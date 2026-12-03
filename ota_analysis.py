#!/usr/bin/env python3
import csv
from collections import defaultdict
from datetime import datetime
import matplotlib.pyplot as plt

def parse_dt(s):
    if not s or s.strip() == '':
        return None
    return datetime.strptime(s.strip(), '%Y-%m-%d %H:%M:%S')

def main(csv_path='ota_report_sample.csv'):
    data = defaultdict(list)
    with open(csv_path, newline='') as f:
        reader = csv.DictReader(f)
        for row in reader:
            timsi = row['TIMSI'].strip()
            cdt = parse_dt(row['CDT'])
            mdt = parse_dt(row.get('MDT', ''))
            status = (row.get('DLR_STATUS') or '').strip().upper()
            data[timsi].append((cdt, mdt, status))

    delivered = {}
    for timsi, rows in data.items():
        cdts = [r[0] for r in rows if r[0]]
        mdts = [r[1] for r in rows if r[1] is not None and r[2] == 'DELIVERED']
        if cdts and mdts:
            first_cdt = min(cdts)
            last_mdt = max(mdts)
            mins = (last_mdt - first_cdt).total_seconds() / 60.0
            delivered[timsi] = mins

    slots = {
        '0-5 min': 0,
        '5-10 min': 0,
        '10-15 min': 0,
        '15-60 min': 0,
        'over 60 min': 0,
    }
    order = list(slots.keys())
    for mins in delivered.values():
        if mins <= 5:
            slots['0-5 min'] += 1
        elif mins <= 10:
            slots['5-10 min'] += 1
        elif mins <= 15:
            slots['10-15 min'] += 1
        elif mins <= 60:
            slots['15-60 min'] += 1
        else:
            slots['over 60 min'] += 1

    total = sum(slots.values()) or 1
    print(f"{'Slot':<14} {'Count':>6} {'Pct':>7} {'Cumul%':>8}")
    print('-' * 40)
    cumul = 0
    for s in order:
        cnt = slots[s]
        pct = 100.0 * cnt / total
        cumul += pct
        print(f"{s:<14} {cnt:>6} {pct:>6.1f}% {cumul:>7.1f}%")

    plt.figure(figsize=(8, 5))
    pcts = [100.0 * slots[s] / total for s in order]
    bars = plt.bar(order, pcts, color='#2c7bb6')
    plt.ylabel('Percentage of delivered TIMSIs')
    plt.title('OTA Delivery Time slots')
    plt.xticks(rotation=15)
    for bar, p in zip(bars, pcts):
        plt.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.5,
                 f'{p:.1f}%', ha='center', va='bottom', fontsize=9)
    plt.tight_layout()
    plt.savefig('ota_slots.png', dpi=120)
    print('\nBar chart saved as ota_slots.png')

if __name__ == '__main__':
    main()

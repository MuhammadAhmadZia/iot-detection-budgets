# COMPILED_RESULTS_FOR_CLAUDE: compiled detectors on the Linux machine

Written by energy_compiled_v5.py. Every number comes from this run. Values are medians over the repeats, per flow. `net_uj` is CPU package energy minus idle power times run time, in microjoules. `ratio_to_one_detector` divides by the single attack detector of budget size in the same dataset and mode (based on net_uj_per_flow).

## Part 1. Integrity

| item | expected | found | status |
|---|---|---|---|
| Energy counters readable (RAPL) | yes | yes | OK |
| Models and schemes compiled, scores equal to LightGBM | 108 | 108 | OK |
| Repeats per measurement | 30 | 30 | OK |
| Measurements with negative net energy | 0 | 0 | OK |
| Largest score difference, compiled against LightGBM | - | 0.0e+00 | INFO |
| Idle package power (W): median, lowest, highest of 216 readings | - | 1.02, 0.78, 5.50 | INFO |

## Part 2. Machine

```json
{
  "date_utc": "2026-12-22 12:59 UTC",
  "cpu": "Intel(R) Core(TM) i5-8500 CPU @ 3.00GHz",
  "machine": "x86_64",
  "logical_cpus": 6,
  "kernel": "7.0.0-48-generic",
  "python": "3.14.4",
  "numpy": "2.5.5",
  "lightgbm": "4.7.0",
  "gcc": "15.2.0",
  "measurement": "rapl",
  "rapl_packages": 1,
  "pinned_core": 5,
  "governor": "powersave",
  "settings": {
    "repeats": 30,
    "window_s": 0.3,
    "idle_s": 2.0,
    "idle_every": 20,
    "seed": 2026,
    "warmup_s": 5.0,
    "cflags": "-O2 -fPIC -shared"
  },
  "quick_mode": false
}
```

## Part 3. Deployment schemes: compiled, flow by flow

| dataset | kind | models | split_nodes | mode | ns_per_flow | net_uj_per_flow | net_uj_q25 | net_uj_q75 | ratio_to_one_detector |
|---|---|---|---|---|---|---|---|---|---|
| CIC-IIoT-2025 | scheme: one attack detector (ceiling) | 1 | 7881 | compiled, flow by flow | 1429.89 | 20.64542 | 20.50129 | 20.89113 | 100.37 |
| CIC-IIoT-2025 | scheme: one attack detector (knee) | 1 | 55 | compiled, flow by flow | 13.19 | 0.20569 | 0.20464 | 0.20652 | 1.0 |
| CIC-IIoT-2025 | scheme: one multi-class model (knee) | 1 | 1152 | compiled, flow by flow | 115.07 | 1.82529 | 1.81096 | 1.84068 | 8.87 |
| CIC-IIoT-2025 | scheme: tactic bank (knee) | 4 | 438 | compiled, flow by flow | 35.32 | 0.58651 | 0.57789 | 0.58932 | 2.85 |
| CIC-IIoT-2025 | scheme: technique bank (ceiling) | 19 | 5024 | compiled, flow by flow | 2893.48 | 40.54976 | 40.18933 | 40.8555 | 197.14 |
| CIC-IIoT-2025 | scheme: technique bank (knee) | 19 | 689 | compiled, flow by flow | 72.91 | 1.20524 | 1.19254 | 1.21468 | 5.86 |
| CICIoMT2024 | scheme: one attack detector (ceiling) | 1 | 6411 | compiled, flow by flow | 1163.22 | 17.14122 | 17.00102 | 17.29666 | 231.36 |
| CICIoMT2024 | scheme: one attack detector (knee) | 1 | 6 | compiled, flow by flow | 4.68 | 0.07409 | 0.0732 | 0.07457 | 1.0 |
| CICIoMT2024 | scheme: one multi-class model (knee) | 1 | 604 | compiled, flow by flow | 45.55 | 0.76012 | 0.75756 | 0.7688 | 10.26 |
| CICIoMT2024 | scheme: tactic bank (knee) | 2 | 14 | compiled, flow by flow | 6.52 | 0.10541 | 0.10433 | 0.10614 | 1.42 |
| CICIoMT2024 | scheme: technique bank (ceiling) | 7 | 132 | compiled, flow by flow | 24.81 | 0.42145 | 0.41721 | 0.42466 | 5.69 |
| CICIoMT2024 | scheme: technique bank (knee) | 7 | 29 | compiled, flow by flow | 14.86 | 0.24442 | 0.2423 | 0.24674 | 3.3 |
| CICIoT2023 | scheme: one attack detector (ceiling) | 1 | 8455 | compiled, flow by flow | 1878.38 | 26.45591 | 26.23401 | 26.73641 | 4.62 |
| CICIoT2023 | scheme: one attack detector (knee) | 1 | 1011 | compiled, flow by flow | 386.07 | 5.72311 | 5.67939 | 5.77107 | 1.0 |
| CICIoT2023 | scheme: one multi-class model (knee) | 1 | 13911 | compiled, flow by flow | 24042.92 | 294.71005 | 290.15267 | 298.19286 | 51.49 |
| CICIoT2023 | scheme: tactic bank (knee) | 4 | 5433 | compiled, flow by flow | 1404.13 | 19.9436 | 19.81669 | 20.12895 | 3.48 |
| CICIoT2023 | scheme: technique bank (ceiling) | 19 | 20514 | compiled, flow by flow | 16020.73 | 198.87022 | 195.2918 | 201.20623 | 34.75 |
| CICIoT2023 | scheme: technique bank (knee) | 19 | 4012 | compiled, flow by flow | 769.0 | 11.18379 | 11.0674 | 11.24785 | 1.95 |

## Part 4. Deployment schemes: compiled, batch

| dataset | kind | models | split_nodes | mode | ns_per_flow | net_uj_per_flow | net_uj_q25 | net_uj_q75 | ratio_to_one_detector |
|---|---|---|---|---|---|---|---|---|---|
| CIC-IIoT-2025 | scheme: one attack detector (ceiling) | 1 | 7881 | compiled, batch | 1435.24 | 20.80066 | 20.66087 | 20.88291 | 101.5 |
| CIC-IIoT-2025 | scheme: one attack detector (knee) | 1 | 55 | compiled, batch | 13.14 | 0.20494 | 0.20314 | 0.20656 | 1.0 |
| CIC-IIoT-2025 | scheme: one multi-class model (knee) | 1 | 1152 | compiled, batch | 115.28 | 1.82166 | 1.79778 | 1.8395 | 8.89 |
| CIC-IIoT-2025 | scheme: tactic bank (knee) | 4 | 438 | compiled, batch | 56.47 | 0.90392 | 0.89832 | 0.90991 | 4.41 |
| CIC-IIoT-2025 | scheme: technique bank (ceiling) | 19 | 5024 | compiled, batch | 1547.64 | 23.29976 | 23.12273 | 23.48735 | 113.69 |
| CIC-IIoT-2025 | scheme: technique bank (knee) | 19 | 689 | compiled, batch | 166.74 | 2.70708 | 2.69869 | 2.74102 | 13.21 |
| CICIoMT2024 | scheme: one attack detector (ceiling) | 1 | 6411 | compiled, batch | 1164.29 | 17.19586 | 16.99431 | 17.32706 | 231.38 |
| CICIoMT2024 | scheme: one attack detector (knee) | 1 | 6 | compiled, batch | 4.64 | 0.07432 | 0.07354 | 0.07483 | 1.0 |
| CICIoMT2024 | scheme: one multi-class model (knee) | 1 | 604 | compiled, batch | 45.51 | 0.76136 | 0.75538 | 0.76385 | 10.24 |
| CICIoMT2024 | scheme: tactic bank (knee) | 2 | 14 | compiled, batch | 8.37 | 0.1354 | 0.13354 | 0.13775 | 1.82 |
| CICIoMT2024 | scheme: technique bank (ceiling) | 7 | 132 | compiled, batch | 45.89 | 0.74241 | 0.73986 | 0.74827 | 9.99 |
| CICIoMT2024 | scheme: technique bank (knee) | 7 | 29 | compiled, batch | 27.84 | 0.43554 | 0.43375 | 0.44069 | 5.86 |
| CICIoT2023 | scheme: one attack detector (ceiling) | 1 | 8455 | compiled, batch | 1876.02 | 26.40008 | 26.1727 | 26.60476 | 4.58 |
| CICIoT2023 | scheme: one attack detector (knee) | 1 | 1011 | compiled, batch | 386.94 | 5.76339 | 5.69972 | 5.78616 | 1.0 |
| CICIoT2023 | scheme: one multi-class model (knee) | 1 | 13911 | compiled, batch | 24089.48 | 294.80189 | 291.77287 | 297.2945 | 51.15 |
| CICIoT2023 | scheme: tactic bank (knee) | 4 | 5433 | compiled, batch | 1140.71 | 16.73503 | 16.56211 | 16.86746 | 2.9 |
| CICIoT2023 | scheme: technique bank (ceiling) | 19 | 20514 | compiled, batch | 5377.96 | 75.96879 | 75.40283 | 76.74638 | 13.18 |
| CICIoT2023 | scheme: technique bank (knee) | 19 | 4012 | compiled, batch | 706.03 | 10.64559 | 10.55485 | 10.6869 | 1.85 |

## Part 5. Deployment schemes: library, one flow per call

| dataset | kind | models | split_nodes | mode | ns_per_flow | net_uj_per_flow | net_uj_q25 | net_uj_q75 | ratio_to_one_detector |
|---|---|---|---|---|---|---|---|---|---|
| CIC-IIoT-2025 | scheme: one attack detector (ceiling) | 1 | 7881 | library, one flow per call | 53325.12 | 794.81177 | 787.50144 | 815.88051 | 1.3 |
| CIC-IIoT-2025 | scheme: one attack detector (knee) | 1 | 55 | library, one flow per call | 41587.67 | 612.05012 | 602.6889 | 626.99198 | 1.0 |
| CIC-IIoT-2025 | scheme: one multi-class model (knee) | 1 | 1152 | library, one flow per call | 45623.65 | 673.79155 | 663.47964 | 687.18023 | 1.1 |
| CIC-IIoT-2025 | scheme: tactic bank (knee) | 4 | 438 | library, one flow per call | 156976.24 | 2305.56728 | 2281.81144 | 2367.33133 | 3.77 |
| CIC-IIoT-2025 | scheme: technique bank (ceiling) | 19 | 5024 | library, one flow per call | 763768.68 | 11368.12637 | 11282.05137 | 11608.09604 | 18.57 |
| CIC-IIoT-2025 | scheme: technique bank (knee) | 19 | 689 | library, one flow per call | 724750.18 | 10864.81209 | 10672.89994 | 11011.27854 | 17.75 |
| CICIoMT2024 | scheme: one attack detector (ceiling) | 1 | 6411 | library, one flow per call | 51982.96 | 789.85481 | 781.30473 | 807.18904 | 1.29 |
| CICIoMT2024 | scheme: one attack detector (knee) | 1 | 6 | library, one flow per call | 41443.0 | 611.92929 | 600.92363 | 620.32763 | 1.0 |
| CICIoMT2024 | scheme: one multi-class model (knee) | 1 | 604 | library, one flow per call | 45270.41 | 668.2395 | 662.16168 | 681.01243 | 1.09 |
| CICIoMT2024 | scheme: tactic bank (knee) | 2 | 14 | library, one flow per call | 79841.39 | 1174.03185 | 1159.36689 | 1198.10097 | 1.92 |
| CICIoMT2024 | scheme: technique bank (ceiling) | 7 | 132 | library, one flow per call | 268593.27 | 4043.14046 | 3978.7927 | 4070.33921 | 6.61 |
| CICIoMT2024 | scheme: technique bank (knee) | 7 | 29 | library, one flow per call | 271038.07 | 4080.7699 | 4008.2342 | 4099.06394 | 6.67 |
| CICIoT2023 | scheme: one attack detector (ceiling) | 1 | 8455 | library, one flow per call | 53822.61 | 816.38885 | 805.44648 | 826.60433 | 1.18 |
| CICIoT2023 | scheme: one attack detector (knee) | 1 | 1011 | library, one flow per call | 46196.07 | 690.92936 | 684.34741 | 701.58977 | 1.0 |
| CICIoT2023 | scheme: one multi-class model (knee) | 1 | 13911 | library, one flow per call | 104554.88 | 1639.9819 | 1625.31354 | 1668.66265 | 2.37 |
| CICIoT2023 | scheme: tactic bank (knee) | 4 | 5433 | library, one flow per call | 170314.62 | 2573.79482 | 2508.19659 | 2602.72109 | 3.73 |
| CICIoT2023 | scheme: technique bank (ceiling) | 19 | 20514 | library, one flow per call | 793028.19 | 11990.67984 | 11694.3458 | 12214.48646 | 17.35 |
| CICIoT2023 | scheme: technique bank (knee) | 19 | 4012 | library, one flow per call | 740992.19 | 11007.82797 | 10914.17964 | 11190.53103 | 15.93 |

## Part 6. Attack-type models: compiled, batch

| dataset | technique | kind | split_nodes | ns_per_flow | net_uj_per_flow | net_uj_q25 | net_uj_q75 |
|---|---|---|---|---|---|---|---|
| CIC-IIoT-2025 | ICMP fragmentation flood | technique ceiling | 1 | 0.93 | 0.01459 | 0.0145 | 0.01476 |
| CIC-IIoT-2025 | UDP fragmentation flood | technique ceiling | 1 | 0.87 | 0.01357 | 0.01348 | 0.0137 |
| CIC-IIoT-2025 | RST-FIN flood | technique ceiling | 7 | 2.84 | 0.04611 | 0.04581 | 0.04665 |
| CIC-IIoT-2025 | SynonymousIP flood | technique ceiling | 12 | 0.76 | 0.01282 | 0.01276 | 0.01297 |
| CIC-IIoT-2025 | Port scan | technique ceiling | 12 | 5.28 | 0.07837 | 0.07785 | 0.07877 |
| CIC-IIoT-2025 | PSH-ACK flood | technique ceiling | 13 | 4.78 | 0.07685 | 0.07646 | 0.07736 |
| CIC-IIoT-2025 | SYN flood | technique ceiling | 13 | 5.25 | 0.07887 | 0.07846 | 0.07943 |
| CIC-IIoT-2025 | ACK fragmentation flood | technique ceiling | 13 | 5.16 | 0.07968 | 0.07901 | 0.08062 |
| CIC-IIoT-2025 | TCP flood | technique ceiling | 16 | 0.7 | 0.01184 | 0.01178 | 0.01194 |
| CIC-IIoT-2025 | OS scan | technique ceiling | 35 | 7.89 | 0.12492 | 0.1243 | 0.12594 |
| CIC-IIoT-2025 | ICMP flood | technique ceiling | 50 | 30.62 | 0.43653 | 0.43066 | 0.44127 |
| CIC-IIoT-2025 | UDP flood | technique ceiling | 50 | 28.78 | 0.42911 | 0.42634 | 0.43307 |
| CIC-IIoT-2025 | SQL injection | technique ceiling | 200 | 177.67 | 2.50459 | 2.48686 | 2.53491 |
| CIC-IIoT-2025 | HTTP flood | technique ceiling | 204 | 23.53 | 0.39161 | 0.38947 | 0.39432 |
| CIC-IIoT-2025 | Slowloris | technique ceiling | 346 | 43.02 | 0.69432 | 0.68752 | 0.70018 |
| CIC-IIoT-2025 | Dictionary brute force | technique ceiling | 490 | 67.85 | 1.05517 | 1.05101 | 1.05983 |
| CIC-IIoT-2025 | ARP spoofing | technique ceiling | 1022 | 194.72 | 2.9179 | 2.89017 | 2.94841 |
| CIC-IIoT-2025 | Vulnerability scan | technique ceiling | 1188 | 414.01 | 6.22962 | 6.17233 | 6.28024 |
| CIC-IIoT-2025 | Host discovery | technique ceiling | 1351 | 513.62 | 7.71946 | 7.65355 | 7.8042 |
| CIC-IIoT-2025 | UDP fragmentation flood | technique knee | 1 | 0.88 | 0.01367 | 0.0136 | 0.01391 |
| CIC-IIoT-2025 | TCP flood | technique knee | 1 | 0.88 | 0.01362 | 0.01356 | 0.01375 |
| CIC-IIoT-2025 | ICMP fragmentation flood | technique knee | 1 | 0.88 | 0.01386 | 0.0138 | 0.01394 |
| CIC-IIoT-2025 | UDP flood | technique knee | 2 | 3.48 | 0.05082 | 0.05031 | 0.05147 |
| CIC-IIoT-2025 | ACK fragmentation flood | technique knee | 6 | 3.3 | 0.05233 | 0.05208 | 0.0529 |
| CIC-IIoT-2025 | Port scan | technique knee | 6 | 4.73 | 0.07079 | 0.07023 | 0.0715 |
| CIC-IIoT-2025 | SynonymousIP flood | technique knee | 6 | 0.76 | 0.0127 | 0.01262 | 0.01275 |
| CIC-IIoT-2025 | PSH-ACK flood | technique knee | 6 | 4.39 | 0.0686 | 0.06808 | 0.06906 |
| CIC-IIoT-2025 | ICMP flood | technique knee | 6 | 4.67 | 0.073 | 0.07239 | 0.07363 |
| CIC-IIoT-2025 | OS scan | technique knee | 7 | 2.84 | 0.04397 | 0.04343 | 0.04464 |
| CIC-IIoT-2025 | RST-FIN flood | technique knee | 7 | 2.82 | 0.04562 | 0.04524 | 0.04605 |
| CIC-IIoT-2025 | SYN flood | technique knee | 7 | 3.05 | 0.04904 | 0.04866 | 0.0496 |
| CIC-IIoT-2025 | SQL injection | technique knee | 12 | 5.24 | 0.08167 | 0.08115 | 0.0827 |
| CIC-IIoT-2025 | Slowloris | technique knee | 19 | 11.68 | 0.18789 | 0.18688 | 0.18915 |
| CIC-IIoT-2025 | Vulnerability scan | technique knee | 46 | 10.8 | 0.1678 | 0.16727 | 0.16911 |
| CIC-IIoT-2025 | Dictionary brute force | technique knee | 55 | 15.11 | 0.23192 | 0.23078 | 0.23484 |
| CIC-IIoT-2025 | HTTP flood | technique knee | 136 | 17.53 | 0.27711 | 0.27513 | 0.27988 |
| CIC-IIoT-2025 | Host discovery | technique knee | 165 | 16.29 | 0.263 | 0.26139 | 0.26555 |
| CIC-IIoT-2025 | ARP spoofing | technique knee | 200 | 19.83 | 0.32957 | 0.32646 | 0.33218 |
| CICIoMT2024 | SYN flood | technique ceiling | 1 | 0.97 | 0.01512 | 0.01502 | 0.01526 |
| CICIoMT2024 | TCP flood | technique ceiling | 5 | 3.71 | 0.05924 | 0.0586 | 0.05965 |
| CICIoMT2024 | UDP flood | technique ceiling | 13 | 7.12 | 0.1064 | 0.10519 | 0.10709 |
| CICIoMT2024 | ICMP flood | technique ceiling | 20 | 11.68 | 0.18322 | 0.18244 | 0.18425 |
| CICIoMT2024 | OS scan | technique ceiling | 27 | 4.7 | 0.07489 | 0.07403 | 0.07576 |
| CICIoMT2024 | Port scan | technique ceiling | 31 | 5.68 | 0.08594 | 0.08516 | 0.08728 |
| CICIoMT2024 | Vulnerability scan | technique ceiling | 35 | 5.65 | 0.09416 | 0.09329 | 0.09503 |
| CICIoMT2024 | TCP flood | technique knee | 1 | 0.96 | 0.015 | 0.01488 | 0.01508 |
| CICIoMT2024 | ICMP flood | technique knee | 1 | 0.98 | 0.01547 | 0.01536 | 0.01558 |
| CICIoMT2024 | SYN flood | technique knee | 1 | 0.98 | 0.01517 | 0.01508 | 0.01533 |
| CICIoMT2024 | UDP flood | technique knee | 5 | 5.51 | 0.08047 | 0.07972 | 0.08079 |
| CICIoMT2024 | Vulnerability scan | technique knee | 7 | 3.46 | 0.05569 | 0.05542 | 0.05613 |
| CICIoMT2024 | OS scan | technique knee | 7 | 4.19 | 0.06753 | 0.0671 | 0.06798 |
| CICIoMT2024 | Port scan | technique knee | 7 | 4.66 | 0.06978 | 0.06941 | 0.07016 |
| CICIoT2023 | ACK fragmentation flood | technique ceiling | 1 | 0.92 | 0.01433 | 0.01421 | 0.01445 |
| CICIoT2023 | ICMP flood | technique ceiling | 1 | 0.95 | 0.01488 | 0.01479 | 0.015 |
| CICIoT2023 | TCP flood | technique ceiling | 3 | 5.4 | 0.08061 | 0.07999 | 0.08116 |
| CICIoT2023 | SynonymousIP flood | technique ceiling | 7 | 4.66 | 0.06974 | 0.06935 | 0.07024 |
| CICIoT2023 | RST-FIN flood | technique ceiling | 9 | 5.56 | 0.08472 | 0.08387 | 0.08558 |
| CICIoT2023 | UDP fragmentation flood | technique ceiling | 20 | 5.21 | 0.07765 | 0.07692 | 0.07802 |
| CICIoT2023 | OS scan | technique ceiling | 50 | 15.38 | 0.24686 | 0.24449 | 0.24845 |
| CICIoT2023 | PSH-ACK flood | technique ceiling | 50 | 28.38 | 0.40534 | 0.40047 | 0.40685 |
| CICIoT2023 | ICMP fragmentation flood | technique ceiling | 86 | 10.87 | 0.16938 | 0.16824 | 0.17032 |
| CICIoT2023 | UDP flood | technique ceiling | 100 | 54.48 | 0.81303 | 0.80911 | 0.81624 |
| CICIoT2023 | Dictionary brute force | technique ceiling | 150 | 115.72 | 1.39023 | 1.36683 | 1.39847 |
| CICIoT2023 | HTTP flood | technique ceiling | 150 | 138.67 | 1.93461 | 1.91316 | 1.95262 |
| CICIoT2023 | Port scan | technique ceiling | 287 | 15.57 | 0.25021 | 0.24848 | 0.25218 |
| CICIoT2023 | SYN flood | technique ceiling | 628 | 195.5 | 2.94769 | 2.92539 | 2.97746 |
| CICIoT2023 | Slowloris | technique ceiling | 1009 | 380.07 | 5.55483 | 5.50199 | 5.58739 |
| CICIoT2023 | SQL injection | technique ceiling | 1022 | 467.88 | 6.81651 | 6.73844 | 6.88107 |
| CICIoT2023 | Host discovery | technique ceiling | 2555 | 259.34 | 3.86896 | 3.82856 | 3.90139 |
| CICIoT2023 | Vulnerability scan | technique ceiling | 6917 | 1659.57 | 23.51037 | 23.40609 | 23.67605 |
| CICIoT2023 | ARP spoofing | technique ceiling | 7469 | 1843.1 | 25.60878 | 25.47384 | 25.80252 |
| CICIoT2023 | ICMP flood | technique knee | 1 | 0.93 | 0.01451 | 0.01443 | 0.01465 |
| CICIoT2023 | ICMP fragmentation flood | technique knee | 1 | 0.96 | 0.01495 | 0.01493 | 0.01502 |
| CICIoT2023 | OS scan | technique knee | 1 | 0.93 | 0.01442 | 0.0143 | 0.01453 |
| CICIoT2023 | Port scan | technique knee | 1 | 1.0 | 0.01544 | 0.0154 | 0.01553 |
| CICIoT2023 | ACK fragmentation flood | technique knee | 1 | 0.93 | 0.01471 | 0.01466 | 0.0148 |
| CICIoT2023 | TCP flood | technique knee | 1 | 0.89 | 0.01395 | 0.01384 | 0.01403 |
| CICIoT2023 | PSH-ACK flood | technique knee | 2 | 3.27 | 0.04801 | 0.04745 | 0.04879 |
| CICIoT2023 | RST-FIN flood | technique knee | 2 | 3.49 | 0.05035 | 0.04994 | 0.0505 |
| CICIoT2023 | SynonymousIP flood | technique knee | 4 | 1.71 | 0.0273 | 0.02713 | 0.02749 |
| CICIoT2023 | UDP fragmentation flood | technique knee | 6 | 5.06 | 0.07853 | 0.07796 | 0.07927 |
| CICIoT2023 | UDP flood | technique knee | 7 | 4.42 | 0.06603 | 0.06582 | 0.06641 |
| CICIoT2023 | SYN flood | technique knee | 19 | 8.65 | 0.1265 | 0.12515 | 0.12786 |
| CICIoT2023 | HTTP flood | technique knee | 30 | 24.85 | 0.41412 | 0.41019 | 0.41596 |
| CICIoT2023 | Host discovery | technique knee | 47 | 11.48 | 0.17307 | 0.17197 | 0.17413 |
| CICIoT2023 | Dictionary brute force | technique knee | 70 | 42.95 | 0.59405 | 0.59247 | 0.59642 |
| CICIoT2023 | Slowloris | technique knee | 138 | 20.26 | 0.334 | 0.33077 | 0.33864 |
| CICIoT2023 | Vulnerability scan | technique knee | 390 | 21.29 | 0.33844 | 0.33534 | 0.34304 |
| CICIoT2023 | SQL injection | technique knee | 472 | 142.16 | 2.13141 | 2.11786 | 2.14091 |
| CICIoT2023 | ARP spoofing | technique knee | 2819 | 344.65 | 5.0363 | 4.99855 | 5.08202 |

END OF COMPILED RESULTS
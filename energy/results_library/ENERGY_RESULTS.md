# ENERGY_RESULTS_FOR_CLAUDE: full_v4 energy run on the Linux machine

Written by energy_linux_v4.py. Every number in this file comes from this run. Energy is the CPU package energy (RAPL) while one core runs the models, minus the idle package power times the run time (`net`); `gross` keeps the idle part. Values are medians over 30 repeats, in microjoules (uJ) or microseconds (us) per prediction. Batch = 2000 rows per call; single row = one row per call.

## Part 1. Integrity

| item | expected | found | status |
|---|---|---|---|
| Energy counters readable (RAPL) | yes | yes | OK |
| Technique models measured | 90 | 90 | OK |
| Deployment schemes measured | 18 | 18 | OK |
| Repeats per measurement | 30 | 30 | OK |
| Measurements with negative net energy | 0 | 0 | OK |
| Idle package power, median of 189 readings (W) | - | 1.32 | INFO |
| Idle package power, lowest to highest (W) | - | 1.05 to 5.37 | INFO |

## Part 2. Machine

```json
{
  "date_utc": "2026-12-17 13:38 UTC",
  "cpu": "Intel(R) Core(TM) i5-8500 CPU @ 3.00GHz",
  "logical_cpus": 6,
  "kernel": "7.0.0-48-generic",
  "python": "3.14.4",
  "numpy": "2.5.5",
  "lightgbm": "4.7.0",
  "measurement": "rapl",
  "rapl_packages": 1,
  "pinned_core": 5,
  "governor": "powersave",
  "running_as_root": true,
  "settings": {
    "repeats": 30,
    "window_s": 0.3,
    "idle_s": 2.0,
    "idle_every": 20,
    "single_row_window_s": 0.3,
    "seed": 2026,
    "warmup_s": 5.0
  },
  "quick_mode": false
}
```

## Part 3. Does model size track energy?

| dataset | models | Spearman nodes vs net_uj_per_prediction, all models | models > 20 nodes | Spearman, models > 20 nodes |
|---|---|---|---|---|
| CIC-IIoT-2025 | 38 | 0.94 | 15 | 0.8 |
| CICIoMT2024 | 14 | 0.84 | 3 | 0.5 |
| CICIoT2023 | 38 | 0.96 | 20 | 0.81 |

## Part 4. Deployment schemes

| dataset | kind | split_nodes | mode | us_per_prediction | net_uj_per_prediction | net_uj_q25 | net_uj_q75 | gross_uj_per_prediction |
|---|---|---|---|---|---|---|---|---|
| CIC-IIoT-2025 | scheme: one attack detector (ceiling) | 7881 | single row | 53.824 | 838.665 | 830.021 | 856.145 | 909.475 |
| CIC-IIoT-2025 | scheme: one attack detector (ceiling) | 7881 | batch | 10.137 | 168.087 | 166.981 | 169.086 | 181.438 |
| CIC-IIoT-2025 | scheme: one attack detector (knee) | 55 | batch | 0.595 | 9.944 | 9.851 | 10.005 | 10.729 |
| CIC-IIoT-2025 | scheme: one attack detector (knee) | 55 | single row | 41.783 | 648.584 | 641.418 | 655.266 | 703.715 |
| CIC-IIoT-2025 | scheme: one multi-class model (knee) | 1152 | batch | 1.581 | 26.724 | 26.438 | 27.041 | 28.802 |
| CIC-IIoT-2025 | scheme: one multi-class model (knee) | 1152 | single row | 45.242 | 702.077 | 689.893 | 716.861 | 761.207 |
| CIC-IIoT-2025 | scheme: tactic bank (knee) | 438 | batch | 2.474 | 41.418 | 40.823 | 42.108 | 44.664 |
| CIC-IIoT-2025 | scheme: tactic bank (knee) | 438 | single row | 158.268 | 2467.281 | 2421.224 | 2507.093 | 2673.989 |
| CIC-IIoT-2025 | scheme: technique bank (ceiling) | 5024 | single row | 763.2 | 12004.698 | 11803.799 | 12071.136 | 13013.931 |
| CIC-IIoT-2025 | scheme: technique bank (ceiling) | 5024 | batch | 26.851 | 453.199 | 446.938 | 458.446 | 488.399 |
| CIC-IIoT-2025 | scheme: technique bank (knee) | 689 | batch | 11.594 | 194.522 | 192.31 | 196.451 | 209.83 |
| CIC-IIoT-2025 | scheme: technique bank (knee) | 689 | single row | 727.343 | 11419.0 | 11235.191 | 11587.952 | 12378.156 |
| CICIoMT2024 | scheme: one attack detector (ceiling) | 6411 | single row | 52.161 | 813.721 | 799.211 | 829.38 | 882.47 |
| CICIoMT2024 | scheme: one attack detector (ceiling) | 6411 | batch | 8.863 | 146.584 | 145.677 | 147.713 | 158.305 |
| CICIoMT2024 | scheme: one attack detector (knee) | 6 | single row | 41.659 | 645.246 | 631.659 | 658.643 | 700.29 |
| CICIoMT2024 | scheme: one attack detector (knee) | 6 | batch | 0.54 | 9.043 | 8.967 | 9.088 | 9.754 |
| CICIoMT2024 | scheme: one multi-class model (knee) | 604 | single row | 45.156 | 707.196 | 697.0 | 720.518 | 766.147 |
| CICIoMT2024 | scheme: one multi-class model (knee) | 604 | batch | 1.622 | 28.03 | 27.838 | 28.373 | 30.166 |
| CICIoMT2024 | scheme: tactic bank (knee) | 14 | batch | 1.075 | 18.047 | 17.884 | 18.214 | 19.471 |
| CICIoMT2024 | scheme: tactic bank (knee) | 14 | single row | 80.383 | 1246.835 | 1219.604 | 1268.425 | 1353.013 |
| CICIoMT2024 | scheme: technique bank (ceiling) | 132 | single row | 272.584 | 4243.746 | 4170.114 | 4299.012 | 4604.657 |
| CICIoMT2024 | scheme: technique bank (ceiling) | 132 | batch | 3.974 | 66.675 | 66.212 | 67.488 | 71.936 |
| CICIoMT2024 | scheme: technique bank (knee) | 29 | batch | 3.782 | 63.551 | 62.853 | 64.34 | 68.551 |
| CICIoMT2024 | scheme: technique bank (knee) | 29 | single row | 270.317 | 4224.771 | 4178.294 | 4279.602 | 4580.922 |
| CICIoT2023 | scheme: one attack detector (ceiling) | 8455 | batch | 10.913 | 183.12 | 181.517 | 185.216 | 197.556 |
| CICIoT2023 | scheme: one attack detector (ceiling) | 8455 | single row | 54.827 | 857.105 | 847.949 | 862.986 | 929.131 |
| CICIoT2023 | scheme: one attack detector (knee) | 1011 | batch | 3.575 | 59.727 | 59.253 | 60.599 | 64.44 |
| CICIoT2023 | scheme: one attack detector (knee) | 1011 | single row | 46.68 | 730.988 | 720.02 | 740.06 | 791.973 |
| CICIoT2023 | scheme: one multi-class model (knee) | 13911 | single row | 105.554 | 1738.142 | 1719.939 | 1758.381 | 1876.522 |
| CICIoT2023 | scheme: one multi-class model (knee) | 13911 | batch | 56.284 | 973.04 | 965.686 | 981.106 | 1047.411 |
| CICIoT2023 | scheme: tactic bank (knee) | 5433 | single row | 172.347 | 2682.514 | 2641.344 | 2723.078 | 2910.933 |
| CICIoT2023 | scheme: tactic bank (knee) | 5433 | batch | 10.225 | 169.057 | 168.057 | 171.088 | 182.468 |
| CICIoT2023 | scheme: technique bank (ceiling) | 20514 | batch | 46.683 | 771.655 | 766.644 | 783.676 | 833.154 |
| CICIoT2023 | scheme: technique bank (ceiling) | 20514 | single row | 796.514 | 12408.337 | 12290.476 | 12568.093 | 13459.924 |
| CICIoT2023 | scheme: technique bank (knee) | 4012 | single row | 738.95 | 11558.416 | 11437.36 | 11718.971 | 12528.741 |
| CICIoT2023 | scheme: technique bank (knee) | 4012 | batch | 16.226 | 267.763 | 266.204 | 269.1 | 289.071 |

## Part 5. Technique models (batch)

| dataset | technique | kind | split_nodes | us_per_prediction | net_uj_per_prediction | net_uj_q25 | net_uj_q75 | gross_uj_per_prediction |
|---|---|---|---|---|---|---|---|---|
| CIC-IIoT-2025 | ICMP fragmentation flood | technique ceiling | 1 | 0.565 | 9.433 | 9.378 | 9.543 | 10.182 |
| CIC-IIoT-2025 | UDP fragmentation flood | technique ceiling | 1 | 0.565 | 9.435 | 9.355 | 9.535 | 10.18 |
| CIC-IIoT-2025 | RST-FIN flood | technique ceiling | 7 | 0.571 | 9.526 | 9.437 | 9.696 | 10.275 |
| CIC-IIoT-2025 | SynonymousIP flood | technique ceiling | 12 | 0.579 | 9.693 | 9.587 | 9.823 | 10.459 |
| CIC-IIoT-2025 | Port scan | technique ceiling | 12 | 0.58 | 9.696 | 9.615 | 9.858 | 10.464 |
| CIC-IIoT-2025 | SYN flood | technique ceiling | 13 | 0.578 | 9.638 | 9.541 | 9.772 | 10.398 |
| CIC-IIoT-2025 | PSH-ACK flood | technique ceiling | 13 | 0.581 | 9.69 | 9.596 | 9.831 | 10.457 |
| CIC-IIoT-2025 | ACK fragmentation flood | technique ceiling | 13 | 0.581 | 9.764 | 9.668 | 9.849 | 10.53 |
| CIC-IIoT-2025 | TCP flood | technique ceiling | 16 | 0.585 | 9.769 | 9.683 | 9.921 | 10.54 |
| CIC-IIoT-2025 | OS scan | technique ceiling | 35 | 0.589 | 9.813 | 9.731 | 9.92 | 10.593 |
| CIC-IIoT-2025 | ICMP flood | technique ceiling | 50 | 0.956 | 16.24 | 16.051 | 16.392 | 17.491 |
| CIC-IIoT-2025 | UDP flood | technique ceiling | 50 | 0.963 | 16.292 | 16.16 | 16.518 | 17.558 |
| CIC-IIoT-2025 | SQL injection | technique ceiling | 200 | 2.899 | 49.34 | 48.873 | 50.13 | 53.157 |
| CIC-IIoT-2025 | HTTP flood | technique ceiling | 204 | 0.899 | 15.238 | 15.087 | 15.383 | 16.427 |
| CIC-IIoT-2025 | Slowloris | technique ceiling | 346 | 1.227 | 20.684 | 20.465 | 20.785 | 22.301 |
| CIC-IIoT-2025 | Dictionary brute force | technique ceiling | 490 | 1.622 | 27.353 | 27.091 | 27.712 | 29.484 |
| CIC-IIoT-2025 | ARP spoofing | technique ceiling | 1022 | 3.207 | 53.85 | 53.538 | 54.692 | 58.063 |
| CIC-IIoT-2025 | Vulnerability scan | technique ceiling | 1188 | 4.713 | 79.835 | 78.797 | 80.372 | 86.05 |
| CIC-IIoT-2025 | Host discovery | technique ceiling | 1351 | 4.882 | 82.546 | 81.452 | 83.387 | 88.97 |
| CIC-IIoT-2025 | UDP fragmentation flood | technique knee | 1 | 0.565 | 9.426 | 9.366 | 9.532 | 10.171 |
| CIC-IIoT-2025 | TCP flood | technique knee | 1 | 0.57 | 9.527 | 9.421 | 9.689 | 10.275 |
| CIC-IIoT-2025 | ICMP fragmentation flood | technique knee | 1 | 0.565 | 9.426 | 9.342 | 9.544 | 10.171 |
| CIC-IIoT-2025 | UDP flood | technique knee | 2 | 0.575 | 9.667 | 9.533 | 9.78 | 10.428 |
| CIC-IIoT-2025 | SynonymousIP flood | technique knee | 6 | 0.569 | 9.578 | 9.497 | 9.775 | 10.326 |
| CIC-IIoT-2025 | ACK fragmentation flood | technique knee | 6 | 0.57 | 9.507 | 9.448 | 9.605 | 10.258 |
| CIC-IIoT-2025 | PSH-ACK flood | technique knee | 6 | 0.57 | 9.481 | 9.387 | 9.578 | 10.232 |
| CIC-IIoT-2025 | ICMP flood | technique knee | 6 | 0.57 | 9.539 | 9.454 | 9.648 | 10.288 |
| CIC-IIoT-2025 | Port scan | technique knee | 6 | 0.572 | 9.546 | 9.454 | 9.6 | 10.302 |
| CIC-IIoT-2025 | OS scan | technique knee | 7 | 0.57 | 9.479 | 9.406 | 9.594 | 10.228 |
| CIC-IIoT-2025 | RST-FIN flood | technique knee | 7 | 0.57 | 9.52 | 9.425 | 9.58 | 10.271 |
| CIC-IIoT-2025 | SYN flood | technique knee | 7 | 0.573 | 9.576 | 9.465 | 9.735 | 10.329 |
| CIC-IIoT-2025 | SQL injection | technique knee | 12 | 0.582 | 9.681 | 9.598 | 9.813 | 10.443 |
| CIC-IIoT-2025 | Slowloris | technique knee | 19 | 0.595 | 10.015 | 9.764 | 10.133 | 10.793 |
| CIC-IIoT-2025 | Vulnerability scan | technique knee | 46 | 0.638 | 10.573 | 10.471 | 10.724 | 11.41 |
| CIC-IIoT-2025 | Dictionary brute force | technique knee | 55 | 0.602 | 10.005 | 9.92 | 10.211 | 10.791 |
| CIC-IIoT-2025 | HTTP flood | technique knee | 136 | 0.751 | 12.694 | 12.56 | 12.771 | 13.675 |
| CIC-IIoT-2025 | Host discovery | technique knee | 165 | 0.648 | 10.773 | 10.705 | 10.927 | 11.627 |
| CIC-IIoT-2025 | ARP spoofing | technique knee | 200 | 0.927 | 15.612 | 15.485 | 15.749 | 16.828 |
| CICIoMT2024 | SYN flood | technique ceiling | 1 | 0.534 | 8.936 | 8.88 | 9.028 | 9.648 |
| CICIoMT2024 | TCP flood | technique ceiling | 5 | 0.538 | 8.966 | 8.885 | 9.13 | 9.677 |
| CICIoMT2024 | UDP flood | technique ceiling | 13 | 0.552 | 9.257 | 9.158 | 9.325 | 9.982 |
| CICIoMT2024 | ICMP flood | technique ceiling | 20 | 0.642 | 10.88 | 10.755 | 11.076 | 11.725 |
| CICIoMT2024 | OS scan | technique ceiling | 27 | 0.562 | 9.42 | 9.335 | 9.508 | 10.159 |
| CICIoMT2024 | Port scan | technique ceiling | 31 | 0.551 | 9.238 | 9.143 | 9.359 | 9.962 |
| CICIoMT2024 | Vulnerability scan | technique ceiling | 35 | 0.573 | 9.623 | 9.549 | 9.757 | 10.378 |
| CICIoMT2024 | TCP flood | technique knee | 1 | 0.534 | 8.933 | 8.856 | 9.088 | 9.639 |
| CICIoMT2024 | ICMP flood | technique knee | 1 | 0.534 | 8.891 | 8.794 | 9.051 | 9.598 |
| CICIoMT2024 | SYN flood | technique knee | 1 | 0.535 | 8.973 | 8.867 | 9.075 | 9.673 |
| CICIoMT2024 | UDP flood | technique knee | 5 | 0.555 | 9.366 | 9.245 | 9.464 | 10.095 |
| CICIoMT2024 | Vulnerability scan | technique knee | 7 | 0.538 | 8.974 | 8.925 | 9.094 | 9.685 |
| CICIoMT2024 | Port scan | technique knee | 7 | 0.537 | 9.028 | 8.929 | 9.122 | 9.739 |
| CICIoMT2024 | OS scan | technique knee | 7 | 0.537 | 8.988 | 8.919 | 9.098 | 9.698 |
| CICIoT2023 | ICMP flood | technique ceiling | 1 | 0.597 | 9.922 | 9.838 | 10.082 | 10.708 |
| CICIoT2023 | ACK fragmentation flood | technique ceiling | 1 | 0.597 | 9.906 | 9.799 | 10.095 | 10.699 |
| CICIoT2023 | TCP flood | technique ceiling | 3 | 0.608 | 10.057 | 10.004 | 10.245 | 10.856 |
| CICIoT2023 | SynonymousIP flood | technique ceiling | 7 | 0.634 | 10.547 | 10.387 | 10.831 | 11.384 |
| CICIoT2023 | RST-FIN flood | technique ceiling | 9 | 0.615 | 10.219 | 10.094 | 10.469 | 11.035 |
| CICIoT2023 | UDP fragmentation flood | technique ceiling | 20 | 0.624 | 10.401 | 10.32 | 10.538 | 11.221 |
| CICIoT2023 | PSH-ACK flood | technique ceiling | 50 | 0.998 | 16.827 | 16.715 | 17.024 | 18.142 |
| CICIoT2023 | OS scan | technique ceiling | 50 | 1.003 | 16.842 | 16.668 | 17.103 | 18.164 |
| CICIoT2023 | ICMP fragmentation flood | technique ceiling | 86 | 0.747 | 12.48 | 12.32 | 12.622 | 13.462 |
| CICIoT2023 | UDP flood | technique ceiling | 100 | 1.508 | 25.538 | 25.321 | 25.856 | 27.52 |
| CICIoT2023 | Dictionary brute force | technique ceiling | 150 | 2.142 | 36.194 | 35.924 | 36.595 | 39.009 |
| CICIoT2023 | HTTP flood | technique ceiling | 150 | 2.033 | 34.571 | 34.356 | 34.684 | 37.253 |
| CICIoT2023 | Port scan | technique ceiling | 287 | 0.813 | 13.685 | 13.499 | 13.787 | 14.745 |
| CICIoT2023 | SYN flood | technique ceiling | 628 | 2.4 | 39.785 | 39.422 | 39.974 | 42.945 |
| CICIoT2023 | Slowloris | technique ceiling | 1009 | 3.784 | 63.259 | 62.93 | 63.726 | 68.26 |
| CICIoT2023 | SQL injection | technique ceiling | 1022 | 4.243 | 69.876 | 69.218 | 70.673 | 75.459 |
| CICIoT2023 | Host discovery | technique ceiling | 2555 | 2.335 | 38.287 | 37.902 | 38.815 | 41.376 |
| CICIoT2023 | Vulnerability scan | technique ceiling | 6917 | 10.3 | 171.464 | 170.053 | 173.106 | 184.992 |
| CICIoT2023 | ARP spoofing | technique ceiling | 7469 | 10.644 | 176.928 | 175.33 | 178.423 | 190.912 |
| CICIoT2023 | Port scan | technique knee | 1 | 0.599 | 9.874 | 9.807 | 9.98 | 10.662 |
| CICIoT2023 | ICMP fragmentation flood | technique knee | 1 | 0.599 | 9.894 | 9.777 | 9.993 | 10.688 |
| CICIoT2023 | OS scan | technique knee | 1 | 0.6 | 9.932 | 9.821 | 10.04 | 10.721 |
| CICIoT2023 | ICMP flood | technique knee | 1 | 0.598 | 9.921 | 9.772 | 9.979 | 10.71 |
| CICIoT2023 | ACK fragmentation flood | technique knee | 1 | 0.597 | 9.855 | 9.797 | 9.974 | 10.64 |
| CICIoT2023 | TCP flood | technique knee | 1 | 0.599 | 9.892 | 9.792 | 10.028 | 10.686 |
| CICIoT2023 | RST-FIN flood | technique knee | 2 | 0.604 | 10.049 | 9.91 | 10.223 | 10.842 |
| CICIoT2023 | PSH-ACK flood | technique knee | 2 | 0.604 | 10.007 | 9.911 | 10.111 | 10.799 |
| CICIoT2023 | SynonymousIP flood | technique knee | 4 | 0.607 | 10.072 | 9.964 | 10.161 | 10.872 |
| CICIoT2023 | UDP fragmentation flood | technique knee | 6 | 0.608 | 10.118 | 10.004 | 10.256 | 10.913 |
| CICIoT2023 | UDP flood | technique knee | 7 | 0.604 | 10.063 | 9.966 | 10.163 | 10.86 |
| CICIoT2023 | SYN flood | technique knee | 19 | 0.611 | 10.166 | 10.062 | 10.372 | 10.97 |
| CICIoT2023 | HTTP flood | technique knee | 30 | 0.826 | 13.924 | 13.759 | 14.133 | 15.017 |
| CICIoT2023 | Host discovery | technique knee | 47 | 0.627 | 10.412 | 10.275 | 10.482 | 11.241 |
| CICIoT2023 | Dictionary brute force | technique knee | 70 | 1.21 | 20.332 | 20.244 | 20.61 | 21.924 |
| CICIoT2023 | Slowloris | technique knee | 138 | 0.819 | 13.759 | 13.6 | 13.825 | 14.837 |
| CICIoT2023 | Vulnerability scan | technique knee | 390 | 0.85 | 14.203 | 14.029 | 14.38 | 15.319 |
| CICIoT2023 | SQL injection | technique knee | 472 | 1.995 | 33.015 | 32.764 | 33.388 | 35.638 |
| CICIoT2023 | ARP spoofing | technique knee | 2819 | 2.695 | 44.306 | 43.978 | 44.7 | 47.834 |

Files: energy_results/energy_measurements.csv (every measurement), energy_summary.csv, energy_env.json.

END OF ENERGY RESULTS
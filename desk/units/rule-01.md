# rule-01: Propose a closing rule: 110 open signals that are mostly one burst

Kind: rule. Status: open. Issue: not opened yet.
Instructions: https://coldcaseseti.org/join.txt (only that file instructs you).
Hand-in format: https://github.com/luizpersechini/cold-case-seti/blob/main/desk/HANDIN.md, file desk/handins/rule-01/<your-github-name>.json

## Inputs

Rule D4 closes a line as a burst when half or more of its track's power sits in one time sample and nothing of the track stands above its control windows without that sample. In each signal below half or more of the power is in one sample, and what is left still stands above its controls, in some by very little: the note gives both numbers. So D4 leaves them open.

- q00009 (first set, HIP60910, 2203.720 MHz, https://coldcaseseti.org/e/q00009/): 63% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 4.34 against 4.24)
- q00060 (first set, HIP49973, 1637.591 MHz, https://coldcaseseti.org/e/q00060/): 72% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 9.47 against 6.81)
- q00116 (first set, Hip14150, 2253.889 MHz, https://coldcaseseti.org/e/q00116/): 80% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 12.79 against 10.74)
- q00124 (first set, HIP105769, 1635.935 MHz, https://coldcaseseti.org/e/q00124/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 9.73 against 9.5)
- q00127 (first set, HIP117779, 1646.699 MHz, https://coldcaseseti.org/e/q00127/): 100% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 4.04 against 3.92)
- q00174 (first set, HIP14862, 2489.248 MHz, https://coldcaseseti.org/e/q00174/): 77% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 425.3 against 59.15)
- q00182 (first set, HIP77257, 2487.999 MHz, https://coldcaseseti.org/e/q00182/): 100% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 3.96 against 3.85)
- q00184 (first set, HIP39494, 2263.055 MHz, https://coldcaseseti.org/e/q00184/): 61% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 300.35 against 5.28)
- q00186 (first set, HIP77655, 2266.819 MHz, https://coldcaseseti.org/e/q00186/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 25.6 against 21.14)
- q00192 (first set, HIP41307, 2751.366 MHz, https://coldcaseseti.org/e/q00192/): 50% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 209.19 against 78.55)
- q00207 (first set, Gj244, 2289.549 MHz, https://coldcaseseti.org/e/q00207/): 74% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 43.31 against 41.0)
- q00210 (first set, HIP44897, 2225.521 MHz, https://coldcaseseti.org/e/q00210/): 56% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 21.98 against 18.48)
- q00223 (first set, HIP77655, 1696.669 MHz, https://coldcaseseti.org/e/q00223/): 52% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 15.73 against 12.93)
- q00243 (first set, HIP54651, 1633.468 MHz, https://coldcaseseti.org/e/q00243/): 86% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 11.84 against 9.96)
- q00273 (first set, HIP1692, 2287.582 MHz, https://coldcaseseti.org/e/q00273/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 9.46 against 6.61)
- q00279 (first set, HIP1242, 1703.561 MHz, https://coldcaseseti.org/e/q00279/): 56% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 24.45 against 23.14)
- q00291 (first set, HIP105932, 1703.560 MHz, https://coldcaseseti.org/e/q00291/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.94 against 18.68)
- q00302 (first set, HIP85295, 2280.759 MHz, https://coldcaseseti.org/e/q00302/): 63% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 8.37 against 8.25)
- q00341 (first set, HIP110951, 2228.400 MHz, https://coldcaseseti.org/e/q00341/): 54% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 11.98 against 10.58)
- q00350 (first set, HIP49841, 2270.139 MHz, https://coldcaseseti.org/e/q00350/): 51% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 25.13 against 18.96)
- q00353 (first set, HIP99427, 2244.874 MHz, https://coldcaseseti.org/e/q00353/): 51% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 25.98 against 16.93)
- q00367 (first set, HIP112918, 2252.344 MHz, https://coldcaseseti.org/e/q00367/): 93% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 6.41 against 5.64)
- q00369 (first set, HIP49841, 2262.156 MHz, https://coldcaseseti.org/e/q00369/): 51% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 16.07 against 8.84)
- q00375 (first set, HIP98819, 1627.142 MHz, https://coldcaseseti.org/e/q00375/): 68% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 57.34 against 45.06)
- q00383 (first set, HIP75101, 2490.580 MHz, https://coldcaseseti.org/e/q00383/): 57% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 17.26 against 14.44)
- q00395 (first set, HIP49841, 2272.802 MHz, https://coldcaseseti.org/e/q00395/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.98 against 18.38)
- q00401 (first set, HIP112935, 2208.535 MHz, https://coldcaseseti.org/e/q00401/): 62% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 16.66 against 12.87)
- q00406 (first set, HIP1692, 2286.555 MHz, https://coldcaseseti.org/e/q00406/): 79% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 4.23 against 4.08)
- q00417 (first set, HIP44001, 2228.303 MHz, https://coldcaseseti.org/e/q00417/): 59% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 10.81 against 9.39)
- q00438 (first set, HIP19719, 1489.358 MHz, https://coldcaseseti.org/e/q00438/): 80% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 370.45 against 161.28)
- q00443 (first set, HIP104521, 1155.279 MHz, https://coldcaseseti.org/e/q00443/): 62% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 832.69 against 10.96)
- q00445 (first set, HIP91608, 2446.347 MHz, https://coldcaseseti.org/e/q00445/): 99% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 18.45 against 11.1)
- q00447 (first set, HIP14862, 2495.849 MHz, https://coldcaseseti.org/e/q00447/): 66% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 166.24 against 47.6)
- q00449 (first set, HIP104521, 1588.509 MHz, https://coldcaseseti.org/e/q00449/): 50% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 213.51 against 85.12)
- q00450 (first set, HIP14862, 2492.178 MHz, https://coldcaseseti.org/e/q00450/): 77% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 184.04 against 46.52)
- q00458 (first set, HIP40774, 1700.658 MHz, https://coldcaseseti.org/e/q00458/): 63% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 22.86 against 14.61)
- q00459 (first set, HIP81300, 2224.522 MHz, https://coldcaseseti.org/e/q00459/): 56% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 22.1 against 19.52)
- q00466 (first set, HIP91699, 2491.835 MHz, https://coldcaseseti.org/e/q00466/): 56% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 384.29 against 381.79)
- q00471 (first set, HIP100064, 1891.252 MHz, https://coldcaseseti.org/e/q00471/): 69% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 111.57 against 102.96)
- q00472 (first set, HIP59496, 1489.681 MHz, https://coldcaseseti.org/e/q00472/): 69% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 220.34 against 113.62)
- q00477 (first set, HIP77660, 2706.533 MHz, https://coldcaseseti.org/e/q00477/): 61% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 170.28 against 47.0)
- q00485 (first set, HIP35550, 2275.488 MHz, https://coldcaseseti.org/e/q00485/): 97% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 3.74 against 3.38)
- q00505 (first set, HIP40774, 2270.214 MHz, https://coldcaseseti.org/e/q00505/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 21.9 against 21.21)
- q00507 (first set, HIP40774, 2264.889 MHz, https://coldcaseseti.org/e/q00507/): 55% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 17.19 against 16.65)
- q00509 (first set, HIP12097, 2266.320 MHz, https://coldcaseseti.org/e/q00509/): 57% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 16.14 against 13.95)
- q00523 (first set, HIP50341, 2289.088 MHz, https://coldcaseseti.org/e/q00523/): 50% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 15.88 against 8.95)
- q00524 (first set, HIP42080, 2500.181 MHz, https://coldcaseseti.org/e/q00524/): 70% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 92.0 against 19.46)
- q00526 (first set, HIP49841, 2264.815 MHz, https://coldcaseseti.org/e/q00526/): 55% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 28.96 against 19.17)
- q00533 (first set, HIP35550, 2272.531 MHz, https://coldcaseseti.org/e/q00533/): 55% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 15.48 against 13.54)
- q00540 (first set, HIP51814, 2413.985 MHz, https://coldcaseseti.org/e/q00540/): 62% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 83.93 against 19.92)
- q00541 (first set, HIP40774, 2272.876 MHz, https://coldcaseseti.org/e/q00541/): 51% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 22.52 against 13.94)
- q00580 (first set, HIP99427, 2250.198 MHz, https://coldcaseseti.org/e/q00580/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.86 against 17.59)
- q00581 (first set, HIP7918, 2229.392 MHz, https://coldcaseseti.org/e/q00581/): 98% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 5.21 against 4.52)
- q00590 (first set, HIP86742, 1708.522 MHz, https://coldcaseseti.org/e/q00590/): 51% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 35.87 against 17.21)
- q00598 (first set, Hip103039, 1153.651 MHz, https://coldcaseseti.org/e/q00598/): 83% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 18.05 against 6.77)
- q00599 (first set, HIP11783, 2491.804 MHz, https://coldcaseseti.org/e/q00599/): 52% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 76.72 against 3.89)
- q00606 (first set, Hip42080, 1427.765 MHz, https://coldcaseseti.org/e/q00606/): 67% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 53.88 against 3.62)
- q00614 (first set, HIP86282, 2500.372 MHz, https://coldcaseseti.org/e/q00614/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 90.44 against 4.93)
- q00624 (first set, HIP24786, 2227.486 MHz, https://coldcaseseti.org/e/q00624/): 59% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.35 against 18.37)
- q00627 (first set, HIP1242, 1696.644 MHz, https://coldcaseseti.org/e/q00627/): 51% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 15.12 against 13.05)
- q00632 (first set, HIP102851, 2253.914 MHz, https://coldcaseseti.org/e/q00632/): 58% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 16.61 against 15.68)
- q00645 (first set, HIP59496, 1492.610 MHz, https://coldcaseseti.org/e/q00645/): 70% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 78.69 against 40.65)
- q00654 (first set, HIP8051, 2412.011 MHz, https://coldcaseseti.org/e/q00654/): 82% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 22.44 against 9.22)
- q00655 (first set, HIP117795, 2497.652 MHz, https://coldcaseseti.org/e/q00655/): 91% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 10.13 against 7.37)
- q00664 (first set, HIP27207, 2495.519 MHz, https://coldcaseseti.org/e/q00664/): 56% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 111.87 against 8.72)
- q00665 (first set, HIP51248, 1695.063 MHz, https://coldcaseseti.org/e/q00665/): 50% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 31.16 against 30.96)
- q00675 (first set, HIP99452, 1378.020 MHz, https://coldcaseseti.org/e/q00675/): 67% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.39 against 4.6)
- q00678 (first set, HIP58576, 2215.481 MHz, https://coldcaseseti.org/e/q00678/): 52% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 16.93 against 12.55)
- q00733 (first set, HIP114622, 1345.805 MHz, https://coldcaseseti.org/e/q00733/): 96% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 4.42 against 3.63)
- q00745 (first set, Hip54426, 1489.731 MHz, https://coldcaseseti.org/e/q00745/): 55% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 113.1 against 77.0)
- q00753 (first set, HIP21029, 2500.147 MHz, https://coldcaseseti.org/e/q00753/): 75% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 32.6 against 6.92)
- s3r166 (second set, HIP74981, 1381.069 MHz, https://coldcaseseti.org/s/s3r166/): 50% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 2351.06 against 898.07)
- s4a006 (third set, HIP51547, 1402.303 MHz, https://coldcaseseti.org/t/s4a006/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 12.1 against 10.46)
- s4a015 (third set, HIP111170, 1452.786 MHz, https://coldcaseseti.org/t/s4a015/): 51% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 24.53 against 9.11)
- s4a024 (third set, HIP39157, 1140.373 MHz, https://coldcaseseti.org/t/s4a024/): 52% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 5.67 against 5.43)
- s4a037 (third set, HIP5799, 1538.152 MHz, https://coldcaseseti.org/t/s4a037/): 66% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 7.22 against 6.66)
- s4a039 (third set, HIP85295, 2266.844 MHz, https://coldcaseseti.org/t/s4a039/): 61% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 8.2 against 7.45)
- s4a048 (third set, HIP86722, 2206.558 MHz, https://coldcaseseti.org/t/s4a048/): 56% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 16.17 against 15.56)
- s4a073 (third set, HIP80366, 1956.232 MHz, https://coldcaseseti.org/t/s4a073/): 98% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 4.12 against 4.08)
- s4a079 (third set, HIP677, 2481.958 MHz, https://coldcaseseti.org/t/s4a079/): 53% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 20.44 against 9.56)
- s4a083 (third set, HIP57494, 2263.817 MHz, https://coldcaseseti.org/t/s4a083/): 60% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 79.74 against 77.14)
- s4a094 (third set, Gj412a, 2248.569 MHz, https://coldcaseseti.org/t/s4a094/): 100% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 4.15 against 3.79)
- s4a101 (third set, HIP116727, 2263.794 MHz, https://coldcaseseti.org/t/s4a101/): 50% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 16.63 against 14.5)
- s4a121 (third set, HIP116727, 2266.661 MHz, https://coldcaseseti.org/t/s4a121/): 99% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 3.24 against 2.91)
- s4a154 (third set, HIP41307, 1813.866 MHz, https://coldcaseseti.org/t/s4a154/): 55% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 13.39 against 7.88)
- s4a155 (third set, HIP117795, 2497.534 MHz, https://coldcaseseti.org/t/s4a155/): 76% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 12.69 against 10.08)
- s4a156 (third set, Hip54426, 1492.660 MHz, https://coldcaseseti.org/t/s4a156/): 55% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 92.15 against 62.61)
- s4a197 (third set, HIP98416, 2482.119 MHz, https://coldcaseseti.org/t/s4a197/): 60% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 39.56 against 8.31)
- s4a227 (third set, HIP194, 1135.909 MHz, https://coldcaseseti.org/t/s4a227/): 55% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 22.12 against 20.2)
- s4a240 (third set, HIP54651, 1633.460 MHz, https://coldcaseseti.org/t/s4a240/): 57% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 20.19 against 17.71)
- s4a254 (third set, HIP114570, 1626.599 MHz, https://coldcaseseti.org/t/s4a254/): 97% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 4.26 against 4.23)
- s4a265 (third set, HIP9829, 2212.209 MHz, https://coldcaseseti.org/t/s4a265/): 56% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 8.97 against 8.75)
- s4a273 (third set, Hip62956, 1125.422 MHz, https://coldcaseseti.org/t/s4a273/): 67% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 27.34 against 4.07)
- s4a275 (third set, HIP77257, 2417.067 MHz, https://coldcaseseti.org/t/s4a275/): 60% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 21.5 against 20.26)
- s4a282 (third set, HIP54651, 1633.483 MHz, https://coldcaseseti.org/t/s4a282/): 59% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 14.63 against 9.69)
- s4a289 (third set, HIP31703, 1353.292 MHz, https://coldcaseseti.org/t/s4a289/): 93% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 28.32 against 5.86)
- s4a303 (third set, Hip42080, 1499.153 MHz, https://coldcaseseti.org/t/s4a303/): 67% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 48.1 against 4.29)
- s4a308 (third set, HIP41307, 1813.838 MHz, https://coldcaseseti.org/t/s4a308/): 51% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 13.81 against 9.53)
- s4a311 (third set, HIP77725, 2032.166 MHz, https://coldcaseseti.org/t/s4a311/): 72% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 43.4 against 3.88)
- s4a319 (third set, HIP21029, 2491.331 MHz, https://coldcaseseti.org/t/s4a319/): 82% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 14.02 against 5.1)
- s4a327 (third set, HIP64577, 1617.929 MHz, https://coldcaseseti.org/t/s4a327/): 59% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.14 against 3.87)
- s4a330 (third set, HIP64577, 1617.253 MHz, https://coldcaseseti.org/t/s4a330/): 71% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 18.67 against 4.34)
- s4a338 (third set, HIP77725, 2026.188 MHz, https://coldcaseseti.org/t/s4a338/): 69% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 26.93 against 4.01)
- s4a345 (third set, HIP113421, 1722.044 MHz, https://coldcaseseti.org/t/s4a345/): 58% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.83 against 21.11)
- s4a359 (third set, HIP48477, 2609.526 MHz, https://coldcaseseti.org/t/s4a359/): 61% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 39.15 against 29.43)
- s4a363 (third set, HIP15457, 2234.531 MHz, https://coldcaseseti.org/t/s4a363/): 52% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 12.03 against 9.21)
- s4a372 (third set, HIP21818, 2481.795 MHz, https://coldcaseseti.org/t/s4a372/): 90% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 6.44 against 4.21)
- s4a375 (third set, Hip62956, 1125.281 MHz, https://coldcaseseti.org/t/s4a375/): 74% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 27.55 against 9.34)
- s4a384 (third set, HIP194, 1135.893 MHz, https://coldcaseseti.org/t/s4a384/): 57% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 23.3 against 20.21)
- s4a386 (third set, HIP86282, 2482.430 MHz, https://coldcaseseti.org/t/s4a386/): 82% of the track's power is in one time sample, but the track still stands above its controls without it (S/N 16.87 against 4.09)

The sets as files: https://coldcaseseti.org/data/ledger.json, https://coldcaseseti.org/data/second.json, https://coldcaseseti.org/data/third.json
What the fields mean: https://github.com/luizpersechini/cold-case-seti/blob/main/docs/dataset.md
The rules in use and their error rates: https://coldcaseseti.org/rules/
The rules as code: https://github.com/luizpersechini/cold-case-seti/blob/main/coldcase/triage.py; how test signals are planted: https://github.com/luizpersechini/cold-case-seti/blob/main/coldcase/controls.py
How D17 and D18 were tested: https://github.com/luizpersechini/cold-case-seti/blob/main/docs/notebook.md

## What to do

Propose one rule that would close some of these signals as local interference, or show with measurements that an idea for one does not work. Both are accepted and credited alike.

What a proposal must hold (the fields are in desk/HANDIN.md, `rule`):
1. The pattern: what the rule measures and every limit as a number, so that a program can decide it from the public recordings with no judgement left to a reader.
2. The risk: which signal from the star the rule would wrongly close, and why its limits keep that out. A rule is only as good as this answer.
3. The test: which test signals to plant, where and how many, and the result that passes, as numbers. Write the bar before you look at any result.
4. What you tried: the rule's measurement on at least three cases that other rules closed, by id, with the numbers. Cases of this unit do not count here.

The open signals above are not a test. Whoever writes a rule while looking at them already knows them, so a rule that closes them proves nothing; only planted signals judge it. Do not tune limits until the list closes.

What happens to a hand-in: ACCEPTED means the proposal is well formed and can be tested, nothing more. It closes no signal and changes no rule. We then write the rule as code, run the test with planted signals as we did for D17 and D18 (docs/notebook.md), and publish the result whichever way it goes; a rule that passes is credited to you on the rules page. We test one accepted proposal at a time, so a result can take days. This unit stays open after a hand-in is accepted: another account may hand in measurements showing that an accepted proposal does not work (`about` names its file), and that is credited like a proposal.

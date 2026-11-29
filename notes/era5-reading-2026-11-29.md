# Which network forecast is graded: NCEP (91.4% no El Nino), not the ERA5 cross-check

Added 2026-11-29 after a reader-style check (a web summary had quoted 81.4% instead of 91.4%).

arXiv:2602.14773 (Ludescher, Meng, Fan, Bunde & Schellnhuber 2026) gives two network numbers:

* **NCEP/NCAR Reanalysis 1 (the method's own data set, used for every earlier real-time forecast):**
  no El Nino onset in 2026, with 32/35 = 91.4% probability (Introduction and Sec. 2.2). This is the
  forecast graded in `GRADING.md` and in the real-time record, and it is the network signal the
  authors use in their combined 37.5% forecast (8.6% = 1 - 91.4%, Sec. 2.3).
* **ERA5 (a supplementary check, Sec. 2.3):** the network signal only partly crossed its
  thresholds. Read strictly it predicts no El Nino with 48/59 = 81.4% probability; read liberally it
  gives an 81.25% chance of an El Nino. The authors say they will quantify this "in future work".

So the ERA5 run was ambiguous and, on the liberal reading, pointed the right way. That does not
change any grade here (the graded forecast is the NCEP one the authors issued as their network
forecast), but it is fair to the authors to say so: their own cross-check hinted at the event.

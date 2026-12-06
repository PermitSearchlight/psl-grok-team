# Work queue scheduler

Bots tag work with a **category** and a **size**; `workq_schedule.py` computes the due time, so bots never guess.
Examples: an outside message is due by 15:45 in the recipient's time zone minus the work time (S=30 min, M=2 h, L=6 h);
a pipeline failure is immediate; an entry for the shared decision document rides the nightly merge.

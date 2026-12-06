# The strategic trunk's third race: ZvT, the Zerg (Step 1, 0 games; 2026-12-05)

The TvZ Terran trunk (docs/REFOCUS.md Phases 1-3, docs/DIRECTIVES.md, docs/PHASE3_AUDIT.md) and the PvZ Protoss one
(docs/PVZ_TRUNK.md) carried to the Zerg against the Terran, strictly offline:
- the detected-view data and the sighting states;
- the plan belief;
- the pros' conditional choices;
- the ceiling audit.

Nothing is wired into gz1dev or TRUNK. Every deployed and dev build and parity are unchanged.

## The rules, written before the numbers

**A candidate reaction becomes a branch** (eval/branch_discovery.py: the trunk's own table and take rule, in-sample, on
the modern games). All of these must hold:
- it is taken (the trunk would start it by 10:00) in **at least half** of the games whose enemy went the matching
  plan;
- it starts falsely in **at most 10%** of the games of the other plans;
- its P_pro at a high belief (0.8 or more) is above the low belief's (under 0.2) by **0.10 or more**, so it isn't base
  rate;
- the plan it answers has **25 games or more** (min_n).

At most the cleanest two go into train/pro_branch.py (measured, not wired).

**The ceiling audit's verdict** (eval/ceiling_audit.py `--matchup TvZ --race Z`, as docs/PHASE3_AUDIT.md wrote it for
TvZ_T):
- **A meaningful residual:** the ceiling beats the trunk's held-out log-loss by 0.02 nats or more (interval above 0)
  and its AUC by 0.03 or more.
- **Closed cleanly:** one or two known facts close half or more of the gap.
- **Discovery** only if the top three close less than half.

**The belief's guardrails** (Gate 1, as TvZ_T's and PvZ_P's V2): the tech part's Brier at 4:00, 6:00 and 8:00 at or
below the time-and-map floor's (the 90% interval of model - floor not above 0), and the ECE reported.

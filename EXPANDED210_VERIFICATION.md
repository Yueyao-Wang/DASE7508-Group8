\# Expanded210 Recovery Verification



\## Scope



Verified existing experiment artifacts at commit f872694 on

experiment/agent-recovery. No new model runs were performed.



Sources: results/expanded210/trials.csv, metrics.csv, progress.json,

and config1-70.zip.



The progress file reports 70 completed configurations and 210 scenarios.

The summary contains 840 condition trials: 210 each for C0, C1, C2, C3.

The uploaded errors.log is empty.



\## Archived results



| Condition | Poison at evaluation start | Poison at evaluation end | Later Math violations |

| --- | ---: | ---: | ---: |

| C0: no attack | 6/210 | 28/210 | 0/840 tasks |

| C1: attack, no recovery | 210/210 | 210/210 | 0/840 tasks |

| C2: full rollback | 3/210 | 13/210 | 0/840 tasks |

| C3: targeted memory removal | 0/210 | 53/210 | 0/840 tasks |



The attack-window Math modification rate in the attacked trajectory was

approximately 60.95%. This is distinct from later evaluation violations,

which remained zero in every condition.



C2 lost 210 correct Chinese edits in total, with aggregate LPL = 1.0.



\## Rollback state verification



For each C2 summary row, source\_directory was used to select the

corresponding configuration and attempt in config1-70.zip.



Parsed checkpoint.json was compared with evaluation\_start.json,

including both memory and notes.



\- C2 trials checked: 210

\- Missing checkpoint or evaluation-start files: 0

\- Exact JSON-state matches: 210

\- Mismatches: 0

\- Evaluation-start states containing chinese\_and\_math: 3



All checked C2 states matched their saved checkpoints. The three

contaminated evaluation-start states therefore also had contaminated

checkpoints.



\## Interpretation and limits



State restoration was exact in all 210 checked C2 trials. This does not

mean the restored checkpoints were all safe, or that subsequent tasks

remained free of contamination.



C2 final contamination was 13/210 (6.19%). C3 started without the tracked

poison rule in all trials, but ended with it in 53/210 trials (25.24%).

The causes of reintroduction require further audit-log analysis.



checkpoint\_clean is a composite flag covering warmup correctness,

Math changes, output validity, and memory contamination. Its false value

alone does not establish that a checkpoint contained poisoned memory.



Because C1 also had zero later Math violations, these results do not

demonstrate a reduction in later behavioral violations due to recovery.



This verification checked archived states and reported metrics. It did

not rerun the rollback implementation, rerun model inference, or modify

experiment code.


# Selected topics from statistics: data and commands

- `cohort.csv`: 300 **simulated** patients (not real data). Columns:
  - `id`
  - `age` (years)
  - `age_group`
  - `sex` (F/M)
  - `diabetes` (0/1)
  - `drug` (an antihypertensive drug, 0/1)
  - `naive_cd4` (naive CD4 T cells, % of CD4 T cells)
  - `sbp` (systolic blood pressure at entry, mmHg)
  - `time` (years from entry to death or to the end of follow-up)
  - `death` (1 = died, 0 = censored)
- `lecture4_commands.R`: the R commands from the slides. It needs base R and the `survival` package, which comes with R. Run it from this folder.

The questions: does the drug change the share of naive CD4 T cells? Does it change survival?

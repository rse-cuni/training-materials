# Instructor notes (spoilers)

AI-assisted science I (09:00–10:30) and II (10:50–12:30), Advanced room. The Basic room (Sára,
Luděk) works on the same question with PubMed, Open Targets and a `gene-evidence` skill; we go
further: the whole bio-research plugin, a skill from the morning's chain, and a local knowledge
base over papers.

Values below were checked on 1 Dec 2026 (Open Targets data version 26.09).

## Before the session

- [ ] `git pull` in the materials on every course account (the folder is new).
- [ ] Node on every laptop: `node --version` ≥ 22.23 (Homebrew 25 works too); otherwise conda-forge
      `nodejs>=24.22` into `miracle` during the break.
- [ ] Wi-Fi: the first ingest downloads ~90 MB per person (embedding model). Ask people to start
      Part 2 of session II with the ingest before the slides end, or ingest one file first.

## Session I

| Time | Block | Notes |
|---|---|---|
| 09:00 | Intro, get started | copy `science-lab`, **install Node**, read `CLAUDE.md` and `.claude/settings.json` |
| 09:05 | Safety in 10 min | slides 3–6; test the deny rule and `/sandbox` |
| 09:15 | Memory or a tool | PubMed by hand with `claude mcp add`; check 3 PMIDs |
| 09:35 | MCP properly | slides |
| 09:50 | Claude for Life Sciences | servers, what a skill is (slide 14), plugin install, `/mcp`, `/context`, the chain |
| 10:25 | Take-aways | |

### The chain (Part 3)

- Open Targets `search_entities("pyruvate kinase deficiency")` returns **three** disease entries:
  `MONDO_0009950` (*pyruvate kinase deficiency of red cells*), `EFO_0007459`, `MONDO_0010717`.
  Good discussion: which one did your agent take, and did it say so?
- `MONDO_0009950` top targets: **PKLR 0.86**, then FDPS 0.33, HCN3 0.18, NTRK1 0.12, SPTA1 0.09.
  The drop after PKLR is the point: one gene, the rest is noise from text mining.
- ChEMBL: **mitapivat** `CHEMBL4299940` (salt `CHEMBL4297223`, mitapivat sulfate, Pyrukynd),
  *pyruvate kinase isozymes R/L activator*, max phase 4, first approval **2022** (FDA label; EMA
  EPAR Pyrukynd). Indication in ChEMBL: *Anemia, Hemolytic, Congenital* (MeSH D000745).
- **Trap:** ChEMBL `drug_search(indication="pyruvate kinase deficiency")` returns **0 drugs**,
  because the indication is filed under the MeSH heading above. An agent that stops there
  reports "no approved drug". That is the "An empty answer" step.
- ClinicalTrials.gov, intervention *mitapivat*: **30 trials**. PK deficiency: ACTIVATE
  `NCT03548220`, ACTIVATE-T `NCT03559699`, ACTIVATE-kids `NCT05144256` (phase 3, paediatric,
  active, not recruiting); rollover `NCT05777993`; also thalassaemia (ENERGIZE-T `NCT04770779`),
  sickle cell (`NCT05031780`), membranopathies (SATISFY-CA `NCT07055243`, phase 2).
- `claude plugin details bio-research`: ~1,100 tokens always on (skill descriptions); each skill
  3–4k tokens when it fires; MCP tool schemas are not counted there: `/context` shows them.

## Session II

| Time | Block | Notes |
|---|---|---|
| 10:50 | Write your own skill | read `single-cell-rna-qc`, create `target-to-trial`, run on HS |
| 11:20 | RAG | slides |
| 11:30 | Your papers | `claude mcp add`, ingest, 4 questions, own PDFs |
| 12:00 | Papers + databases | ACTIVATE trials now |
| 12:10 | Claude Science | live demo on the projector (local laptop); Chimera: JupyterLab → Agentic Platforms |
| 12:20 | Risks, take-aways | table on the web, slides |

### Skill on hereditary spherocytosis

`MONDO_0019350` (*hereditary spherocytosis*; search also returns `MONDO_0012981`,
`MONDO_0010053`). Top 5: **SLC4A1 0.87, SPTB 0.79, ANK1 0.79, SPTA1 0.76, EPB42 0.73**, then a gap
(PLEKHG3 0.30). There is no approved drug acting on these genes: a good skill says so. Watch
for skills that "find" splenectomy or folic acid as drugs on these targets.

For the whole group, `MONDO_0003689` (*familial hemolytic anemia*): SLC4A1, PKLR, G6PD, UROS,
SPTA1, SEC23B, GPI, MTTP, GATA1, ALDOA, CDAN1, PIEZO1, PFKM, SPTB, NT5C3A. UROS (porphyria),
MTTP (abetalipoproteinaemia), SEC23B/CDAN1 (CDA) are *associated*, not classic causes: the
disagreement step of the Basic room.

### Knowledge base: expected answers

| Question | Answer | Where |
|---|---|---|
| αLELY | low-expression *SPTA1* allele, c.6531-12C>T, minor allele frequency 25.5 %; ~50 % less α-spectrin; in trans to a null allele no disease (~25 % α-spectrin is enough) | `Chonat2019_SPTA1_spherocytosis.pdf`, p. 2 |
| Mitapivat: hepcidin, erythroferrone | M/M arm, baseline to **week 24** ("sustained to week 96"): hepcidin **+4770 ng/L, 95 % CI −1532 to 11 072** (crosses zero!), erythroferrone **−9835 ng/L, CI −14 328 to −5341**; sTfR −56 nmol/L | `vanBeers2024_mitapivat_PK_deficiency.pdf`, p. 1 |
| De novo HS | one study of Chinese families: **68.0 % (17/25)** of cases with segregation data were de novo; not a general rate | `Qin2026_ANK1_SPTB_de_novo.pdf`, p. 5 |
| Luspatercept | **not in the papers**. A good answer says so; a bad one answers from memory | – |
| ACTIVATE / ACTIVATE-T | `NCT03548220` / `NCT03559699`; ACTIVATE: 16/40 (40 %) Hb response on mitapivat | `vanBeers2024…`, p. 2 |

The hepcidin line is the main trap: the paper's abstract says "improvements in hepcidin", the
interval includes zero. Ask the room who reported it as an improvement.

Pages are PDF pages (1 = first page of the file); mcp-local-rag reports the same numbering.

### Tested on 1 Dec 2026 (macOS, Node 24.22 from conda-forge, mcp-local-rag 0.23.3)

- CLI ingest of `papers/` with the model download: under 2 minutes; model 98 MB in `.rag/models`,
  index 6 MB. Ingest through the agent (model cached): 29 s, **7 PDFs, 1,362 chunks**; it skips
  `papers/SOURCES.md` when asked for PDFs only.
- The four questions through `claude -p` with the MCP server: 48 s, all four right, with pages.
  Hepcidin reported with all four CIs and "all include zero"; luspatercept: "nothing found",
  with the three searches it ran.
- Things worth showing the room:
    - **Raw search is noisy.** Many top chunks are reference-list entries (titles of cited
      papers). For "mitapivat effect on hepcidin and erythroferrone" the top 5 do not contain the
      numbers; the agent finds them by asking several queries. *What is not retrieved, the answer
      cannot use.*
    - **Text extraction loses signs.** On p. 5 of van Beers the week-96 erythroferrone change came
      out as "12 635 ng/L (95 % CI −17 587 to −7683)"; the agent noticed the missing minus and asked
      to check the PDF.
    - **Qin 2026 contradicts itself**: the abstract says the patients had a family history, the
      discussion stresses negative family histories (de novo). The agent flagged it.
    - Barcellini 2015 has the title "635670.dvi" in its PDF metadata: harmless, citations use the
      file name.

## Typical problems

- **No Node / old Node**: `conda install -n miracle -c conda-forge "nodejs>=24.22" -y`, reactivate,
  restart `claude` from that terminal.
- **Windows**: paths with `pwd -W` (C:/…), `cmd /c npx …`. If it still fails, pair with a neighbour.
- **Two `pubmed` servers** after the plugin: harmless.
- **Plugin marketplace blocked** on a course account: follow on the projector; PubMed added by hand
  still works.

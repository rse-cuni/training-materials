# science-lab (Advanced)

Practice folder for **AI-assisted science I and II (Advanced)**. Instructions are on the course
page.

| Path | What it is |
|---|---|
| `CLAUDE.md` | Rules for every task in this folder: what may be cited, what is read-only |
| `.claude/settings.json` | Permission rules: `data/` and `papers/` can't be edited, no `chmod`, no `rm` |
| `data/cbc_samples.csv` | Synthetic blood counts: 18 patients, 4 visits each. No real patient data |
| `papers/` | Seven open-access (CC BY) papers on inherited haemolytic anaemia; add your own PDFs here. Sources in `papers/SOURCES.md` |

During AI-assisted science I you add:

- the PubMed MCP server and the bio-research plugin (literature and databases);
- `literature.md` and `targets.md`, with sources you checked yourself.

During AI-assisted science II you add:

- a skill in `.claude/skills/`;
- the local knowledge base (`mcp-local-rag`, index in `.rag/`) over `papers/`, and `answers.md`.

Keep this folder for AI-assisted science II.

CC BY 4.0, Charles University. The papers keep their own CC BY licences (see `papers/SOURCES.md`).

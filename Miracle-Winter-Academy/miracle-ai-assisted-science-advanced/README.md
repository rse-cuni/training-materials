# AI-assisted science I and II (Advanced)

MIRACLE Winter Academy 2026, Wednesday 2 December, Advanced track. Instructions for participants
are on the course page: *AI-assisted science I* and *II*, Advanced tab.

| Path | What it is |
|---|---|
| `science-lab/` | The practice folder participants copy to `~/miracle-academy/science-lab` |
| `ai_assisted_science_advanced.pptx` / `.pdf` | Slides for both sessions |
| `INSTRUCTORS.md` | Timings, expected answers, traps (spoilers) |

What the sessions use:

- **Claude for Life Sciences**: the `bio-research` plugin from
  [anthropics/knowledge-work-plugins](https://github.com/anthropics/knowledge-work-plugins)
  (PubMed, Open Targets, ChEMBL, ClinicalTrials.gov and more, as MCP servers).
- **mcp-local-rag** ([shinpr/mcp-local-rag](https://github.com/shinpr/mcp-local-rag), MIT,
  pinned to 0.23.3): a local knowledge base over PDFs. Needs Node.js 22.23+ (conda-forge
  `nodejs`).
- `skill-creator` from the official Claude Code plugins.

The Basic track of the same sessions is in `../miracle-ai-assisted-science-basics/`.

CC BY 4.0, Charles University. The papers in `science-lab/papers/` keep their own CC BY licences.

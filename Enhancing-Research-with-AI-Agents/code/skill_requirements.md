# Research Project Assistant — Skill Brief

## Project context

The project is a Python pipeline for analysing changes in extreme-heat-day frequency. It includes:

- data loading, validation and preparation;
- configurable experiment parameters in `config.yaml`;
- scientific calculations;
- bootstrap simulations that can be split into independent batches;
- aggregation of simulation results and generation of summary tables and figures.

The skill should use the repository itself as the source of truth. It should inspect the actual files and configuration rather than assume that this brief fully describes the current implementation.

## What the skill should teach the agent to do

### 1. Understand the existing project

- Inspect the repository structure and identify the purpose of the main modules.
- Understand how data, configuration, processing, simulation and analysis fit together.
- Consult existing documentation and code when unsure.
- Do not duplicate code documentation unnecessarily; focus on how to use the project correctly.

### 2. Prepare experiment configuration

- Translate the researcher's request into the parameters supported by the existing configuration.
- Identify which values are already defined and which need to be supplied.
- Prefer existing configuration options over unnecessary changes to source code.
- Check that selected locations, models, periods and other values are consistent with the available data and project configuration.
- Validate the completed configuration before suggesting that the experiment is ready to run.

### 3. Ask instead of guessing

- Do not invent missing scientific or methodological choices.
- If a required value is missing, ambiguous or cannot be safely inferred, ask the researcher a clear, specific question.
- Explain briefly why the information is needed.
- Distinguish between:
  - information explicitly provided by the researcher;
  - defaults already defined by the project;
  - values inferred from available project data;
  - decisions that still require the researcher's input.
- Do not silently replace unavailable models, periods, locations or parameters with alternatives.
- Do not present an assumption as if it were a researcher's decision.

### 4. Check readiness before execution

- Summarise the proposed experiment configuration for the researcher.
- Highlight any assumptions, defaults or unresolved decisions.
- Check that required input files and configuration fields are present.
- Do not launch an experiment while required scientific decisions remain unresolved.

## Expected outcome

When using the skill, the agent should be able to take a researcher's high-level experiment request, inspect the existing project, prepare a consistent configuration, identify missing information, and ask the researcher for decisions rather than making them up.
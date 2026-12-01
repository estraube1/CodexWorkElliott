# CodexWorkElliott
CodexWorkElliott

## Figma morning brief

The GitHub Actions workflow runs at 2:05, 2:35, 3:05 and 3:35 a.m. Pacific on weekdays. Each pass reads public references on metric definitions, Sigma workbooks and evaluating AI tools and the most recent cached brief. The four passes explore opportunities, compare solutions, challenge assumptions and rank the morning recommendations. The jobs finish between passes so they use runner time only while working. GitHub may delay scheduled jobs. A scheduled job that starts outside the window skips inference.

Open **Actions → Figma morning brief** and select the latest successful pass. The run summary contains the brief and the downloadable artifact is retained for 30 days. If a pass fails, the previous successful pass still has its own brief.

To activate, place the workflow on the repository’s default branch with GitHub Actions enabled. The runner uses llama.cpp and the public Qwen2.5 3B Instruct model. Inference uses Actions runner minutes. Changes to the agent or workflow on main and **Run workflow** each trigger an immediate decision brief. In public repositories, GitHub may disable schedules after 60 days of repository inactivity.

To personalize the recommendations, set the optional repository Actions variable `FIGMA_FOCUS` to a role and one or two priorities suitable for readers of this repository. The default covers the Sales Ops data center of excellence. Monday focuses on metric definitions, Tuesday on Sigma dashboards, Wednesday on ChatGPT prototypes, Thursday on testing leader-built tools and Friday on deciding which prototypes to maintain. The model receives that context, public excerpts and the previous brief. People with repository access can read the output.

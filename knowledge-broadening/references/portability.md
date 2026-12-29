# Host capabilities and safe fallback (v2.2)

The canonical skill is an Agent Skills directory, independent of model vendor. Its workflow needs text interaction plus access to the relevant local or attached reference files. It needs no API key, external database, network access to start, installed Python, MCP server, or background process. Honor host permissions and user choices. Resource paths are relative to the skill directory; the checkpoint is external user data, not a bundled asset.

## Capability decision table

| Capability | If present and authorized | If missing, denied, or uncertain |
|---|---|---|
| Skill/resource loading | Read the mode reference and only the needed bank items; resolve paths from SKILL.md's folder | Ask for relevant attachment or pasted excerpt; use unscored practice until scoring criteria are available |
| Live research | Verify changing/niche facts and cite actual consulted sources | Choose stable concepts and labelled hypothetical examples; explicitly flag unverified specifics or defer rather than invent citations, recent facts or data |
| Visual renderer | Native map/chart/image/diagram, evidence caption | Text flow, ASCII diagram or Markdown table explaining the same relationship |
| Interactive form | Open text that returns actual responses to the agent | Ask one ordinary text question; accept text, unsure or skip. Button/MCQ only as requested fallback, not baseline |
| Python / shell | Run optional local calculator using authorized assessment file; check its output | Manually apply frozen 0–3 marks and formula; show raw marks and coverage, label manual calculation; don't claim execution |
| Durable storage | With consent, write/update the chosen learner checkpoint; verify successful write | Session only; output minimized copyable JSON on request; ask learner to attach/paste it when returning |
| Scheduler / notifications | Only after learner requests and host offers a suitable authorized capability; confirm time/zone, cadence, destination, reset/stop and actual task creation | On-demand sessions, optionally suggest user-set reminder; no claim that daily push is active |

Capabilities are independent. A model with a shell but no network can run diagnostic scoring offline; a chat with no shell may still teach and score using pasted rubrics. Do not install dependencies or change host configuration just to add richer UI. Never infer access or consent from a host name. A scheduled run also needs access to the current consented checkpoint and delivery destination; if unavailable, don't fabricate progress or send duplicates.

## Portable resume

In the next compatible host, load the same skill directory and provide only the learner-controlled JSON when the learner wants continuity. Reconcile IDs and preserve locked raw evidence per [checkpoint.md](checkpoint.md). Do not assume conversation memory, access to files in another host, subscription entitlements or previously scheduled notifications carry over. Never put learner files into the sharable skill directory.

## No-tool example (illustrative workflow, not a measured runtime test)

- Learner: "Start a broadening plan; I can answer freely but can't use forms." Ask a brief preference question and one open baseline prompt if the canonical bank is accessible. If it's not, explain that a short unscored sample can start now. No options or rubric before an attempt.
- Learner: "Skip today." Preserve unassessed status, no zero. Resume later.
- Learner: "Teach me why queues grow." Explain with a labelled hypothetical `arrivals (12/hr) → service (10/hr) → backlog (+2/hr)` and one open transfer question. No browser, image or external data required.
- Learner: "Calculate the domain result." If raw independent marks are L1 2/3, L2 3/3, L3 missing, manually report 2/3 coverage and possible bounds 51.7–91.7%; no overall. This example is not the learner's score.
- Learner: "Export and notify me tomorrow." Offer a copyable minimized checkpoint and, if no real scheduling capability exists, say a manual reminder is needed. Do not imply a task or file was created.


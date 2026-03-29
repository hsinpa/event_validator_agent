---
trigger: always_on
---

The repository is made with python uv
When in doubt, execute with prefix ./.venv/Scripts/python.exe

Pipeline Overview
Phase 1: DATA LOADING & VALIDATION
Phase 2: TREND COMPUTATION (per event)
Phase 3: NEWS VERIFICATION (per event, web search)
Phase 4: CORRELATION SYNTHESIS (per event)

Phase Execution Rules
Rule 1: One phase at a time
Do NOT begin Phase N+1 until Phase N is complete

Rule 2: Per-event iteration
Phases 2–4 are executed per event row. Process one event at a time through all three phases before moving to the next event. This keeps context focused and avoids confusion.
For event_1:
  → Phase 2 (compute trend)
  → Phase 3 (verify news)
  → Phase 4 (correlate)
For event_2:
  → Phase 2 → Phase 3 → Phase 4
...
Rule 3: Checkpoint format
After each phase, present results in this format:
## [Phase Name] — Complete

**Event:** [event description]
**Key Findings:**
- [finding 1]
- [finding 2]

**Status:** Ready to proceed to [next phase name]

Rule 4: Error handling
If any phase encounters a problem (missing data, no search results, ambiguous trend):

Stop immediately
Describe the problem clearly
Suggest options (skip event, adjust parameters, ask user for input)
Wait for user decision before continuing
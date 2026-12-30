# UI handoff
Vanilla HTML/CSS/ES modules, Python stdlib reverse proxy. No changes to the existing rendering engine or approved presets. The branch is independent; do not merge before integration. The production UI only displays server-reported states. Legacy engine detection is not v1 readiness. The approved narration preview is hash-gated and missing assets remain unavailable. Local imports are labeled separately from generated outputs.

Verified: 9 Python HTTP integration tests, 5 JS tests, syntax checks. Test backend is a fixture only. Browser smoke test could not launch (Chromium binary missing). No actual engine connection, rendered video or Safari validation in this branch.

Next: engine implements API.md and returns real stage events, stable job IDs, output IDs and checkpoint-aware recovery. Run an actual short production, verify media playback/download on desktop and phone, then consider merging. See CHECKLIST.md.

## Integration milestone
The cinematic-engine branch now provides a real local v1 API. UI adds Load approved episode, limits generation to the exact available script, and disables unsupported duration/voice options. Six JS tests and nine gateway tests passed. Independent real abbreviated 2-part smoke (144×256, 2fps, two scene fixtures) via HTTP gateway passed verified MP4 range retrieval. Not the final episode; no browser/Safari or Mac test. Keep branches independent until full production and browser playback are verified.



## Integrated review branch (2026-12-31)
Same-checkout launcher and actual single/two-part API rendering smoke verified. Supported Narration/Visual beats; general prompts unsupported. See ../LOCAL_STUDIO.md. Browser/Mac verification and full production render pending. 9 HTTP and 6 JS tests passed.

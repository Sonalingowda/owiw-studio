# UI handoff
Vanilla HTML/CSS/ES modules, Python stdlib reverse proxy. No changes to the existing rendering engine or approved presets. The branch is independent; do not merge before integration. The production UI only displays server-reported states. Legacy engine detection is not v1 readiness. The approved narration preview is hash-gated and missing assets remain unavailable. Local imports are labeled separately from generated outputs.

Verified: 9 Python HTTP integration tests, 5 JS tests, syntax checks. Test backend is a fixture only. Browser smoke test could not launch (Chromium binary missing). No actual engine connection, rendered video or Safari validation in this branch.

Next: engine implements API.md and returns real stage events, stable job IDs, output IDs and checkpoint-aware recovery. Run an actual short production, verify media playback/download on desktop and phone, then consider merging. See CHECKLIST.md.

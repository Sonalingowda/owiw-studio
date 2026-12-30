# Studio UI checklist (independent branch)
Completion: 7/10 (70%). Only implemented and checked tasks count.
- ✅ Inspect repository and isolate changes on studio-ui; no engine edits.
- ✅ Versioned localhost gateway and capability checks (Python integration tests).
- ✅ Validate generation inputs and locked preset identifiers (Python and JS tests).
- ✅ Model real job-stage, output and recovery states (JS tests).
- ✅ Proxy MP4 ranges and download responses (HTTP fixture integration tests, not a live rendered movie).
- ✅ Guard private narrator preview, reject unsupported engine and avoid fabricated progress (Python tests).
- ✅ Document startup, contract, limitations and validation (README, API, HANDOFF).
- 🔄 Script editor, saved presets, history, advanced controls and preview implemented; browser layout/playback smoke test unavailable locally.
- ⚠️ Live Claude engine endpoint, idempotency, generation and actual retry/resume not integrated.
- ⬜ Verify production preview and download on M1/Safari and deploy only after integration.

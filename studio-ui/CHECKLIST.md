# Studio UI checklist (independent branch)
Completion: 8/10 (80%). Only implemented and checked tasks count.
- ✅ Inspect repository and isolate changes on studio-ui; no engine edits.
- ✅ Versioned localhost gateway and capability checks (Python integration tests).
- ✅ Validate generation inputs and locked preset identifiers (Python and JS tests).
- ✅ Model real job-stage, output and recovery states (JS tests).
- ✅ Proxy MP4 ranges and download responses (HTTP fixture integration tests, not a live rendered movie).
- ✅ Guard private narrator preview, reject unsupported engine and avoid fabricated progress (Python tests).
- ✅ Document startup, contract, limitations and validation (README, API, HANDOFF).
- 🔄 Script editor, saved presets, history, advanced controls and preview implemented; browser layout/playback smoke test unavailable locally.
- ✅ Live cinematic-engine endpoint connected through the UI gateway: real abbreviated Blender/Kokoro/FFmpeg two-part smoke with duplicate request ID, validated combined MP4 and 206 byte-range retrieval. Recovery state tested; full interrupted render recovery remains unverified.
- ⬜ Verify production preview and download on M1/Safari and deploy only after integration.



## Integrated review branch (2026-12-31)
Same-checkout launcher and actual single/two-part API rendering smoke verified. Supported Narration/Visual beats; general prompts unsupported. See ../LOCAL_STUDIO.md. Browser/Mac verification and full production render pending. 9 HTTP and 6 JS tests passed.

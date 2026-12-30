# OWIW Studio UI
Independent UI on the studio-ui branch. No npm packages, no paid APIs. Python 3.10+ and a current browser; Node.js 18+ for JS tests.

From repository root: `python3 studio-ui/server.py`. Open http://127.0.0.1:8767. The upstream loopback engine defaults to port 8766; see server.py for configuration. The cinematic-engine branch now provides a compatible loopback API in owiw-cinematic/engine_api.py. Run it from its own checkout with Blender, FFmpeg, the approved Kokoro weights and dependencies installed, then open this UI. Load approved episode populates the only production script currently supported. Arbitrary prompts, single-video mode and custom duration/voice settings remain unavailable. Never treats a test fixture as a production job. An existing MP4 can be explicitly imported for local preview.

Tests:
```
python3 -m unittest discover -s studio-ui/tests -p 'test_*.py'
node --test studio-ui/tests/test_model.mjs
```



## Integrated review branch (2026-12-31)
Same-checkout launcher and actual single/two-part API rendering smoke verified. Supported Narration/Visual beats; general prompts unsupported. See ../LOCAL_STUDIO.md. Browser/Mac verification and full production render pending. 9 HTTP and 6 JS tests passed.

# OWIW Studio UI
Independent UI on the studio-ui branch. No npm packages, no paid APIs. Python 3.10+ and a current browser; Node.js 18+ for JS tests.

From repository root: `python3 studio-ui/server.py`. Open http://127.0.0.1:8767. The upstream loopback engine defaults to port 8766; see server.py for configuration. The UI shows unavailable until the engine implements API.md. Never treats a test fixture as a production job. An existing MP4 can be explicitly imported for local preview.

Tests:
```
python3 -m unittest discover -s studio-ui/tests -p 'test_*.py'
node --test studio-ui/tests/test_model.mjs
```

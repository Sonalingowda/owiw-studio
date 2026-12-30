# Engine interface v1 (implemented approved-episode subset)
The UI gateway is localhost-only; the rendering service is independent. Never publish local files, narrator secrets, or model assets to a public API. JSON requests/responses, UTF-8. Return non-2xx with a readable error message when a request cannot be fulfilled. See server.py and public/model.mjs for exact validation.

- GET /api/v1/capabilities: api_version (1), ready (boolean), features (supported episode_modes, aspect_ratios and optional controls), preset_ids (array of verified IDs), message. Only claim ready with actual assets and worker.
- POST /api/v1/jobs: request_id, script, episode_mode, presets, settings. Deduplicate request_id; return durable job. Use approved assets exactly; reject unsupported settings. Duration is per part.
- GET /api/v1/jobs: {jobs:[...]}.
- GET /api/v1/jobs/{id}: job id, title, episode_mode, created_at, state, stages (script, scenes, animation, narration, editing, export), optional measured progress_percent, message/error, retryable/resumable flags, outputs. Each output has id, part, status, width, height, duration_seconds. Mark ready only when complete and readable. Never estimate progress from elapsed time.
- POST /api/v1/jobs/{id}/retry or /resume: request_id; only expose if safe; resume uses checkpointed work and retry must not silently reuse invalid frames.
- GET /api/v1/jobs/{id}/outputs/{output_id}: completed MP4 with correct content type and Range support. No placeholders. Combined output only if actually assembled.
 
The real cinematic-engine adapter adds features.script_mode=approved_episode_only, capabilities.approved_script, and features.duration_seconds=[60]. The UI loads the exact approved script, and the engine refuses unsupported prompts. The gateway passed live abbreviated two-part generation and byte-range retrieval; production full episode and browser playback still need validation. Stage counts are per active part; actual durations follow speech.


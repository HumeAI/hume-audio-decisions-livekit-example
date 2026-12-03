# Agent instructions

Before writing code that calls the Audio Decisions API, read https://dev.hume.ai/audio-decisions/docs/for-coding-agents.md. For any other Audio Decisions page, find it in https://dev.hume.ai/audio-decisions/llms.txt and fetch its Markdown by adding .md to the page URL. The LiveKit integration is described at https://dev.hume.ai/audio-decisions/docs/integrations/livekit.md. For a LiveKit Agents page, find it in https://docs.livekit.io/llms.txt and fetch its Markdown the same way.

`audio_decisions.py` is the plugin that sends the caller's audio to the Audio Decisions API with `hume.DecisionModel` from `livekit-plugins-hume`, and `agent.py` is the voice agent that uses it.

## Commands

1. `uv sync` installs the agent's dependencies and the development tools.
2. `lk agent console` starts the agent in the terminal. It needs the LiveKit CLI, and the agent reads `HUME_API_KEY`, `LIVEKIT_URL`, `LIVEKIT_API_KEY` and `LIVEKIT_API_SECRET` from the environment or from `.env.local`.
3. `uv run ruff format --check`, `uv run ruff check` and `uv run mypy .` are the checks CI runs.

## Rules

1. `requirements.txt` is exported from `uv.lock` for pip users, and CI fails when the two differ. After any change to `uv.lock`, run:

   ```bash
   uv export --locked --format requirements-txt --no-dev --no-hashes --output-file requirements.txt
   ```

2. Fix the code rather than adding `# type: ignore`, `# noqa`, or exceptions to the ruff or mypy configuration.
3. Never write an API key into the repository.

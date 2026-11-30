# hume-audio-decisions-livekit-example

A LiveKit voice agent that you talk to from the terminal. It uses OpenAI for speech-to-text, the LLM, and text-to-speech, and runs in LiveKit's [console mode](https://docs.livekit.io/agents/server/startup-modes/#console-mode), which doesn't connect to a LiveKit server.

## Prerequisites

1. Python 3.10 to 3.14. [uv](https://docs.astral.sh/uv/) installs the version in `.python-version` for you.
2. The [LiveKit CLI](https://docs.livekit.io/reference/developer-tools/livekit-cli/#install-the-cli), which runs the agent in console mode. On macOS, run `brew install livekit-cli`.
3. A microphone and speakers.
4. An [OpenAI API key](https://platform.openai.com/api-keys).

## Getting started

1. Clone the repository:

   ```bash
   git clone https://github.com/HumeAI/hume-audio-decisions-livekit-example.git
   cd hume-audio-decisions-livekit-example
   ```

2. Install the dependencies with uv:

   ```bash
   uv sync
   ```

   Or with pip, after checking that `python3 --version` reports 3.10 to 3.14:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

3. Copy the example environment file and set your OpenAI API key in `.env.local`:

   ```bash
   cp .env.example .env.local
   ```

   A key exported in your shell takes precedence over the file.

4. Start the agent:

   ```bash
   lk agent console
   ```

   It introduces itself, then listens. Press Ctrl+C to stop it.

## Development

1. `uv run ruff format --check` checks formatting, and `uv run ruff format` applies it.
2. `uv run ruff check` lints.
3. `uv run mypy .` type checks.

## License

[MIT](LICENSE)

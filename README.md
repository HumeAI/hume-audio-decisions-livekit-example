# Audio Decisions in LiveKit

A LiveKit voice agent that you talk to from the terminal. When you stop speaking, the agent asks the [Audio Decisions API](https://dev.hume.ai/audio-decisions/docs/overview) questions about how you sound, and the LLM sees the answers beside your transcript. The agent does this with a small plugin, `audio_decisions.py`, which follows the [LiveKit integration page](https://dev.hume.ai/audio-decisions/docs/integrations/livekit) and sends its requests with `hume.DecisionModel` from [LiveKit's Hume plugin](https://github.com/livekit/agents/tree/main/livekit-plugins/livekit-plugins-hume).

## Prerequisites

1. Python 3.10 to 3.14. [uv](https://docs.astral.sh/uv/) installs the version in `.python-version` for you.
2. A microphone, and headphones so the agent doesn't hear its own voice.
3. An API key from the [API keys page](https://cloud.hume.ai/settings/organization/api-keys) of the Hume Platform. Your organization needs access to the Audio Decisions API. If requests return 403, request access through the [contact form](https://www.hume.ai/contact-form).
4. A [LiveKit Cloud](https://cloud.livekit.io/) project. The agent's speech-to-text, LLM, and text-to-speech run through [LiveKit Inference](https://docs.livekit.io/agents/models/inference/), which uses the project's API key.

## Getting started

1. Install the LiveKit CLI, which runs the agent in [console mode](https://docs.livekit.io/agents/server/startup-modes/#console-mode): on your machine, with your microphone and speakers, without joining a LiveKit room. On macOS:

   ```bash
   brew install livekit-cli
   ```

   For Linux and Windows, see [Install the CLI](https://docs.livekit.io/reference/developer-tools/livekit-cli/#install-the-cli).

2. Clone the repository:

   ```bash
   git clone https://github.com/HumeAI/hume-audio-decisions-livekit-example.git
   cd hume-audio-decisions-livekit-example
   ```

3. Install the dependencies with uv:

   ```bash
   uv sync
   ```

   Or with pip, after checking that `python3 --version` reports 3.10 to 3.14:

   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   pip install -r requirements.txt
   ```

4. Copy the example environment file:

   ```bash
   cp .env.example .env.local
   ```

   In `.env.local`, set `HUME_API_KEY` to your Hume API key, and set `LIVEKIT_URL`, `LIVEKIT_API_KEY`, and `LIVEKIT_API_SECRET` from your project's settings in LiveKit Cloud. A value exported in your shell takes precedence over the file.

5. Start the agent:

   ```bash
   lk agent console
   ```

   It introduces itself, then listens. Press `q` to stop it.

## Talking to the agent

1. Speak, then pause. When your turn ends, the agent logs what the LLM receives: the reading, then your words, as in `User: ([frustration value=0.82],[speakers one=0.97, two=0.02],[intelligibility value=2.9]) This is the third time I've asked.`
2. The agent asks for one decision of each kind. `frustration` is a probability, and its value estimates the share of raters who would say you sound frustrated, from 0 to 1. `speakers` is a choice about how many voices are in your audio, shown as its two likeliest options with their probabilities. Without headphones it can count the agent's own voice. `intelligibility` is a score, shown as a position from 0 (almost none of the speech can be understood) to 3 (all of it). `INSTRUCTIONS` tells the LLM what to do with each: acknowledge frustration at 0.6 or above, answer only you when a second voice is likely, and confirm what it heard when intelligibility is below 1.5.
3. `(no reading)` means the turn has no answer. Either Hume didn't answer within 2 seconds of you stopping, which is logged as a warning, or the request failed, which is logged as an error, or Hume answered none of the decisions, which is logged as a warning for each. `401` in that error means the Hume API key is wrong, and `403` means your organization lacks Audio Decisions access. The agent keeps running without readings until you fix the key.
4. A turn also has no reading, and nothing is logged, when it holds no new speech. That happens when part of your transcript arrives after LiveKit has ended the turn, and becomes a turn of its own.
5. A short reply such as "Yes." is still sent, since each clip starts half a second before you speak, but readings are most reliable with at least 5 seconds of speech.

## How it works

1. `Assistant.stt_node` passes your audio through `AudioDecisions.listen` on its way to speech-to-text. `listen` yields every frame unchanged and keeps the last 5 seconds.
2. `AudioDecisions` listens for the session's `user_state_changed` event. Each time you stop speaking, it cuts a clip from the audio it kept: at most 5 seconds, starting no earlier than half a second before your first speech of the turn. It sends the clip with `hume.DecisionModel` from a background task. A newer clip replaces a request that is still running.
3. While the agent can't be interrupted, such as during its first 3 seconds of speech in a session while echo cancellation warms up, LiveKit by default sends speech-to-text silence in place of your audio. That speech never becomes a turn, so when the agent stops, `AudioDecisions` drops that speech's clip and starts the next clip after it.
4. LiveKit calls `Assistant.on_user_turn_completed` before the LLM replies. It awaits `AudioDecisions.reading` and puts the reading at the head of your message. A request gives up 2 seconds after you stop speaking, and the reply goes ahead without a reading.
5. `INSTRUCTIONS` tells the LLM how to read the reading and what to do with each signal.
6. The session turns off preemptive generation, because a reply that starts before the reading is in your message is discarded when the message changes.

## Adapt it

1. To ask something else, change a decision in `DECISIONS`, or add more, and describe each in `INSTRUCTIONS`. Each name appears in the reading. See [Writing questions](https://dev.hume.ai/audio-decisions/docs/writing-questions).
2. The thresholds are in `INSTRUCTIONS`. Set yours from your own calls, as in [Setting thresholds](https://dev.hume.ai/audio-decisions/docs/interpreting-answers#setting-thresholds).
3. To add Audio Decisions to your own agent, install `livekit-plugins-hume` 1.9.1 or later, copy `audio_decisions.py`, create an `AudioDecisions` for your session as `entrypoint` does, turn off preemptive generation as `entrypoint` does, and add the two methods that `Assistant` overrides.
4. Any LiveKit Inference model, or a LiveKit plugin for a provider you have an account with, can replace the models in `entrypoint`.

## Development

1. `uv run ruff format --check` checks formatting, and `uv run ruff format` applies it.
2. `uv run ruff check` lints.
3. `uv run mypy .` type checks.

## License

[MIT](LICENSE)

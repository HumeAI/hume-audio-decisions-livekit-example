import logging
from collections.abc import AsyncGenerator, AsyncIterable

from dotenv import load_dotenv
from livekit import rtc
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    ModelSettings,
    TurnHandlingOptions,
    cli,
    inference,
    llm,
    stt,
)

from audio_decisions import AudioDecisions

load_dotenv(".env.local")

logger = logging.getLogger("agent")

DECISIONS: dict[str, llm.Decision] = {
    "frustration": llm.Probability("Does the speaker sound frustrated?"),
    "speakers": llm.Choice(
        "How many distinct speakers are there?",
        # An option's description is optional.
        options={"one": "", "two": "", "three_or_more": ""},
    ),
    "intelligibility": llm.Score(
        "How much of the speaker's speech can a listener understand?",
        levels=["Almost none", "Some", "Most", "All"],
    ),
}

INSTRUCTIONS = """\
You are a helpful assistant in a voice conversation. Your responses will be spoken \
aloud, so avoid emojis, bullet points, or other formatting that can't be spoken. Keep \
your responses brief.

Each user message starts with a reading of how the user sounded, in parentheses, such \
as ([frustration value=0.12],[speakers one=0.98, two=0.01],[intelligibility \
value=2.8]). The user's words follow it. The user never sees the reading, so don't \
mention it or its numbers. (no reading) means there is none for that message.

frustration is the estimated share of raters who would say the user sounded \
frustrated, from 0 to 1. If it is 0.6 or above, acknowledge once that the user sounds \
frustrated, then focus on helping.

speakers is how many distinct voices were in the user's audio, with how likely each \
count is. If two or three_or_more is 0.5 or above, someone near the user may be \
talking too: answer only what the user asked you, and if the words seem meant for \
someone else, ask whether they're talking to you.

intelligibility is how much of the user's speech a listener could understand, as a \
position on a scale from 0 (almost none) to 3 (all). It is a measure, not a \
confidence, so a low value is a real reading. If it is below 1.5, the transcription \
may be wrong: say back what you heard and ask the user to confirm or repeat it before \
acting on it.
"""


class Assistant(Agent):
    def __init__(self, audio_decisions: AudioDecisions) -> None:
        super().__init__(instructions=INSTRUCTIONS)
        self._audio_decisions = audio_decisions

    def stt_node(
        self, audio: AsyncIterable[rtc.AudioFrame], model_settings: ModelSettings
    ) -> AsyncGenerator[stt.SpeechEvent, None]:
        return Agent.default.stt_node(
            self, self._audio_decisions.listen(audio), model_settings
        )

    async def on_user_turn_completed(
        self, turn_ctx: llm.ChatContext, new_message: llm.ChatMessage
    ) -> None:
        reading = await self._audio_decisions.reading()
        new_message.content = [f"{reading} {new_message.text_content}"]
        logger.info("User: %s", new_message.text_content)


server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    session = AgentSession[None](
        stt=inference.STT(model="assemblyai/assemblyai-stt-3-7-realtime-agent"),
        llm=inference.LLM(model="google/gemma-4-31b-it"),
        tts=inference.TTS(
            model="fishaudio/s2.1-pro",
            voice="fa4c9eb3dccc4806b382b40d61c6b10a",
        ),
        turn_handling=TurnHandlingOptions(
            turn_detection=inference.TurnDetector(),
            # A preemptive reply starts before the reading is in the caller's message,
            # and LiveKit discards it when the message changes.
            preemptive_generation={"enabled": False},
        ),
    )

    audio_decisions = AudioDecisions(session, DECISIONS)

    await session.start(agent=Assistant(audio_decisions), room=ctx.room)

    await session.generate_reply(instructions="Introduce yourself to the user.")


if __name__ == "__main__":
    cli.run_app(server)

from dotenv import load_dotenv
from livekit.agents import (
    Agent,
    AgentServer,
    AgentSession,
    JobContext,
    TurnHandlingOptions,
    cli,
)
from livekit.plugins import openai

load_dotenv(".env.local")

INSTRUCTIONS = (
    "You are a helpful assistant in a voice conversation. Your responses will be "
    "spoken aloud, so avoid emojis, bullet points, or other formatting that can't be "
    "spoken. Keep your responses brief."
)

server = AgentServer()


@server.rtc_session()
async def entrypoint(ctx: JobContext) -> None:
    session = AgentSession[None](
        stt=openai.STT(),
        llm=openai.LLM(),
        tts=openai.TTS(),
        # Adaptive interruption handling, the default, needs LiveKit Cloud credentials.
        turn_handling=TurnHandlingOptions(interruption={"mode": "vad"}),
    )

    await session.start(agent=Agent(instructions=INSTRUCTIONS), room=ctx.room)

    await session.generate_reply(instructions="Introduce yourself to the user.")


if __name__ == "__main__":
    cli.run_app(server)

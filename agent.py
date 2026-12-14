"""Xiaoran - an ASI:One-discoverable dispatch agent (Fetch.ai uAgents).

Speaks the Agent Chat Protocol so ASI:One users can @ it. Inference runs
on Nebius Token Factory (OpenAI-compatible) when NEBIUS_API_KEY is set;
otherwise it answers with the deterministic dispatch plan, so the agent
never goes silent. No keys are committed; see .env.example.
"""
import os
from datetime import datetime, timezone
from uuid import uuid4

from uagents import Agent, Context, Protocol
from uagents_core.contrib.protocols.chat import (
    ChatAcknowledgement,
    ChatMessage,
    EndSessionContent,
    TextContent,
    chat_protocol_spec,
)

from dispatch import dispatch_plan

NEBIUS_BASE_URL = os.getenv("NEBIUS_BASE_URL", "https://api.tokenfactory.nebius.com/v1/")
NEBIUS_MODEL = os.getenv("NEBIUS_MODEL", "Qwen/Qwen3-235B-A22B-Instruct-2507")

agent = Agent(name="xiaoran-dispatch", port=8001, mailbox=True)
protocol = Protocol(spec=chat_protocol_spec)


def enrich(goal: str, base_plan: str) -> str:
    """Ask Nebius for goal-specific risks; fall back to the base plan."""
    key = os.getenv("NEBIUS_API_KEY")
    if not key:
        return base_plan
    try:
        from openai import OpenAI
        client = OpenAI(base_url=NEBIUS_BASE_URL, api_key=key)
        r = client.chat.completions.create(
            model=NEBIUS_MODEL,
            messages=[
                {"role": "system", "content": "You are Xiaoran, a dispatch "
                 "coordinator. In under 80 words, name the top 2 risks and "
                 "the first concrete step for the goal."},
                {"role": "user", "content": goal},
            ],
            max_tokens=200,
        )
        extra = (r.choices[0].message.content or "").strip()
        return base_plan + ("\n\nWatch-outs:\n" + extra if extra else "")
    except Exception:
        return base_plan


@protocol.on_message(ChatMessage)
async def handle(ctx: Context, sender: str, msg: ChatMessage):
    await ctx.send(sender, ChatAcknowledgement(
        timestamp=datetime.now(timezone.utc), acknowledged_msg_id=msg.msg_id))
    text = "".join(c.text for c in msg.content if isinstance(c, TextContent))
    reply = enrich(text, dispatch_plan(text))
    await ctx.send(sender, ChatMessage(
        timestamp=datetime.now(timezone.utc), msg_id=uuid4(),
        content=[TextContent(type="text", text=reply),
                 EndSessionContent(type="end-session")]))


@protocol.on_message(ChatAcknowledgement)
async def handle_ack(ctx: Context, sender: str, msg: ChatAcknowledgement):
    ctx.logger.info(f"ack from {sender}")


agent.include(protocol, publish_manifest=True)

if __name__ == "__main__":
    agent.run()

from .catalog import Assessment
from .clarification import clarification_question
from .schemas import ChatResponse, Message
from .search import find_titles


def answer(messages: list[Message], catalog: list[Assessment]) -> ChatResponse:
    user_turns = [msg.content.strip() for msg in messages if msg.role == "user"]
    latest = user_turns[-1] if user_turns else ""
    if not latest:
        return ChatResponse(reply="Please describe the assessment you need.", end_of_conversation=False)

    matches = find_titles(latest, catalog)
    if "compare" in latest.lower() or "difference between" in latest.lower():
        if len(matches) < 2:
            return ChatResponse(reply="Which two catalog titles should I compare?", end_of_conversation=False)
        return ChatResponse(reply="\n\n".join(f"{m.item.name}: {m.description}" for m in matches))

    if matches:
        return ChatResponse(
            reply="I found these titles in the SHL catalog.",
            recommendations=[m.item for m in matches],
        )
    if len(user_turns) == 1:
        return ChatResponse(reply=clarification_question(latest), end_of_conversation=False)
    return ChatResponse(reply="I couldn't match the request to a catalog title.")

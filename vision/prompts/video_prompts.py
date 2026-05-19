FRAME_TEXT_PROMPT = "Extract all visible text from this frame."
FRAME_REDDIT_PROMPT = "If this frame shows a Reddit post screenshot, identify visible post metadata."
FRAME_ENTITY_PROMPT = "List dish names, venue names, and comments visible in this frame."
FRAME_NULL_POLICY_PROMPT = "Return null for anything not visible."


def combined_video_prompt() -> str:
    return "\n".join(
        [
            FRAME_TEXT_PROMPT,
            FRAME_REDDIT_PROMPT,
            FRAME_ENTITY_PROMPT,
            FRAME_NULL_POLICY_PROMPT,
            "Respond as compact JSON with keys: visible_text, post_metadata, entities.",
        ]
    )


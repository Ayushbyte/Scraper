VISIBLE_TEXT_PROMPT = "Extract all visible text from this image."
REDDIT_METADATA_PROMPT = "Identify any subreddit post metadata visible in this screenshot."
ENTITY_PROMPT = "List all dish names, place names, and user comments visible."
NULL_POLICY_PROMPT = "Return null for anything not visible."


def combined_image_prompt() -> str:
    return "\n".join(
        [
            VISIBLE_TEXT_PROMPT,
            REDDIT_METADATA_PROMPT,
            ENTITY_PROMPT,
            NULL_POLICY_PROMPT,
            "Respond as compact JSON with keys: visible_text, post_metadata, entities.",
        ]
    )


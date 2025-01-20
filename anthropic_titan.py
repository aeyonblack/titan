import anthropic
from prompt import *

client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-3-opus-20240229",
    max_tokens=4096,
    temperature=0,
    system="Only reply with json, no extra words or text, just the correct json format, a list of question objects as provided in the message prompt.",
    messages=[
        {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": user_prompt
                }
            ]
        }
    ]
)

print(message.content)

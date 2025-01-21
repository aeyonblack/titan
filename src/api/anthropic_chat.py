import json
import anthropic
from prompt import *
from utils.json_parser import parse_message_json

client = anthropic.Anthropic()

message = client.messages.create(
    model="claude-3-5-sonnet-20241022",
    max_tokens=8192,
    temperature=0,
    system=system_prompt,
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

try:
    parsed_data = parse_message_json(message.content[0].text, "../out/maths/grade12_p1")
    print(f"Successfully saved JSON to questions.json")
except (ValueError, json.JSONDecodeError) as e:
    print(f"Error: {str(e)}")


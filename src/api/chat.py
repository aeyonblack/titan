from openai import OpenAI
from utils.json_encoder import save_to_json_file
from api.prompt import *

client = OpenAI()

client.beta

completion = client.beta.chat.completions.parse(
    model="gpt-4o-mini",
    messages=[
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ],
    response_format=Questions
)

questions = completion.choices[0].message.parsed

save_to_json_file(questions, "questions.json")

print(questions)

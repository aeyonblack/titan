from openai import OpenAI
client = OpenAI()

completion = client.chat.completions.create(
    model="o1-mini-2024-09-12",
    messages=[
        {"role": "system", "content": "You are a helpful assistant."},
        {
            "role": "user",
            "content": "Write a haiku about recursion in programming."
        }
    ],
    
)

print(completion.choices[0].message.content)
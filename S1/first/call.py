from common.helper import client, MODEL3

# reads your API key from the environment
response = client.chat.completions.create(
    model=MODEL3,
    messages=[
        {"role": "system", "content": "You are a witty travel guide."},
        {"role": "user",   "content": "Suggest one thing to do in Bangalore."},
    ],
)
print(response.choices[0].message.content)


# now OpenAI() finds the key automatically — no key in your code 🎉
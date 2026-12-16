from common.helper import client, MODEL1, MODEL2


def battle(prompt):
    msgs = [{"role": "user", "content": prompt}]

    # Model A — OpenAI's GPT
    a = client.chat.completions.create(model=MODEL1, messages=msgs)

    # Model B — Llama on Groq (same code, different brain!)
    b = client.chat.completions.create(model=MODEL2, messages=msgs)

    return a.choices[0].message.content, b.choices[0].message.content
# …now we wrap this in Gradio with two columns + thumbs up/down 👇


def ask(client, model, prompt):
    r = client.chat.completions.create(
        model=model, messages=[{"role": "user", "content": prompt}])
    return r.choices[0].message.content

def battlefunc(prompt):
    a = ask(client, MODEL1, prompt)
    b = ask(client, MODEL2, prompt)
    return a, b
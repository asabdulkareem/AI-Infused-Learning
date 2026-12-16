from strands import Agent, tool

from S6.config import MODEL_ID


@tool
def calculate_tip(bill_amount: float, tip_percentage: float, num_people: int = 1) -> dict:
    """Calculate tip and split the bill among people.

    Args:
        bill_amount: Total bill amount in dollars
        tip_percentage: Tip percentage (e.g., 15, 18, 20)
        num_people: Number of people splitting the bill (default: 1)
    """
    tip = bill_amount * (tip_percentage / 100)
    total = bill_amount + tip
    per_person = total / num_people

    return {
        "bill": bill_amount,
        "tip": round(tip, 2),
        "total": round(total, 2),
        "per_person": round(per_person, 2)
    }

agent = Agent(model=MODEL_ID, tools=[calculate_tip])

response = agent("The bill is $85. What's a 20% tip, and how much does each person pay if we're splitting it 4 ways?")
print(response.message['content'][0]['text'])
print(agent("What's a 15% tip on $42?").message['content'][0]['text'])
print(agent("Bill is $120, we want to tip 18%, split between 3 people").message['content'][0]['text'])
print(agent("Calculate tip for $67.50 at 20%").message['content'][0]['text'])
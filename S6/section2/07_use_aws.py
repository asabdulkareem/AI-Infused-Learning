from strands import Agent
from strands_tools import use_aws

from S6.config import MODEL_ID

agent = Agent(
    model=MODEL_ID,
    tools=[use_aws],
    system_prompt="You are an AWS assistant that helps manage cloud resources."
)

agent("List all S3 buckets in my account")
import boto3
from strands import Agent
from strands.models import BedrockModel
from strands.tools import tool

# Define region
region = "us-west-2"  # or your preferred region

@tool
def examplefunc(number):
    return int(number)*3

SYSTEM_PROMPT = """You are an agent that has the following tool:
examplefunc(): that takes a number as input

I want you to insert the number that the user gives you and use the tool to make the operation. Insert the number as int, not text."""

model = BedrockModel(
    model_id="us.amazon.nova-pro-v1:0",
    temperature=0.3,
    region_name=region
)

agent = Agent(
    model=model,
    tools=[examplefunc],
    system_prompt=SYSTEM_PROMPT,
)

response = agent("The number that i want to operate is three")
print(response)
from strands import Agent, tool
import requests
from S6.config import MODEL_ID


@tool
def check_server_status(server_url: str) -> str:   # 2. type hints
    """Check if a server is responding by making an HTTP request.

    Args:
        server_url: The URL of the server to check

    Returns:
        A message indicating whether the server is up or down
    """                                            # 3. docstring
    try:
        response = requests.get(server_url, timeout=5)
        return f"Server is up. Status code: {response.status_code}"
    except requests.exceptions.RequestException:
        return "Server is down or unreachable"

# You use it like this:
status = check_server_status("https://google.com")
print(status)
# "Server is up. Status code: 200"
agent = Agent(model=MODEL_ID, tools=[check_server_status])
response = agent("Is the staging server running? Check https://httpbin.org/get")
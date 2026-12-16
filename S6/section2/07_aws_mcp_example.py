"""
Example: Using AWS MCP Server with Strands Agent

The AWS MCP Server runs as a separate process. This example shows how to:
1. Start the MCP server
2. Connect to it from your agent
3. Use AWS tools (S3, DynamoDB, Lambda, etc.)
"""

import os
import asyncio
from strands import Agent, tool
from strands.vended_tools import http_request
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from S6.config import MODEL_ID
import ast
import operator

# ============================================================
# Local tools (calculator, file_write)
# ============================================================
operators = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
}

@tool
def safe_eval(expression: str):
    """Evaluate a mathematical expression safely."""
    node = ast.parse(expression, mode='eval')
    def _eval_node(node):
        if isinstance(node, ast.Expression):
            return _eval_node(node.body)
        elif isinstance(node, ast.Num):
            return node.n
        elif isinstance(node, ast.BinOp):
            left = _eval_node(node.left)
            right = _eval_node(node.right)
            op_type = type(node.op)
            if op_type not in operators:
                raise ValueError(f"Unsupported operator: {op_type}")
            return operators[op_type](left, right)
        elif isinstance(node, ast.UnaryOp):
            operand = _eval_node(node.operand)
            if isinstance(node.op, ast.USub):
                return -operand
            elif isinstance(node.op, ast.UAdd):
                return +operand
            raise ValueError(f"Unsupported unary op: {node.op}")
        raise ValueError(f"Unsupported node type: {type(node)}")
    return _eval_node(node.body)

@tool
def file_write(content: str, filename: str = "output.txt"):
    """Write content to a file."""
    with open(filename, "w") as f:
        f.write(content)
    return f"Written to {filename}"


# ============================================================
# AWS MCP Server Integration
# ============================================================
async def create_aws_mcp_agent():
    """Create an agent with AWS MCP tools."""

    # Configure the MCP server connection
    server_params = StdioServerParameters(
        command="python",
        args=["-m", "awslabs.aws_api_mcp_server.server"],
        env={"AWS_REGION": "us-east-1", **os.environ}
    )

    # Connect to the MCP server
    async with stdio_client(server_params) as (read, write):
        async with ClientSession(read, write) as session:
            # Initialize the session
            await session.initialize()

            # List available tools from the MCP server
            tools_result = await session.list_tools()
            print("Available AWS MCP tools:")
            for tool in tools_result.tools:
                print(f"  - {tool.name}: {tool.description}")

            # Create a wrapper to call MCP tools
            @tool
            async def aws_mcp_tool(tool_name: str, **kwargs):
                """Call an AWS MCP server tool."""
                result = await session.call_tool(tool_name, kwargs)
                return result.content[0].text if result.content else str(result)

            # Create agent with both local and MCP tools
            agent = Agent(
                model=MODEL_ID,
                tools=[http_request, safe_eval, file_write, aws_mcp_tool],
                system_prompt="You help with AWS and data analysis tasks. Use aws_mcp_tool for AWS operations."
            )

            return agent, session


# ============================================================
# Simpler approach: Use boto3 directly (recommended for most cases)
# ============================================================
import boto3
from botocore.exceptions import ClientError

@tool
def list_s3_buckets():
    """List all S3 buckets in the account."""
    s3 = boto3.client('s3')
    try:
        response = s3.list_buckets()
        return [bucket['Name'] for bucket in response['Buckets']]
    except ClientError as e:
        return f"Error: {e}"

@tool
def read_s3_object(bucket: str, key: str):
    """Read an object from S3."""
    s3 = boto3.client('s3')
    try:
        response = s3.get_object(Bucket=bucket, Key=key)
        return response['Body'].read().decode('utf-8')
    except ClientError as e:
        return f"Error: {e}"

@tool
def write_s3_object(bucket: str, key: str, content: str):
    """Write an object to S3."""
    s3 = boto3.client('s3')
    try:
        s3.put_object(Bucket=bucket, Key=key, Body=content.encode('utf-8'))
        return f"Written to s3://{bucket}/{key}"
    except ClientError as e:
        return f"Error: {e}"

@tool
def list_dynamodb_tables():
    """List all DynamoDB tables."""
    dynamodb = boto3.client('dynamodb')
    try:
        response = dynamodb.list_tables()
        return response['TableNames']
    except ClientError as e:
        return f"Error: {e}"

@tool
def invoke_lambda(function_name: str, payload: dict = None):
    """Invoke a Lambda function."""
    lambda_client = boto3.client('lambda')
    try:
        import json
        response = lambda_client.invoke(
            FunctionName=function_name,
            Payload=json.dumps(payload or {}).encode('utf-8')
        )
        return response['Payload'].read().decode('utf-8')
    except ClientError as e:
        return f"Error: {e}"


# ============================================================
# Main: Create agent with boto3 tools (simpler, no MCP server needed)
# ============================================================
def create_agent_with_aws():
    """Create agent with direct AWS tools using boto3."""
    agent = Agent(
        model=MODEL_ID,
        tools=[
            http_request, 
            safe_eval, 
            file_write,
            list_s3_buckets,
            read_s3_object,
            write_s3_object,
            list_dynamodb_tables,
            invoke_lambda
        ],
        system_prompt="You help with AWS and data analysis tasks."
    )
    return agent


if __name__ == "__main__":
    os.environ["BYPASS_TOOL_CONSENT"] = "true"
    
    # Option 1: Simple boto3-based tools (recommended)
    agent = create_agent_with_aws()
    
    # Example usage
    agent("""
    List all S3 buckets in my account.
    Then create a test file with the bucket names.
    """)

    # Option 2: MCP Server (async, more complex)
    # asyncio.run(create_aws_mcp_agent())
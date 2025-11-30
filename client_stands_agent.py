# agent.py
import asyncio
from strands import Agent
from strands.tools.mcp import MCPClient
from mcp import stdio_client, StdioServerParameters

async def main():
    # 1. Define the connection to our local server.py
    # This tells Strands: "Run this python script to get tools"
    mcp_tool_client = MCPClient(
        lambda: stdio_client(
            StdioServerParameters(
                command="python", 
                args=["server.py"] # Ensure this path is correct
            )
        )
    )

    # 2. Create the Agent
    # By default, this uses Claude 3.5 Sonnet on AWS Bedrock
    agent = Agent(
        name="S3-Manager",
        tools=[mcp_tool_client], # We give it the MCP tools here
        system_prompt="You are a cloud admin. Use tools to answer questions."
    )

    # 3. Ask a question
    print("Agent is thinking...")
    response = await agent.invoke_async("Check my AWS account and list my S3 buckets.")
    
    # 4. Print the result
    print("\n--- AGENT RESPONSE ---")
    print(response.message)

if __name__ == "__main__":
    asyncio.run(main())
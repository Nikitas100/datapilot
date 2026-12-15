
import asyncio
import json
import sys
from pathlib import Path

from ollama import chat
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from agent.local_llm import MODEL_NAME


PROJECT_ROOT = Path(__file__).resolve().parents[1]
MAX_TOOL_ROUNDS = 5


SYSTEM_PROMPT = """
You are DataPilot, an AI data analyst.

You have access to tools for inspecting datasets, executing SQL,
listing available datasets, and searching documentation.

Rules:
1. Use execute_sql for questions requiring numerical analysis.
2. Use inspect_data to understand dataset columns and types.
3. Use list_datasets to discover available datasets.
4. Use search_docs when you need dataset documentation.
5. Never invent data, figures, or query results.
6. Base numerical answers only on actual tool results.
7. Use read-only SQL queries.
8. Explain your findings clearly and concisely.
"""


async def run_agent(question: str) -> str:
    """Run the local AI agent with access to MCP tools."""

    if not question or not question.strip():
        raise ValueError("Question cannot be empty.")

    server_params = StdioServerParameters(
        command=sys.executable,
        args=["-m", "mcp_server.server"],
        cwd=str(PROJECT_ROOT),
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:

            await session.initialize()

            print("\nConnected to DataPilot MCP server.")

            # Discover tools from the MCP server.
            mcp_response = await session.list_tools()
            available_tools = {
                tool.name: tool for tool in mcp_response.tools
            }

            print("\nAvailable tools:")
            for name in available_tools:
                print(f"- {name}")

            # Convert MCP tool schemas into Ollama tool definitions.
            ollama_tools = []

            for tool in mcp_response.tools:
                ollama_tools.append({
                    "type": "function",
                    "function": {
                        "name": tool.name,
                        "description": tool.description or "",
                        "parameters": tool.inputSchema,
                    },
                })

            messages = [
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": question,
                },
            ]

            # Agent loop: model -> tool -> result -> model.
            for round_number in range(MAX_TOOL_ROUNDS):

                print(f"\nAgent round {round_number + 1}...")

                response = chat(
                    model=MODEL_NAME,
                    messages=messages,
                    tools=ollama_tools,
                )

                messages.append(response.message)

                tool_calls = response.message.tool_calls or []

                # No tool requested: return the final answer.
                if not tool_calls:
                    return response.message.content or "No response generated."

                # Execute every tool requested by the model.
                for tool_call in tool_calls:

                    tool_name = tool_call.function.name
                    arguments = dict(tool_call.function.arguments)

                    if tool_name not in available_tools:
                        tool_output = f"Unknown tool: {tool_name}"
                    else:
                        print(f"\nCalling MCP tool: {tool_name}")
                        print("Arguments:", arguments)

                        try:
                            result = await session.call_tool(
                                tool_name,
                                arguments,
                            )

                            text_parts = [
                                item.text
                                for item in result.content
                                if hasattr(item, "text")
                            ]

                            tool_output = "\n".join(text_parts)

                            if getattr(result, "isError", False):
                                tool_output = f"Tool error: {tool_output}"

                            if not tool_output:
                                tool_output = "Tool returned no text result."

                        except Exception as error:
                            tool_output = f"Tool execution failed: {error}"

                    print("MCP result received.")

                    messages.append({
                        "role": "tool",
                        "tool_name": tool_name,
                        "content": tool_output,
                    })

            return (
                "I reached the maximum number of tool rounds. "
                "Please try a simpler question."
            )


async def main():
    question = (
        "Which region generated the highest total revenue? "
        "Calculate revenue for every region using the sales dataset. "
        "Show the results and identify the highest."
    )

    print("\nDataPilot is analysing your question...")

    answer = await run_agent(question)

    print("\n" + "=" * 50)
    print("DATAPILOT FINAL ANSWER")
    print("=" * 50)
    print(answer)


if __name__ == "__main__":
    asyncio.run(main())

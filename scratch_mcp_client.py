"""Minimal MCP client: starts policy_mcp over stdio and exercises tool, resource and prompt."""
import asyncio
import sys

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from pydantic import AnyUrl


async def main() -> None:
    server = StdioServerParameters(command=sys.executable,          # this venv's python
                                   args=["-m", "policy_mcp.server"])

    async with stdio_client(server) as (read, write):               # host starts server as a subprocess
        async with ClientSession(read, write) as session:
            await session.initialize()                              # protocol handshake

            tools = await session.list_tools()
            print("TOOLS:", [t.name for t in tools.tools])

            ok = await session.call_tool("get_policy", {"policy_number": "CVX-2026-0042"})
            print("\nget_policy(CVX-2026-0042)  isError =", ok.isError)
            print(ok.content[0].text)

            bad = await session.call_tool("get_policy", {"policy_number": "abc"})
            print("\nget_policy(abc)  isError =", bad.isError)
            print(bad.content[0].text)

            res = await session.read_resource(AnyUrl("policy://CVX-2026-0042/summary"))
            print("\nRESOURCE:", res.contents[0].text)

            prompt = await session.get_prompt("explain_policy", {"policy_number": "CVX-2026-0042"})
            print("\nPROMPT:", prompt.messages[0].content.text)


asyncio.run(main())
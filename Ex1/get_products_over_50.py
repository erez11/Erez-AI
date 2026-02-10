"""
Uses MCP to get products from the Products MCP server, filters to price > 50,
stores them in a list, and prints the list.
"""
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters, stdio_client


def get_server_path() -> str:
    """Path to the Products MCP server main.py (relative to this script)."""
    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(base, "main.py"))


async def main() -> None:
    server_main = get_server_path()
    if not os.path.isfile(server_main):
        print(f"Error: Server not found at {server_main}", file=sys.stderr)
        sys.exit(1)

    server_params = StdioServerParameters(
        command=sys.executable,
        args=[server_main],
    )

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()

            # Call get_products; if server supports min_price we could pass {"min_price": 50}
            result = await session.call_tool("get_products", {"min_price": 50})

            # Parse tool result: content is a list of parts, text is JSON
            if not result.content:
                print("No content returned from get_products.")
                return

            text = result.content[0].text if hasattr(result.content[0], "text") else str(result.content[0])
            try:
                products = json.loads(text)
            except json.JSONDecodeError:
                # Server might return structured result wrapped in {"result": [...]}
                data = json.loads(text)
                products = data.get("result", data) if isinstance(data, dict) else data

            if not isinstance(products, list):
                products = [products] if products is not None else []

            # Filter to price > 50 (in case server didn't support min_price)
            over_50: list[dict] = [
                p for p in products
                if isinstance(p, dict) and isinstance(p.get("price"), (int, float)) and p["price"] > 50
            ]

            print("Products over $50:")
            print(json.dumps(over_50, indent=2))


if __name__ == "__main__":
    asyncio.run(main())

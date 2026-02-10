"""
Uses MCP to get users 1 and 5 from the Users MCP server (Lab B),
stores them in an array, and prints the array.
"""
import asyncio
import json
import os
import sys

from mcp import ClientSession, StdioServerParameters, stdio_client



def get_users_server_path() -> str:
    """Path to the Lab B Users MCP server server.js."""
    base = os.path.dirname(os.path.abspath(__file__))
    return os.path.normpath(os.path.join(base, "..", "Lab B", "Users MCP Server", "server.js"))


def parse_tool_text(content_item) -> str:
    """Extract text from MCP tool result content item."""
    return content_item.text if hasattr(content_item, "text") else str(content_item)


async def main() -> None:
    print("[LOG] Starting get_users_1_and_5 script...")

    server_script = get_users_server_path()
    print(f"[LOG] Users MCP server path: {server_script}")

    if not os.path.isfile(server_script):
        print(f"Error: Server not found at {server_script}", file=sys.stderr)
        sys.exit(1)

    server_params = StdioServerParameters(
        command="node",
        args=[server_script],
    )
    print("[LOG] Connecting to Users MCP server (stdio)...")

    users_array: list[dict] = []

    async with stdio_client(server_params) as (read_stream, write_stream):
        async with ClientSession(read_stream, write_stream) as session:
            await session.initialize()
            print("[LOG] MCP session initialized.")

            for user_id in [1, 5]:
                print(f"[LOG] Calling getUser(id={user_id})...")
                result = await session.call_tool("getUser", {"id": user_id})
                if not result.content:
                    print(f"[LOG] No content for user {user_id}, adding error entry.")
                    users_array.append({"id": user_id, "error": "No content returned"})
                    continue
                text = parse_tool_text(result.content[0])
                try:
                    data = json.loads(text)
                    if isinstance(data, dict) and "error" in data:
                        print(f"[LOG] API error for user {user_id}: {data['error']}")
                        users_array.append({"id": user_id, "error": data["error"]})
                    else:
                        name = data.get("name", "?") if isinstance(data, dict) else "?"
                        print(f"[LOG] Fetched user {user_id}: {name}")
                        users_array.append(data)
                except json.JSONDecodeError:
                    print(f"[LOG] Failed to parse response for user {user_id}.")
                    users_array.append({"id": user_id, "raw": text})

    print(f"[LOG] Done. Array has {len(users_array)} user(s).")
    print("Users (1 and 5) in array:")
    print(json.dumps(users_array, indent=2))


if __name__ == "__main__":
    asyncio.run(main())

from typing import Any
import httpx
from mcp.server.fastmcp import FastMCP

# initialize the server
mcp = FastMCP("Products Service")
# api base
base_url = "https://fakestoreapi.com/products"


# define the methods
@mcp.tool()
async def get_products(min_price: float | None = None):
    """Returns products data from an external api. Pass min_price (e.g. 50) to get only products that cost more than that value."""
    async with httpx.AsyncClient() as client:
        response = await client.get(base_url)
        products = response.json()
    if min_price is not None:
        products = [p for p in products if isinstance(p.get("price"), (int, float)) and p["price"] > min_price]
    return products



if __name__ == "__main__":
    print("Starting name origin server...")
    mcp.run(transport='stdio')

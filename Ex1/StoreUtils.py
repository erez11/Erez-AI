from dataclasses import dataclass
from typing import Any


@dataclass
class Product:
    """Product model matching the Fake Store API product object."""

    id: int
    title: str
    price: float
    description: str
    category: str
    image: str
    rating: dict[str, Any] | None = None  # e.g. {"rate": 3.9, "count": 120}

    @classmethod
    def from_api(cls, data: dict[str, Any]) -> "Product":
        """Build a Product from an API response dict."""
        return cls(
            id=data["id"],
            title=data["title"],
            price=float(data["price"]),
            description=data["description"],
            category=data["category"],
            image=data["image"],
            rating=data.get("rating"),
        )

"""MCP tool server. Streamable HTTP on http://127.0.0.1:3333/mcp"""
from typing import Annotated

from mcp.server.fastmcp import FastMCP
from pydantic import Field

import store

# Stateless: n8n can reconnect after a server restart without an old session.
mcp = FastMCP("customer-support", host="127.0.0.1", port=3333, stateless_http=True)

Customer = Annotated[str, Field(description="Customer ID: A or B", pattern="^[AB]$")]
Event = Annotated[str, Field(description="Unique ID of the request", min_length=1, max_length=100)]

POLICIES = {
    "shipping": "Standard shipping takes three to five business days.",
    "returns": "Unopened items may be returned within 30 days of delivery. Staff review all refunds.",
    "damage": "For damaged goods, keep the packaging and request a staff inspection. Staff review all refunds.",
}


@mcp.tool()
def get_order_status(
    customer: Customer,
    order: Annotated[str, Field(description="Order number, for example A101")],
) -> str:
    """Return the status of an order if it belongs to the customer, otherwise 'Unavailable'."""
    return store.order_status(customer, order)


@mcp.tool()
def policy(
    topic: Annotated[str, Field(description="Exactly one of: shipping, returns, damage")],
) -> str:
    """Return the official store rule for a topic."""
    rule = POLICIES.get(topic.strip().lower())
    return rule or "Unknown topic. Store rules exist only for: shipping, returns, damage."


@mcp.tool()
def recall(
    customer: Customer,
    question: Annotated[str, Field(description="The new question", max_length=500)],
) -> dict:
    """Return the closest and the latest past turns of this customer only."""
    return {"turns": store.recall_turns(customer, question)}


@mcp.tool()
def remember(
    customer: Customer,
    event: Event,
    question: Annotated[str, Field(description="The customer's message")],
    reply: Annotated[str, Field(description="The reply that was given")],
) -> str:
    """Save one completed turn. Repeating the same customer and event changes nothing."""
    return store.save_turn(customer, event, question, reply)


@mcp.tool()
def request_review(
    customer: Customer,
    event: Event,
    frustration: Annotated[str, Field(description="low, medium or high")] = "unknown",
    summary: Annotated[str, Field(description="Short ticket summary for staff")] = "",
) -> str:
    """Queue a case for staff and return its reference. Never moves money."""
    return store.open_case(customer, event, frustration, summary)


if __name__ == "__main__":
    store.init_db()
    mcp.run(transport="streamable-http")

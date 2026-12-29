"""Educational single-instrument order matching engine.

All prices are integer ticks, quantities are positive integers, and orders
are processed sequentially. No dependencies beyond the Python standard library.
"""

from collections import deque
from dataclasses import dataclass
from typing import Literal

Side = Literal["buy", "sell"]


@dataclass
class RestingOrder:
    order_id: int
    side: Side
    price: int
    quantity: int


@dataclass(frozen=True)
class Trade:
    maker_id: int
    taker_id: int
    price: int
    quantity: int


@dataclass(frozen=True)
class ExecutionReport:
    order_id: int
    trades: tuple[Trade, ...]
    unfilled: int
    resting: bool


class OrderBook:
    """Match by best price first, then FIFO within each price level."""

    def __init__(self):
        self.bids: dict[int, deque[RestingOrder]] = {}
        self.asks: dict[int, deque[RestingOrder]] = {}
        self._live: dict[int, RestingOrder] = {}
        self._next_id = 1

    @staticmethod
    def _validate(side: Side, quantity: int, price: int | None):
        if side not in ("buy", "sell"):
            raise ValueError("side must be 'buy' or 'sell'")
        if type(quantity) is not int or quantity <= 0:
            raise ValueError("quantity must be a positive integer")
        if price is not None and (type(price) is not int or price <= 0):
            raise ValueError("limit price must be a positive integer tick")

    def submit(self, side: Side, quantity: int, price: int | None = None) -> ExecutionReport:
        """Submit a limit order, or an immediate market order if price is None."""
        self._validate(side, quantity, price)
        order_id = self._next_id
        self._next_id += 1
        remaining = quantity
        trades = []
        opposite = self.asks if side == "buy" else self.bids
        own = self.bids if side == "buy" else self.asks

        # A buyer wants the cheapest offer; a seller wants the highest bid.
        while remaining and opposite:
            best = min(opposite) if side == "buy" else max(opposite)
            if price is not None:
                crosses = best <= price if side == "buy" else best >= price
                if not crosses:
                    break

            queue = opposite[best]
            maker = queue[0]
            fill = min(remaining, maker.quantity)
            trades.append(Trade(maker.order_id, order_id, best, fill))
            remaining -= fill
            maker.quantity -= fill

            if maker.quantity == 0:
                queue.popleft()
                del self._live[maker.order_id]
                if not queue:
                    del opposite[best]

        # Market orders never rest. Any unfilled limit quantity joins the queue.
        resting = remaining > 0 and price is not None
        if resting:
            order = RestingOrder(order_id, side, price, remaining)
            own.setdefault(price, deque()).append(order)
            self._live[order_id] = order

        return ExecutionReport(order_id, tuple(trades), remaining, resting)

    def cancel(self, order_id: int) -> bool:
        """Remove a live order. Return False for filled or unknown orders."""
        order = self._live.pop(order_id, None)
        if order is None:
            return False
        book = self.bids if order.side == "buy" else self.asks
        queue = book[order.price]
        queue.remove(order)
        if not queue:
            del book[order.price]
        return True

    @property
    def best_bid(self) -> int | None:
        return max(self.bids) if self.bids else None

    @property
    def best_ask(self) -> int | None:
        return min(self.asks) if self.asks else None

    @property
    def spread(self) -> int | None:
        if self.best_bid is None or self.best_ask is None:
            return None
        return self.best_ask - self.best_bid

    @property
    def midprice(self) -> float | None:
        if self.best_bid is None or self.best_ask is None:
            return None
        return (self.best_bid + self.best_ask) / 2

    def depth(self, levels: int = 5) -> dict[str, list[tuple[int, int]]]:
        """Aggregate resting volume at the best N prices on each side."""
        if type(levels) is not int or levels < 0:
            raise ValueError("levels must be a non-negative integer")

        def aggregate(book, reverse):
            prices = sorted(book, reverse=reverse)[:levels]
            return [(p, sum(o.quantity for o in book[p])) for p in prices]

        return {"bids": aggregate(self.bids, True), "asks": aggregate(self.asks, False)}

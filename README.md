# Limit Order Book Simulator

A small Python learning project exploring the mechanics of electronic markets.
It models a single-instrument exchange where incoming orders match using
price-time priority: the most competitive price first, then earliest arrival.

## Features

- Market and limit orders, on both buy and sell sides
- FIFO matching within the same price level
- Partial fills and matching across multiple prices
- Order cancellation and aggregated depth
- Best bid, best ask, bid-ask spread and midprice
- Reproducible synthetic demonstration and 11 unit tests

## Quick start

Requires Python 3.10 or later. No third-party packages.

```bash
python3 demo.py
python3 -m unittest -v
```

## Worked example

Suppose the sell side contains 4 units at 101, another 6 units at 101,
and 8 at 102. An incoming market buy for 12 units executes against:

| Quantity | Execution price |
| ---: | ---: |
| 4 | 101 |
| 6 | 101 |
| 2 | 102 |

The volume-weighted average execution price is 101.17 ticks, and 6 units
remain available at 102. The two orders at 101 are matched in arrival order.

```python
from order_book import OrderBook

book = OrderBook()
book.submit("sell", 5, 101)
book.submit("sell", 5, 102)
report = book.submit("buy", 7, 102)
print(report.trades)
print(book.depth())
```

## Design

Each side is a dictionary keyed by integer price ticks. A deque holds the
resting orders at each price. Matching scans the available price levels
to locate the best price, then takes the oldest order from the front of
its queue. It executes at the resting order's price. Unfilled limit
orders are queued; unfilled market orders are discarded.

Using integer ticks avoids floating-point rounding errors in price
comparisons. Synthetic orders make the demonstrations deterministic.

## Limitations and possible extensions

This is an educational simulator, not a production exchange or a trading
strategy. It is single-threaded, has no timestamps, fees, persistence,
order amendments or live market connectivity. Finding the best price
scans the price-level dictionary (O(P) for P active prices); cancellation
also scans the relevant queue. A heap or sorted tree with direct order
indexing could improve performance.

Potential extensions:
- Add an order flow replay and measure spread/depth changes.
- Calculate order book imbalance and compare it with subsequent midprice moves.
- Benchmark a heap-based price index against this implementation.

## Development notes

This starter implementation was developed with AI assistance as an educational
exercise. The examples and tests provide a basis for reviewing the matching
logic, experimenting with changes, and building an understanding of market
microstructure. It does not claim live trading results.

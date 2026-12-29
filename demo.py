"""Reproducible example with synthetic orders; no live market data."""

from order_book import OrderBook


def show(book):
    print("\nASKS (lowest first):", book.depth()["asks"])
    print("BIDS (highest first):", book.depth()["bids"])
    print(f"Best bid: {book.best_bid} | Best ask: {book.best_ask} | "
          f"Spread: {book.spread} ticks | Mid: {book.midprice}")


def main():
    book = OrderBook()
    book.submit("buy", 10, 99)
    book.submit("buy", 15, 98)
    book.submit("sell", 4, 101)
    book.submit("sell", 6, 101)
    book.submit("sell", 8, 102)

    print("INITIAL ORDER BOOK")
    show(book)

    print("\nMARKET BUY: 12 units")
    result = book.submit("buy", 12)
    for trade in result.trades:
        print(f"  Filled {trade.quantity} at {trade.price} (maker #{trade.maker_id})")
    volume = sum(t.quantity for t in result.trades)
    if volume:
        vwap = sum(t.price * t.quantity for t in result.trades) / volume
        print(f"  Volume-weighted execution price: {vwap:.2f}")
    show(book)

    print("\nLIMIT BUY: 4 units at 100 (does not cross)")
    order = book.submit("buy", 4, 100)
    show(book)
    print(f"\nCANCEL order #{order.order_id}: {book.cancel(order.order_id)}")
    show(book)


if __name__ == "__main__":
    main()

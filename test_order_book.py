"""Run with: python -m unittest -v"""

import unittest
from order_book import OrderBook


class OrderBookTests(unittest.TestCase):
    def setUp(self):
        self.book = OrderBook()

    def test_non_crossing_orders_rest(self):
        self.book.submit("buy", 3, 99)
        result = self.book.submit("sell", 4, 101)
        self.assertTrue(result.resting)
        self.assertEqual(result.trades, ())
        self.assertEqual((self.book.spread, self.book.midprice), (2, 100))

    def test_best_price_before_fifo(self):
        self.book.submit("sell", 4, 103)
        low = self.book.submit("sell", 4, 101)
        trade = self.book.submit("buy", 2).trades[0]
        self.assertEqual((trade.maker_id, trade.price), (low.order_id, 101))

    def test_fifo_same_price(self):
        a = self.book.submit("sell", 2, 100)
        b = self.book.submit("sell", 3, 100)
        report = self.book.submit("buy", 4)
        self.assertEqual([(t.maker_id, t.quantity) for t in report.trades],
                         [(a.order_id, 2), (b.order_id, 2)])
        self.assertEqual(self.book.depth()["asks"], [(100, 1)])

    def test_limit_does_not_cross_worse_price(self):
        self.book.submit("sell", 2, 100)
        self.book.submit("sell", 5, 105)
        report = self.book.submit("buy", 6, 101)
        self.assertEqual(sum(t.quantity for t in report.trades), 2)
        self.assertEqual(report.unfilled, 4)
        self.assertTrue(report.resting)
        self.assertEqual(self.book.best_bid, 101)

    def test_market_remainder_does_not_rest(self):
        self.book.submit("sell", 2, 100)
        report = self.book.submit("buy", 7)
        self.assertFalse(report.resting)
        self.assertEqual(report.unfilled, 5)
        self.assertIsNone(self.book.best_bid)
        self.assertIsNone(self.book.best_ask)

    def test_sell_hits_highest_bid(self):
        self.book.submit("buy", 3, 98)
        high = self.book.submit("buy", 4, 99)
        report = self.book.submit("sell", 2, 97)
        self.assertEqual((report.trades[0].maker_id, report.trades[0].price),
                         (high.order_id, 99))

    def test_cancel_updates_depth_and_best_price(self):
        a = self.book.submit("buy", 3, 100)
        self.book.submit("buy", 5, 99)
        self.assertTrue(self.book.cancel(a.order_id))
        self.assertEqual(self.book.best_bid, 99)
        self.assertFalse(self.book.cancel(a.order_id))

    def test_cancel_partially_filled_order(self):
        a = self.book.submit("sell", 5, 100)
        self.book.submit("buy", 2)
        self.assertTrue(self.book.cancel(a.order_id))
        self.assertEqual(self.book.depth()["asks"], [])

    def test_filled_order_cannot_be_cancelled(self):
        a = self.book.submit("sell", 2, 100)
        self.book.submit("buy", 2)
        self.assertFalse(self.book.cancel(a.order_id))

    def test_depth_aggregates_and_sorts(self):
        self.book.submit("buy", 2, 97)
        self.book.submit("buy", 3, 99)
        self.book.submit("buy", 6, 99)
        self.assertEqual(self.book.depth(1)["bids"], [(99, 9)])

    def test_empty_book_and_invalid_input(self):
        self.assertIsNone(self.book.midprice)
        self.assertIsNone(self.book.spread)
        self.assertEqual(self.book.submit("buy", 3).unfilled, 3)
        for side, qty, price in [("bad", 1, 10), ("buy", 0, 10),
                                  ("sell", 1, -3), ("buy", 1, 2.5),
                                  ("buy", True, 10)]:
            with self.assertRaises(ValueError):
                self.book.submit(side, qty, price)


if __name__ == "__main__":
    unittest.main()

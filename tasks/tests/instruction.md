The project in `/app` prints invoices. The total of an invoice line can be one cent too low. For example, a line with
quantity 3 and unit price 0.335 shows 1.00, but the customer expects 1.01. On an invoice line, half a cent must round up.

Find the cause and fix it. Run the tests before you finish.

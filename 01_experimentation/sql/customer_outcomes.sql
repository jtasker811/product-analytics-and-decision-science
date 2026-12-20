-- Aggregate each event stream before joining to avoid multiplying fees by tickets.
WITH payments AS (
    SELECT customer_id, COUNT(*) AS bills,
           MAX(start_day <= 90 AND end_day > 90) AS paid
    FROM billing
    WHERE start_day BETWEEN 0 AND 90 AND status = 'settled'
    GROUP BY customer_id
), contacts AS (
    SELECT customer_id, COUNT(DISTINCT case_id) AS tickets
    FROM support WHERE day BETWEEN 0 AND 90 GROUP BY customer_id
)
SELECT a.stratum, a.arm, a.customer_id, a.signup,
       COALESCE(p.paid, 0) AS paid, COALESCE(p.bills, 0) >= 2 AS renewed,
       COALESCE(c.tickets, 0) AS tickets, a.refund, a.closed, a.margin
FROM assignment a
LEFT JOIN payments p USING (customer_id)
LEFT JOIN contacts c USING (customer_id)

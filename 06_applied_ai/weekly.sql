-- One row per eligible customer per week. Include inactive customers.
SELECT week, tenure, channel, platform, plan, COUNT(*) AS eligible,
       SUM(purchases > 0) AS buyers, SUM(purchases) AS purchases,
       SUM(revenue_pence) AS revenue_pence
FROM activity
GROUP BY week, tenure, channel, platform, plan
ORDER BY week, tenure, channel, platform, plan

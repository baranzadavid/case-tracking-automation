-- Is the backlog of critical cases growing? Critical = more than 30 days in one activity.
WITH weekly AS (
    SELECT snapshot_date, COUNT(*) AS open_cases,
           SUM(CASE WHEN days_in_activity > 30 THEN 1 ELSE 0 END) AS critical_cases
    FROM fact_snapshot
    GROUP BY snapshot_date
)
SELECT snapshot_date, open_cases, critical_cases,
       ROUND(100.0 * critical_cases / open_cases, 1) AS critical_pct,
       critical_cases - LAG(critical_cases) OVER (ORDER BY snapshot_date) AS weekly_change
FROM weekly
ORDER BY snapshot_date;

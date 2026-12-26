-- Who holds the most open cases in each office today?
WITH today AS (
    SELECT * FROM fact_snapshot
    WHERE snapshot_date = (SELECT MAX(snapshot_date) FROM fact_snapshot)
)
SELECT c.office, t.officer, COUNT(*) AS open_cases,
       ROUND(AVG(t.days_in_activity), 1) AS avg_days_in_activity,
       RANK() OVER (PARTITION BY c.office ORDER BY COUNT(*) DESC) AS office_rank
FROM today AS t
JOIN dim_case AS c ON c.case_id = t.case_id
GROUP BY c.office, t.officer
ORDER BY c.office, office_rank;

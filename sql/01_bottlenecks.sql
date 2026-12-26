-- Where do cases spend their time?
-- LEAD() reads the date of the next step, so each step gets a duration.
WITH durations AS (
    SELECT s.case_id, c.office, s.activity,
           julianday(LEAD(s.entered_on) OVER (PARTITION BY s.case_id ORDER BY s.step_no))
             - julianday(s.entered_on) AS days
    FROM fact_step AS s
    JOIN dim_case AS c ON c.case_id = s.case_id
)
SELECT office, activity, COUNT(*) AS completed_steps, ROUND(AVG(days), 1) AS avg_days
FROM durations
WHERE days IS NOT NULL
GROUP BY office, activity
ORDER BY avg_days DESC;

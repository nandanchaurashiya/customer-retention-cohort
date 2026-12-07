WITH starts AS (
    SELECT customer, MIN(month) AS cohort FROM purchases GROUP BY customer
), counts AS (
    SELECT cohort, month - cohort AS age, COUNT(*) AS active
    FROM purchases JOIN starts USING(customer) GROUP BY cohort, age
)
SELECT cohort, age, active, MAX(CASE WHEN age = 0 THEN active END)
       OVER (PARTITION BY cohort) AS size
FROM counts ORDER BY cohort, age

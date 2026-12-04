    SELECT treatment, 
        exposure, 
        COUNT(*) AS n_users,
        AVG(visit) AS visit_rate,
        AVG(conversion) AS conversion_rate
    FROM criteo
    GROUP BY treatment, exposure
    ORDER BY treatment, exposure
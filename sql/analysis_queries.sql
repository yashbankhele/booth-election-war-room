-- Booth-Level Election War Room: SQL version of the core analysis.
-- Assumes booth_results_2024.csv is loaded as table booth_results_2024
-- (e.g. in SQLite / PostgreSQL / MySQL with the same column names).

-- 1. Booth classification by lead %
SELECT
    booth_no,
    dilip_walse_patil,
    devdatta_jayvantrao_nikam,
    dilip_walse_patil - devdatta_jayvantrao_nikam AS lead_votes,
    ROUND(100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
          / total_valid_votes, 2) AS lead_pct,
    CASE
        WHEN total_votes_polled = 0 THEN 'No votes recorded'
        WHEN 100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
             / total_valid_votes >= 20 THEN 'Strong - Dilip'
        WHEN 100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
             / total_valid_votes >= 10 THEN 'Lean - Dilip'
        WHEN 100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
             / total_valid_votes > -10 THEN 'Swing / Competitive'
        WHEN 100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
             / total_valid_votes > -20 THEN 'Lean - Devdatta'
        ELSE 'Strong - Devdatta'
    END AS classification
FROM booth_results_2024
ORDER BY serial_no;

-- 2. Classification summary: booths, votes and net lead per segment
WITH classified AS (
    SELECT *,
        CASE
            WHEN total_votes_polled = 0 THEN 'No votes recorded'
            WHEN ABS(100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
                     / total_valid_votes) < 10 THEN 'Swing / Competitive'
            WHEN ABS(100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
                     / total_valid_votes) < 20 THEN 'Lean'
            ELSE 'Strong'
        END AS segment
    FROM booth_results_2024
)
SELECT
    segment,
    COUNT(*) AS booths,
    SUM(total_votes_polled) AS votes_polled,
    SUM(dilip_walse_patil - devdatta_jayvantrao_nikam) AS net_lead
FROM classified
GROUP BY segment
ORDER BY booths DESC;

-- 3. Booths won by each candidate
SELECT
    SUM(CASE WHEN dilip_walse_patil > devdatta_jayvantrao_nikam THEN 1 ELSE 0 END)
        AS booths_won_dilip,
    SUM(CASE WHEN devdatta_jayvantrao_nikam > dilip_walse_patil THEN 1 ELSE 0 END)
        AS booths_won_devdatta,
    SUM(CASE WHEN dilip_walse_patil = devdatta_jayvantrao_nikam
              AND total_votes_polled > 0 THEN 1 ELSE 0 END) AS booths_tied
FROM booth_results_2024;

-- 4. Top 20 priority swing booths (closeness + booth size)
--    PERCENT_RANK is available in PostgreSQL/MySQL 8+/SQLite 3.25+.
WITH scored AS (
    SELECT
        booth_no,
        dilip_walse_patil - devdatta_jayvantrao_nikam AS lead_votes,
        total_votes_polled,
        (1 - MIN(ABS(100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
                     / total_valid_votes), 10) / 10.0) * 60
        + PERCENT_RANK() OVER (ORDER BY total_votes_polled) * 40
            AS priority_score
    FROM booth_results_2024
    WHERE total_votes_polled > 0
      AND ABS(100.0 * (dilip_walse_patil - devdatta_jayvantrao_nikam)
              / total_valid_votes) < 10
)
SELECT
    booth_no, lead_votes, total_votes_polled,
    ROUND(priority_score, 1) AS priority_score,
    ROW_NUMBER() OVER (ORDER BY priority_score DESC) AS priority_rank
FROM scored
ORDER BY priority_score DESC
LIMIT 20;

-- 5. Validation: extracted totals must match official Form 20 EVM totals
SELECT
    SUM(dilip_walse_patil)        AS dilip_evm_votes,        -- official: 106095
    SUM(devdatta_jayvantrao_nikam) AS devdatta_evm_votes,    -- official: 104434
    SUM(total_valid_votes)        AS total_valid_votes,      -- official: 219585
    SUM(nota_votes)               AS nota_votes              -- official: 1146
FROM booth_results_2024;

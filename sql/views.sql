USE SCHEMA NOTEBOOK_WARS.ANALYTICS;
CREATE OR REPLACE VIEW SEARCH_WEEKLY COMMENT='Google Trends weekly index, long format' AS
SELECT week, 'Hobonichi' AS brand, hobonichi AS interest, YEAR(week) AS year,
       (MONTH(week)=8 AND DAY(week)>=26) OR (MONTH(week)=9 AND DAY(week)<=1) AS launch_week
FROM RAW.GOOGLE_TRENDS_WEEKLY
UNION ALL
SELECT week, 'Moleskine', moleskine, YEAR(week),
       (MONTH(week)=8 AND DAY(week)>=26) OR (MONTH(week)=9 AND DAY(week)<=1)
FROM RAW.GOOGLE_TRENDS_WEEKLY;
CREATE OR REPLACE VIEW YEARLY_AVG AS
SELECT year, brand, ROUND(AVG(interest),1) AS avg_interest, COUNT(*) AS weeks
FROM SEARCH_WEEKLY GROUP BY year, brand;
CREATE OR REPLACE VIEW SEASONALITY AS
SELECT MONTH(week) AS month_num, MONTHNAME(week) AS month, year, brand, ROUND(AVG(interest),1) AS avg_interest
FROM SEARCH_WEEKLY GROUP BY 1,2,3,4;
CREATE OR REPLACE VIEW HEAD_TO_HEAD AS
SELECT YEAR(week) AS year, COUNT(*) AS weeks,
       COUNT_IF(hobonichi > moleskine) AS weeks_hobonichi_ahead,
       MAX(hobonichi) AS hobonichi_peak, MAX(moleskine) AS moleskine_peak
FROM RAW.GOOGLE_TRENDS_WEEKLY GROUP BY 1;
CREATE OR REPLACE VIEW KPIS AS SELECT * FROM RAW.FINANCIALS;
CREATE OR REPLACE VIEW TIKTOK_MIX AS
SELECT measure, 'Hobonichi' AS brand, TRY_TO_NUMBER(hobonichi) AS videos FROM RAW.TIKTOK_CODING WHERE measure NOT LIKE 'Videos coded%'
UNION ALL
SELECT measure, 'Moleskine', TRY_TO_NUMBER(moleskine) FROM RAW.TIKTOK_CODING WHERE measure NOT LIKE 'Videos coded%';
CREATE OR REPLACE VIEW PRICE_GAP AS
SELECT item, brand, currency, official, seen, ROUND((seen/official-1)*100) AS change_pct, where_seen, date_seen
FROM RAW.PRICES;
CREATE OR REPLACE VIEW WEBSITE AS SELECT * FROM RAW.WEBSITE_OBSERVATIONS;
SELECT * FROM HEAD_TO_HEAD ORDER BY year;
SELECT * FROM TIKTOK_MIX;

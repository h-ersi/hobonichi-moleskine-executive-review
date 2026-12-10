create or replace view SEASONALITY(
	MONTH_NUM,
	MONTH,
	YEAR,
	BRAND,
	AVG_INTEREST
) as
SELECT MONTH(week) AS month_num, MONTHNAME(week) AS month, year, brand, ROUND(AVG(interest),1) AS avg_interest
FROM SEARCH_WEEKLY GROUP BY 1,2,3,4;
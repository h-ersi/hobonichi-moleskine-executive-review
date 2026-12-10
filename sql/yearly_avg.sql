create or replace view YEARLY_AVG(
	YEAR,
	BRAND,
	AVG_INTEREST,
	WEEKS
) as
SELECT year, brand, ROUND(AVG(interest),1) AS avg_interest, COUNT(*) AS weeks
FROM SEARCH_WEEKLY GROUP BY year, brand;
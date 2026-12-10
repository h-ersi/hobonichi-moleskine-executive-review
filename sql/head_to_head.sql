create or replace view HEAD_TO_HEAD(
	YEAR,
	WEEKS,
	WEEKS_HOBONICHI_AHEAD,
	HOBONICHI_PEAK,
	MOLESKINE_PEAK
) as
SELECT YEAR(week) AS year, COUNT(*) AS weeks,
       COUNT_IF(hobonichi > moleskine) AS weeks_hobonichi_ahead,
       MAX(hobonichi) AS hobonichi_peak, MAX(moleskine) AS moleskine_peak
FROM RAW.GOOGLE_TRENDS_WEEKLY GROUP BY 1;
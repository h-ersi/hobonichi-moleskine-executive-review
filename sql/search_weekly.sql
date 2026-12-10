create or replace view SEARCH_WEEKLY(
	WEEK,
	BRAND,
	INTEREST,
	YEAR,
	LAUNCH_WEEK
) COMMENT='Google Trends weekly index, long format'
 as
SELECT week, 'Hobonichi' AS brand, hobonichi AS interest, YEAR(week) AS year,
       (MONTH(week)=8 AND DAY(week)>=26) OR (MONTH(week)=9 AND DAY(week)<=1) AS launch_week
FROM RAW.GOOGLE_TRENDS_WEEKLY
UNION ALL
SELECT week, 'Moleskine', moleskine, YEAR(week),
       (MONTH(week)=8 AND DAY(week)>=26) OR (MONTH(week)=9 AND DAY(week)<=1)
FROM RAW.GOOGLE_TRENDS_WEEKLY;
create or replace view PRICE_GAP(
	ITEM,
	BRAND,
	CURRENCY,
	OFFICIAL,
	SEEN,
	CHANGE_PCT,
	WHERE_SEEN,
	DATE_SEEN
) as
SELECT item, brand, currency, official, seen, ROUND((seen/official-1)*100) AS change_pct, where_seen, date_seen
FROM RAW.PRICES;
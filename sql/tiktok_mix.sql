create or replace view TIKTOK_MIX(
	MEASURE,
	BRAND,
	VIDEOS
) as
SELECT measure, 'Hobonichi' AS brand, TRY_TO_NUMBER(hobonichi) AS videos FROM RAW.TIKTOK_CODING WHERE measure NOT LIKE 'Videos coded%'
UNION ALL
SELECT measure, 'Moleskine', TRY_TO_NUMBER(moleskine) FROM RAW.TIKTOK_CODING WHERE measure NOT LIKE 'Videos coded%';
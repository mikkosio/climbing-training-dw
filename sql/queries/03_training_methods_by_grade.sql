-- Grips, Protocols, Endurance drills, Strength exercises in Different Climber levels
with band_totals as (
	select grade_band_order, count(*) as total_climbers
	from fact_survey_response f
	join dim_grade g on f.grade_send_key = g.grade_key
	where g.v_number is not null
	group by g.grade_band_order
)
select 
	tm.method_category,
	tm.method_name,
	coalesce(round(100.0 * count(*) filter (where g.grade_band_order = 1) / 
		nullif(max(bt.total_climbers) filter (where bt.grade_band_order = 1), 0), 1),
		0.0) as "v0-v3_pct",
	coalesce(round(100.0 * count(*) filter (where g.grade_band_order = 2) / 
		nullif(max(bt.total_climbers) filter (where bt.grade_band_order = 2), 0), 1),
		0.0) as "v4-v6_pct",
	coalesce(round(100.0 * count(*) filter (where g.grade_band_order = 3) / 
		nullif(max(bt.total_climbers) filter (where bt.grade_band_order = 3), 0), 1),
		0.0) as "v7-v9_pct",
	coalesce(round(100.0 * count(*) filter (where g.grade_band_order = 4) / 
		nullif(max(bt.total_climbers) filter (where bt.grade_band_order = 4), 0), 1),
		0.0) as "v10+_pct"
from fact_survey_response f
join dim_grade g on f.grade_send_key = g.grade_key
join band_totals bt on g.grade_band_order = bt.grade_band_order
join bridge_training_method b on f.response_key = b.response_key
join dim_training_method tm on b.method_key = tm.method_key
where g.v_number is not null
group by tm.method_category, tm.method_name
order by tm.method_category, "v7-v9_pct" desc;
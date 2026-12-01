-- Experience in Different Climber levels
with band_totals as (
	select grade_band_order, count(*) as total_climbers
	from fact_survey_response f
	join dim_grade g on f.grade_send_key = g.grade_key
	where g.v_number is not null
	group by g.grade_band_order
)
select
	c.experience_band,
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
join dim_climber_profile c on f.profile_key = c.profile_key
join dim_grade g on f.grade_send_key = g.grade_key
join band_totals bt on g.grade_band_order = bt.grade_band_order
where g.v_number is not null
group by c.experience_band, c.experience_order
order by c.experience_order;
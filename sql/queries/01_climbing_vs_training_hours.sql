-- Climbing hours & Training hours in Different Climber levels
select 
	g.grade_band, 
	round(avg(f.climbing_hours_per_wk), 2) as avg_climbing_hours,
	round(avg(f.training_hours_per_wk), 2) as avg_training_hours,
	round(avg(f.training_hours_per_wk + f.climbing_hours_per_wk), 2) as total_hours,
	round(
		100.0 * sum(f.training_hours_per_wk) 
		/ nullif(sum(f.climbing_hours_per_wk + f.training_hours_per_wk), 0), 
		1
	) as training_pct_of_total,
	count(*) as climber_count
from fact_survey_response f
join dim_grade g on f.grade_recent_key = g.grade_key
where g.v_number is not null
group by g.grade_band, g.grade_band_order
order by g.grade_band_order;
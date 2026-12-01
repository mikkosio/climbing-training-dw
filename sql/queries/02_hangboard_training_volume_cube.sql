-- Hangboard Frequency & Weekly Training Volume vs Consistent Send Grade
select 
	coalesce(tb.hangboard_band, 'All Hb bands') as hangboard_band,
    coalesce(tb.training_hours_band, 'All Th bands') as training_hours_band,
	round(avg(v_number), 2) as avg_max_v_grade,
	count(*) as climber_count
from fact_survey_response f
join dim_grade g on f.grade_send_key = g.grade_key
join dim_training_band tb on f.training_band_key = tb.training_band_key
where g.v_number is not null
group by cube(tb.hangboard_band, tb.training_hours_band)
order by
    grouping(tb.hangboard_band),
    min(tb.hangboard_band_order),
    grouping(tb.training_hours_band),
    min(tb.training_hours_band_order);
-- How far do letters get? A letter that was opened twice counts once.
select what, count(distinct letter_id) as letters
from page_events
where what in ('opened letter', 'approved', 'sent')
group by what
order by letters desc;

-- How far do letters get? Write one query for your own CRM's log.
--
-- The table is page_events, with the columns: id, at, staff_id, what, letter_id
--
-- Return two columns and three rows, one each for 'opened letter', 'approved' and 'sent':
--     what, and how many different letters got that far
--
-- Staff often open the same letter more than once. It should count once.
-- Use plain SQL that works on Postgres and SQLite. Try it in the SQL Editor on neon.com.


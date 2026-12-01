--Start the demo by running 
psql -U postgres -d vgsales

-- Setup: run once before starting
\pset pager off

--LIST OF TABLES
\dt 

-- Question 1 Tables: Fill in the database with data (synthetically generated, scraped 
--from web data or integrated from open data) (4 pt): . That should be done through 
--a sequence of SQL Insert/Copy statements.
SELECT * FROM Publisher LIMIT 10;
SELECT * FROM Platform;
SELECT * FROM Genre;
SELECT * FROM Region;
SELECT * FROM Game LIMIT 15;
SELECT * FROM GamePlatform LIMIT 10;
SELECT * FROM Sales LIMIT 15;

--Question 2 Information Representation Type Checks. Data type selection 
--checks based on Info in model. EG. if someone put's price, then the 
--data-type should be float or real and not integer. Eg Datatypes Found :
SELECT table_name, column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
ORDER BY table_name, column_name;

\d game 
\d gameplatform
\d genre
\d platform
\d publisher
\d region
\d sales

--Question 3: DEMO
--#(1pt) DEMO : Insert Query
INSERT INTO Game (game_id, title, game_rank, release_year, publisher_id, genre_id)
VALUES (77777, 'Flyin Aces: Dog Fight', 250, 2026, 15, 3);

--Verify Insert
SELECT * FROM GAME WHERE game_id = 77777;

(--1pt) DEMO : Update Query
UPDATE Game
SET game_rank = 450
WHERE game_id = 77777;

--Verify Update
SELECT * FROM GAME WHERE game_id = 77777;

(--1pt) DEMO : Delete Query
DELETE FROM Game
WHERE game_id = 77777;

--Verify Delete
SELECT * FROM GAME WHERE game_id = 77777;

--DEMO two selection queries

--QUERY #1: What are the top 10 best-selling video games of all time worldwide
SELECT g.title AS game_title, SUM(s.units_million) AS worldwide_sales_million
FROM Game g
JOIN GamePlatform gp ON g.game_id = gp.game_id
JOIN Sales s ON gp.game_platform_id = s.game_platform_id
GROUP BY g.title
ORDER BY worldwide_sales_million DESC
LIMIT 10;

--QUERY #2: Compare video game sales in Japan and Europe.
SELECT r.region_name, SUM(s.units_million) AS total_sales_millions
FROM region r 
JOIN Sales s ON r.region_id = s.region_id 
WHERE r.region_name IN ('Japan', 'Europe')
GROUP BY r.region_name
ORDER BY total_sales_millions DESC;
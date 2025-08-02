 create database college;
Use college;
-- create table students(
-- 	id INT PRIMARY KEY,
--     name VARCHAR(50),
--     age INT NOT NULL
-- );
-- insert into students values(1,'isha',21);
-- insert into students values(2,'mohsin',21);
-- SELECT* FROM students;
-- -- CREATE DATABASE IF NOT EXISTS college
-- SHOW DATABASES;
-- SHOW TABLES;

-- -- for office
-- CREATE DATABASE office;
-- USE office;
-- CREATE TABLE employee(
-- 	id INT PRIMARY KEY,
--     name VARCHAR(100),
--     salary INT
--     );
-- INSERT into employee
-- (id,name,salary)
-- VALUES
-- (234,'ISHA HASHAM',25000),
-- (235,'dania HASHAM',25000),
-- (236,'mehvish HASHAM',25000);

-- insert into employee values(238,'HASHAM',25000);
-- select* from employee where name="HASHAM";
-- CREATE TABLE temp1(
-- 	id INT UNIQUE
--     );
-- INSERT INTO temp1 VALUES(12450);
-- INSERT INTO temp1 VALUES(1244);
-- SELECT* FROM temp1;

-- -- foreign keys

-- CREATE TABLE customer(
-- 	id INT PRIMARY KEY,
--     name varchar(50),
--     salary int default 25000
-- );
-- INSERT INTO customer (id) values (101);
-- select* from customer;
-- CREATE TABLE temp2(
-- 	cust_id int,
--     foreign key (cust_id) references customer(id)
--     );
--     
-- SELECT* FROM temp2;







CREATE TABLE thirdyear(
 id int primary key,
 name varchar(100),
 marks int,
 city varchar(50)
);
insert into thirdyear 
(id,name,marks,city) 
values 
(01,'isha',91,'karachi'),
(02,'sara',71,'lahore'), 
(03,'taha',61,'lahore'),
(04,'adan',56,'karachi'),
(05,'zara',24,'karachi'),
(06,'zoha',11,'pindi'), 
(07,'alia',38,'pindi');

UPDATE thirdyear
SET id = 8, name = 'ibrahim', city = 'islamabad'
WHERE id = 7;



SELECT * FROM thirdyear WHERE id in (7,8);
SELECT* FROM thirdyear;
DELETE FROM thirdyear WHERE marks < 20;
SELECT* FROM thirdyear order by city ASC;
SELECT* FROM thirdyear order by city DESC;
SELECT* FROM thirdyear WHERE MARKS>90;
SELECT* FROM thirdyear WHERE MARKS>90 AND CITY="LAHORE";
SELECT* FROM thirdyear WHERE MARKS>90 OR CITY="LAHORE";


-- CREATE TABLE dept(
-- id INT PRIMARY KEY,
-- name varchar(50));

-- CREATE TABLE teacher(
-- id INT PRIMARY KEY,
-- name varchar(50),
-- dept_id int,
-- foreign key (dept_id) references dept(id)
-- );


-- ALTER table thirdyear
-- ADD COLUMN age int;






-- join


CREATE TABLE forthyear(
 id int primary key,
 name varchar(100),
 marks int
);
insert into forthyear
(id,name,marks) 
values 
(01,'isa',37),
(02,'bari',51), 
(03,'taha',61),
(07,'alia',28);

SELECT*
FROM thirdyear
INNER JOIN forthyear
ON thirdyear.id=forthyear.id;

-- Drop user if exists (optional, run if you want to reset)
-- DROP USER movies_user CASCADE;

-- Create user with tablespace and quota
CREATE USER movies_user IDENTIFIED BY movies_pass
    DEFAULT TABLESPACE users
    TEMPORARY TABLESPACE temp
    QUOTA UNLIMITED ON users;

-- Grant permissions
GRANT CONNECT, RESOURCE TO movies_user;

-- Switch to new user schema
ALTER SESSION SET CURRENT_SCHEMA = movies_user;

-- Drop table if exists
BEGIN
   EXECUTE IMMEDIATE 'DROP TABLE movies CASCADE CONSTRAINTS';
EXCEPTION
   WHEN OTHERS THEN NULL;
END;
/

-- Drop sequence if exists
BEGIN
   EXECUTE IMMEDIATE 'DROP SEQUENCE movies_seq';
EXCEPTION
   WHEN OTHERS THEN NULL;
END;
/

-- Create sequence
CREATE SEQUENCE movies_seq START WITH 1 INCREMENT BY 1;

-- Create movies table
CREATE TABLE movies (
    id NUMBER PRIMARY KEY,
    title VARCHAR2(300),
    released_year NUMBER(4),
    certificates VARCHAR2(20),
    runtime_minutes NUMBER,
    genre VARCHAR2(200),
    imdb_rating FLOAT,
    meta_score NUMBER,
    director VARCHAR2(200),
    star1 VARCHAR2(200),
    star2 VARCHAR2(200),
    star3 VARCHAR2(200),
    star4 VARCHAR2(200),
    no_of_votes NUMBER,
    gross NUMBER,
    overview CLOB
);

-- Trigger to auto-fill id
CREATE OR REPLACE TRIGGER movies_bir
BEFORE INSERT ON movies
FOR EACH ROW
BEGIN
    IF :new.id IS NULL THEN
        SELECT movies_seq.NEXTVAL INTO :new.id FROM dual;
    END IF;
END;
/

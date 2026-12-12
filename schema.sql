CREATE TABLE IF NOT EXISTS students (
    id          SERIAL PRIMARY KEY,
    full_name   VARCHAR(200) NOT NULL,
    group_name  VARCHAR(50)  NOT NULL
);

CREATE TABLE IF NOT EXISTS lessons (
    id          SERIAL PRIMARY KEY,
    lesson_date DATE         NOT NULL,
    subject     VARCHAR(100) NOT NULL,
    topic       VARCHAR(200) NOT NULL
);
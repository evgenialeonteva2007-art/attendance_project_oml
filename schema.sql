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

CREATE TABLE IF NOT EXISTS attendance (
    id          SERIAL PRIMARY KEY,
    -- ID of lesson | existing only | autodelete
    lesson_id INTEGER NOT NULL REFERENCES lessons(id) ON DELETE CASCADE, 
    -- ID of student | existing only | autodelete
    student_id INTEGER NOT NULL REFERENCES students(id) ON DELETE CASCADE, 
    -- attendance status | no more 3 options
    status VARCHAR(20) NOT NULL CHECK (status IN ('present', 'absent', 'late')),
    UNIQUE (student_id, lesson_id)
);

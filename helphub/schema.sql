CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    email VARCHAR(100) UNIQUE,
    password VARCHAR(100),
    phone VARCHAR(20),
    address TEXT
);

CREATE TABLE helprequests (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id),
    title VARCHAR(100),
    category VARCHAR(100),
    description TEXT,
    location VARCHAR(100),
    status VARCHAR(20) DEFAULT 'Pending'
);

CREATE TABLE volunteers (
    id SERIAL PRIMARY KEY,
    user_id INT REFERENCES users(id),
    availability VARCHAR(50)
);
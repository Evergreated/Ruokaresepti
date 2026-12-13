CREATE TABLE users(
    id INTEGER PRIMARY KEY,
    username TEXT UNIQUE NOT NULL, 
    password_hash TEXT NOT NULL
); 

CREATE TABLE recipes (
    id INTEGER PRIMARY KEY, 
    user_id INTEGER NOT NULL, 
    title TEXT NOT NULL,
    ingredients TEXT NOT NULL,
    instructions TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id)
);


CREATE TABLE categories (
    id INTEGER PRIMARY KEY,
    group_name TEXT NOT NULL,
    name TEXT NOT NULL,
    UNIQUE (group_name, name)
);

CREATE TABLE recipe_categories (
    recipe_id INTEGER NOT NULL,
    category_id INTEGER NOT NULL,
    PRIMARY KEY (recipe_id, category_id),
    FOREIGN KEY (recipe_id) REFERENCES recipes(id),
    FOREIGN KEY (category_id) REFERENCES categories(id)
);



INSERT INTO categories (group_name, name) VALUES
('type', 'Alkuruoka'),
('type', 'Pääruoka'),
('type', 'Jälkiruoka'),
('diet', 'Laktoositon'),
('diet', 'Gluteeniton'),
('diet', 'Vegaaninen');


CREATE TABLE comments (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL,
    recipe_id INTEGER NOT NULL,
    content TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (recipe_id) REFERENCES recipes(id)
);
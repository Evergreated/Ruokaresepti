
import db

connection = db.get_connection()

try:
    connection.execute("""
        CREATE TABLE IF NOT EXISTS categories (
            id INTEGER PRIMARY KEY,
            group_name TEXT NOT NULL,
            name TEXT NOT NULL,
            UNIQUE (group_name, name)
        )
    """)

    connection.execute("""
        CREATE TABLE IF NOT EXISTS recipe_categories (
            recipe_id INTEGER NOT NULL,
            category_id INTEGER NOT NULL,
            PRIMARY KEY (recipe_id, category_id),
            FOREIGN KEY (recipe_id) REFERENCES recipes(id),
            FOREIGN KEY (category_id) REFERENCES categories(id)
        )
    """)

    categories = [
        ("type", "Alkuruoka"),
        ("type", "Pääruoka"),
        ("type", "Jälkiruoka"),
        ("diet", "Laktoositon"),
        ("diet", "Gluteeniton"),
        ("diet", "Vegaaninen")
    ]

    connection.executemany(
        """INSERT OR IGNORE INTO categories (group_name, name)
           VALUES (?, ?)""",
        categories
    )

    connection.commit()

finally:
    connection.close()

print("Categories created successfully!")

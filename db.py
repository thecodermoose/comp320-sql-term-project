"""Database setup for the RPG Guild Manager

This file creates the five tables and adds sample data the first time the app runs
"""

import sqlite3


db_file = "guild.db"


def get_connection(file_name=db_file):
    # I open the SQLite database here
    conn = sqlite3.connect(file_name)
    return conn


def create_tables(conn):
    with conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS guilds (
                guild_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                motto TEXT
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS heroes (
                hero_id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                hero_class TEXT NOT NULL,
                level INTEGER NOT NULL DEFAULT 1,
                xp INTEGER NOT NULL DEFAULT 0,
                guild_id INTEGER,
                FOREIGN KEY (guild_id) REFERENCES guilds(guild_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS quests (
                quest_id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL UNIQUE,
                description TEXT,
                min_level INTEGER NOT NULL DEFAULT 1,
                xp_reward INTEGER NOT NULL DEFAULT 100,
                gold_reward INTEGER NOT NULL DEFAULT 0
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS quest_stages (
                quest_id INTEGER NOT NULL,
                stage_no INTEGER NOT NULL,
                title TEXT NOT NULL,
                enemy TEXT NOT NULL,
                difficulty INTEGER NOT NULL DEFAULT 1,
                PRIMARY KEY (quest_id, stage_no),
                FOREIGN KEY (quest_id) REFERENCES quests(quest_id)
            )
        """)

        conn.execute("""
            CREATE TABLE IF NOT EXISTS quest_log (
                hero_id INTEGER NOT NULL,
                quest_id INTEGER NOT NULL,
                status TEXT NOT NULL DEFAULT 'Accepted',
                PRIMARY KEY (hero_id, quest_id),
                FOREIGN KEY (hero_id) REFERENCES heroes(hero_id),
                FOREIGN KEY (quest_id) REFERENCES quests(quest_id)
            )
        """)


def count_records(conn):
    # I check all five tables so existing work is not replaced
    total = 0
    total = total + conn.execute("SELECT COUNT(*) FROM guilds").fetchone()[0]
    total = total + conn.execute("SELECT COUNT(*) FROM heroes").fetchone()[0]
    total = total + conn.execute("SELECT COUNT(*) FROM quests").fetchone()[0]
    total = total + conn.execute("SELECT COUNT(*) FROM quest_stages").fetchone()[0]
    total = total + conn.execute("SELECT COUNT(*) FROM quest_log").fetchone()[0]
    return total


def seed_data(conn):
    with conn:
        guilds = [
            ("The Iron Lanterns", "We light the way."),
            ("Order of the Ember Owl", "Wisdom burns bright."),
            ("Moonwell Wanderers", "Every road is home.")
        ]

        guild_ids = {}
        for name, motto in guilds:
            cursor = conn.execute(
                "INSERT INTO guilds (name, motto) VALUES (?, ?)",
                (name, motto)
            )
            guild_ids[name] = cursor.lastrowid

        heroes = [
            ("Dish", "Ranger", 6, 1500, guild_ids["Moonwell Wanderers"]),
            ("Sophie", "Warrior", 5, 1000, guild_ids["The Iron Lanterns"]),
            ("Harj", "Mage", 4, 600, guild_ids["Order of the Ember Owl"]),
            ("Mark", "Rogue", 3, 300, guild_ids["The Iron Lanterns"]),
            ("Julie", "Cleric", 2, 100, guild_ids["Order of the Ember Owl"]),
            ("Alice", "Warrior", 2, 100, guild_ids["Moonwell Wanderers"]),
            ("Jason", "Rogue", 1, 0, guild_ids["Order of the Ember Owl"]),
            ("Bob", "Mage", 1, 0, None)
        ]

        hero_ids = {}
        for name, hero_class, level, xp, guild_id in heroes:
            cursor = conn.execute(
                """INSERT INTO heroes (name, hero_class, level, xp, guild_id)
                   VALUES (?, ?, ?, ?, ?)""",
                (name, hero_class, level, xp, guild_id)
            )
            hero_ids[name] = cursor.lastrowid

        quests = [
            ("Rats in the Cellar", "The tavern keeper hears scratching below.", 1, 120, 20),
            ("The Goblin Toll Bridge", "Goblins are charging travellers to cross.", 2, 250, 60),
            ("Whispers in the Old Mill", "Lights flicker in an abandoned mill.", 3, 400, 90),
            ("Siege of Frostpeak", "A frost giant army approaches the town.", 4, 800, 200),
            ("The Dragon of Cinder Vale", "The final challenge for brave heroes.", 6, 2000, 500)
        ]

        quest_ids = {}
        for title, description, min_level, xp_reward, gold_reward in quests:
            cursor = conn.execute(
                """INSERT INTO quests
                   (title, description, min_level, xp_reward, gold_reward)
                   VALUES (?, ?, ?, ?, ?)""",
                (title, description, min_level, xp_reward, gold_reward)
            )
            quest_ids[title] = cursor.lastrowid

        stages = [
            ("Rats in the Cellar", 1, "The Dusty Stairs", "Giant Rat", 1),
            ("Rats in the Cellar", 2, "The Nest", "Rat Queen", 2),
            ("The Goblin Toll Bridge", 1, "Bridge Approach", "Goblin Scouts", 2),
            ("The Goblin Toll Bridge", 2, "Under the Bridge", "Goblin Brute", 3),
            ("The Goblin Toll Bridge", 3, "The Toll House", "Chieftain Grub", 4),
            ("Whispers in the Old Mill", 1, "Creaking Floorboards", "Restless Spirits", 4),
            ("Whispers in the Old Mill", 2, "The Grinding Room", "The Miller's Ghost", 6),
            ("Siege of Frostpeak", 1, "The Lower Pass", "Ice Wolves", 4),
            ("Siege of Frostpeak", 2, "The Outer Wall", "Frost Giant Sentry", 6),
            ("Siege of Frostpeak", 3, "Avalanche Ridge", "Snow Wraiths", 5),
            ("Siege of Frostpeak", 4, "The Frozen Throne", "Jarl Rimeheart", 7),
            ("The Dragon of Cinder Vale", 1, "Scorched Foothills", "Ash Wyrmlings", 7),
            ("The Dragon of Cinder Vale", 2, "The Lava Tunnels", "Magma Golem", 8),
            ("The Dragon of Cinder Vale", 3, "The Dragon's Lair", "Cinderwing the Dragon", 9)
        ]

        for quest_title, stage_no, stage_title, enemy, difficulty in stages:
            conn.execute(
                """INSERT INTO quest_stages
                   (quest_id, stage_no, title, enemy, difficulty)
                   VALUES (?, ?, ?, ?, ?)""",
                (quest_ids[quest_title], stage_no, stage_title, enemy, difficulty)
            )

        log_entries = [
            ("Dish", "Rats in the Cellar", "Completed"),
            ("Dish", "The Goblin Toll Bridge", "Completed"),
            ("Dish", "Whispers in the Old Mill", "Completed"),
            ("Dish", "Siege of Frostpeak", "Completed"),
            ("Sophie", "Rats in the Cellar", "Completed"),
            ("Sophie", "The Goblin Toll Bridge", "Completed"),
            ("Harj", "Rats in the Cellar", "Completed"),
            ("Jason", "Rats in the Cellar", "Accepted")
        ]

        for hero_name, quest_title, status in log_entries:
            conn.execute(
                "INSERT INTO quest_log (hero_id, quest_id, status) VALUES (?, ?, ?)",
                (hero_ids[hero_name], quest_ids[quest_title], status)
            )


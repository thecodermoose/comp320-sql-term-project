"""Functions for adding, viewing, changing and deleting database records"""

hero_classes = ["Warrior", "Mage", "Rogue", "Cleric", "Ranger"]
quest_statuses = ["Accepted", "Completed", "Failed"]


def clean_name(value, field="Name"):
    name = " ".join(str(value).split())
    if name == "":
        raise ValueError(field + " cannot be empty")
    if len(name) > 60:
        raise ValueError(field + " must be 60 characters or fewer")
    return name


def clean_int(value, field, low, high):
    try:
        number = int(str(value).strip())
    except ValueError:
        raise ValueError(field + " must be a whole number")

    if number < low or number > high:
        raise ValueError(field + " must be between " + str(low) + " and " + str(high))
    return number


def clean_choice(value, choices, field):
    text = str(value).strip().lower()
    for choice in choices:
        if choice.lower() == text:
            return choice
    raise ValueError(field + " must be one of: " + ", ".join(choices))


def get_guild(conn, guild_id):
    row = conn.execute(
        "SELECT * FROM guilds WHERE guild_id = ?", (guild_id,)
    ).fetchone()
    if row is None:
        raise ValueError("Guild not found")
    return row


def list_guilds(conn):
    return conn.execute(
        "SELECT * FROM guilds ORDER BY name"
    ).fetchall()


def create_guild(conn, name, motto):
    name = clean_name(name, "Guild name")
    old_guild = conn.execute(
        "SELECT * FROM guilds WHERE name = ?", (name,)
    ).fetchone()
    if old_guild is not None:
        raise ValueError("This guild name is already being used")

    with conn:
        cursor = conn.execute(
            "INSERT INTO guilds (name, motto) VALUES (?, ?)",
            (name, motto)
        )
    return cursor.lastrowid


def update_guild(conn, guild_id, name, motto):
    get_guild(conn, guild_id)
    name = clean_name(name, "Guild name")
    old_guild = conn.execute(
        "SELECT * FROM guilds WHERE name = ? AND guild_id != ?",
        (name, guild_id)
    ).fetchone()
    if old_guild is not None:
        raise ValueError("This guild name is already being used")

    with conn:
        conn.execute(
            "UPDATE guilds SET name = ?, motto = ? WHERE guild_id = ?",
            (name, motto, guild_id)
        )


def guild_members(conn, guild_id):
    get_guild(conn, guild_id)
    return conn.execute(
        """SELECT hero_id, name, hero_class, level, xp
           FROM heroes WHERE guild_id = ? ORDER BY name""",
        (guild_id,)
    ).fetchall()


def delete_guild(conn, guild_id):
    get_guild(conn, guild_id)
    members = conn.execute(
        "SELECT COUNT(*) FROM heroes WHERE guild_id = ?", (guild_id,)
    ).fetchone()[0]

    with conn:
        # Heroes stay in the database, but no longer belong to this guild
        conn.execute(
            "UPDATE heroes SET guild_id = NULL WHERE guild_id = ?", (guild_id,)
        )
        conn.execute("DELETE FROM guilds WHERE guild_id = ?", (guild_id,))

    return members


def get_hero(conn, hero_id):
    row = conn.execute(
        "SELECT * FROM heroes WHERE hero_id = ?", (hero_id,)
    ).fetchone()
    if row is None:
        raise ValueError("Hero not found")
    return row


def list_heroes(conn):
    return conn.execute(
        """SELECT heroes.hero_id, heroes.name, heroes.hero_class,
                  heroes.level, heroes.xp, guilds.name
           FROM heroes
           LEFT JOIN guilds ON guilds.guild_id = heroes.guild_id
           ORDER BY heroes.name"""
    ).fetchall()


def create_hero(conn, name, hero_class, level, xp, guild_id):
    name = clean_name(name, "Hero name")
    hero_class = clean_choice(hero_class, hero_classes, "Hero class")
    level = clean_int(level, "Level", 1, 20)
    xp = clean_int(xp, "XP", 0, 1000000)

    if guild_id is not None:
        guild_id = clean_int(guild_id, "Guild ID", 1, 1000000)
        get_guild(conn, guild_id)

    old_hero = conn.execute(
        "SELECT * FROM heroes WHERE name = ?", (name,)
    ).fetchone()
    if old_hero is not None:
        raise ValueError("This hero name is already being used")

    with conn:
        cursor = conn.execute(
            """INSERT INTO heroes (name, hero_class, level, xp, guild_id)
               VALUES (?, ?, ?, ?, ?)""",
            (name, hero_class, level, xp, guild_id)
        )
    return cursor.lastrowid


def update_hero(conn, hero_id, name, hero_class, level, xp, guild_id):
    get_hero(conn, hero_id)
    name = clean_name(name, "Hero name")
    hero_class = clean_choice(hero_class, hero_classes, "Hero class")
    level = clean_int(level, "Level", 1, 20)
    xp = clean_int(xp, "XP", 0, 1000000)

    if guild_id is not None:
        guild_id = clean_int(guild_id, "Guild ID", 1, 1000000)
        get_guild(conn, guild_id)

    old_hero = conn.execute(
        "SELECT * FROM heroes WHERE name = ? AND hero_id != ?",
        (name, hero_id)
    ).fetchone()
    if old_hero is not None:
        raise ValueError("This hero name is already being used")

    with conn:
        conn.execute(
            """UPDATE heroes
               SET name = ?, hero_class = ?, level = ?, xp = ?, guild_id = ?
               WHERE hero_id = ?""",
            (name, hero_class, level, xp, guild_id, hero_id)
        )


def delete_hero(conn, hero_id):
    get_hero(conn, hero_id)
    with conn:
        # I remove the hero's quest records before deleting the hero
        conn.execute("DELETE FROM quest_log WHERE hero_id = ?", (hero_id,))
        conn.execute("DELETE FROM heroes WHERE hero_id = ?", (hero_id,))


def search_heroes(conn, name="", hero_class=""):
    name_pattern = "%" + name.strip() + "%"
    class_pattern = "%" + hero_class.strip() + "%"
    return conn.execute(
        """SELECT heroes.hero_id, heroes.name, heroes.hero_class,
                  heroes.level, heroes.xp, guilds.name
           FROM heroes
           LEFT JOIN guilds ON guilds.guild_id = heroes.guild_id
           WHERE heroes.name LIKE ? AND heroes.hero_class LIKE ?
           ORDER BY heroes.name""",
        (name_pattern, class_pattern)
    ).fetchall()


def get_quest(conn, quest_id):
    row = conn.execute(
        "SELECT * FROM quests WHERE quest_id = ?", (quest_id,)
    ).fetchone()
    if row is None:
        raise ValueError("Quest not found")
    return row


def list_quests(conn):
    return conn.execute(
        "SELECT * FROM quests ORDER BY min_level, title"
    ).fetchall()


def create_quest(conn, title, description, min_level, xp_reward, gold_reward):
    title = clean_name(title, "Quest title")
    old_quest = conn.execute(
        "SELECT * FROM quests WHERE title = ?", (title,)
    ).fetchone()
    if old_quest is not None:
        raise ValueError("This quest title is already being used")
    min_level = clean_int(min_level, "Minimum level", 1, 20)
    xp_reward = clean_int(xp_reward, "XP reward", 0, 100000)
    gold_reward = clean_int(gold_reward, "Gold reward", 0, 100000)

    with conn:
        cursor = conn.execute(
            """INSERT INTO quests
               (title, description, min_level, xp_reward, gold_reward)
               VALUES (?, ?, ?, ?, ?)""",
            (title, description, min_level, xp_reward, gold_reward)
        )
    return cursor.lastrowid


def update_quest(conn, quest_id, title, description, min_level, xp_reward, gold_reward):
    get_quest(conn, quest_id)
    title = clean_name(title, "Quest title")
    old_quest = conn.execute(
        "SELECT * FROM quests WHERE title = ? AND quest_id != ?",
        (title, quest_id)
    ).fetchone()
    if old_quest is not None:
        raise ValueError("This quest title is already being used")
    min_level = clean_int(min_level, "Minimum level", 1, 20)
    xp_reward = clean_int(xp_reward, "XP reward", 0, 100000)
    gold_reward = clean_int(gold_reward, "Gold reward", 0, 100000)

    with conn:
        conn.execute(
            """UPDATE quests
               SET title = ?, description = ?, min_level = ?,
                   xp_reward = ?, gold_reward = ?
               WHERE quest_id = ?""",
            (title, description, min_level, xp_reward, gold_reward, quest_id)
        )


def delete_quest(conn, quest_id):
    get_quest(conn, quest_id)
    stages = conn.execute(
        "SELECT COUNT(*) FROM quest_stages WHERE quest_id = ?", (quest_id,)
    ).fetchone()[0]

    with conn:
        # I remove the linked records first so they do not point to a missing quest
        conn.execute("DELETE FROM quest_log WHERE quest_id = ?", (quest_id,))
        conn.execute("DELETE FROM quest_stages WHERE quest_id = ?", (quest_id,))
        conn.execute("DELETE FROM quests WHERE quest_id = ?", (quest_id,))

    return stages


def get_stages(conn, quest_id):
    get_quest(conn, quest_id)
    return conn.execute(
        """SELECT quest_id, stage_no, title, enemy, difficulty
           FROM quest_stages WHERE quest_id = ? ORDER BY stage_no""",
        (quest_id,)
    ).fetchall()


def list_all_stages(conn):
    return conn.execute(
        """SELECT quests.title, quest_stages.quest_id, quest_stages.stage_no,
                  quest_stages.title, quest_stages.enemy, quest_stages.difficulty
           FROM quest_stages
           JOIN quests ON quests.quest_id = quest_stages.quest_id
           ORDER BY quests.title, quest_stages.stage_no"""
    ).fetchall()


def add_stage(conn, quest_id, title, enemy, difficulty):
    get_quest(conn, quest_id)
    title = clean_name(title, "Stage title")
    enemy = clean_name(enemy, "Enemy")
    difficulty = clean_int(difficulty, "Difficulty", 1, 10)

    old_stages = get_stages(conn, quest_id)
    next_stage = 1
    for stage in old_stages:
        if stage[1] >= next_stage:
            next_stage = stage[1] + 1

    with conn:
        conn.execute(
            """INSERT INTO quest_stages
               (quest_id, stage_no, title, enemy, difficulty)
               VALUES (?, ?, ?, ?, ?)""",
            (quest_id, next_stage, title, enemy, difficulty)
        )
    return next_stage


def get_stage(conn, quest_id, stage_no):
    row = conn.execute(
        """SELECT * FROM quest_stages
           WHERE quest_id = ? AND stage_no = ?""",
        (quest_id, stage_no)
    ).fetchone()
    if row is None:
        raise ValueError("Stage not found")
    return row


def update_stage(conn, quest_id, stage_no, title, enemy, difficulty):
    get_stage(conn, quest_id, stage_no)
    title = clean_name(title, "Stage title")
    enemy = clean_name(enemy, "Enemy")
    difficulty = clean_int(difficulty, "Difficulty", 1, 10)

    with conn:
        conn.execute(
            """UPDATE quest_stages
               SET title = ?, enemy = ?, difficulty = ?
               WHERE quest_id = ? AND stage_no = ?""",
            (title, enemy, difficulty, quest_id, stage_no)
        )


def delete_stage(conn, quest_id, stage_no):
    get_stage(conn, quest_id, stage_no)
    with conn:
        conn.execute(
            "DELETE FROM quest_stages WHERE quest_id = ? AND stage_no = ?",
            (quest_id, stage_no)
        )


def get_quest_log(conn, hero_id):
    get_hero(conn, hero_id)
    return conn.execute(
        """SELECT quests.quest_id, quests.title, quest_log.status
           FROM quest_log
           JOIN quests ON quests.quest_id = quest_log.quest_id
           WHERE quest_log.hero_id = ?
           ORDER BY quests.title""",
        (hero_id,)
    ).fetchall()


def list_quest_log(conn):
    return conn.execute(
        """SELECT heroes.name, quests.title, quest_log.hero_id,
                  quest_log.quest_id, quest_log.status
           FROM quest_log
           JOIN heroes ON heroes.hero_id = quest_log.hero_id
           JOIN quests ON quests.quest_id = quest_log.quest_id
           ORDER BY heroes.name, quests.title"""
    ).fetchall()


def accept_quest(conn, hero_id, quest_id):
    hero = get_hero(conn, hero_id)
    quest = get_quest(conn, quest_id)

    if hero[3] < quest[3]:
        raise ValueError("This hero does not meet the quest's minimum level")

    old_entry = conn.execute(
        "SELECT * FROM quest_log WHERE hero_id = ? AND quest_id = ?",
        (hero_id, quest_id)
    ).fetchone()
    if old_entry is not None:
        raise ValueError("This quest is already in the hero's quest log")

    with conn:
        conn.execute(
            "INSERT INTO quest_log (hero_id, quest_id, status) VALUES (?, ?, 'Accepted')",
            (hero_id, quest_id)
        )


def update_quest_status(conn, hero_id, quest_id, status):
    get_hero(conn, hero_id)
    get_quest(conn, quest_id)
    status = clean_choice(status, quest_statuses, "Quest status")

    old_entry = conn.execute(
        "SELECT * FROM quest_log WHERE hero_id = ? AND quest_id = ?",
        (hero_id, quest_id)
    ).fetchone()
    if old_entry is None:
        raise ValueError("This quest is not in the hero's quest log")

    with conn:
        conn.execute(
            "UPDATE quest_log SET status = ? WHERE hero_id = ? AND quest_id = ?",
            (status, hero_id, quest_id)
        )


def delete_quest_log_entry(conn, hero_id, quest_id):
    old_entry = conn.execute(
        "SELECT * FROM quest_log WHERE hero_id = ? AND quest_id = ?",
        (hero_id, quest_id)
    ).fetchone()
    if old_entry is None:
        raise ValueError("Quest log entry not found")

    with conn:
        conn.execute(
            "DELETE FROM quest_log WHERE hero_id = ? AND quest_id = ?",
            (hero_id, quest_id)
        )


def search_quests(conn, keyword=""):
    pattern = "%" + keyword.strip() + "%"
    return conn.execute(
        """SELECT quest_id, title, min_level, xp_reward, gold_reward
           FROM quests
           WHERE title LIKE ? OR description LIKE ?
           ORDER BY title""",
        (pattern, pattern)
    ).fetchall()

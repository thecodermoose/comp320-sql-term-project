"""RPG Guild Manager command-line application

Run python app.py to start the program
To reload the sample data, delete guild.db and run the program again
"""

import sqlite3

import crud
import db


def show_table(headers, rows):
    if len(rows) == 0:
        print("No records found")
        return

    widths = []
    for index in range(len(headers)):
        width = len(str(headers[index]))
        for row in rows:
            value = "-" if row[index] is None else str(row[index])
            if len(value) > width:
                width = len(value)
        if width > 28:
            width = 28
        widths.append(width + 2)

    line = ""
    for index in range(len(headers)):
        line = line + str(headers[index]).ljust(widths[index])
    print(line)
    print("-" * sum(widths))

    for row in rows:
        line = ""
        for index in range(len(row)):
            value = "-" if row[index] is None else str(row[index])
            if len(value) > widths[index] - 2:
                value = value[:widths[index] - 3] + "."
            line = line + value.ljust(widths[index])
        print(line)


def ask(prompt):
    return input(prompt + ": ").strip()


def ask_int(prompt, low, high):
    while True:
        try:
            return crud.clean_int(input(prompt + ": "), prompt, low, high)
        except ValueError as error:
            print(error)


def ask_optional_guild():
    text = input("Guild ID (leave blank for no guild): ").strip()
    if text == "":
        return None
    return crud.clean_int(text, "Guild ID", 1, 1000000)


def confirm(prompt):
    answer = input(prompt + " (y/n): ").strip().lower()
    return answer == "y" or answer == "yes"


def run_menu(conn, title, options, last_option="Back"):
    while True:
        print("\n" + title)
        number = 1
        for label, action in options:
            print("  " + str(number) + ". " + label)
            number = number + 1
        print("  0. " + last_option)

        choice = input("Choose: ").strip()
        if choice == "0":
            return

        if choice.isdigit() and 1 <= int(choice) <= len(options):
            action = options[int(choice) - 1][1]
            try:
                action(conn)
            except (ValueError, sqlite3.IntegrityError) as error:
                print("Error: " + str(error))
        else:
            print("Please choose a number from the menu")


def list_heroes(conn):
    rows = crud.list_heroes(conn)
    show_table(["ID", "Name", "Class", "Level", "XP", "Guild"], rows)


def view_hero(conn):
    hero_id = ask_int("Hero ID", 1, 1000000)
    hero = crud.get_hero(conn, hero_id)
    guild_name = "No guild"
    if hero[5] is not None:
        guild_name = crud.get_guild(conn, hero[5])[1]
    print("Name:", hero[1])
    print("Class:", hero[2])
    print("Level:", hero[3])
    print("XP:", hero[4])
    print("Guild:", guild_name)


def add_hero(conn):
    name = ask("Hero name")
    hero_class = ask("Class (Warrior/Mage/Rogue/Cleric/Ranger)")
    level = ask_int("Level", 1, 20)
    xp = ask_int("XP", 0, 1000000)
    guild_id = ask_optional_guild()
    hero_id = crud.create_hero(conn, name, hero_class, level, xp, guild_id)
    print("Hero added with ID", hero_id)


def update_hero(conn):
    hero_id = ask_int("Hero ID to update", 1, 1000000)
    hero = crud.get_hero(conn, hero_id)
    print("Leave a field blank to keep its current value")

    name = input("Name [" + hero[1] + "]: ").strip()
    if name == "":
        name = hero[1]

    hero_class = input("Class [" + hero[2] + "]: ").strip()
    if hero_class == "":
        hero_class = hero[2]

    level_text = input("Level [" + str(hero[3]) + "]: ").strip()
    if level_text == "":
        level = hero[3]
    else:
        level = level_text

    xp_text = input("XP [" + str(hero[4]) + "]: ").strip()
    if xp_text == "":
        xp = hero[4]
    else:
        xp = xp_text

    guild_text = input("Guild ID [" + str(hero[5]) + "] (type none to remove): ").strip()
    if guild_text == "":
        guild_id = hero[5]
    elif guild_text.lower() == "none":
        guild_id = None
    else:
        guild_id = guild_text

    crud.update_hero(conn, hero_id, name, hero_class, level, xp, guild_id)
    print("Hero updated")


def delete_hero(conn):
    hero_id = ask_int("Hero ID to delete", 1, 1000000)
    hero = crud.get_hero(conn, hero_id)
    if confirm("Delete " + hero[1] + " and their quest log entries?"):
        crud.delete_hero(conn, hero_id)
        print("Hero deleted")
    else:
        print("Nothing was deleted")


def heroes_menu(conn):
    run_menu(conn, "Heroes", [
        ("List heroes", list_heroes),
        ("View a hero", view_hero),
        ("Add a hero", add_hero),
        ("Update a hero", update_hero),
        ("Delete a hero", delete_hero)
    ])


def list_guilds(conn):
    show_table(["ID", "Name", "Motto"], crud.list_guilds(conn))


def view_guild(conn):
    guild_id = ask_int("Guild ID", 1, 1000000)
    guild = crud.get_guild(conn, guild_id)
    print("Guild:", guild[1])
    print("Motto:", guild[2])
    print("Members:")
    show_table(["ID", "Name", "Class", "Level", "XP"], crud.guild_members(conn, guild_id))


def add_guild(conn):
    name = ask("Guild name")
    motto = ask("Motto (optional)")
    guild_id = crud.create_guild(conn, name, motto)
    print("Guild added with ID", guild_id)


def update_guild(conn):
    guild_id = ask_int("Guild ID to update", 1, 1000000)
    guild = crud.get_guild(conn, guild_id)
    name = input("Name [" + guild[1] + "]: ").strip()
    if name == "":
        name = guild[1]
    motto = input("Motto [" + str(guild[2]) + "]: ").strip()
    if motto == "":
        motto = guild[2]
    crud.update_guild(conn, guild_id, name, motto)
    print("Guild updated")


def delete_guild(conn):
    guild_id = ask_int("Guild ID to delete", 1, 1000000)
    guild = crud.get_guild(conn, guild_id)
    if confirm("Delete " + guild[1] + "? Its heroes will stay without a guild"):
        members = crud.delete_guild(conn, guild_id)
        print("Guild deleted. Members without a guild:", members)
    else:
        print("Nothing was deleted")


def guilds_menu(conn):
    run_menu(conn, "Guilds", [
        ("List guilds", list_guilds),
        ("View a guild and its members", view_guild),
        ("Add a guild", add_guild),
        ("Update a guild", update_guild),
        ("Delete a guild", delete_guild)
    ])


def list_quests(conn):
    show_table(
        ["ID", "Title", "Min level", "XP reward", "Gold reward"],
        crud.list_quests(conn)
    )


def view_quest(conn):
    quest_id = ask_int("Quest ID", 1, 1000000)
    quest = crud.get_quest(conn, quest_id)
    print("Title:", quest[1])
    print("Description:", quest[2])
    print("Minimum level:", quest[3])
    print("XP reward:", quest[4])
    print("Gold reward:", quest[5])
    print("Stages:")
    stages = crud.get_stages(conn, quest_id)
    show_table(["Quest ID", "Stage", "Title", "Enemy", "Difficulty"], stages)


def add_quest(conn):
    title = ask("Quest title")
    description = ask("Description")
    min_level = ask_int("Minimum hero level", 1, 20)
    xp_reward = ask_int("XP reward", 0, 100000)
    gold_reward = ask_int("Gold reward", 0, 100000)
    quest_id = crud.create_quest(conn, title, description, min_level, xp_reward, gold_reward)
    print("Quest added with ID", quest_id)
    print("Use the Quest Stages menu to add stages to this quest")


def update_quest(conn):
    quest_id = ask_int("Quest ID to update", 1, 1000000)
    quest = crud.get_quest(conn, quest_id)
    print("Leave a field blank to keep its current value")

    title = input("Title [" + quest[1] + "]: ").strip()
    if title == "":
        title = quest[1]
    description = input("Description [" + str(quest[2]) + "]: ").strip()
    if description == "":
        description = quest[2]
    min_level = input("Minimum level [" + str(quest[3]) + "]: ").strip()
    if min_level == "":
        min_level = quest[3]
    xp_reward = input("XP reward [" + str(quest[4]) + "]: ").strip()
    if xp_reward == "":
        xp_reward = quest[4]
    gold_reward = input("Gold reward [" + str(quest[5]) + "]: ").strip()
    if gold_reward == "":
        gold_reward = quest[5]

    crud.update_quest(conn, quest_id, title, description, min_level, xp_reward, gold_reward)
    print("Quest updated")


def delete_quest(conn):
    quest_id = ask_int("Quest ID to delete", 1, 1000000)
    quest = crud.get_quest(conn, quest_id)
    if confirm("Delete " + quest[1] + ", its stages and quest log entries?"):
        stage_count = crud.delete_quest(conn, quest_id)
        print("Quest deleted. Stages removed:", stage_count)
    else:
        print("Nothing was deleted")


def quests_menu(conn):
    run_menu(conn, "Quests", [
        ("List quests", list_quests),
        ("View a quest and its stages", view_quest),
        ("Add a quest", add_quest),
        ("Update a quest", update_quest),
        ("Delete a quest", delete_quest)
    ])


def list_all_stages(conn):
    rows = crud.list_all_stages(conn)
    show_table(["Quest", "Quest ID", "Stage", "Title", "Enemy", "Difficulty"], rows)


def add_stage(conn):
    quest_id = ask_int("Quest ID", 1, 1000000)
    title = ask("Stage title")
    enemy = ask("Enemy")
    difficulty = ask_int("Difficulty", 1, 10)
    stage_no = crud.add_stage(conn, quest_id, title, enemy, difficulty)
    print("Stage added with number", stage_no)


def update_stage(conn):
    quest_id = ask_int("Quest ID", 1, 1000000)
    stage_no = ask_int("Stage number", 1, 1000000)
    stage = crud.get_stage(conn, quest_id, stage_no)

    title = input("Stage title [" + stage[2] + "]: ").strip()
    if title == "":
        title = stage[2]
    enemy = input("Enemy [" + stage[3] + "]: ").strip()
    if enemy == "":
        enemy = stage[3]
    difficulty = input("Difficulty [" + str(stage[4]) + "]: ").strip()
    if difficulty == "":
        difficulty = stage[4]

    crud.update_stage(conn, quest_id, stage_no, title, enemy, difficulty)
    print("Stage updated")


def delete_stage(conn):
    quest_id = ask_int("Quest ID", 1, 1000000)
    stage_no = ask_int("Stage number", 1, 1000000)
    if confirm("Delete this stage?"):
        crud.delete_stage(conn, quest_id, stage_no)
        print("Stage deleted")
    else:
        print("Nothing was deleted")


def stages_menu(conn):
    run_menu(conn, "Quest Stages", [
        ("List all stages", list_all_stages),
        ("Add a stage", add_stage),
        ("Update a stage", update_stage),
        ("Delete a stage", delete_stage)
    ])


def list_quest_log(conn):
    rows = crud.list_quest_log(conn)
    show_table(["Hero", "Quest", "Hero ID", "Quest ID", "Status"], rows)


def view_hero_quests(conn):
    hero_id = ask_int("Hero ID", 1, 1000000)
    hero = crud.get_hero(conn, hero_id)
    print("Quest log for", hero[1])
    show_table(["Quest ID", "Quest", "Status"], crud.get_quest_log(conn, hero_id))


def accept_quest(conn):
    hero_id = ask_int("Hero ID", 1, 1000000)
    quest_id = ask_int("Quest ID", 1, 1000000)
    crud.accept_quest(conn, hero_id, quest_id)
    print("Quest added to the hero's log")


def update_quest_status(conn):
    hero_id = ask_int("Hero ID", 1, 1000000)
    quest_id = ask_int("Quest ID", 1, 1000000)
    status = ask("New status (Accepted/Completed/Failed)")
    crud.update_quest_status(conn, hero_id, quest_id, status)
    print("Quest status updated")


def delete_quest_log_entry(conn):
    hero_id = ask_int("Hero ID", 1, 1000000)
    quest_id = ask_int("Quest ID", 1, 1000000)
    if confirm("Remove this quest from the hero's log?"):
        crud.delete_quest_log_entry(conn, hero_id, quest_id)
        print("Quest log entry removed")
    else:
        print("Nothing was deleted")


def quest_log_menu(conn):
    run_menu(conn, "Quest Log", [
        ("View all quest log entries", list_quest_log),
        ("View one hero's quest log", view_hero_quests),
        ("Accept a quest", accept_quest),
        ("Update quest status", update_quest_status),
        ("Remove a quest log entry", delete_quest_log_entry)
    ])


def search_heroes(conn):
    name = ask("Hero name contains (blank for any)")
    hero_class = ask("Hero class contains (blank for any)")
    rows = crud.search_heroes(conn, name, hero_class)
    show_table(["ID", "Name", "Class", "Level", "XP", "Guild"], rows)


def search_quests(conn):
    keyword = ask("Word in quest title or description")
    rows = crud.search_quests(conn, keyword)
    show_table(["ID", "Title", "Min level", "XP reward", "Gold reward"], rows)


def search_menu(conn):
    run_menu(conn, "Search", [
        ("Search heroes", search_heroes),
        ("Search quests", search_quests)
    ])


def main():
    conn = db.get_connection()
    db.create_tables(conn)
    if db.count_records(conn) == 0:
        db.seed_data(conn)

    print("\nRPG GUILD MANAGER")
    run_menu(conn, "Main Menu", [
        ("Heroes", heroes_menu),
        ("Guilds", guilds_menu),
        ("Quests", quests_menu),
        ("Quest Stages", stages_menu),
        ("Quest Log", quest_log_menu),
        ("Search", search_menu)
    ], "Exit")
    conn.close()
    print("Goodbye")


if __name__ == "__main__":
    try:
        main()
    except (KeyboardInterrupt, EOFError):
        print("\nGoodbye")

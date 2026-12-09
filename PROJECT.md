# RPG Guild Manager

## Project Overview

I created RPG Guild Manager using Python and SQLite

It is a simple program where I can manage heroes, guilds and quests using a numbered menu

A user can add new records, view them, update them, delete them and search for records

## Dataset

I made a fictional RPG dataset for this project. It is not downloaded from another website

The sample data includes heroes, guilds, quests, enemies and quest stages. I used AI to help create some sample names, quest details and values

## Database Tables

My database has five tables

| Table | What it stores |
|---|---|
| `guilds` | Guild names and mottos |
| `heroes` | Hero names, classes, levels, XP and guild IDs |
| `quests` | Quest names, descriptions and rewards |
| `quest_stages` | Stages and enemies for each quest |
| `quest_log` | Quests accepted or completed by each hero |

## Database Design

I used primary keys to give each record its own ID and foreign keys to connect the tables

I have three strong entities: `guilds`, `heroes` and `quests`

`quest_stages` is a weak entity because a stage belongs to a particular quest. I use `quest_id` and `stage_no` together as its primary key because stage numbers can repeat in different quests

`quest_log` connects heroes and quests. It allows one hero to have many quests and one quest to be connected to many heroes

## Relationships

My database has these relationships

- One guild can have many heroes, but a hero can belong to one guild or have no guild
- One quest can have many stages, and each stage belongs to one quest
- Heroes and quests have a many-to-many relationship through `quest_log`

## ERD

The ERD was created using dbdiagram.io. It shows the five database tables and their relationships. The diagram is saved in the project folder as `ERD.pdf`

## CRUD Operations

I added CRUD operations to manage the records in my database

- **Create:** Add new guilds, heroes, quests, stages and quest log records
- **Read:** View records and their related information
- **Update:** Change existing records
- **Delete:** Remove records from the database

I also added checks when deleting records so related information is handled properly. For example, when I delete a guild, its heroes stay in the database but no longer belong to that guild

## Search Feature

I added a search feature so users can find heroes by name or class and quests by words in their title or description

## Data Validation

I added checks to prevent common mistakes

- Names cannot be empty
- Numbers must be within the allowed range
- Duplicate names are not allowed
- Entered IDs must exist in the database
- Hero classes and quest statuses must be valid

I also used database rules such as `PRIMARY KEY`, `FOREIGN KEY`, `NOT NULL`, `UNIQUE` and `DEFAULT`

## How to Run the Program

I used Python and SQLite for this project. SQLite is included with Python through the built-in `sqlite3` module

I also used my own Python files, `app.py`, `crud.py` and `db.py`. No extra packages are needed

To run the program:

1. Open a terminal in the project folder
2. Type `python app.py`
3. Press Enter

The program creates `guild.db` and adds the sample records when it is first run

To start again with the original sample data, close the program, delete `guild.db` and run `python app.py` again

## Testing

I checked the main features using the program menus

I tested adding, viewing, updating, deleting and searching for records

I also checked what happens when I enter an empty name, an incorrect number, an unknown ID or a duplicate name

## AI Acknowledgement

I used ChatGPT to help develop the database idea, plan the relationships between the tables, create some sample data and help with parts of the Python code

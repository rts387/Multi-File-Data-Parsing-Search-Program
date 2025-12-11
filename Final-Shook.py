# -*- coding: utf-8 -*-
"""
Author: Rebecca Shook

Class: CYBR 6150 A - Programming for Investigators

"""
#Used Packages 
import os
import sqlite3
import re

#Reads all files from the folder inputted 
def get_all_files(folder):
    files = []
    try:
        for f in os.listdir(folder):
            full = os.path.join(folder, f)
            if os.path.isfile(full):
                files.append(full)
   #Error
    except FileNotFoundError:
        print("ERROR: Folder not found.")
        return []
    return files


#Parse 
def parse_file(filename):
    try:
        with open(filename, "r", encoding="utf-8", errors="ignore") as f:
            text = f.read()
     #Error
    except Exception:
        print(f"ERROR: Could not read {filename}")
        return None

    #Sets up parasing specifications
    lines = text.splitlines()
    
    data = {
        "moniker": "",
        "date": "",
        "subject": "",
        "comment": "",
        "posts": "",
        "registered": "",
        "source": filename
    }

    #Extract simple header fields by scanning first 20 lines
    for line in lines[:20]:
        if line.lower().startswith("moniker:"):
            data["moniker"] = line.split(":", 1)[1].strip()
        elif line.lower().startswith("date:"):
            data["date"] = line.split(":", 1)[1].strip()
        elif line.lower().startswith("subject:"):
            data["subject"] = line.split(":", 1)[1].strip()
        elif line.lower().startswith("registered:"):
            data["registered"] = line.split(":", 1)[1].strip()
        elif line.lower().startswith("posts:"):
            data["posts"] = line.split(":", 1)[1].strip()

    #Everything after first blank line = comment
    try:
        blank_index = lines.index("")
        comment = "\n".join(lines[blank_index + 1:]).strip()
        data["comment"] = comment
    except ValueError:
        #No blank line found, use whole file
        data["comment"] = text

    return data


#Write to databse and create table 
def init_db():
    conn = sqlite3.connect("forumposts.db")
    c = conn.cursor()
    c.execute("""
        CREATE TABLE IF NOT EXISTS posts (
            id INTEGER PRIMARY KEY,
            moniker TEXT,
            date TEXT,
            subject TEXT,
            comment TEXT,
            posts TEXT,
            registered TEXT,
            source TEXT
        )
    """)
    conn.commit()
    return conn


def insert_into_db(conn, data):
    try:
        c = conn.cursor()
        c.execute("""
            INSERT INTO posts (moniker, date, subject, comment, posts, registered, source)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            data["moniker"], data["date"], data["subject"],
            data["comment"], data["posts"], data["registered"],
            data["source"]
        ))
        conn.commit()
        #Error
    except Exception as e:
        print("DB INSERT ERROR:", e)


#Search Function
def search_db(conn, term):
    c = conn.cursor()
    results = []
    total_count = 0

    c.execute("SELECT id, subject, comment FROM posts")
    for row in c.fetchall():
        pid, subject, comment = row

        #Search Subject
        if subject:
            count = subject.lower().count(term.lower())
            if count > 0:
                results.append((pid, subject))
                total_count += count

        #Search Comments
        if comment:
            lines = comment.splitlines()
            for line in lines:
                count = line.lower().count(term.lower())
                if count > 0:
                    results.append((pid, line))
                    total_count += count

    return results, total_count


#Main program
def main():
    folder = input("Enter folder with text files: ").strip()
    if not folder:
        print("No folder entered.")
        return
    
    #No Files 
    files = get_all_files(folder)
    if not files:
        print("No files found.")
        return

    conn = init_db()

    #Parse and insert each file
    for f in files:
        post = parse_file(f)
        if post:
            insert_into_db(conn, post)

    print("All files processed and stored in forumposts.db")

    #Search loop
    while True:
        term = input("\nEnter search term (or press Enter to quit): ").strip()
        if not term:
            print("Goodbye!")
            break

        results, count = search_db(conn, term)

        print(f"\nFound {count} total matches for '{term}'.\n")
        for pid, line in results:
            print(f"[Post ID {pid}] {line}")

    conn.close()


if __name__ == "__main__":
    main()
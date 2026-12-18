#!/usr/bin/env python3
"""Simple command-line notepad manager that stores notes in a JSON file."""

import json
import os
import argparse
from datetime import datetime

NOTES_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "notes.json")


def _load_notes():
    if not os.path.exists(NOTES_FILE):
        return []
    with open(NOTES_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def _save_notes(notes):
    with open(NOTES_FILE, "w", encoding="utf-8") as f:
        json.dump(notes, f, ensure_ascii=False, indent=2)


def add_note(title, body):
    notes = _load_notes()
    note = {
        "id": len(notes) + 1,
        "title": title,
        "body": body,
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    notes.append(note)
    _save_notes(notes)
    print(f"Note added (ID {note['id']}).")


def list_notes():
    notes = _load_notes()
    if not notes:
        print("No notes found.")
        return
    for n in notes:
        print(f"ID {n['id']} | {n['title']} | {n['created_at']}")
        print(f"  {n['body']}\n")


def delete_note(note_id):
    notes = _load_notes()
    new_notes = [n for n in notes if n["id"] != note_id]
    if len(new_notes) == len(notes):
        print(f"Note ID {note_id} not found.")
        return
    _save_notes(new_notes)
    print(f"Note ID {note_id} deleted.")


def main():
    parser = argparse.ArgumentParser(description="Notepad Manager")
    sub = parser.add_subparsers(dest="command")

    p_add = sub.add_parser("add", help="Add a new note")
    p_add.add_argument("title", help="Note title")
    p_add.add_argument("body", help="Note body")

    p_list = sub.add_parser("list", help="List all notes")

    p_del = sub.add_parser("delete", help="Delete a note by ID")
    p_del.add_argument("id", type=int, help="Note ID to delete")

    args = parser.parse_args()

    if args.command == "add":
        add_note(args.title, args.body)
    elif args.command == "list":
        list_notes()
    elif args.command == "delete":
        delete_note(args.id)
    else:
        parser.print_help()


if __name__ == "__main__":
    main()
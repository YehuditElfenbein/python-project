"""Main of task 8 - separated from the sales project."""
import os

import users
from helpers import handle_errors, show

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
TEAM_SIZES = [15, 20, 76, 88, 4, 43, 19, 5, 9]


@handle_errors
def show_user(names, index):
    """Print a user, or an error message if the user is blocked."""
    print("user {}: {}".format(index, names[index]))


@handle_errors
def main():
    """Run all the exercises of task 8."""
    names_path = users.ensure_file(os.path.join(BASE_DIR, "UsersName.txt"),
                                   ["Chana", "Rochel"])
    emails_path = users.ensure_file(
        os.path.join(BASE_DIR, "UsersEmail.txt"),
        ["ChanaRosen@gmail.com", "RochelKatz@gmail.com"])
    show("8.1 Files", "{}\n{}".format(names_path, emails_path))

    generator = users.read_lines(names_path)
    show("8.2 First name from the generator", next(generator))

    for title, smart_list in (
            ("8.3 All the users", users.get_users(names_path)),
            ("8.4 Even lines", users.get_even_users(names_path))):
        show(title, "{} users, {} are blocked".format(
            len(smart_list), smart_list.blocked))
        show_user(smart_list, 0)
        show_user(smart_list, smart_list.blocked)

    names = list(users.read_lines(names_path))
    emails = list(users.read_lines(emails_path))
    valid, invalid = users.check_emails(emails)
    show("8.5 Emails", "{} valid, invalid: {}".format(len(valid), invalid))
    show("8.6 Gmail emails", users.get_gmail_emails(valid))

    matches = users.match_emails_to_names(emails, names)
    show("8.7 Is the email made of the name")
    for email, is_match in matches.items():
        print("{}: {}".format(email, is_match))

    name = input("\nEnter your name: ").strip()
    is_found, formats, count = users.check_user_name(name, names)
    show("8.8 Is {} in the list".format(name), is_found)
    for title, value in formats.items():
        print("{}: {}".format(title, value))
    print("The letter A appears {} times".format(count))

    show("8.9 Capital letters", users.capitalize_names(names))
    show("8.10 Total profit", users.calculate_profit(TEAM_SIZES))


if __name__ == "__main__":
    main()

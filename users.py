"""Task 8 - the users of the store and their emails."""
import os
import pickle
import re
from functools import reduce
from itertools import islice

EMAIL_PATTERN = re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+(\.[A-Za-z]{2,})+")
GROUP_SIZE, GROUP_PRICE, EXTRA_PRICE = 8, 200, 50


class SmartList:
    """A list whose first 10% of items cannot be accessed (8.3)."""

    __slots__ = ("_items", "_blocked")

    def __init__(self, items, blocked_part=0.1):
        self._items = list(items)
        self._blocked = int(len(self._items) * blocked_part)

    @property
    def blocked(self):
        """Number of the blocked items."""
        return self._blocked

    def __len__(self):
        return len(self._items)

    def __getitem__(self, index):
        """Return an item or a slice, raise an error if it is blocked."""
        positions = range(len(self._items))[index]
        first = (min(positions, default=self._blocked)
                 if isinstance(index, slice) else positions)
        if first < self._blocked:
            raise PermissionError("the first {} users are blocked".format(
                self._blocked))
        return self._items[index]

    def __iter__(self):
        """Go over the allowed items only."""
        return iter(self._items[self._blocked:])


def ensure_file(file_path, default_lines):
    """8.1 - return the path if the file exists, else create a new file.

    The new file is created in the sub folder 'created_files'.
    """
    if os.path.exists(file_path):
        return file_path
    folder = os.path.join(os.path.dirname(file_path), "created_files")
    os.makedirs(folder, exist_ok=True)
    new_path = os.path.join(folder, os.path.basename(file_path))
    with open(new_path, "w", encoding="utf-8") as file:
        file.write("\n".join(default_lines))
    return new_path


def read_lines(file_path):
    """8.2 - generator of the lines in the file, without empty lines."""
    with open(file_path, encoding="utf-8") as file:
        for line in file:
            if line.strip():
                yield line.strip()


def get_users(file_path):
    """8.3 - all the users, the first 10% are blocked."""
    return SmartList(read_lines(file_path))


def get_even_users(file_path):
    """8.4 - the users of the even lines, the first 10% are blocked."""
    return SmartList(islice(read_lines(file_path), 1, None, 2))


def check_emails(emails):
    """8.5 - return two lists: the valid emails and the invalid emails."""
    valid = [email for email in emails if EMAIL_PATTERN.fullmatch(email)]
    return valid, [email for email in emails if email not in valid]


def get_gmail_emails(emails):
    """8.6 - return only the Gmail addresses."""
    return list(filter(lambda email: email.lower().endswith("@gmail.com"),
                       emails))


def match_emails_to_names(emails, names):
    """8.7 - check for every email if it contains the name of its user.

    The dictionary keeps every email once, and zip goes over the two lists
    together, so every email stays next to its own name.
    """
    return {email: name.replace(" ", "").lower() in email.lower()
            for email, name in zip(emails, names)}


def check_user_name(name, names):
    """8.8 - search a name, convert it to other formats and count 'A'.

    :return: is the name in the list, dictionary of formats, count of 'A'.
    """
    formats = {"ascii": [ord(letter) for letter in name],
               "binary": [format(ord(letter), "08b") for letter in name],
               "bytes": name.encode("utf-8"),
               "pickle": pickle.dumps(name)}
    restored = "".join(map(chr, formats["ascii"]))
    return restored in names, formats, restored.upper().count("A")


def capitalize_names(names):
    """8.9 - make sure that every name starts with a capital letter."""
    return [name.title() for name in names]


def calculate_profit(team_sizes):
    """8.10 - 200 for every 8 users and 50 for every additional user."""
    return reduce(lambda total, size: total
                  + size // GROUP_SIZE * GROUP_PRICE
                  + size % GROUP_SIZE * EXTRA_PRICE, team_sizes, 0)

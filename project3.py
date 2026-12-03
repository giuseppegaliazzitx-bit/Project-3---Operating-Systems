# Name: Giuseppe Galiazzi
# NetId: dal315218

import sys

# Sizes from the assignment
BLOCK_SIZE = 512
MAGIC = b"4348PRJ3"
MIN_DEGREE = 10
MAX_KEYS = 19
MAX_CHILDREN = 20


# Create a new index file
def cmd_create(args):
    print("not done yet")


# Insert a key and value
def cmd_insert(args):
    print("not done yet")


# Search for a key
def cmd_search(args):
    print("not done yet")


# Load keys and values from a csv file
def cmd_load(args):
    print("not done yet")


# Print every key and value
def cmd_print(args):
    print("not done yet")


# Save every key and value to a csv file
def cmd_extract(args):
    print("not done yet")


# Show how to use the program
def print_usage():
    print("usage: project3 <command> <args>")
    print("  create <indexfile>")
    print("  insert <indexfile> <key> <value>")
    print("  search <indexfile> <key>")
    print("  load <indexfile> <csvfile>")
    print("  print <indexfile>")
    print("  extract <indexfile> <outputfile>")


# Run the right command
def main():
    if len(sys.argv) < 2:
        print_usage()
        return 1

    command = sys.argv[1]
    args = sys.argv[2:]

    if command == "create":
        cmd_create(args)
    elif command == "insert":
        cmd_insert(args)
    elif command == "search":
        cmd_search(args)
    elif command == "load":
        cmd_load(args)
    elif command == "print":
        cmd_print(args)
    elif command == "extract":
        cmd_extract(args)
    else:
        print(f"unknown command {command}")
        print_usage()
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())

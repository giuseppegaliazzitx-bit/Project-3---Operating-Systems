# Name: Giuseppe Galiazzi
# NetId: dal315218

import os
import sys

# Sizes from the assignment
BLOCK_SIZE = 512
MAGIC = b"4348PRJ3"
MIN_DEGREE = 10
MAX_KEYS = 19
MAX_CHILDREN = 20


# Turn a number into 8 bytes big endian
def to_bytes(n):
    return n.to_bytes(8, "big")


# Turn 8 bytes big endian into a number
def from_bytes(b):
    return int.from_bytes(b, "big")


# Build the header block for an empty tree
def empty_header():
    data = MAGIC + to_bytes(0) + to_bytes(1)
    return data + bytes(BLOCK_SIZE - len(data))


# Write the header to the start of the file
def write_header(f, root, next_block):
    f.seek(0)
    data = MAGIC + to_bytes(root) + to_bytes(next_block)
    f.write(data + bytes(BLOCK_SIZE - len(data)))


# Read the root id and next block id from the header
def read_header(f):
    f.seek(0)
    data = f.read(BLOCK_SIZE)
    if len(data) != BLOCK_SIZE or data[0:8] != MAGIC:
        return None
    root = from_bytes(data[8:16])
    next_block = from_bytes(data[16:24])
    return root, next_block


# Open an index file and check that it is valid
def open_index(name):
    if not os.path.exists(name):
        print(f"Error: {name} does not exist", file=sys.stderr)
        return None
    if not os.path.isfile(name):
        print(f"Error: {name} is not a regular file", file=sys.stderr)
        return None
    size = os.path.getsize(name)
    if size < BLOCK_SIZE or size % BLOCK_SIZE != 0:
        print(f"Error: {name} is not a valid index file", file=sys.stderr)
        return None
    try:
        f = open(name, "r+b")
    except OSError as e:
        print(f"Error: could not open {name}: {e.strerror}", file=sys.stderr)
        return None
    header = read_header(f)
    if header is None:
        f.close()
        print(f"Error: {name} is not a valid index file", file=sys.stderr)
        return None
    return f, header[0], header[1]


# Create a new index file
def cmd_create(args):
    if len(args) != 1:
        print("Error: usage: project3 create <indexfile>", file=sys.stderr)
        return 1
    name = args[0]

    # x mode fails if the file is already there so it is never changed
    try:
        f = open(name, "xb")
    except FileExistsError:
        print(f"Error: {name} already exists", file=sys.stderr)
        return 1
    except OSError as e:
        print(f"Error: could not create {name}: {e.strerror}", file=sys.stderr)
        return 1

    with f:
        f.write(empty_header())
    print(f"Created index file {name}")
    return 0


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
        return cmd_create(args)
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

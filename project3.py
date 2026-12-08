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
MAX_NUMBER = 2 ** 64 - 1
MAX_NODES_IN_MEMORY = 3

# How many nodes are loaded right now and the most there have been
nodes_in_memory = 0
most_nodes_in_memory = 0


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


# One node of the b-tree
# keys and values have the same length and children has one more than that
# a leaf has all zeros for children
class Node:
    def __init__(self, block_id, parent):
        self.block_id = block_id
        self.parent = parent
        self.keys = []
        self.values = []
        self.children = [0]


# Turn a node into a 512 byte block
def node_to_bytes(node):
    n = len(node.keys)
    data = to_bytes(node.block_id) + to_bytes(node.parent) + to_bytes(n)
    for i in range(MAX_KEYS):
        data += to_bytes(node.keys[i] if i < n else 0)
    for i in range(MAX_KEYS):
        data += to_bytes(node.values[i] if i < n else 0)
    for i in range(MAX_CHILDREN):
        data += to_bytes(node.children[i] if i <= n else 0)
    return data + bytes(BLOCK_SIZE - len(data))


# Turn a 512 byte block back into a node
def bytes_to_node(data):
    node = Node(from_bytes(data[0:8]), from_bytes(data[8:16]))
    n = from_bytes(data[16:24])
    if n > MAX_KEYS:
        return None
    node.keys = [from_bytes(data[24 + 8 * i:32 + 8 * i]) for i in range(n)]
    node.values = [from_bytes(data[176 + 8 * i:184 + 8 * i]) for i in range(n)]
    node.children = [from_bytes(data[328 + 8 * i:336 + 8 * i]) for i in range(n + 1)]
    return node


# Keep count of the nodes in memory so I can check the limit of 3
def count_node():
    global nodes_in_memory, most_nodes_in_memory
    nodes_in_memory += 1
    most_nodes_in_memory = max(most_nodes_in_memory, nodes_in_memory)
    if nodes_in_memory > MAX_NODES_IN_MEMORY:
        raise RuntimeError("more than 3 nodes in memory")


# Read the node in a block from the file
def read_node(f, block_id):
    f.seek(block_id * BLOCK_SIZE)
    data = f.read(BLOCK_SIZE)
    node = None
    if len(data) == BLOCK_SIZE:
        node = bytes_to_node(data)
    if node is None or node.block_id != block_id:
        print(f"Error: block {block_id} is not a good node so the file is bad", file=sys.stderr)
        sys.exit(1)
    count_node()
    return node


# Make a new empty node (it goes at the end of the file when it is written)
def new_node(parent, next_block):
    count_node()
    return Node(next_block, parent)


# Write a node to its block and forget about it
def write_node(f, node):
    global nodes_in_memory
    f.seek(node.block_id * BLOCK_SIZE)
    f.write(node_to_bytes(node))
    nodes_in_memory -= 1


# Forget about a node without writing it
def drop_node():
    global nodes_in_memory
    nodes_in_memory -= 1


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

    # The root and next block have to be inside the file
    if header is None or header[1] < 1 or header[1] * BLOCK_SIZE > size or header[0] >= header[1]:
        f.close()
        print(f"Error: {name} is not a valid index file", file=sys.stderr)
        return None
    return f, header[0], header[1]


# Turn a command line argument into a number that is not negative
def parse_number(text, what):
    if not (text.isascii() and text.isdigit()):
        print(f"Error: {what} must be a whole number that is not negative but got '{text}'", file=sys.stderr)
        return None
    n = int(text)
    if n > MAX_NUMBER:
        print(f"Error: {what} {text} is too big", file=sys.stderr)
        return None
    return n


# Find where the key goes in a node (the first key that is not smaller)
def find_spot(node, key):
    i = 0
    while i < len(node.keys) and key > node.keys[i]:
        i += 1
    return i


# Look for a key and give back its value or None
# only 1 node is in memory at a time
def search(f, root, key):
    block_id = root
    while block_id != 0:
        node = read_node(f, block_id)
        i = find_spot(node, key)
        if i < len(node.keys) and node.keys[i] == key:
            drop_node()
            return node.values[i]
        block_id = node.children[i]
        drop_node()
    return None


# Split a full child of the parent at spot i
# the middle key goes up to the parent and the right half goes in a new node
# nothing is written here and the new node is given back
def split_child(parent, i, child, next_block):
    middle = MIN_DEGREE - 1
    new = new_node(parent.block_id, next_block)
    new.keys = child.keys[middle + 1:]
    new.values = child.values[middle + 1:]
    new.children = child.children[middle + 1:]

    parent.keys.insert(i, child.keys[middle])
    parent.values.insert(i, child.values[middle])
    parent.children.insert(i + 1, new.block_id)

    child.keys = child.keys[:middle]
    child.values = child.values[:middle]
    child.children = child.children[:middle + 1]
    return new


# The children that moved to a new node need to know their new parent
# they are loaded and written one at a time
def fix_parents(f, parent_id, child_ids):
    for child_id in child_ids:
        if child_id != 0:
            node = read_node(f, child_id)
            node.parent = parent_id
            write_node(f, node)


# Put a key and value in the tree and give back the new root and next block
# full nodes get split on the way down so I never have to go back up
# at most 3 nodes are in memory (the parent and the child and the new node)
def insert(f, root, next_block, key, value):
    # Empty tree so the first node is the root
    if root == 0:
        node = new_node(0, next_block)
        root = next_block
        next_block += 1
    else:
        node = read_node(f, root)

    # If the root is full make a new root and split the old one under it
    if len(node.keys) == MAX_KEYS:
        new_root = new_node(0, next_block)
        root = next_block
        next_block += 1
        new_root.children = [node.block_id]
        node.parent = new_root.block_id
        new = split_child(new_root, 0, node, next_block)
        next_block += 1
        moved = new.children[:]
        write_node(f, node)
        write_node(f, new)
        fix_parents(f, new.block_id, moved)
        node = new_root

    # Go down to a leaf and split any full child before going into it
    while node.children[0] != 0:
        i = find_spot(node, key)
        child = read_node(f, node.children[i])
        if len(child.keys) == MAX_KEYS:
            new = split_child(node, i, child, next_block)
            next_block += 1
            moved = new.children[:]

            # The middle key is at spot i now so it says which half to go into
            if key > node.keys[i]:
                keep = new
                other = child
            else:
                keep = child
                other = new
            write_node(f, node)
            write_node(f, other)
            fix_parents(f, new.block_id, moved)
            node = keep
        else:
            write_node(f, node)
            node = child

    # Now it is a leaf with room so put the key in
    i = find_spot(node, key)
    node.keys.insert(i, key)
    node.values.insert(i, value)
    node.children.append(0)
    write_node(f, node)
    return root, next_block



# Give out every key and value in order
# only 1 node is in memory because the parent id is used to go back up
def all_pairs(f, root):
    if root == 0:
        return
    node = read_node(f, root)

    # Go down the left side to the first leaf
    while node.children[0] != 0:
        child_id = node.children[0]
        drop_node()
        node = read_node(f, child_id)

    i = 0
    while True:
        if i < len(node.keys):
            yield node.keys[i], node.values[i]
            i += 1

            # After a key go down the left side of the child to the right of it
            if node.children[0] != 0:
                child_id = node.children[i]
                drop_node()
                node = read_node(f, child_id)
                while node.children[0] != 0:
                    child_id = node.children[0]
                    drop_node()
                    node = read_node(f, child_id)
                i = 0
        else:
            # Out of keys so go back up and find where we came from
            if node.parent == 0:
                drop_node()
                return
            came_from = node.block_id
            parent_id = node.parent
            drop_node()
            node = read_node(f, parent_id)
            if came_from not in node.children:
                print("Error: a parent id is wrong so the file is bad", file=sys.stderr)
                sys.exit(1)
            i = node.children.index(came_from)


# Check that a path is a real file
def check_file(name):
    if not os.path.exists(name):
        print(f"Error: {name} does not exist", file=sys.stderr)
        return False
    if not os.path.isfile(name):
        print(f"Error: {name} is not a regular file", file=sys.stderr)
        return False
    return True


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
    if len(args) != 3:
        print("Error: usage: project3 insert <indexfile> <key> <value>", file=sys.stderr)
        return 1
    key = parse_number(args[1], "key")
    value = parse_number(args[2], "value")
    if key is None or value is None:
        return 1
    opened = open_index(args[0])
    if opened is None:
        return 1
    f, root, next_block = opened

    with f:
        # Duplicates are an error and the file is left alone
        if search(f, root, key) is not None:
            print(f"Error: key {key} is already in the index", file=sys.stderr)
            return 1
        root, next_block = insert(f, root, next_block, key, value)
        write_header(f, root, next_block)
    print(f"Inserted {key},{value}")
    return 0


# Search for a key
def cmd_search(args):
    if len(args) != 2:
        print("Error: usage: project3 search <indexfile> <key>", file=sys.stderr)
        return 1
    key = parse_number(args[1], "key")
    if key is None:
        return 1
    opened = open_index(args[0])
    if opened is None:
        return 1
    f, root, next_block = opened

    with f:
        value = search(f, root, key)
    if value is None:
        print(f"Error: key {key} not found", file=sys.stderr)
        return 1
    print(f"{key},{value}")
    return 0


# Load keys and values from a csv file
def cmd_load(args):
    if len(args) != 2:
        print("Error: usage: project3 load <indexfile> <csvfile>", file=sys.stderr)
        return 1
    opened = open_index(args[0])
    if opened is None:
        return 1
    f, root, next_block = opened

    if not check_file(args[1]):
        f.close()
        return 1
    try:
        csv = open(args[1], "r", encoding="utf-8-sig", errors="replace")
    except OSError as e:
        f.close()
        print(f"Error: could not open {args[1]}: {e.strerror}", file=sys.stderr)
        return 1

    loaded = 0
    skipped = 0
    with f, csv:
        for line_number, line in enumerate(csv, 1):
            line = line.strip()
            if line == "":
                continue
            parts = [p.strip() for p in line.split(",")]
            if len(parts) != 2:
                print(f"Warning: line {line_number} skipped: needs to look like key,value", file=sys.stderr)
                skipped += 1
                continue
            key_text, value_text = parts
            if not (key_text.isascii() and key_text.isdigit()):
                print(f"Warning: line {line_number} skipped: key must be a whole number that is not negative but got '{key_text}'", file=sys.stderr)
                skipped += 1
                continue
            if not (value_text.isascii() and value_text.isdigit()):
                print(f"Warning: line {line_number} skipped: value must be a whole number that is not negative but got '{value_text}'", file=sys.stderr)
                skipped += 1
                continue
            key = int(key_text)
            value = int(value_text)
            if key > MAX_NUMBER or value > MAX_NUMBER:
                print(f"Warning: line {line_number} skipped: number is too big", file=sys.stderr)
                skipped += 1
                continue
            if search(f, root, key) is not None:
                print(f"Warning: line {line_number} skipped: key {key} is already in the index", file=sys.stderr)
                skipped += 1
                continue
            root, next_block = insert(f, root, next_block, key, value)
            write_header(f, root, next_block)
            loaded += 1
    print(f"Loaded {loaded} pairs and skipped {skipped}")
    if skipped > 0:
        print(f"Error: {skipped} lines could not be loaded", file=sys.stderr)
        return 1
    return 0


# Print every key and value
def cmd_print(args):
    if len(args) != 1:
        print("Error: usage: project3 print <indexfile>", file=sys.stderr)
        return 1
    opened = open_index(args[0])
    if opened is None:
        return 1
    f, root, next_block = opened
    with f:
        for key, value in all_pairs(f, root):
            print(f"{key},{value}")
    return 0


# Save every key and value to a csv file
def cmd_extract(args):
    if len(args) != 2:
        print("Error: usage: project3 extract <indexfile> <outputfile>", file=sys.stderr)
        return 1
    opened = open_index(args[0])
    if opened is None:
        return 1
    f, root, next_block = opened

    # x mode so an existing file is never changed
    try:
        out = open(args[1], "x")
    except FileExistsError:
        f.close()
        print(f"Error: {args[1]} already exists", file=sys.stderr)
        return 1
    except OSError as e:
        f.close()
        print(f"Error: could not create {args[1]}: {e.strerror}", file=sys.stderr)
        return 1

    count = 0
    try:
        with f, out:
            for key, value in all_pairs(f, root):
                out.write(f"{key},{value}\n")
                count += 1
    except OSError as e:
        # do not leave a half written file around
        if os.path.exists(args[1]):
            os.remove(args[1])
        print(f"Error: could not write {args[1]}: {e.strerror}", file=sys.stderr)
        return 1
    print(f"Extracted {count} pairs to {args[1]}")
    return 0


# Show how to use the program
def print_usage():
    print("usage: project3 <command> <args>", file=sys.stderr)
    print("  create <indexfile>", file=sys.stderr)
    print("  insert <indexfile> <key> <value>", file=sys.stderr)
    print("  search <indexfile> <key>", file=sys.stderr)
    print("  load <indexfile> <csvfile>", file=sys.stderr)
    print("  print <indexfile>", file=sys.stderr)
    print("  extract <indexfile> <outputfile>", file=sys.stderr)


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
        return cmd_insert(args)
    elif command == "search":
        return cmd_search(args)
    elif command == "load":
        return cmd_load(args)
    elif command == "print":
        return cmd_print(args)
    elif command == "extract":
        return cmd_extract(args)
    else:
        print(f"Error: unknown command {command}", file=sys.stderr)
        print_usage()
        return 1
    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except BrokenPipeError:
        # happens when the output goes to something like head that closes early
        try:
            sys.stderr.close()
        except Exception:
            pass
        sys.exit(0)

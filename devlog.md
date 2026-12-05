# Name: Giuseppe Galiazzi
# NetId: dal315218

# Devlog - CS4348 Project 3 (B-Tree Index File)

## Session 1

### Dec 3, 9:44am - Plan
This project is a program that stores a b-tree in an index file. The file is
made of 512 byte blocks and the first block is a header. Each node fits in one
block. The hard part will probably be only keeping 3 nodes in memory at a time,
especially when splitting.

I'm using Python again like project 2. Today I just want to set up the repo and
a starting file with the commands.

### Dec 3, 10:14am - Reflection
Feeling good so far. The repo is set up and project3.py has all the commands
with stubs so I have something to build on. Next session I'm going to work on
the header and the create command.

### Dec 3, 10:27am - Plan
Today I want to write the helpers for reading and writing the header with 8
byte big endian numbers, and get the create command working. Create should
fail if the file already exists and leave it alone.

### Dec 3, 11:48am - Reflection
Create works. It writes a 512 byte header and I checked the bytes with xxd.
I used x mode so if the file already exists it fails and the file is not
changed. Next session I want to do nodes and then insert and search.

## Session 2

### Dec 4, 5:43pm - Plan
Today is the big one. First I want to write the node helpers that turn a node
into a 512 byte block and back, and read and write a node by its block id.
Then insert with splitting and search. The hard part is only having 3 nodes
in memory at a time, so I will split full nodes on the way down and only 
keep the parent and the child I am looking at.

### Dec 4, 7:45pm - Reflection
Insert and search both work now. I wrote the node helpers first and checked that
a node always comes back out of its block the same then did search, then
insert. The tricky part was splitting. When a node splits the children that
move to the new node need their parent id changed so I save the parent and
the other half first and then fix those children one at a time so I never
have more than 3 nodes loaded. I also had to remember to go into the right
half after a split by looking at the middle key that moved up. I put a counter
in that crashes if more than 3 nodes are loaded and it never went over 3 with
3000 random keys, and the tree was still correct after checking the whole
file. Duplicate keys are an error and the file stays the same. Next session is
load, print and extract.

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

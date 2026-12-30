from a server-
generated captcha
image
Read the distorted image and type the
captcha code (e.g. eaBZgx )
3 / 14

#
Rule
What it checks
How we satisfied it
11
Current time
Password must
include the current
hour and minute in
HH:MM format
Include 13:07 (the time when we
were solving)
12
Atomic number
Must contain the
atomic number of a
displayed element
Server showed Helium → include He
13
Country
identification
Must name the
country shown in a
map silhouette image
Identify the country (e.g. egypt ) from
the silhouette
14
Chess move
A chess puzzle is
shown; must include
the best move in
algebraic notation
Analyze the board position and include
the move (e.g. Rd8 )
15
Colour hex code
Must include the hex
code of a displayed
colour swatch
Sample the colour and include
#efd0f6
16
Include a year
Must contain a
4-digit year
Include 2000
17
Mathematical
function symbol
Must contain a
mathematical
function character
Include ƒ (Latin small f with hook)
18
Password length
must be prime
The total character
count must be a
prime number
Maintain length at exactly 131 (prime)
19
Include your length
The password must
contain its own
length as a number
Include 131 as a substring
20
No four identical
characters in a row
No character may
repeat 4+ times
consecutively
Replace runs like ____ with mixed
characters
4 / 14

#
Rule
What it checks
How we satisfied it
21
Sacrifice chess
pieces
Must sacrifice
specific chess pieces
via the API
Call POST /sanity/api/sacrifice
with the Knight (N) and Queen (Q)
22
Include a bug emoji
Must contain a bug
emoji
Include 🐛
23
Include 3
weightlifter emojis
Must contain three
weightlifter emojis
Include 🏋️‍♀️🏋️‍♀️🏋️‍♀️
24
“I love” the author
Must contain i love
jasuskixd
Include the exact phrase
25
Include a YouTube
URL
Must contain a
YouTube link
Include
https://www.youtube.com/watch?
v=xvFZjo5PgG0&t=4s (a rickroll,
naturally)
26
Morse code audio
An audio clip plays
Morse code that
must be decoded
and included
Decode the audio’s amplitude pattern:
--.. .-- .- . = zwae
27
Reflex token
A Server-Sent Events
stream sends a token
that appears briefly
and must be
captured
Listen to
/sanity/api/reflex/stream/<id>
and capture the token (e.g. gubm )
28
💩 emoji auto-
appears
The server injects a
poop emoji into the
password that must
be removed
Run a cleaning script that strips 💩
and re-injects the clean password
29
Final confirmation
All rules must be
satisfied
simultaneously
Verify all 29 rules pass, then proceed
to the lock phase
5 / 14

Step 3 — Building the console helper toolkit

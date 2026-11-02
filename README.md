#### L.E.X.I

## What is it? (& story behind):
L.E.X.I (working acronym) started out as simple idea through my first-ever (2nd) read-through of "A Game of Thrones", I was tired of reaching for my phone to constantly look up definitions for words I've never seen before, and the sheer volume of words I didn't know the meaning to, made it near impossible to even recall the words I did learn.
So to justify my 5 years of coursework in CS & AI, I took it upon myself to create a small widget/app for my phone/wearable(if I'd ever be able to afford a wearable) that could use Text-To-Speech to give me working definitions for the words during my reading "endeavors"(seems to be working already). 
Well for that reason obviously, I started working on a basic web-app that would have me pick up my phone everytime I need to look up a new word (wait weren't you trying to avoid that??, uh well "All Roads lead to Rome?" & "Rome wasn't built in a day??", so gotta start somewhere). Anyway this is my first commit, with the L.E.X.I-v1 (if you know why it's called lexi, you're a real one.)

# Current Capabilities:
1. Maintains a single local DB, that stores unique combinations per book & words, with their meanings, pos, count & last_looked_up timestamp.
2. (That's pretty much it for now)

# Task per File (for my reference):
1. `lookup.py`: Contains custom fun. lookup() that uses nlkt's WordNet to pick appropriate synsets (i.e their definitions) and return the first one.
2. `db.py`: Uses sqlite3 to maintain a db for storing unique combinations per book & words... , and functions to log a new word, return a list of logged words for a specific book and to delete a word.
3. `main.py`: Uses FastAPI through HTTP routes to wire the two files together.
4. `index.html`: I have limited experience, with JavaScript so this is maintained by Claude. 


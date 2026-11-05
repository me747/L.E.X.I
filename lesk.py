import nltk
from nltk.wsd import lesk
from nltk.corpus import wordnet as wn

test_cases = [
    # (word, sent., expected synset name or None)

    # own cases 
    ("clout",    "a clout on the ear",                          "punch.n.01"),
    ("whetting", "whetting the edge of his axe",                "whet.v.02"),
    ("dugs",     "their withered dugs swayed back and forth",   "dug.n.01"),
    ("bantam",   "he was a swaggering bantam rooster of a youth", None),   # figurative, not in WordNet
    ("forfeits", "a buxom wench and harwin played at forfeits", None),     # the game sense isn't there
    ("solar",    "lysa was waiting alone in her solar",         None),     # no noun sense
    ("unmortared", "the unmortared stones of the old wall",     None),     # word not in WordNet

    # sense exists but isn't first
    ("mail",    "the knight's mail was heavy with rust after the rain",   "chain_mail.n.01"),
    ("keep",    "they retreated to the keep when the outer walls fell",   "keep.n.02"),
    ("page",    "the page ran to fetch the knight's horse",               "page.n.06"),
    ("pike",    "a line of soldiers with long pikes held the bridge",     "pike.n.04"),
    ("bailey",  "the horses were stabled in the bailey",                  "bailey.n.03"),
    ("board",   "he paid for a hot meal and board for the night",         "board.n.04"),

    # controls: first sense is already right
    ("ward",    "the old lord took the orphan boy as his ward",           "ward.n.01"),
    ("squire",  "the squire polished his knight's helm",                  "squire.n.01"),
    ("steward", "the steward counted the household's grain",              "steward.n.01"),
    ("charge",  "the cavalry charge broke their line",                    "charge.n.01"),

    # not in WordNet with the medieval meaning
    ("mace",    "he swung a spiked mace at the guard",                    None),
    ("lists",   "the knights rode onto the lists at dawn",                None),
]


first_wins = 0 # cases when first-sense pick got it right
lesk_wins = 0 # cases when lesk got it right
scored = 0 # cases that have an expected answer
unscored = 0 # cases where expected is None (can't be scored )

for word, sentence, expected in test_cases:
    context = sentence.lower().split()
    candidates = wn.synsets(word)
    first = candidates[0] if candidates else None
    pick = lesk(context, word)

    if expected is None:
        unscored += 1
        first_mark = "-"
        lesk_mark = "-"           
    else: # for cases that can be scored
        scored += 1
        if first is not None and first.name() == expected:
            first_wins += 1
            first_mark = "OK"
        else:
            first_mark = "WRONG"
        
        if pick is not None and pick.name() == expected:
            lesk_wins += 1
            lesk_mark = "OK"
        else:
            lesk_mark = "WRONG"
   
    first_def = first.definition() if first is not None else "(nothing found)"
    lesk_def = pick.definition() if pick is not None else "(nothing found)"
       
    print(f"\n{word}: {sentence}")
    print(f"  expected: {expected}")
    print(f"  first-sense [{first_mark}], {first_def}")
    print(f"  lesk        [{lesk_mark}], {lesk_def}")

print("\nsummary:")
print(f"scored cases: {scored}")
print(f"first-sense correct: {first_wins}/{scored}")
print(f"lesk correct:        {lesk_wins}/{scored}")
print(f"not scorable (expected None): {unscored}")

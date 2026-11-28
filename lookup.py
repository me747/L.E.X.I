# turns word into definition, no web, no database in here

import re
import nltk 
from nltk.corpus import wordnet as wn

# nltk.download("wordnet")


MAX_SENSES = 5
POS_NAMES = {
        "n": "noun",
        "v": "verb",
        "a": "adjective",
        "s": "adjective", # s -> adjective satellite in WordNet
        "r": "adverb" 
    }

def normalize(word):

    return re.sub(r"[^\w\s]", '', word).lower()

def normalize_title(title):
    cleaned =  re.sub(r"[^\w\s]", '', title).lower()

    return " ".join(cleaned.split())

def lookup(word):
    """return {"definition":str, "pos": str} for the word, None if not found
    - download wordnet, one time initially 
    - get synsets for the word, if none, return None
    - otherwise use the first synset's def. and part of speech
    """
   
    synsets = wn.synsets(word)

    if not synsets:
        return None

    synset = synsets[0]
    definition = synset.definition()
    pos = synset.pos()

    return {"definition": definition,
            "pos": POS_NAMES.get(pos, pos)}

def all_senses(word):
    """returns a list of dict. each with a definition and pos
    """

    synsets = wn.synsets(word)

    if not synsets:
        return []

    senses = []

    for synset in synsets[:MAX_SENSES]:
        senses.append({"synset":synset.name(),"definition":synset.definition(),
        "pos": POS_NAMES.get(synset.pos(), synset.pos())})

    return senses 
    
    
if __name__ == "__main__":

    # for w in ["insipid", "Raucous", "portcullis", "contrite.", "asdfgh"]:
    #     print(w, "->", lookup(normalize(w)))
    
    # for s in wn.synsets("clout")[:5]:
    #     print(s.pos(), s.definition())

    # added new func. to return list of dict. word senses

    print(all_senses("clout"))
"""
Brisart File Organizer — tokenizing and stopwords.

Purpose:
    Splits transcript text into lowercase word tokens and decides which tokens
    carry meaning (content words) versus conversational glue, fillers and
    profanity that say nothing about what a recording is about.

Communication / relationships:
    Used by analysis/keywords.py, analysis/highlights.py, analysis/groups.py
    and library/search.py, so every part of the tool tokenizes identically.

Settings / parameters:
    STOPWORDS — standard English function words plus spoken filler
    ("yeah", "gonna", "basically", "um" and so on).
    Content words are longer than two characters, not stopwords, not numbers.

Edge cases:
    Curly apostrophes are normalised. A trailing possessive "'s" is removed so
    "bcc's" counts as "bcc". Contractions stay whole ("don't") and are stopwords.

Known limitations:
    English only. No stemming: "compiler" and "compilers" are separate terms.

Examples:
    tokenize("Yeah, BCC's compiler is basically done")
        -> ["yeah", "bcc", "compiler", "is", "basically", "done"]
    is_content("compiler") -> True; is_content("basically") -> False
"""

import re

_TOKEN = re.compile(r"[a-z0-9]+(?:'[a-z]+)*")

STOPWORDS = frozenset("""
a about above after again against all almost along already also although always am among an and another any
anybody anyone anything anyway anyways anywhere are aren't around as at away back be became because become been
before being below between both but by came can can't cannot come comes coming could couldn't did didn't do does
doesn't doing don't done down during each either else enough even ever every everybody everyone everything
few for from further get gets getting go goes going gone got gotten had hadn't has hasn't have haven't having he
he'd he'll her here hers herself him himself his how however i i'd i'll i'm i've if in into is isn't it it'll
its itself just know knew known least less let let's like likes liked made make makes making many may maybe me
mean means meant might mine more most much must my myself need needs needed neither never no nobody none nor not
nothing now of off often oh ok okay on once one only onto or other others our ours ourselves out over own
per perhaps put quite rather really right said same saw say saying says see seen seem seems she she'd she'll
should shouldn't since so some somebody someone something sometimes somewhere still such sure take taken takes
taking tell than that that's the their theirs them themselves then there there's these they they'd they'll
they're they've thing things think thinking thought this those though through thus to together too took toward
towards under until up upon us use used using very want wanted wants was wasn't way ways we we'd we'll we're
we've well went were weren't what what's whatever when where whether which while who who's whole whom whose why
will with within without won't would wouldn't yeah yes yep yup you you'd you'll you're you've your yours
yourself yourselves
um umm uh uhh uhm hmm mm mhm huh ah ahh eh er erm hey wow lol unk
gonna wanna gotta kinda sorta dunno lemme gimme ain't y'all
actually basically literally totally pretty probably definitely obviously exactly honestly seriously
anyway stuff lot lots bit kind sort guy guys dude bro man people person
good great cool awesome nice bad fine big little new old real true
today tonight now time times day days week weeks year years
two three four five six seven eight nine ten hundred thousand million billion first second last next
look looking looked feel feels felt try trying tried talk talking talked told tells
put puts work works going getting gets give gives gave
fuck fucking fucked fuckin shit shitty damn hell crap ass
""".split())


def tokenize(text):
    tokens = _TOKEN.findall(text.lower().replace("\u2019", "'"))
    return [token[:-2] if token.endswith("'s") else token for token in tokens]


def is_content(token):
    return len(token) > 2 and token not in STOPWORDS and not token.isdigit()

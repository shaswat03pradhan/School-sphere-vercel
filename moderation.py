import re

# Banned words list for content moderation (250+ entries)
BANNED_WORDS = [
    # ── Profanity ──
    "fuck", "f*ck", "fck", "fuk", "fuq", "fux", "phuck", "phuk",
    "fucking", "fucked", "fucker", "fuckoff", "fuckhead", "fucktard",
    "shit", "sh1t", "sh!t", "shite", "shitty", "shithead", "shitface",
    "bullshit", "horseshit", "dipshit", "batshit",
    "damn", "dammit", "goddamn", "goddammit",
    "ass", "a$$", "a55", "arse", "arsehole", "asshole", "a**hole",
    "asshat", "asswipe", "jackass", "dumbass", "fatass", "smartass",
    "bitch", "b1tch", "b!tch", "biatch", "biotch",
    "bastard", "b*stard",
    "crap", "crappy",
    "dick", "d1ck", "d!ck", "dickhead", "dickwad",
    "cock", "c0ck", "cocksucker",
    "piss", "pissed", "pissoff",
    "cunt", "c*nt", "cvnt",
    "twat", "tw4t",
    "wanker", "w4nker", "tosser",
    "bellend", "knobhead", "pillock", "plonker",
    "douche", "douchebag", "douche bag",
    "mofo", "motherfucker", "motherf*cker", "mf",
    "stfu", "gtfo", "lmfao",

    # ── Slurs & Hate Speech ──
    "nigger", "n1gger", "nigg3r", "n!gger", "nigga", "n1gga",
    "faggot", "f4ggot", "fag", "f4g",
    "dyke", "d1ke",
    "tranny", "tr4nny",
    "retard", "retarded", "r3tard", "r3tarded",
    "spic", "sp1c",
    "chink", "ch1nk",
    "gook", "g00k",
    "wetback", "w3tback",
    "beaner", "b3aner",
    "kike", "k1ke",
    "cracker", "honky",
    "coon", "c00n",
    "raghead", "towelhead", "sandnigger",
    "zipperhead",
    "jap",
    "paki", "p4ki",
    "gringo",
    "negro",
    "halfbreed", "half breed",
    "mongrel",
    "savage",
    "subhuman", "sub human",
    "white trash",
    "white power", "white supremacy",
    "heil hitler", "sieg heil", "nazi",

    # ── Violence & Threats ──
    "kill yourself", "kill your self", "kys",
    "kill him", "kill her", "kill them",
    "go die", "hope you die", "deserve to die",
    "hang yourself", "hang your self",
    "slit your wrists", "slit wrists",
    "shoot up", "shoot you", "shoot him", "shoot her",
    "stab you", "stab him", "stab her",
    "murder", "murder you",
    "rape", "r4pe", "rap3",
    "terrorist", "terrorism",
    "bomb threat", "bomb this",
    "mass shooting", "school shooting",
    "genocide", "ethnic cleansing",
    "lynch", "lynching",
    "decapitate", "behead",
    "torture",
    "mutilate",
    "bloodbath",
    "slaughter",
    "massacre",
    "execute", "execution",
    "assassinate",
    "strangle",
    "suffocate",
    "drown you",
    "burn alive",
    "acid attack",

    # ── Self-Harm & Suicide ──
    "suicide", "su1cide", "suicidal",
    "cut myself", "cutting myself",
    "self harm", "self-harm", "selfharm",
    "end my life", "end it all",
    "jump off", "jump off a bridge",
    "overdose", "od myself",
    "i want to die", "i wanna die",
    "no reason to live",
    "better off dead",
    "kill myself",

    # ── Drugs & Substances ──
    "drugs", "drug dealer", "drug deal",
    "weed", "w33d", "marijuana",
    "cocaine", "coke line", "crack",
    "meth", "methamphetamine", "crystal meth",
    "heroin", "h3roin", "smack",
    "ecstasy", "mdma", "molly",
    "lsd", "acid tab",
    "shrooms", "mushrooms trip",
    "ketamine", "ket",
    "xanax", "xans", "percocet", "percs",
    "oxycodone", "oxy",
    "fentanyl", "fenty",
    "adderall abuse",
    "snort", "snorting",
    "inject", "shooting up",
    "get high", "getting high",
    "blunt", "doobie", "joint",
    "bong", "dab rig", "edibles",
    "drug plug", "plug me",

    # ── Sexual Content ──
    "nude", "nudes", "n00ds",
    "naked", "nak3d",
    "porn", "p0rn", "pr0n", "pornography",
    "sex", "s3x", "sexx",
    "xxx", "xxxx",
    "hentai", "h3ntai",
    "orgasm", "0rgasm",
    "masturbate", "masturbation", "fap", "fapping",
    "blowjob", "blow job", "bj",
    "handjob", "hand job", "hj",
    "boobs", "b00bs", "tits", "t1ts", "titties",
    "pussy", "pu$$y", "pvssy",
    "penis", "p3nis",
    "vagina", "vag1na",
    "dildo", "vibrator",
    "threesome", "gangbang",
    "milf", "m1lf",
    "onlyfans", "only fans",
    "camgirl", "cam girl",
    "hooker", "escort",
    "stripper", "strip club",
    "erection", "boner",
    "horny", "h0rny",
    "kinky", "fetish",
    "bondage", "bdsm",
    "creampie",
    "cum", "c*m", "cumshot",
    "anal", "an4l",

    # ── Bullying & Insults ──
    "loser", "l0ser",
    "ugly", "ugly af",
    "fat pig", "fat cow", "fatso", "lardass",
    "worthless", "w0rthless",
    "pathetic", "path3tic",
    "nobody likes you", "no one likes you",
    "nobody loves you", "no one loves you",
    "nobody cares", "no one cares",
    "you have no friends",
    "die alone",
    "waste of space", "waste of oxygen", "waste of air",
    "piece of shit", "piece of crap", "piece of trash",
    "go away", "just leave",
    "shut up", "shut the hell up",
    "you suck", "you stink",
    "idiot", "id1ot",
    "moron", "m0ron",
    "imbecile",
    "dimwit", "nitwit", "halfwit",
    "braindead", "brain dead",
    "stupid", "stup1d",
    "dumb", "dumbo",
    "creep", "creepy",
    "freak", "weirdo",
    "psycho", "psych0",
    "mental case",
    "spaz", "sp4z",
    "cripple",
    "lame",

    # ── Weapons ──
    "gun", "g*n",
    "pistol", "handgun",
    "rifle", "ar-15", "ar15", "ak47", "ak-47",
    "shotgun", "sniper",
    "weapon", "w3apon",
    "ammo", "ammunition", "bullets",
    "grenade", "explosive",
    "bomb", "b0mb",
    "knife attack",
    "machete",
    "switchblade",

    # ── Misc Toxic ──
    "wtf", "wth",
    "lmao die",
    "screw you", "screw off",
    "pedo", "p3do", "pedophile",
    "predator",
    "grooming", "groom me",
    "catfish",
    "doxx", "doxxing", "dox",
    "swat", "swatting",
    "cyberbully", "cyber bully",
    "troll",
    "spam",
    "scam", "scammer",
]

# Patterns for harassment (regex)
HARASSMENT_PATTERNS = [
    r"i\s*(will|wanna|want\s*to|am\s*going\s*to|gonna)\s*(hurt|kill|beat|punch|stab|shoot|attack|destroy|ruin|end)\s*(you|him|her|them|everyone|u)",
    r"you\s*(should|deserve\s*to|need\s*to|ought\s*to)\s*(die|suffer|burn|rot|disappear|get\s*hurt)",
    r"nobody\s*(likes|loves|cares\s*about|wants|needs)\s*(you|u)",
    r"no\s*one\s*(likes|loves|cares\s*about|wants|needs)\s*(you|u)",
    r"you\s*(are|r)\s*(so\s*)?(ugly|stupid|dumb|worthless|pathetic|disgusting|repulsive|hideous|gross|useless|trash)",
    r"go\s*(and\s*)?(kill|hang|hurt|cut|shoot|stab)\s*(yourself|urself|ur\s*self)",
    r"i\s*(hope|wish)\s*(you|u)\s*(die|get\s*hurt|suffer|disappear|fail|lose|never)",
    r"the\s*world\s*(would\s*be|is)\s*better\s*(off\s*)?without\s*(you|u)",
    r"everyone\s*(hates|despises|is\s*sick\s*of)\s*(you|u)",
    r"you\s*(don.?t|do\s*not)\s*(deserve|belong|matter)",
    r"(send|show)\s*(me\s*)?(nudes|nude|naked\s*pics|pics\s*of\s*you)",
    r"(wanna|want\s*to)\s*(hook\s*up|smash|bang|get\s*with)",
    r"(i.?ll|gonna|going\s*to)\s*(find|track|hunt)\s*(you|u|where\s*you\s*live)",
    r"(dox|doxx|swat)\s*(you|u|him|her|them)",
]


def check_content(text):
    """
    Check if content is safe for the school platform.
    Returns: {"safe": bool, "reason": str or None}
    """
    if not text or not text.strip():
        return {"safe": False, "reason": "Content cannot be empty."}

    text_lower = text.lower().strip()

    # Check banned words
    for word in BANNED_WORDS:
        # Use word boundary check for single words, substring for phrases
        if ' ' in word:
            if word in text_lower:
                return {
                    "safe": False,
                    "reason": f"Your message contains inappropriate language. Please keep it school-friendly! 🏫"
                }
        else:
            pattern = r'\b' + re.escape(word) + r'\b'
            if re.search(pattern, text_lower):
                return {
                    "safe": False,
                    "reason": f"Your message contains inappropriate language. Please keep it school-friendly! 🏫"
                }

    # Check harassment patterns
    for pattern in HARASSMENT_PATTERNS:
        if re.search(pattern, text_lower):
            return {
                "safe": False,
                "reason": "Your message appears to contain harassment or threats. Let's keep SchoolSphere a safe space! 💜"
            }

    # Check excessive caps (shouting) — more than 70% caps in a message > 10 chars
    if len(text) > 10:
        caps_ratio = sum(1 for c in text if c.isupper()) / len(text)
        if caps_ratio > 0.7:
            return {
                "safe": False,
                "reason": "Please avoid using excessive caps. It feels like shouting! 📢"
            }

    return {"safe": True, "reason": None}

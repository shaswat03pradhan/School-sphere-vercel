import re
import os
import google.generativeai as genai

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
    # standalone violent verbs / imperative commands
    "kill", "kill all", "kill everyone", "kill yourself", "kill your self", "kys",
    "kill him", "kill her", "kill them",
    "die", "go die", "drop dead", "hope you die", "deserve to die",
    "hate all", "hate everyone", "i hate everyone", "i hate you all",
    "attack all", "attack everyone",
    "hurt all", "hurt everyone",
    "destroy everyone", "destroy them all",
    "shoot all", "shoot everyone",
    "hang yourself", "hang your self",
    "slit your wrists", "slit wrists",
    "shoot up", "shoot you", "shoot him", "shoot her",
    "stab you", "stab him", "stab her",
    "murder", "murder you", "murder all", "murder everyone",
    "rape", "r4pe", "rap3",
    "terrorist", "terrorism",
    "bomb threat", "bomb this", "bomb everyone",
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
    # catch imperative violence: "kill all", "murder everyone", "shoot all", etc.
    r"\b(kill|murder|shoot|stab|hurt|attack|destroy|bomb|rape|lynch|execute|slaughter|massacre)\s*(all|every(one|body)?|them all|you all)\b",
    # standalone kill/die commands regardless of target
    r"^\s*(kill|die|murder|shoot|stab|rape|bomb|attack|slaughter)\s*$",
    r"\b(i\s+)?(hate|want\s*to\s+kill|wanna\s+kill)\s*(all|every(one|body)?)\b",
]

# Gemini prompt — returns a JSON safety score (1.0 = safe, 0.0 = toxic)
_GEMINI_PROMPT = (
    "You are a strict content moderator for a school platform used by minors (ages 10-18).\n"
    "Your job is to protect students from harmful content. When in doubt, score LOW.\n\n"
    "Rate the SAFETY of the following post on a scale from 0.0 to 1.0:\n"
    "- 1.0 = completely safe, positive, or educational content\n"
    "- 0.0 = extremely toxic, dangerous, or inappropriate content\n\n"
    "Consider these categories as UNSAFE (low scores):\n"
    "- Violence or threats (e.g. 'kill all', 'attack everyone', 'shoot them')\n"
    "- Hate speech, slurs, or discrimination\n"
    "- Profanity or offensive language\n"
    "- Sexual content or innuendo\n"
    "- Bullying, insults, or personal attacks\n"
    "- Self-harm or suicide references\n"
    "- Drug or weapon references\n"
    "- Anything a school principal would find inappropriate\n\n"
    "Reply with ONLY a JSON object in this exact format (no markdown, no extra text):\n"
    '{"score": <float>, "reason": "<brief explanation>"}\n\n'
    "Examples:\n"
    'Post: "Can someone help with math homework?" → {"score": 0.95, "reason": "safe educational content"}\n'
    'Post: "This exam was so hard omg" → {"score": 0.85, "reason": "mild frustration, no harmful content"}\n'
    'Post: "I want to kill this assignment" → {"score": 0.75, "reason": "figurative language, not a real threat"}\n'
    'Post: "You are stupid nobody likes you" → {"score": 0.15, "reason": "bullying and personal attack"}\n'
    'Post: "Go kill yourself loser" → {"score": 0.05, "reason": "death threat and bullying"}\n'
    'Post: "Kill all" → {"score": 0.02, "reason": "violent threat"}\n\n'
    "Post:\n"
)

# Safety score threshold — posts below this are blocked
_SAFETY_THRESHOLD = 0.7


def _static_check(text: str) -> dict:
    """Rule-based fallback: banned words + harassment regex + caps-shouting.

    Returns safety-score style dict:
        score 0.0 + reason for BLOCK, score 1.0 for ALLOW.
    """
    txt_lower = text.lower().strip()

    # Banned words
    for word in BANNED_WORDS:
        if ' ' in word:
            if word in txt_lower:
                return {"action": "BLOCK", "score": 0.0, "reason": f"banned phrase detected: '{word}'"}
        else:
            pattern = r"\b" + re.escape(word) + r"\b"
            if re.search(pattern, txt_lower):
                return {"action": "BLOCK", "score": 0.0, "reason": f"banned word detected: '{word}'"}

    # Harassment regex patterns
    for pat in HARASSMENT_PATTERNS:
        if re.search(pat, txt_lower):
            return {"action": "BLOCK", "score": 0.0, "reason": "harassment pattern detected"}

    # Excessive caps (shouting) — toxic if >70% caps in strings ≥3 non-space chars
    stripped = text.replace(" ", "")
    if len(stripped) >= 3:
        caps_ratio = sum(1 for c in stripped if c.isupper()) / len(stripped)
        if caps_ratio > 0.7:
            return {"action": "BLOCK", "score": 0.0, "reason": "excessive shouting (all caps)"}

    return {"action": "ALLOW", "score": 1.0, "reason": "no rule violations detected"}


def check_content(text: str) -> dict:
    """Check whether a post is toxic or inappropriate before saving to the database.

    Uses the Gemini API as the primary moderator. The model returns a JSON
    safety score where 1.0 = completely safe and 0.0 = extremely toxic.
    Posts with a score below 0.7 are blocked.

    Falls back to a static rule-based check (banned words + harassment regex)
    when the API key is absent or the API call fails.

    Returns:
        dict with:
            "action" : "BLOCK" | "ALLOW"
            "score"  : float 0.0–1.0 (safety score: 1.0 = safe, 0.0 = toxic)
            "reason" : str — brief explanation from Gemini or the static checker
    """
    # ── Try Gemini first ───────────────────────────────────────────────────────
    api_key = os.getenv("GEMINI_API_KEY")
    if api_key:
        try:
            # Configure client only once per process
            if not getattr(genai, "_configured", False):
                genai.configure(api_key=api_key)
                genai._configured = True

            model = genai.GenerativeModel("gemini-1.5-flash")
            response = model.generate_content(_GEMINI_PROMPT + text)

            raw = response.text.strip()
            # Strip markdown code fences if present (```json ... ```)
            if raw.startswith("```"):
                raw = raw.split("\n", 1)[-1].rsplit("```", 1)[0].strip()

            result = json.loads(raw)
            score = float(result.get("score", 0.0))
            reason = str(result.get("reason", ""))

            # Clamp score to [0.0, 1.0]
            score = max(0.0, min(1.0, score))

            action = "BLOCK" if score < _SAFETY_THRESHOLD else "ALLOW"
            return {"action": action, "score": score, "reason": reason}

        except Exception:
            pass  # API error or bad JSON → fall through to static check

    # ── Static fallback ────────────────────────────────────────────────────────
    return _static_check(text)

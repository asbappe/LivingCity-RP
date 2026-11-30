#!/usr/bin/env python3
"""Makes VOICE_SCRIPTS.md: every voice line the gamemode looks for, in one place, for the owner to record or
generate (the owner, 10 November: "consolidate all the missing voice lines that still need to be recorded/
generated ... all in a single document"), written the way ElevenLabs wants each line. The lists come from the
code itself (the announcer's triggers and tones, the radio's, the G-Man's collapse lines, every dream line), so
it's never out of date: rerun it after adding lines. Never edit VOICE_SCRIPTS.md by hand.

One file since 16 November (the owner: "We previously were using VOICE_SCRIPTS, what happened? please
consolidate"): there used to be a second, VOICE_LINES.md, with the same lines as a plain checklist. It is no
longer written; its layout is still built in memory, because the scripts are made from it.

    python3 _dev/voice_lines.py

The words suggested for the announcements are below (WORDS); the G-Man's clip list is _dev/gman_sounds.md
(where each comes from in Half-Life 2, and what to splice); the dream lines are read by dream_lines.py.
"""
OVERWATCH_TAGS = "[intimidating, overly enunciating, robotic, very slow]"
import os, re, subprocess, sys, tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
OUT = os.path.join(ROOT, "VOICE_LINES.md")
sys.path.insert(0, HERE)
import dream_lines  # noqa: E402

# What the owner has already recorded (the owner, 13 November: their checked-off copy of the citizen lines came back
# unchecked, because both files are written afresh from the code). _dev/voice_done.txt lists each recorded file's
# name (no ending), one to a line; a row ticked [x] by hand in VOICE_LINES.md or VOICE_SCRIPTS.md is added to it
# before they are written again, and every row whose files are all on it is written ticked.
DONE = os.path.join(HERE, "voice_done.txt")
_TICK = re.compile(r"`([A-Za-z0-9_./-]+?)(?:\.(?:wav|mp3|ogg))?`")

def load_done():
    done = set()
    if os.path.exists(DONE):
        done |= {l.strip() for l in open(DONE, encoding="utf-8") if l.strip() and not l.startswith("#")}
    for name in ("VOICE_LINES.md", "VOICE_SCRIPTS.md"):  # (the first is gone since 16 November; an old copy's ticks are still read once)
        path = os.path.join(ROOT, name)
        if not os.path.exists(path):
            continue
        pre, folder = "", ""
        for line in open(path, encoding="utf-8"):
            if line.startswith("## "):
                folder = scripts_folder(line) or ""
                pre = ANNOUNCE_PRE.get(folder, "")
            if line.lower().startswith("| [x] |"):
                names = _TICK.findall(line.split("|")[2] + "|" + (line.split("|")[3] if line.count("|") > 4 else ""))
                done |= {pre + n for n in names}
                if name == "VOICE_SCRIPTS.md" and folder:
                    HAND.update(folder + n for n in names)
    save_since()
    with open(DONE, "w", encoding="utf-8") as f:
        f.write("# Recorded already (kept by python3 _dev/voice_lines.py; tick a row [x] in VOICE_SCRIPTS.md, or add a file name here)\n")
        for n in sorted(done):
            f.write(n + "\n")
    return done

# Ticked by hand since the server's list came in (the owner, 29 November: their new recordings, ticked, came back
# unticked because the server's older list said they were missing). _dev/voice_ticked_since.txt keeps them, each with
# its folder, until a newer list from the server arrives (then the server's word decides again).
SINCE = os.path.join(HERE, "voice_ticked_since.txt")
HAND = set()
_SINCE = set()

def save_since():
    h = missing_hash()
    old = open(SINCE, encoding="utf-8").read().split("\n") if os.path.exists(SINCE) else []
    if old and old[0].strip() == "# list " + h:
        _SINCE.update(l.strip() for l in old[1:] if l.strip())
        _SINCE.update(HAND)
    elif not old:
        _SINCE.update(HAND)
    # (a newer list: it is the server's word now, and the ticks read this time came before it)
    with open(SINCE, "w", encoding="utf-8") as f:
        f.write("# list " + h + "\n" + "\n".join(sorted(_SINCE)) + "\n")

# The server's own list of what it lacks (lc_voice_missing writes garrysmod/data/livingcity/voice_missing.txt; a copy kept
# here as _dev/voice_missing.txt): every line of a folder it checks that isn't on it is recorded, and is ticked.
SERVER_MISSING = os.path.join(HERE, "voice_missing.txt")
# (the folders lc_voice_missing checks; the Colonel's are not among them, so his are never ticked from it)
SERVER_FOLDERS = ["dreams/voice/", "overwatch/", "administrator/", "radio/", "gman/", "citizens/", "units/", "clerk/", "oldtimer/",
                  "machines/", "cubbage/", "resistance/"]

def load_missing():
    if not os.path.exists(SERVER_MISSING):
        return None
    miss = {f: set() for f in SERVER_FOLDERS}
    for line in open(SERVER_MISSING, encoding="utf-8"):
        line = line.strip().lower()
        if not line or line.startswith("#") or "/" not in line:
            continue
        folder, _, name = line.rpartition("/")
        miss.setdefault(folder + "/", set()).add(name)
    return miss

def file_stem(token, tone=False):
    """A file in a table, as lc_voice_missing names it: no folder, no ending, no take number 1 (or _1), no tone word."""
    n = os.path.basename(token.lower())
    n = re.sub(r"\.(wav|mp3|ogg)$", "", n)
    if n.endswith("1"):
        n = n[:-1]
    n = n.rstrip("_")
    if tone:
        n = re.sub(r"_(firm|stern|furious)$", "", n)
    return n

# Lines added after the server's list was made are not on it, so "not missing" used to read as "the server has
# it": a new line was ticked as done, and her new lines never showed at all (16 November). _dev/voice_seen.txt
# keeps what there was when the server's list (_dev/voice_missing.txt) came in: a row with a name that is not
# in it is new, and stays unticked until the owner sends a newer list.
SEEN = os.path.join(HERE, "voice_seen.txt")
NEW_ROWS = [0]

def row_names(line):
    cells = line.split("|")
    toks = _TICK.findall("|".join(cells[2:4]))
    return {x for t in toks if not t.startswith("npc/") and "<" not in t for x in (file_stem(t), file_stem(t, True))}

def missing_hash():
    import hashlib
    if not os.path.exists(SERVER_MISSING):
        return ""
    return hashlib.sha1(open(SERVER_MISSING, "rb").read()).hexdigest()

def load_seen():
    """What there was when the server's list came in (None: unknown, every row is taken as known)."""
    if os.path.exists(SEEN):
        lines = open(SEEN, encoding="utf-8").read().split("\n")
        if lines and lines[0].strip() == "# list " + missing_hash():
            return {l.strip() for l in lines[1:] if l.strip()}
        if lines and lines[0].startswith("# list "):
            return None  # (a newer list from the server: it covers everything there is now; save_seen writes it)
    # the first time: the checklist as it was when the server's list was last put in the repository
    import subprocess
    try:
        h = subprocess.run(["git", "log", "-1", "--format=%H", "--", "_dev/voice_missing.txt"], cwd=ROOT, capture_output=True, text=True).stdout.strip()
        old = subprocess.run(["git", "show", h + ":VOICE_LINES.md"], cwd=ROOT, capture_output=True, text=True).stdout
    except Exception:
        return None
    if not h or not old:
        return None
    names = set()
    for line in old.split("\n"):
        if line.startswith("| ["):
            names |= row_names(line)
    return names

def save_seen(seen, lines):
    """Kept for next time. With a newer list from the server (seen is None), everything there is now is covered."""
    if seen is None:
        seen = set()
        for line in lines:
            if line.startswith("| ["):
                seen |= row_names(line)
    with open(SEEN, "w", encoding="utf-8") as f:
        f.write("# list " + missing_hash() + "\n" + "\n".join(sorted(seen)) + "\n")

_SEEN = []
def seen_set():
    if not _SEEN:
        _SEEN.append(load_seen())
    return _SEEN[0]

def tick_server(lines, miss, folder_of):
    """Rows ticked from the server's list. folder_of(heading) gives a section's folder (or None: leave it)."""
    if miss is None:
        return lines
    seen = seen_set()
    out, folder = [], None
    for line in lines:
        if line.startswith("## "):
            folder = folder_of(line)
        elif folder and (line.startswith("| [ ] |") or line.lower().startswith("| [x] |")):
            cells = line.split("|")
            line = "| [ ] |" + line[len("| [ ] |"):]  # (the server's word decides, over an older tick)
            names = row_names(line)
            mine = [t for t in _TICK.findall(cells[2] + "|" + (cells[3] if len(cells) > 5 else "")) if not t.startswith("npc/") and "<" not in t]
            if folder != "announce" and mine and all(folder + t in _SINCE for t in mine):
                line = "| [x] |" + line[len("| [ ] |"):]  # (ticked by hand since the server's list)
            elif seen is not None and names and not names <= seen:
                NEW_ROWS[0] += 1  # (added since the server's list: it was never asked about this one)
            elif folder == "announce":
                trig = _TICK.findall(cells[2])
                if trig and trig[0] not in miss["overwatch/"] and trig[0] not in miss["administrator/"]:
                    line = "| [x] |" + line[len("| [ ] |"):]
            else:
                files = _TICK.findall(cells[2] + "|" + (cells[3] if len(cells) > 5 else ""))
                files = [f for f in files if not f.startswith("npc/") and "<" not in f]
                tone = folder == "administrator/"
                if files and all(file_stem(f, tone) not in miss.get(folder, set()) for f in files):
                    line = "| [x] |" + line[len("| [ ] |"):]
        out.append(line)
    return out

def lines_folder(heading):
    """VOICE_LINES.md: each numbered section's folder."""
    m = re.match(r"## (\d+)\.", heading)
    n = int(m.group(1)) if m else 0
    return {1: "announce", 2: "radio/", 4: "dreams/voice/", 5: "citizens/", 6: "clerk/", 7: "oldtimer/", 8: "machines/",
            10: "citizens/", 11: "units/", 12: "cubbage/", 13: "resistance/"}.get(n)

def scripts_folder(heading):
    h = heading.lower()
    for key, f in (("administrator's announcements", "administrator/"), ("what named citizens say", "citizens/"), ("what units say", "units/"),
                   ("not real clips", "gman/"), ("cubbage", "cubbage/"), ("overwatch's announcements", "overwatch/"), ("## the radio", "radio/"),
                   ("the dreams' lines", "dreams/voice/"), ("citizens showing the way", "citizens/"), ("information clerk", "clerk/"),
                   ("the old-timer", "oldtimer/"), ("machines", "machines/"), ("the resistance's people", "resistance/"), ("## the captain", "captain/")):
        if key in h:
            return f
    return None

def section(doc, num):
    """The lines of VOICE_LINES.md's section num (its heading left out)."""
    out, inside = [], False
    for line in doc:
        if line.startswith("## "):
            inside = line.startswith("## %d." % num)
            continue
        if inside:
            out.append(line)
    return out

def more_scripts(doc, rows=()):
    """VOICE_SCRIPTS.md's sections for every other kind of line (from VOICE_LINES.md, with its ticks)."""
    out = []
    def intro(lines):
        for l in lines:
            if l.strip() and not l.startswith("|") and not l.startswith("#"):
                return l
        return ""
    # Overwatch's announcements (section 1: the Overwatch file and words of each)
    # (the owner, 23 November: the custom Overwatch voice needs exactly these ElevenLabs tags, "otherwise the voice
    # doesn't sound right at all")
    s1 = section(doc, 1)
    out += ["", "## Overwatch's announcements", "",
            "Folder: `overwatch/`. Overwatch: the same voice as his existing recordings. **Every line needs these tags in front, or the voice doesn't sound right:** `" + OVERWATCH_TAGS + "` (the owner, 23 November).", "",
            "| Done | File | When | Paste |", "|---|---|---|---|"]
    miss = load_missing()
    for l in s1:
        if l.startswith("| [") and l.count("|") >= 8:
            c = [x.strip() for x in l.split("|")]
            f = _TICK.findall(c[4])
            if not f:
                continue
            done = "[x]" if (miss and file_stem(f[0]) not in miss["overwatch/"]) else "[ ]"
            out.append("| %s | `%s` | %s | %s %s |" % (done, f[0], c[3], OVERWATCH_TAGS, c[5]))
    # the radio (section 2)
    s2 = section(doc, 2)
    out += ["", "## The radio", "", intro(s2), "", "| Done | File | When | Paste |", "|---|---|---|---|"]
    for l in s2:
        if l.startswith("| ["):
            c = [x.strip() for x in l.split("|")]
            words = c[4].strip().strip('"')
            if words.startswith("("):
                continue  # (static, music: nothing to say)
            m = re.search(r'"([^"]+)"', c[4])
            out.append("| %s | %s | %s | %s |" % (c[1], c[2], c[3], m.group(1) if m else words))
    # the dreams (section 4): each dream's lines, "how it should sound" as the tag
    s4 = section(doc, 4)
    out += ["", "## The dreams' lines", "",
            "Folder: `dreams/voice/`. Each dream has its own speakers (the column Who); design a voice for each from how it should sound. "
            "Save as the file named (`.mp3`, `.ogg` or `.wav`).", ""]
    head = None
    for l in s4:
        if l.startswith("#### "):
            head = l[5:]
            out += ["", "### " + head, "", "| Done | File | Who | Paste |", "|---|---|---|---|"]
        elif l.startswith("| [") and head:
            c = [x.strip() for x in l.split("|")]
            out.append("| %s | %s | %s | [%s] %s |" % (c[1], c[2], c[3], c[5], c[4]))
    # the Loyalty Quiz's questions, read out by her (VOICE_LINES.md only mentions them)
    qs = sorted([r for r in rows if r[0] == "quizq"], key=lambda r: int(r[2]))
    if qs:
        out += ["", "### The Loyalty Quiz's questions (`quiz`)", "", "| Done | File | Who | Paste |", "|---|---|---|---|"]
        for r in qs:
            out.append("| [ ] | `%s1.mp3` | The Administrator | [her own voice: warm, regal, a little vain, a quizmaster] %s |" % (r[1], r[3]))
    # citizens showing the way (section 5), the clerk, the old-timer, the machines (6 to 8)
    s5 = section(doc, 5)
    out += ["", "## Citizens showing the way", "", "Folder: `citizens/`. The citizen voices (man and woman) above: paste each line twice.", "",
            "| Done | Man's file | Woman's file | When | Paste |", "|---|---|---|---|---|"]
    out += [l for l in s5 if l.startswith("| [")]
    for num, title in ((6, "The Citizen Information clerk"), (7, "The old-timer"), (8, "Machines"), (9, "The Captain")):
        sx = section(doc, num)
        out += ["", "## " + title, "", intro(sx), "", "| Done | File | When | Paste |", "|---|---|---|---|"]
        out += [l for l in sx if l.startswith("| [")]
    # the G-Man's real clips: nothing to record, kept here for reference (where each file goes)
    s3 = section(doc, 3)
    if s3:
        out += ["", "## The G-Man: his real clips (nothing to record: where each file goes)", ""] + s3
    return out

def summary(miss):
    """What's left to record, by folder, from the server's list."""
    if miss is None:
        return []
    names = {"dreams/voice/": "the dreams' lines", "overwatch/": "Overwatch", "administrator/": "the Administrator", "radio/": "the radio",
             "gman/": "the G-Man", "citizens/": "citizens (named citizens and showing the way)", "units/": "units", "clerk/": "the clerk",
             "oldtimer/": "the old-timer", "machines/": "machines", "cubbage/": "Colonel Cubbage", "resistance/": "the Resistance's people"}
    total = sum(len(v) for v in miss.values())
    out = ["", "## Still to record (the server's `lc_voice_missing`)", "",
           "Ticked [x] below: the server already has it. Left to record, %d files:" % total, ""]
    for f in SERVER_FOLDERS:
        n = len(miss.get(f, ()))
        out.append("- **%s** (`%s`): %s" % (names[f], f, "nothing missing" if n == 0 else "%d missing" % n))
    out += ["", "Run `lc_voice_missing` on the server after uploading, and give Claude the list (or `data/livingcity/voice_missing.txt`) "
            "to update the ticks. The Captain's own lines (the ghost) aren't checked by it.", ""]
    return out

# Overwatch's and her announcements share file names (rations1, speech_soon1): a tick in one section is kept with its
# folder in front (the owner, 29 November: ticking her speech_soon1 ticked his too). A name with no folder in front
# (ticked before then) still counts for both.
ANNOUNCE_PRE = {"overwatch/": "overwatch/", "administrator/": "administrator/"}

def tick(lines, done):
    """Rows whose files are all recorded, ticked."""
    out = []
    pre = ""
    for line in lines:
        if line.startswith("## "):
            pre = ANNOUNCE_PRE.get(scripts_folder(line) or "", "")
        if line.startswith("| [ ] |"):
            cells = line.split("|")
            files = _TICK.findall(cells[2] + "|" + (cells[3] if len(cells) > 5 else ""))
            files = [f for f in files if not f.startswith("npc/")]
            if files and all(f in done or (pre and pre + f in done) for f in files):
                line = "| [x] |" + line[len("| [ ] |"):]
        out.append(line)
    return out

# The owner's own wording (_dev/voice_owner.txt: "folder/name<TAB>paste"), pasted in place of what is made from the code.
OWNER = os.path.join(HERE, "voice_owner.txt")

def load_owner():
    got = {}
    if os.path.exists(OWNER):
        for l in open(OWNER, encoding="utf-8"):
            if l.strip() and not l.startswith("#") and "\t" in l:
                k, v = l.rstrip("\n").split("\t", 1)
                got[k.strip()] = v.strip()
    return got

def owner_words(lines, batch=None):
    """Rows (and batch lines) the owner reworded get their words."""
    own = load_owner()
    if not own:
        return lines
    out, folder = [], ""
    for line in lines:
        if line.startswith("## "):
            folder = scripts_folder(line) or ""
        m = re.match(r"\| (\[[ xX]\]) \| `([^`]+?)(?:\.(?:wav|mp3|ogg))?` \|(.*)\|\s*$", line)
        if m and (folder + m.group(2)) in own:
            cells = line.rstrip().rstrip("|").split("|")
            cells[-1] = " " + own[folder + m.group(2)] + " "
            line = "|".join(cells) + "|"
        out.append(line)
    if batch is not None:
        for i, (v, path, text) in enumerate(batch):
            k = path.replace("livingcity/", "", 1)
            if k in own:
                batch[i] = (v, path, own[k])
    return out

# When each announcement plays, and words to say: (when, Overwatch, the Administrator). Overwatch is cold and
# clinical, a dispatcher; she is a kindly parent with a dash of the cheerful host (sterner as her tone goes up).
WORDS = {
    "rations": ("A ration distribution starts", "Attention, residents: ration distribution is now in progress. Report to your assigned distribution point.", "Good news, everyone! Rations are being handed out right now. Come along, and don't forget your card."),
    "rations_soon": ("Two minutes before a ration distribution", "Attention, residents: ration distribution begins in two minutes.", "In just a couple of minutes, rations! Start making your way over, dears."),
    "sweep": ("An inspection sweep starts", "Attention, residents: inspection sweep in progress. Remain where you are and present your identification.", "A little inspection, nothing to worry about. Stand still, papers out, and it'll be over before you know it."),
    "curfew": ("Curfew starts", "Attention, residents: curfew is now in effect. Return to your residence block immediately.", "Bedtime, everyone. Curfew starts now: home you go, and stay there till morning."),
    "curfew_soon": ("Two minutes before curfew", "Attention, residents: curfew begins in two minutes. Proceed to your residence block.", "Curfew in two minutes. Finish up and head home, please."),
    "lockdown": ("A lockdown starts", "Attention, all residents: the city is now in lockdown. Remain indoors. Civil Protection is authorized to use force.", "The city is in lockdown. Stay inside. I am not asking."),
    "raid": ("A raid on a block starts", "Attention, residents: a block inspection is under way. Do not interfere with Civil Protection.", "Civil Protection is visiting one of our blocks. Cooperate, and everyone sleeps soundly tonight."),
    "supply": ("A supply convoy arrives", "Attention, residents: supply convoy in transit. Clear the route.", "A supply convoy is coming through! Step aside and let it pass, there's a love."),
    "ended": ("An event is over", "Attention, residents: sociostabilization restored. Resume assigned duties.", "That's all done. Thank you, everyone. Back to your day."),
    "socio_green": ("Sociostability goes green", "Sociostability nominal. Resume normal activity.", "Everything is calm again. Well done, all of you."),
    "socio_yellow": ("Sociostability goes yellow", "Sociostability marginal. Expect increased inspections. Keep your papers ready.", "Things are a little tense. Papers ready, heads down, and we'll get through it."),
    "socio_red": ("Sociostability goes red", "Judgment waiver in effect. Civil Protection may act at their discretion. Remain indoors.", "We are on red. Go home. Whatever happens out there now, you were warned."),
    "socio_black": ("The city collapses to BLACK (also every 5 minutes while it lasts): open rebellion, the curfew and the shelling, in one", "Attention all residents: sociostability has collapsed. Martial law is in effect. Mandatory curfew. Suppression fire authorized on all exposed sectors.", "Citizens; go home IMMEDIATELY and stay there. The TRAITORS are attempting to overrun the city in an attempt to harm all of us. Anyone out in the open will be fired upon from our noble protectors and from Overwatch headquarters. THIS IS NOT A DRILL!"),
    "dawn": ("Dawn", "Attention, residents: a new work cycle begins. Report to your assignments.", "Good morning, everyone! Rise and shine: a brand new day for the city."),
    "day": ("Midday", "Attention, residents: productivity quotas remain in effect.", "Halfway through the day. Keep it up, I'm proud of you."),
    "dusk": ("Dusk", "Attention, residents: the work cycle is ending. Prepare for curfew.", "The day's nearly done. Finish up, and think about heading home."),
    "night": ("Night", "Attention, residents: night cycle. Movement outside residence blocks is restricted.", "Goodnight, everyone. Sleep well, and dream of the city."),
    "outbreak": ("Infected break out into the streets", "Alert: biotic contamination in the city. Avoid the affected area. Containment teams are responding.", "Something has got out of the infestation. Keep away from it and let the crews do their work."),
    "blackout": ("A district loses power", "Alert: power failure in your district. Remain calm. Maintenance has been dispatched.", "A little power cut, nothing more. The crews are on it, so stay calm."),
    "power_restored": ("Power comes back", "Power restored. Resume normal activity.", "Lights back on! Thank you for your patience."),
    "skirmish_raid": ("Overwatch answers a fight with the Resistance", "Overwatch response team deployed. Residents, clear the area.", "Overwatch is dealing with some trouble. Stay well away from it."),
    "skirmish_sweep": ("Overwatch sweeps into rebel ground", "Overwatch sweep under way in an anticivil sector. Residents, remain clear.", "Overwatch is cleaning up a troubled corner of the city. Let them work."),
    "response": ("A response squad is sent", "Protection response team dispatched. Do not interfere.", "A response team is on its way. Please don't get in their way."),
    "breakout": ("Prisoners break out", "Alert: unauthorized departure from detention. All residents, report sightings to Civil Protection.", "Some people have run from where they belong. If you see them, tell a unit. Now."),
    "overwatch_drop": ("Overwatch soldiers are dropped in", "Overwatch deployment in progress. Residents, clear the landing zone.", "Overwatch soldiers are arriving. Make way for them."),
    "block_raided": ("A housing block is raided", "Housing block inspection in progress. Remain in your unit.", "We're checking one of our housing blocks. Stay in your room and it'll be quick."),
    "shelled": ("Headcrab canisters come down on a district the Resistance hold (as they come in)", "Biotic ordnance deployed on an anticivil sector. Residents, remain indoors. Do not approach the canisters.", "Some of our city was given over to troublemakers. We are taking it back. Stay indoors, and keep well away from the canisters."),
    "execution": ("A public execution at the wall is called, two minutes ahead (the name is on screen, never in the recording)", "Attention: a public execution of an enemy of the city will take place at the wall. Citizens, attend.", "An enemy of our city will answer for their crimes at the wall. Come and see that justice is done."),
    "rebel_killing": ("The Combine learn the Resistance killed someone (a body found, or witnesses); the name is on screen, never in the recording", "Attention: anticivil elements have murdered a citizen. Report all knowledge of their whereabouts.", "They took one of our own and murdered them. They call it freedom. Love your neighbour, hate the traitor."),
    "territory_grew": ("The Resistance gains ground", "Alert: anticivil activity expanding. Avoid unregistered areas.", "Some troublemakers are spreading out. Don't go near them, and don't listen to them."),
    "train_arrival": ("A train arrives", "Attention: new arrivals at the platform. Proceed to Civil Intake.", "Welcome to the city, all you new faces! Civil Intake is just this way."),
    "welcome": ("Someone joins the server (just for them)", "Attention, new resident: report to Civil Intake for registration.", "Hello, and welcome to the city! You're going to love it here."),
    "ambient": ("General city announcements now and then (also her addresses, with lc_breen_broadcasts 1)", "Attention, residents: inaction is conspiracy. Report suspicious behavior.", "Remember, a good citizen is a happy citizen. And I do so want you all to be happy."),
    "drill": ("The morning drill", "Attention, residents: morning drill. Assemble in the yard.", "Into the yard, everyone, for our morning exercises. Stretch!"),
    "parade": ("The morning parade", "Attention, residents: assemble for the parade.", "Parade time! Chins up, shoulders back, and let's show the city who we are."),
    "black_stand": ("Her last stand begins", "Overwatch acknowledges incursion at the Nexus. All units, converge and protect the Administrator.", "SO, you have come for me huh? Come, then. FACE ME AND DIE!"),
    "black_fallen": ("She's dead (always Overwatch's: she can't announce her own death)", "Administrator biosignal lost. City administration suspended. All units, fall back to the Nexus.", None),
    "black_crushed": ("The uprising is crushed (time ran out)", "Incursion contained. Sociostability restoring. Remain indoors.", "It is over. The city is mine again, and we will remember what you all did, both good and bad."),
    "suppressor_down": ("The suppression device is destroyed", "Alert: Nexus suppression device offline. All units, contain and repair.", "The traitors have managed to penetrate Overwatch headquarters and have destroyed the suppression device. But it changes nothing! COME FACE ME YOU BALL-LESS BASTARDS!"),
    "attempt": ("An attempt on her life at her address, three to five minutes after it (hers with nobody playing her, Overwatch's with a player in the post)", "Attention, all units: an attempt has been made on the life of the City Administrator. The Administrator is secure. All sectors are sealed. Locate and apprehend the assailant.", "Citizens! This is your Administrator. A moment ago someone in this city tried to kill me. I am alive. I am unharmed. And I am not going anywhere. Stay in your homes and let our protectors do their work. I will speak to you all very soon, and I will have a great deal to say. But first, I have traitor scum to deal with!"),
    "speech_soon": ("Her address is called: the city must gather (Overwatch's when a player Administrator calls it from her tablet; hers when the city gives it)", "Attention, all residents: the City Administrator will address the city. Report to the assembly point immediately. Attendance is mandatory.", "My dear citizens, I will be speaking to you all in a few minutes. Come and gather together and let us have a heart to heart. I would so hate to miss anyone."),
}

SPEECH_WORDS = {}  # her addresses (filled from LC.SpeechTopics, sv_livingcity_speech.lua)

RADIO = [
    ("static", "The hiss between stations on the radio repair bench (long and loopable is best)", "(no words: radio static)"),
    ("union", "An ordinary station, the Union band (none: her ambient recordings play instead)", "Union broadcast music or a calm announcer: \"This is the Union band. Work hard, sleep well.\""),
    ("freq7", "The Resistance's pirate broadcast, between songs (its .txt is shown on the panel)", "\"This is Frequency 7. They can't jam us all. Stay low, stay alive.\""),
    ("freq7_song", "Songs on Freq 7 (lc_freq7_songs 1); name them freq7_song_<anything>.ogg", "(music)"),
    ("jam", "The jamming whine when the Combine find Freq 7 (a stock sound otherwise)", "(no words: a harsh whine)"),
    ("freq7_sweep", "Freq 7 warns: a sweep is coming", "\"Heads up: a sweep is coming into our ground. Hide what you've got.\""),
    ("freq7_raid", "Freq 7 warns: a raid is coming", "\"They're raiding a block. If you can get out, get out now.\""),
    ("freq7_curfew", "Freq 7 warns: curfew", "\"Curfew's coming. Get where you need to be.\""),
    ("freq7_supply", "Freq 7 warns: a supply convoy (a chance to hit it)", "\"Supply convoy on the move. Anyone feeling brave?\""),
    ("freq7_incursion", "Freq 7 warns: the Combine are in rebel ground", "\"Combine in our territory. Everyone to your posts.\""),
    ("freq7_lockdown", "Freq 7 warns: lockdown", "\"Lockdown. Stay put, stay quiet, wait it out.\""),
    ("freq7_dropship", "Freq 7 warns: a dropship", "\"Dropship incoming. Find cover.\""),
    # (the Resistance's fund under 50 credits for ten minutes: at most every twenty minutes, one take of these at random;
    # sv_livingcity_fundplea.lua. A fourth item names the file: they are takes of one trigger)
    ("freq7_fund", "Freq 7 asks for the Resistance's fund (under 50 credits for ten minutes; at most every twenty minutes). Tired, pleading, plain", "\"This is Frequency 7. The fund is empty. Our fighters are going out with crowbars. If you have credits, take them to the camp.\"", "freq7_fund1.wav"),
    ("freq7_fund", "The same, another take", "\"Frequency 7. We can't arm anyone on promises. Whatever credits you can spare, the fund needs them.\"", "freq7_fund2.wav"),
    ("freq7_fund", "The same, another take", "\"This is Frequency 7. There's nothing left for guns or rounds. Give what you can at the screen in the camp.\"", "freq7_fund3.wav"),
    ("freq7_fund", "The same, another take", "\"Frequency 7. Some of ours are going out with nothing but a crowbar. Every credit helps. Bring it to the camp.\"", "freq7_fund4.wav"),
]


def CUB_WHAT(i):
    """What one of Colonel Cubbage's lines answers (section 12 and the scripts)."""
    if i.startswith("fund_"):
        return "(after his closing, while the Resistance's fund is under 50 credits for ten minutes; tired, pleading)"
    if i == "shelled":
        return "(on Freq 7, a minute after the Combine shell a district with headcrab canisters; angry, steady)"
    return {"open": "(his opening)", "close": "(his closing)"}.get(i, "her `speech_%s`" % i)


def dump():
    """The announcer's lists and the G-Man's collapse lines, read from the gamemode itself (loaded the way the tests load it)."""
    lua = r'''
local out = io.open(_VOICE_OUT, "w")
local function W(...) out:write(table.concat({ ... }, "\t") .. "\n") end
for _, t in ipairs(LC.AnnounceTriggers or {}) do W("trigger", t, tostring((LC.AnnounceBaseTier or {})[t] or 1), (LC.AnnounceTitles or {})[t] or "") end
for _, n in ipairs(LC.AnnounceTierNames or {}) do W("tier", n) end
for v, ts in pairs(LC.AnnounceExtra or {}) do for _, t in ipairs(ts) do W("extra", v, t) end end
for id, words in pairs(LC.AdviceLines or {}) do W("advice", id, words) end
for _, t in ipairs(LC.InfoDeskTopics or {}) do W("clerk", t[1], t[2], t[3]) end
for id, words in pairs(LC.InfoDeskLines or {}) do W("clerk", id, "", words) end
for _, t in ipairs(LC.OldTimerTopics or {}) do W("oldtimer", t[1], t[3], t[4]) end
for id, words in pairs(LC.OldTimerLines or {}) do W("oldtimer", id, "", words) end
for _, t in ipairs(LC.OldTimerTroubles or {}) do W("oldtimer", "hint_" .. t[1], "What's troubling him (said instead of his greeting)", t[3]) W("oldtimer", "thanks_" .. t[1], "You helped him with it", t[4]) end
for id, l in pairs(LC.MachineLines or {}) do W("machine", id, l[1], l[2]) end
for id, words in pairs(LC.ColonelLines or {}) do W("colonel", id, "", words) end
for id, words in pairs(LC.SpeechAnswerLines or {}) do W("cubbage", id, "", words) end
for id, words in pairs(LC.ResistanceLines or {}) do W("resistance", id, "", words) end
for i, q in ipairs(LC.QuizQuestions or {}) do W("quizq", "quiz_q" .. i, tostring(i), q.q) end
for id, l in pairs(LC.StreetLines or {}) do W("street", id, l[2], l[1], l[3] or l[1]) end
for id, l in pairs(LC.UnitLines or {}) do W("unitline", id, l[2], l[1], l[3] or l[1], table.concat(l[4] or {}, ", ")) end
for _, t in ipairs(LC.SpeechPieces or {}) do W("speech", t.id, t.part, t.when, t.words) end
for _, q in ipairs(LC.AdminQuestions or {}) do W("question", q.key, q.text, "res") end
for _, q in ipairs(LC.AdminQuestionsNobody or {}) do W("question", q.key, q.text, "nobody") end
for key, g in pairs(LC.CollapseGmanLines or {}) do
    local cv = GetConVar(g[1])
    W("gman", key, g[1], cv and cv:GetString() or "", g[2])
end
out:close()
return 0, 0, ""
'''
    with tempfile.TemporaryDirectory() as tmp:
        script, data = os.path.join(tmp, "dump.lua"), os.path.join(tmp, "dump.txt")
        with open(script, "w") as f:
            f.write("_VOICE_OUT = %r\n" % data + lua)
        r = subprocess.run([sys.executable, "run_tests.py", script], cwd=HERE, capture_output=True, text=True)
        if not os.path.exists(data):
            sys.exit("couldn't load the gamemode:\n" + r.stdout[-2000:] + r.stderr[-2000:])
        rows = [l.rstrip("\n").split("\t") for l in open(data, encoding="utf-8")]
    return rows


def her_file(trig, tier, tiers):
    word = tiers[tier - 1] if 1 <= tier <= len(tiers) else "warm"
    return ("%s1.wav" % trig) if word == "warm" else ("%s_%s1.wav" % (trig, word)), word


def demote(lines):
    return [("#" + l) if l.startswith("#") else l for l in lines]


def main():
    rows = dump()
    PART = {"open": "Her speech, the opening", "close": "Her speech, the closing", "event": "Her speech, on what happened lately: when",
            "state": "Her speech, on the state of the city: when", "mood": "Her speech, on the city's mood: when"}
    SPEECH_WORDS.update({"speech_" + r[1]: (PART.get(r[2], "Her speech") + ("" if r[2] in ("open", "close") else " " + r[3]), r[4]) for r in rows if r[0] == "speech"})
    # her questions to whoever tried to kill her (sv_livingcity_adminquestioning.lua): hers only, said in the cells
    QWHEN = {"res": "The city's own Administrator questions whoever tried to kill her, in the cells: asked of a member of the Resistance",
             "nobody": "The city's own Administrator questions whoever tried to kill her, in the cells: asked of anyone else"}
    SPEECH_WORDS.update({"question_" + r[1]: (QWHEN.get(r[3], "Her questioning"), r[2]) for r in rows if r[0] == "question"})
    triggers = [(r[1], int(r[2]), r[3]) for r in rows if r[0] == "trigger"]
    tiers = [r[1] for r in rows if r[0] == "tier"]
    gman = {r[1]: (r[2], r[3], r[4]) for r in rows if r[0] == "gman"}
    count = 0
    doc = [
        "# Voice lines to record",
        "",
        "**Every voice line the gamemode looks for, in one place** (the owner, 10 November). Made from the code by "
        "`python3 _dev/voice_lines.py`: never edit it by hand, rerun it. Tick them off as you go.",
        "",
        "- **Which ones your server still lacks:** run `lc_voice_missing` in the server console: it lists exactly what isn't there yet. "
        "Paste its output to Claude and the boxes here can be ticked for you.",
        "- **Formats:** `.wav` (signed 16-bit PCM, 44100 Hz, mono), `.mp3` or `.ogg`. More than one take: `...1`, `...2` and so on; one is picked at random.",
        "- **Different words from the ones suggested?** Put them in a `.txt` file with the same name beside the recording "
        "(`curfew1.txt` beside `curfew1.wav`): that's what shows in chat or on screen.",
        "- **After adding files:** press FastDL sync on the host panel, then change the map (players download new sounds when they join).",
        "- **Without a recording** the moment is silent (or Half-Life 2's own voice, for Overwatch, with `lc_announce_stock` 1), and the words still show.",
        "",
        "Contents: 1. The city's announcements (Overwatch and the Administrator) · 2. The radio · 3. The G-Man · 4. The dreams · 5. Citizens showing the way · 6. The Citizen Information clerk · 7. The old-timer · 8. Machines · 9. The Captain · 10. What named citizens say · 11. What units say",
        "",
        "## 1. The city's announcements",
        "",
        "Folders on the server: **`garrysmod/sound/livingcity/overwatch/`** and **`garrysmod/sound/livingcity/administrator/`**. "
        "Which voice speaks: the Administrator's with nobody playing the Administrator, Overwatch's with a player in the post. "
        "**Her tone:** each line has a usual tone, the word in her file name (warm has no word: `rations1.wav`; then `firm`, `stern`, `furious`: "
        "`curfew_firm1.wav`). Her tone goes up a step on red sociostability and again after a run of violence, so a `stern` or `furious` take of any line "
        "is worth having; with none in the tone she needs, she uses the nearest one she has.",
        "",
        "| Done | Trigger | When it plays | Overwatch file | Overwatch says | Administrator file (her usual tone) | She says |",
        "|---|---|---|---|---|---|---|",
    ]
    for trig, tier, title in triggers:
        when, ow, adm = WORDS.get(trig, (title or trig, "", ""))
        hf, word = her_file(trig, tier, tiers)
        if trig in SPEECH_WORDS:
            when, adm = SPEECH_WORDS[trig]
            doc.append("| [ ] | `%s` | %s | (not his) | | `%s` (%s) | %s |" % (trig, when, hf, word, adm))
            count += 1
            continue
        doc.append("| [ ] | `%s` | %s | `%s1.wav` | %s | %s | %s |" % (
            trig, when, trig, ow or "", ("`%s` (%s)" % (hf, word)) if adm is not None else "(not hers)", adm or ""))
        count += 2 if adm is not None else 1
    doc += [
        "",
        "## 2. The radio",
        "",
        "Folder: **`garrysmod/sound/livingcity/radio/`**. One voice of your choosing (a Union announcer for `union`, a Resistance voice for Freq 7).",
        "",
        "| Done | File | When it plays | Suggested |",
        "|---|---|---|---|",
    ]
    extra = {r[2] for r in rows if r[0] == "extra" and r[1] == "radio"}
    for row in RADIO:
        trig, when, words = row[:3]
        if extra and trig not in extra:
            continue
        name = row[3] if len(row) > 3 else ("freq7_1.wav" if trig == "freq7" else ("freq7_song_<anything>.ogg" if trig == "freq7_song" else "%s1.wav" % trig))
        doc.append("| [ ] | `%s` | %s | %s |" % (name, when, words))
        count += 1
    doc += [
        "",
        "## 3. The G-Man",
        "",
        "Nothing here needs a new voice: every line is one of his real clips (Half-Life 2, the Episodes, Half-Life: Alyx), as it is or spliced "
        "(\"Mr. Freeman\" cut out). Each has a setting pointing at its file; a `.txt` beside a clip gives its exact words on screen.",
        "",
    ]
    src = open(os.path.join(HERE, "gman_sounds.md"), encoding="utf-8").read().split("\n")
    body = [l for l in src[1:] if not l.startswith("# ")]
    doc += demote(body)
    count += sum(1 for l in body if re.match(r"^\| \d+ \|", l))
    doc += ["", "## 4. The dreams", "",
            "Every line said in the dreams you play. Folder: **`garrysmod/sound/livingcity/dreams/voice/`** (`.mp3`, `.ogg` or `.wav`). "
            "If the words you recorded differ, a `.txt` of the same name holds them. **Music** for any dream goes in `garrysmod/sound/livingcity/dreams/`, "
            "named for the dream's codeword (in brackets): `horse1.mp3`, `boxing1.mp3`; Dance Marathon's tempo goes in `dance1.txt` (just the BPM).",
            "",
            "**The voices in the dark:** The Cheese Dream uses Half-Life 2's own citizens. Hooves and All uses Half-Life 2's hungry line too (always: the owner, 29 November).", ""]
    for heading, rowsfn in (("The strange dreams", dream_lines.strange), ("The propaganda dreams", dream_lines.propaganda)):
        doc += ["### " + heading, ""]
        if heading == "The propaganda dreams":
            doc += ["(The Loyalty Quiz's questions, `quiz_q1` onwards, are read out too: each is its question.)", ""]
        order, by = dream_lines.group(rowsfn())
        for key in order:
            doc.append("#### %s (`%s`)" % (dream_lines.NAMES.get(key, key), key))
            doc.append("")
            t = dream_lines.table(by[key])
            doc.append("| Done " + t[0])
            doc.append("|---" + t[1])
            for l in t[2:]:
                doc.append("| [ ] " + l)
                count += 1
            doc.append("")
    advice = sorted((r[1], r[2]) for r in rows if r[0] == "advice")
    order = {"advice": 0, "lead": 1}
    advice.sort(key=lambda r: (order.get(r[0].split("_")[0], 2), r[0]))
    doc += ["", "## 5. Citizens showing the way", "",
            "When you chat with a citizen and they notice what you need, they say one of these, then point the way (a marker and a trail) "
            "or, if they like you, walk you there. Folder: **`garrysmod/sound/livingcity/citizens/`**. Each line wants a man's take and a woman's "
            "(the citizen's own voice): `advice_bins_male1.wav`, `advice_bins_female1.wav`; more takes `...2`, `...3`. "
            "Without a recording they speak with Half-Life 2's own citizen voice, and the words still show.",
            "",
            "| Done | Man's file | Woman's file | When | Says |",
            "|---|---|---|---|---|"]
    for id, words in advice:
        when = "Walking you there" if id.startswith("lead_") else ("No such place on this map" if id == "advice_nowhere" else "Advice")
        doc.append("| [ ] | `%s_male1.wav` | `%s_female1.wav` | %s | %s |" % (id, id, when, words))
        count += 2
    def simple(kind, num, title, intro, whohead):
        nonlocal count
        rs = [r for r in rows if r[0] == kind]
        topics = [r for r in rs if r[2] != ""] if kind != "machine" else []
        others = sorted([r for r in rs if r[2] == ""], key=lambda r: r[1]) if kind != "machine" else sorted(rs, key=lambda r: r[1])
        doc.extend(["", "## %d. %s" % (num, title), "", intro, "", "| Done | File | %s | Says |" % whohead, "|---|---|---|---|"])
        for r in topics + others:
            doc.append("| [ ] | `%s1.wav` | %s | %s |" % (r[1], r[2] if r[2] else "(said between answers)", r[3]))
            count += 1
    simple("clerk", 6, "The Citizen Information clerk",
           "The clerk behind the Citizen Information desk: flat, tired, official. Folder: **`garrysmod/sound/livingcity/clerk/`**. "
           "One voice for every clerk (or record a man's and a woman's take and keep whichever fits). Without a recording, a terminal's chime, and the words show.",
           "The question asked")
    simple("oldtimer", 7, "The old-timer",
           "The old man who gives advice: warm, worn, a little wry. Folder: **`garrysmod/sound/livingcity/oldtimer/`**. "
           "For \"Is anyone fighting back?\" he goes on to say where the Resistance gathers (that part changes with the map, so it only shows as words). "
           "Without a recording, Half-Life 2's own citizen voice.",
           "The question asked")
    simple("machine", 8, "Machines",
           "The ration dispenser and the vending machines, in a flat machine voice (a Combine terminal's). Folder: **`garrysmod/sound/livingcity/machines/`**. "
           "Without a recording, the machine's beep.",
           "Which machine")
    def colonel_when(i):
        for k, v in (("greet", "Greeting (by how well he knows you)"), ("job_", "What he needs (end of his greeting)"), ("thanks_", "You helped"),
                     ("intel_", "What's the word?"), ("debrief_", "Debrief me"), ("whisper_", "Heard anything strange?"), ("ask", "What's happening to you? (by how ghostly he looks)"),
                     ("fund_", "The Resistance's fund under 50 credits for ten minutes: said instead of his greeting (tired, pleading)")):
            if i.startswith(k): return v
        return "Between answers"
    rs = sorted([r for r in rows if r[0] == "colonel"], key=lambda r: r[1])
    doc.extend(["", "## 9. The Captain", "",
                "The ghost by the quartermaster at the Resistance camp, seen only by the Resistance (called the Colonel until 29 November; Half-Life 2\'s balding grey citizen, `lc_captain_model`). Not Colonel Cubbage (Odessa's face, who answers her speeches) and not the old-timer in the city (his own lines above): weary, dry, kind underneath, a ghost who doesn't quite know it at first. "
                "Folder: **`garrysmod/sound/livingcity/captain/`** (`colonel/` until 30 November: files still there play until you move them). Only the player he's talking to hears these. Without a recording he's silent and the words show. "
                "`job_unit` names a unit's designation where it says %s: record it without the number (\"Designation... still walking around\").",
                "", "| Done | File | When | Says |", "|---|---|---|---|"])
    for r in rs:
        doc.append("| [ ] | `%s1.wav` | %s | %s |" % (r[1], colonel_when(r[1]), r[3]))
        count += 1
    street = sorted([r for r in rows if r[0] == "street"], key=lambda r: r[1])
    groups = [("say_open_", "Openers (a word or two before another line)"), ("say_greet_", "Hello"), ("say_bye_", "Goodbye"),
              ("say_yes", "Yes, no, perhaps"), ("say_no", "Yes, no, perhaps"), ("say_maybe", "Yes, no, perhaps"), ("say_later", "Yes, no, perhaps"),
              ("say_dunno", "What they know"), ("say_heard", "What they know"), ("say_cant_say", "What they know"), ("say_ask_else", "What they know"), ("say_truth", "What they know"),
              ("say_state_", "How they are"),
              ("say_thanks", "Answering how they were spoken to"), ("say_sorry", "Answering how they were spoken to"), ("say_insulted", "Answering how they were spoken to"),
              ("say_threatened", "Answering how they were spoken to"), ("say_laugh", "Answering how they were spoken to"), ("say_agree", "Answering how they were spoken to"),
              ("say_disagree", "Answering how they were spoken to"),
              ("say_loyal", "The Combine"), ("say_careful", "The Combine"), ("say_units_near", "The Combine"), ("say_hate_", "The Combine"), ("say_fear_", "The Combine"), ("say_obey", "The Combine"),
              ("say_res_", "The Resistance"), ("say_warn_", "Warnings and tips"), ("say_tip_", "Warnings and tips"),
              ("say_ask_", "Asking and giving"), ("say_offer", "Asking and giving"), ("say_decline_", "Asking and giving"),
              ("say_break_", "As a mind gives way"), ("say_saw_", "What they saw"), ("say_grief", "What they saw")]
    def group_of(i):
        for k, v in groups:
            if i.startswith(k): return v
        return "Other"
    order = []
    for _, v in groups:
        if v not in order: order.append(v)
    doc.extend(["", "## 10. What named citizens say", "",
                "A small bank of lines the city's named citizens say everywhere: answering you in free talk (the hosted model picks the one that fits), "
                "walking up to you when the director sends them, and as their minds give way. Written by what the line does, not what it is about, "
                "with no names, jobs, places or times in them, so any citizen can say any line. Folder: **`garrysmod/sound/livingcity/citizens/`** "
                "(the same as section 5). Each line wants a man's take and a woman's: `say_dunno_male1.wav`, `say_dunno_female1.wav`; more takes `...2`, `...3`. "
                "Keep them short and flat: tired people, speaking low. An opener is said just before another line, so record it to run on (\"Listen.\" ... \"You should go. Now.\"). "
                "Without a recording they speak with Half-Life 2's own citizen voice, and the words still show. "
                "How it works: `docs/features/recorded-lines.md`.",
                "", "| Done | Man's file | Woman's file | When | Says |", "|---|---|---|---|---|"])
    for g in order + ["Other"]:
        rs = [r for r in street if group_of(r[1]) == g]
        if not rs: continue
        doc.append("| | | | **%s** | |" % g)
        for r in rs:
            doc.append("| [ ] | `%s_male1.wav` | `%s_female1.wav` | %s | %s |" % (r[1], r[1], r[2], r[3]))
            count += 2
    units = sorted([r for r in rows if r[0] == "unitline"], key=lambda r: r[1])
    doc.extend(["", "## 11. What units say", "",
                "The named Civil Protection units' answers in free talk, and what they say when their minds give way. One voice for every unit, "
                "clipped and cold, through the mask (a radio or vocoder effect over it helps). Folder: **`garrysmod/sound/livingcity/units/`**. "
                "**Where Half-Life 2 already has the line** (marked in the table) its own clip is played and nothing needs recording. "
                "Without a recording or a clip a unit is silent and the words show.",
                "", "| Done | File | When | Says |", "|---|---|---|---|"])
    for r in units:
        stock = r[5] if len(r) > 5 else ""
        if stock:
            doc.append("| n/a | `%s1.wav` (optional) | %s | %s (Half-Life 2 has it: `npc/metropolice/vo/%s.wav`, used by itself) |" % (r[1], r[2], r[3], stock.split(", ")[0]))
        else:
            doc.append("| [ ] | `%s1.wav` | %s | %s |" % (r[1], r[2], r[3]))
            count += 1
    order12 = [r[1] for r in rows if r[0] == "speech"]
    cub = sorted([r for r in rows if r[0] == "cubbage"], key=lambda r: (0 if r[1] == "open" else (3 if r[1].startswith("fund_") else (2 if r[1] == "close" else 1)),
                                                                       order12.index(r[1]) if r[1] in order12 else 99, r[1]))
    doc.extend(["", "## 12. Colonel Cubbage answers her speeches", "",
                "Odessa Cubbage, alive and well, at the Resistance's camp a few minutes after her address: defiant, dry, a speaker who enjoys "
                "taking her apart. An opening, an answer to each thing she spoke about (named as her piece in section 1), and a closing. "
                "Folder: **`garrysmod/sound/livingcity/cubbage/`**. Heard near him, and a recording cuts in on Freq 7. Without a recording, "
                "the words show in chat.",
                "", "| Done | File | Answers | Says |", "|---|---|---|---|"])
    for r in cub:
        doc.append("| [ ] | `answer_%s1.wav` | %s | %s |" % (r[1], CUB_WHAT(r[1]), r[3]))
        count += 1
    res = sorted([r for r in rows if r[0] == "resistance"], key=lambda r: r[1])
    doc.extend(["", "## 13. The Resistance's people", "",
                "What a fighter, a lookout, the quartermaster and the medic say to you (sv_livingcity_rebelvoice.lua): a man's take and a "
                "woman's, as for named citizens. Folder: **`garrysmod/sound/livingcity/resistance/`**. Played from the one saying it. "
                "Without a recording, Half-Life 2's own rebel voice where there was one, and the words show in chat.",
                "", "| Done | File | Who | Says |", "|---|---|---|---|"])
    for r in res:
        who = "the medic" if r[1].startswith("medic_") else ("the quartermaster" if r[1].startswith("qm_") else "a fighter or lookout")
        for g in ("male", "female"):
            doc.append("| [ ] | `%s_%s1.wav` | %s | %s |" % (r[1], g, who, r[3]))
            count += 1
    done = load_done()
    doc[:] = tick_server(tick(doc, done), load_missing(), lines_folder)
    # One file since 16 November (the owner: "We previously were using VOICE_SCRIPTS ... please consolidate"):
    # VOICE_LINES.md, the same lines as a plain checklist, is no longer written. Its layout is still built here,
    # in memory, because the scripts are made from it; an old copy on disk is removed (its ticks were read above).
    if os.path.exists(OUT):
        os.remove(OUT)
    scripts(doc, street, units, group_of, order, done, rows)


HER_TONE = {"warm": "[warm, motherly, smiling]", "firm": "[firm, composed, still kind]", "stern": "[stern, cold, slowly]",
            "furious": "[furious, barely controlled, clipped]"}
GMAN_TAG = "[slow, breathy, unsettling calm, odd pauses and emphasis]"

def scripts(doc, street, units, group_of, order, done=frozenset(), rows=()):
    """VOICE_SCRIPTS.md: the same lines as text to paste into ElevenLabs, with voice descriptions."""
    out = ["# Voice scripts: what to paste into ElevenLabs", "",
           "**Every voice line the gamemode looks for, in this one file** (the owner, 10 November; one file since 16 November). "
           "**Made from the code by `python3 _dev/voice_lines.py`: never edit it by hand**, rerun it. Each line is written the way ElevenLabs wants it, "
           "with a voice description for each voice. Tick them off as you go.", "",
           "- **Formats:** `.wav` (signed 16-bit PCM, 44100 Hz, mono), `.mp3` or `.ogg`. More than one take: `...1`, `...2` and so on; one is picked at random.",
           "- **Different words from the ones suggested?** Put them in a `.txt` file with the same name beside the recording (`curfew1.txt` beside `curfew1.wav`): that is what shows in chat or on screen.",
           "- **After adding files:** press FastDL sync on the host panel, then change the map (players download new sounds when they join).",
           "- **Without a recording** the moment is silent (or Half-Life 2's own voice, for Overwatch, with `lc_announce_stock` 1), and the words still show.", "",
           "## How to use it", "",
           "- **Model:** Eleven v4 (or v3). A direction in **square brackets** changes how what follows is said: `[whispers] Careful.` It is not read out. "
           "Put it just before the words it changes. Your own wording works (`[tired, flat]`), as do reactions (`[sighs]`, `[exhales]`, `[short laugh]`) and `[pause]`. "
           "If a tag is read aloud, the model is not v4 or v3, or the brackets are not square.",
           "- **Copy the \"Paste\" cell as it is.** Generate two or three takes and keep the best; a second good take can be saved as `...2` (one is picked at random in game).",
           "- **Save each file under the name in the table**, `.mp3` or `.wav`, into the folder named above the table (on the server, under `garrysmod/sound/livingcity/`).",
           "- **Tags are a starting point.** If a line comes out overacted, delete the tag or soften it (`[quietly]`): these are tired people, not actors. The breaks are the only loud ones.",
           "- **The same voice for every line of a kind:** design the voice once (below), save it to your voices, and use that saved voice for the whole table.",
           "- **Staying legal:** the descriptions below describe a kind of voice in ordinary words. Do not name a game, a character or an actor in a voice prompt, "
           "and do not upload audio from the games to clone a voice: that needs the performer's consent, and ElevenLabs' terms forbid it.", "",
           "## All of them at once (instead of pasting each line)", "",
           "`_dev/tools/elevenlabs_batch.py` sends every line to ElevenLabs and saves each file under its right name, in the right folder, ready to upload. "
           "On Linux Mint, in a terminal in the gamemode's folder:", "",
           "**Just the citizens, the simple way:** keep `record_citizens.sh`, `elevenlabs_batch.py` and `voice_batch.tsv` together in one folder (any folder) and run `bash record_citizens.sh` there: it makes 3 test lines only. `bash record_citizens.sh all` then makes the rest. It asks for your key (hidden, never saved) and makes them louder (needs `ffmpeg`). The two voice ids are at the top of the script. Upload what lands in `voice_out/sound/livingcity/citizens/` (made beside the script) to the server's `garrysmod/sound/livingcity/citizens/`.", "",
           "```",
           "export ELEVENLABS_API_KEY='your key here'",
           "python3 _dev/tools/elevenlabs_batch.py --man VOICE_ID --woman VOICE_ID --dry-run",
           "python3 _dev/tools/elevenlabs_batch.py --man VOICE_ID --woman VOICE_ID --limit 3",
           "python3 _dev/tools/elevenlabs_batch.py --man VOICE_ID --woman VOICE_ID --unit VOICE_ID --administrator VOICE_ID --gman VOICE_ID",
           "```", "",
           "- **A voice id** is shown beside each voice in ElevenLabs' voice list (design and save the voices first, below). Only the voices you give are made: leave one out to skip its lines.",
           "- **`--dry-run`** makes nothing: it says how many lines and characters it would send, so you know the cost first. **`--limit 3`** makes just the first three, to listen before doing the rest.",
           "- **It never makes a file twice:** a file already in the output folder is skipped, so you can stop and run it again, delete the takes you dislike and rerun, or add `--takes 2` for a second take of each (`...2`).",
           "- **Where they go:** `voice_out/sound/livingcity/...`, laid out like the server's `garrysmod/sound/`, so the whole `sound` folder can be uploaded as it is. "
           "Unit lines go to `voice_out/units_clean/` instead: run `bash _dev/tools/unit_radio.sh voice_out/units_clean voice_out/sound/livingcity/units` for their radio sound.",
           "- **Only what your server lacks:** run `lc_voice_missing` on the server, download `data/livingcity/voice_missing.txt`, and add `--missing voice_missing.txt`: lines the server already has a recording of are left out.",
           "- **`--extras`** also makes the G-Man lines that are not in the game yet. **`--model eleven_v4_turbo`** is cheaper than the default `eleven_v4`.",
           "- The G-Man's files must be `.wav`: with `ffmpeg` installed (`sudo apt install ffmpeg`) the script converts them itself.",
           "- **Half-Life 2's own lines, in your voices** (they then play in place of Half-Life 2's clips; never the G-Man): run `lc_hl2_lines` in the server console, download `data/livingcity/hl2_lines.txt`, "
           "then `python3 _dev/tools/elevenlabs_batch.py --hl2 hl2_lines.txt --man ID --woman ID --unit ID --soldier ID --overwatch ID --dry-run`. More: `docs/features/recorded-lines.md`.",
           "- **Not yet tried against the real service.** If the first run prints an error from ElevenLabs, paste it to Claude.", "",
           "## Voice descriptions (ElevenLabs: Voices > Voice Design; paste one, listen, adjust)", "",
           "Each is written to sit close to the people already heard in the city without copying anyone. Try the first; the others lean a different way.", "",
           "### The citizen, a man (every named male citizen)", "",
           "The Half-Life 2 man is not gruff or deep: he is a clear, fairly light, well-spoken voice in his thirties, lively and a little theatrical, an actor playing an ordinary guy. "
           "Start with the first; the others move one thing each (lighter and younger; a touch older and drier).", "",
           "1. `An American man in his mid thirties with a clear, light baritone that leans toward tenor. Clean, neutral General American accent, crisp consonants, well-spoken. A friendly, earnest everyman with a slightly wry edge: lively and expressive, quick to sound worried or urgent, never gravelly, never deep, never sleepy. Sounds like a trained stage actor playing a regular guy. Close, dry studio recording, no reverb.`",
           "2. `American man around thirty, bright clear tenor-baritone, smooth with no rasp. Neutral accent, precise and articulate, energetic and a little breathless, sincere, slightly nervous good humour. An approachable, ordinary, educated-sounding guy. Close, dry studio recording.`",
           "3. `American man in his late thirties, clear medium-pitched voice, clean and resonant but not deep, neutral General American. Articulate, steady, dryly humorous, concerned and alert, speaks with energy and clear emphasis. No gravel, no drawl. Close, dry studio recording.`", "",
           "**If it still misses,** change one word at a time and listen: too deep or old (add `higher, lighter, younger`), too flat (add `animated, expressive`), too smooth or like an announcer (add `natural, conversational, slightly breathy`), too gruff (add `smooth, clean, no rasp`). "
           "The tags on the lines ask for tired and quiet; if this voice then sounds unlike itself, delete the tag for that line.", "",
           "**A voice that is right but too high** (ElevenLabs will not lower a voice without changing it): make the lines with it as it is, then "
           "`bash _dev/tools/voice_deeper.sh FOLDER_IN FOLDER_OUT` writes a deeper copy of every file at the same speed. `SEMITONES=-1` is subtle, `-1.5` the default, `-2` clearly deeper, "
           "`-3` about as far as it stays natural: `SEMITONES=-2 bash _dev/tools/voice_deeper.sh in out`. The originals are never overwritten.", "",
           "### The citizen, a woman (every named female citizen)", "",
           "The Half-Life 2 woman is likewise clear and medium-pitched, in her thirties, earnest and expressive, not husky or low.", "",
           "1. `An American woman in her early thirties with a clear, medium-pitched voice, warm and smooth with no rasp. Clean, neutral General American accent, articulate. Earnest, capable and caring, expressive, quick to sound concerned or urgent, never husky, never low, never sleepy. Sounds like a trained stage actor playing an ordinary woman. Close, dry studio recording, no reverb.`",
           "2. `American woman around thirty, bright clear mezzo voice, neutral accent, precise and lively, sincere, a little anxious, friendly. An approachable, ordinary, educated-sounding woman. Close, dry studio recording.`",
           "3. `American woman in her late thirties, clear mid voice with gentle warmth, neutral General American, steady and articulate, wry, alert and concerned, speaks with clear emphasis. No rasp, no drawl. Close, dry studio recording.`", "",
           "### The unit (one voice for every Civil Protection unit)", "",
           "**The radio sound is not the voice: it is an effect put on afterwards.** No voice model will make it reliably. Record the lines CLEAN with a plain, deep, flat voice, then run them through the effect (next heading). A clean voice to start from:", "",
           "1. `An American man in his forties, deep and flat. Low baritone, clipped and cold, every word the same weight, no emotion, like a man reading orders he has read a thousand times. Speaks close to the microphone, firmly, a little too loud. Dry studio recording, no reverb.`",
           "2. `Deep-voiced American man, thirties, hard and bored. Gravelly bass-baritone, short flat sentences bitten off at the end, faintly contemptuous. Close, dry recording.`",
           "3. `American man, fifties, heavy chest voice. Slow, toneless, official, slightly muffled as if speaking behind a mask, no rise or fall. Close, dry recording.`", "",
           "If you would rather ElevenLabs tried the effect itself, add this to the end of any of them (results vary a lot from take to take): "
           "`Heard through a small helmet radio: narrow, tinny, compressed and slightly distorted, with a faint electronic buzz.`", "",
           "### Giving the unit's lines their radio sound", "",
           "On Linux Mint, once, in a terminal: `sudo apt install ffmpeg`. Then put the clean unit recordings in one folder and run the script that comes with the gamemode:", "",
           "```",
           "bash _dev/tools/unit_radio.sh ~/unit_clean ~/unit_radio",
           "```", "",
           "It writes a `.wav` of each into the second folder: a little deeper, the lows and highs cut like a small speaker, squashed flat and loud, a little digital grit and a fast buzz for the gargle, "
           "and a click of static before and after. Listen to one. To change it, put settings in front: `DEPTH=0.90 BUZZ=0.5 CRUSH=0.4 bash _dev/tools/unit_radio.sh ...` "
           "(DEPTH 0.90 deeper to 1.00 as recorded; BUZZ 0 none to 0.6 heavy; CRUSH 0 clean to 0.6 gritty). Upload the results to `garrysmod/sound/livingcity/units/`.", "",
           "By hand in Audacity instead, in this order: Effect > Pitch and Tempo > Change Pitch (about -6%); Effect > EQ and Filters > High-Pass Filter (300 Hz) and Low-Pass Filter (3000 Hz); "
           "Effect > Volume and Compression > Compressor (ratio 8:1, threshold -24 dB); Effect > Distortion and Modulation > Distortion (Hard Clipping, a little); "
           "Effect > Distortion and Modulation > Tremolo (about 85 Hz, depth 35%).", "",
           "### The G-Man (only for his lines that are not real clips)", "",
           "Most of his lines in game are his real clips and need nothing. These are for the few made-up ones, so they sit beside the real ones without imitating the performer. "
           "Expect to generate several takes: what sells him is where the stress falls, and the tags only nudge that.", "",
           "1. `A middle-aged American man with a soft, breathy, slightly hoarse voice and a strange, halting way of speaking: pauses in the wrong places, stress on the wrong syllables, sibilants drawn out a little, pitch rising and falling where it should not. Polite, bureaucratic, quietly menacing, as if human speech were learned from a manual. Very slow and deliberate. Close, dry recording.`",
           "2. `Older man, sixties, thin dry voice barely above a whisper, formal and courteous, oddly musical, each phrase beginning slowly and ending in a small upward lilt. Unsettlingly calm, patient, amused. Close, dry recording.`",
           "3. `Man in his fifties, smooth low voice with a faint rasp, a government official's careful diction, long unnatural gaps between words, cold and detached, never raising his voice. Close, dry recording.`", "",
           "## The Administrator's announcements", "",
           "Folder: `administrator/`. **Use the voice her existing recordings were made with.** Each line is given in her usual tone; the tone is the word in the file name "
           "(none: warm). A harsher take of any line is worth having, since she steps up a tone when the city is on red or after violence: paste the same words after "
           "`" + HER_TONE["stern"] + "` and save as `<trigger>_stern1`, or after `" + HER_TONE["furious"] + "` as `<trigger>_furious1`.", "",
           "| Done | File | When | Paste |", "|---|---|---|---|"]
    n = 0
    batch = []  # (voice, path under sound/ without its ending, text)
    in1 = False
    for l in doc:
        if l.startswith("## 1."): in1 = True; continue
        if l.startswith("## ") and in1: break
        if not in1 or not l.startswith("| [ ] |"): continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        if len(c) < 7: continue
        m = re.match(r"`([^`]+)`\s*\((\w+)\)", c[5])
        if not m or not c[6]: continue
        out.append("| [ ] | `%s` | %s | %s %s |" % (m.group(1), c[2], HER_TONE.get(m.group(2), HER_TONE["warm"]), c[6]))
        batch.append(("administrator", "livingcity/administrator/" + re.sub(r"\.\w+$", "", m.group(1)), HER_TONE.get(m.group(2), HER_TONE["warm"]) + " " + c[6]))
        n += 1
    out += ["", "## What named citizens say", "",
            "Folder: `citizens/`. Paste each line twice: once with the man's voice (save as the man's file), once with the woman's.", "",
            "| Done | Man's file | Woman's file | Paste |", "|---|---|---|---|"]
    for g in order + ["Other"]:
        rs = [r for r in street if group_of(r[1]) == g]
        if not rs: continue
        out.append("| | | | **%s** |" % g)
        for r in rs:
            out.append("| [ ] | `%s_male1` | `%s_female1` | %s |" % (r[1], r[1], r[4] if len(r) > 4 else r[3]))
            batch.append(("man", "livingcity/citizens/%s_male1" % r[1], r[4] if len(r) > 4 else r[3]))
            batch.append(("woman", "livingcity/citizens/%s_female1" % r[1], r[4] if len(r) > 4 else r[3]))
            n += 2
    out += ["", "## What units say", "",
            "Folder: `units/`. Record clean, then give them the radio sound (above). Half-Life 2's own units are heard beside these, "
            "so the closer the effect gets to theirs the better: compare one of yours with `npc/metropolice/vo/movealong.wav`.", "",
            "| Done | File | Paste |", "|---|---|---|"]
    for r in units:
        if len(r) > 5 and r[5]: continue
        out.append("| [ ] | `%s1` | %s |" % (r[1], r[4] if len(r) > 4 else r[3]))
        batch.append(("unit", "livingcity/units/%s1" % r[1], r[4] if len(r) > 4 else r[3]))
        n += 1
    have = [r for r in units if len(r) > 5 and r[5]]
    if have:
        out += ["", "**Nothing to record for these:** Half-Life 2's own Civil Protection voice says them, and the game uses its clip "
                "(`npc/metropolice/vo/`): " + "; ".join('"%s" (`%s`)' % (r[3], r[5].split(", ")[0]) for r in have) + ". "
                "The clip names are from memory: `lc_voice_missing` on your server lists any unit line that has neither a recording nor a clip, and those can then be recorded."]
    out += ["", "## The G-Man: the lines that are not real clips", "",
            "Folder: as in the File column, under `garrysmod/sound/`. These are the collapse lines the gamemode already looks for; until a file is there the moment is silent and the words show. "
            "Save as `.wav` (signed 16-bit, 44100 Hz, mono).", "",
            "| Done | File | When | Paste |", "|---|---|---|---|"]
    in3 = False
    for l in doc:
        if l.startswith("## 3."): in3 = True; continue
        if l.startswith("## ") and in3: break
        if not in3 or not re.match(r"^\| \d+ \|", l): continue
        c = [x.strip() for x in l.strip().strip("|").split("|")]
        f = next((x for x in c if x.startswith("`livingcity/gman/black_")), None)
        words = next((x for x in c if x.startswith('"')), None)
        if not f or not words: continue
        w = re.match(r'"([^"]+)"', words).group(1)
        out.append("| [ ] | %s | %s | %s %s |" % (f.split(" ")[0], c[1], GMAN_TAG, w))
        batch.append(("gman", re.sub(r"\.\w+$", "", f.split(" ")[0].strip("`")), GMAN_TAG + " " + w))
        n += 1
    out += ["", "## The G-Man: lines it would be nice to have", "",
            "**Not in the game yet.** Nothing plays these today: they are offered as lines worth making while you are designing his voice. "
            "Tell Claude which you record and where you want them heard, and they can be wired in. Suggested folder: `livingcity/gman/`.", "",
            "| File | Where it could be heard | Paste |", "|---|---|---|"]
    for f, where, w in NICE_GMAN:
        out.append("| `%s` | %s | %s |" % (f, where, w))
        batch.append(("gman_extra", "livingcity/gman/" + re.sub(r"\.\w+$", "", f), w))
    owner_words([], batch)
    with open(os.path.join(HERE, "tools", "voice_batch.tsv"), "w", encoding="utf-8") as fh:
        fh.write("# Made by python3 _dev/voice_lines.py for _dev/tools/elevenlabs_batch.py: voice, file (under garrysmod/sound/, no ending), text\n")
        for v, path, text in batch:
            fh.write("%s\t%s\t%s\n" % (v, path, text))
    # Colonel Cubbage answering her speeches (sv_livingcity_speechanswer.lua)
    cub = [r for r in rows if r[0] == "cubbage"]
    if cub:
        order12 = [r[1] for r in rows if r[0] == "speech"]
        cub.sort(key=lambda r: (0 if r[1] == "open" else (3 if r[1].startswith("fund_") else (2 if r[1] == "close" else 1)), order12.index(r[1]) if r[1] in order12 else 99, r[1]))
        out += ["", "## Colonel Cubbage answers her speeches", "",
                "Folder: `cubbage/`. Odessa Cubbage, alive and well, answering her address from the Resistance's camp: a well-spoken, defiant "
                "older man who enjoys taking her apart. Voice: `A British man in his fifties, rich and theatrical baritone, educated, dry and "
                "wry, a confident public speaker with a gleam of mischief; warm toward his listeners, scornful of the one he answers. Close, dry "
                "studio recording.` (Describes a kind of voice: no game or actor named.)", "",
                "| Done | File | Answers | Paste |", "|---|---|---|---|"]
        for r in cub:
            tag = "[tired, pleading, plain]" if r[1].startswith("fund_") else ("[angry, steady, low]" if r[1] == "shelled" else "[defiant, dry, a speaker enjoying himself]")
            out.append("| [ ] | `answer_%s1` | %s | %s %s |" % (r[1], CUB_WHAT(r[1]), tag, r[3]))
            batch.append(("cubbage", "livingcity/cubbage/answer_" + r[1] + "1", tag + " " + r[3]))
            n += 1
    res = sorted([r for r in rows if r[0] == "resistance"], key=lambda r: r[1])
    if res:
        out += ["", "## The Resistance's people", "",
                "Folder: `resistance/`. Fighters, lookouts, the quartermaster and the medic speaking to a player: tired, wary, warm to their "
                "own. Record each twice: `_male1` in a man's voice (`A man in his thirties, gruff and tired, plain-spoken, low and wary, "
                "close dry recording.`) and `_female1` in a woman's (`A woman in her thirties, firm and tired, plain-spoken, wary, close "
                "dry recording.`). (Describes a kind of voice: no game or actor named.)", "",
                "| Done | File | Paste |", "|---|---|---|"]
        for r in res:
            for g in ("male", "female"):
                out.append("| [ ] | `%s_%s1` | [tired, wary, plain] %s |" % (r[1], g, r[3]))
                n += 1
    out += more_scripts(doc, rows)
    NEW_ROWS[0] = 0
    out[:] = tick_server(tick(owner_words(out), done), load_missing(), scripts_folder)
    # what's left, near the top (after "How to use it")
    at = next((i for i, l in enumerate(out) if l.startswith("## How to use it")), 1)
    block = summary(load_missing())
    if NEW_ROWS[0] and block:
        k = max(i for i, l in enumerate(block) if l.startswith("- **")) + 1 if any(l.startswith("- **") for l in block) else len(block)
        block[k:k] = ["- **added since the server's list was made**: %d more rows (unticked below; run `lc_voice_missing` again after uploading and they are checked too)" % NEW_ROWS[0]]
    out[at:at] = block
    save_seen(seen_set(), doc)
    with open(os.path.join(os.path.dirname(OUT), "VOICE_SCRIPTS.md"), "w", encoding="utf-8") as fh:
        fh.write("\n".join(out).rstrip("\n") + "\n")
    print("wrote VOICE_SCRIPTS.md: %d lines to paste" % n)


NICE_GMAN = [
    ("gman_asked_again.wav", "The collapse: he asks the city's own Administrator again", "[slow, breathy, patient, faintly amused] I will ask ... once more."),
    ("gman_poorly.wav", "The collapse: she refuses him again", "[slow, soft, mock regret] She was given a choice. [pause] She chose ... poorly."),
    ("gman_vote_yes.wav", "His vote passes, as time starts again", "[slow, pleased, breathy] Then it is ... decided."),
    ("gman_new_admin.wav", "A new City Administrator takes the post", "[slow, courteous, cold] Congratulations ... Administrator. We will be ... watching."),
    ("gman_glimpse.wav", "A glimpse of him about the city", "[barely a whisper, amused] Not yet."),
    ("gman_crate_taken.wav", "A player takes a weapon from one of his crates", "[slow, breathy, approving] A wise ... investment."),
    ("gman_dream_open.wav", "The start of one of his riddles in a dream", "[very slow, soft, dreamlike] Rise ... and listen."),
    ("gman_dream_close.wav", "The end of one of his riddles", "[slow, fading] Remember this ... when you wake."),
    ("gman_last_stand_won.wav", "The uprising is crushed", "[slow, dry, faintly disappointed] How ... disappointing. Another time, then."),
    ("gman_last_stand_lost.wav", "The Administrator falls in her office", "[slow, satisfied, breathy] The city ... thanks you. In its way."),
    ("gman_time_resumes.wav", "Time starts again after his vote", "[slow, businesslike] Time, I think ... to resume."),
    ("gman_patience.wav", "A directive has waited too long", "[slow, cold, quiet] My employers ... are not patient."),
]


if __name__ == "__main__":
    main()

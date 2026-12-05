# Civil notice posters: a brief for the artwork

Six propaganda posters for Living City, a Half-Life 2 roleplay server. They hang on walls in the city (the editor's "Fixture: Civil notice poster"), and each one shows the poster that fits the official thing closest to it. Give this whole file to whoever (or whatever) makes the pictures.

## The world they belong to

- An occupied city in a grim near future: grey concrete housing blocks, rain, Eastern European architecture, everything worn and rationed. Citizens wear blue Union uniforms, live in assigned rooms, eat rations from machines, and are watched by masked Civil Protection officers and flying scanners.
- The city is run for the occupiers by **the City Administrator, a woman** in her fifties: composed, maternal on the surface, cold underneath. Her office prints these posters.
- **The tone:** kind on the surface, a threat underneath. Warm words, a hard edge. The posters always sound reasonable, and always remind you that someone is watching.

## Style, shared by all six

- **Look:** mid-century state propaganda (Soviet and Eastern Bloc posters of the 1950s to 1970s), cleaned up by a cold, futuristic regime. Flat shapes, strong diagonals, bold blocky sans-serif lettering, a few strong colours on a muted ground. Screen-printed, not photographic.
- **Palette:** dark slate blue, steel grey and off-white, with **one strong accent per poster** (signal red, or a cold cyan). Slightly faded inks.
- **The regime's mark:** a small angular emblem in a corner (a hard, segmented, shield-like or claw-like symbol) and a footer line: **"Office of the City Administrator"**.
- **Wear:** slightly worn paper: soft creases, faint water stains, edges a little lifted, a touch of grime. Not torn to pieces: the city keeps its posters up.
- **People** on the posters are idealised and calm: square-jawed workers in blue Union overalls, a tidy mother and child, a stern Civil Protection officer in a gas mask (seen as protector, not monster). Faces calm and content, eyes up and forward.

## Technical

- **Shape:** portrait, **3 wide by 4 tall**. In game it's about 88 cm wide by 118 cm tall on the wall.
- **Size:** **768 x 1024 pixels** is plenty (1536 x 2048 at most). Keep each file under about 1 MB, since every player downloads them.
- **Format:** PNG or JPG, no transparency needed, the whole image filled edge to edge (it's the full poster, paper included).
- **File names** (exactly these): `dispenser.png`, `commissary.png`, `intake.png`, `water.png`, `law.png`, `curfew.png`.
- **Where they go on the server:** `garrysmod/materials/livingcity/posters/`. Then press FastDL sync on the host panel and change the map. A poster without its picture shows the plain drawn notice instead, so they can be added one at a time.
- **Lettering:** image models often misspell words. Either check every word carefully, or make the picture without text and add the words in an image editor afterwards. The words below are the ones to use (players can read the same text by pressing E on the poster).

## The six posters

### 1. `dispenser.png`: Labor earns rations
- **Hangs:** beside the ration dispenser.
- **Headline:** LABOR EARNS RATIONS
- **Smaller text:** One ration card for each ration. One card for each completed Union shift. No card, no ration.
- **Picture:** a worker in blue overalls handing a small ration card into a gleaming wall-mounted dispenser; a neat grey ration packet sliding out to him. Behind him, a row of identical workers queueing in perfect order. A factory skyline and a raised hand of authority in the background.
- **Accent:** signal red (the card, the headline).
- **Feeling:** fair exchange. You get what you work for, and only that.

### 2. `commissary.png`: The Commissary serves the compliant
- **Hangs:** at the Commissary terminal.
- **Headline:** THE COMMISSARY SERVES THE COMPLIANT
- **Smaller text:** Food, water, medicine and tablets, for credits. Credits are earned by work.
- **Picture:** a clean counter stocked with neat rows of tins, bottles of water and small medicine vials; a smiling citizen accepting a parcel from a gloved hand through a hatch. On the wall behind, a portrait of the Administrator looking on approvingly.
- **Accent:** cold cyan.
- **Feeling:** plenty, for those who behave.

### 3. `intake.png`: All arrivals must register
- **Hangs:** at Civil Intake and the Housing and Labor desks.
- **Headline:** ALL ARRIVALS MUST REGISTER
- **Smaller text:** Unregistered persons receive no rations, no work and no housing. Carry your papers at all times.
- **Picture:** a train platform; new arrivals with suitcases stepping off a train into a pool of light, guided by a Civil Protection officer's outstretched arm toward a registration desk. In the foreground, a hand holding up identity papers with a photo and a stamp.
- **Accent:** signal red (the stamp).
- **Feeling:** welcome, with conditions.

### 4. `water.png`: Untreated water carries parasites
- **Hangs:** by sinks and water machines.
- **Headline:** UNTREATED WATER CARRIES PARASITES
- **Smaller text:** Drink only from approved taps and machines. Antiparasitic tablets are available at the Commissary.
- **Picture:** split down the middle. Left: murky canal water with dark, worm-like shapes in it, a cracked bottle. Right: a gleaming approved tap pouring clear water into a clean cup held by a healthy child. A thin red line divides them.
- **Accent:** cold cyan (the clean water) against sickly green-grey.
- **Feeling:** concern, with a hint of disgust. Only the regime keeps you safe.

### 5. `law.png`: Know the law
- **Hangs:** by the law board.
- **Headline:** KNOW THE LAW
- **Smaller text:** Ignorance of the law is no defence. The city's laws are posted here. Comply.
- **Picture:** a huge stone tablet or board of laws towering over a small crowd of citizens reading it, heads tilted up. A Civil Protection officer stands beside it, baton lowered, calm. Strong upward perspective so the law looms.
- **Accent:** signal red.
- **Feeling:** order. The rules are bigger than you.

### 6. `curfew.png`: Curfew is absolute
- **Hangs:** anywhere else (the default poster).
- **Headline:** CURFEW IS ABSOLUTE
- **Smaller text:** At the two-minute warning, return to your housing block. Do not run in the presence of Civil Protection.
- **Picture:** a night street under a searchlight beam; a citizen walking (not running) calmly home toward a lit housing block door, a mother ushering her child inside. High above, a scanner's eye glows. The windows of the block are warm and safe; the street is cold and empty.
- **Accent:** cold cyan (the searchlight) on deep blue-black.
- **Feeling:** home is safe. Outside is not.

## Don't

- No real-world flags, swastikas, hammers and sickles, or real political figures.
- No gore, and nobody shown being hurt: the threat is always implied, never shown.
- Not cartoony or glossy: these are worn, printed posters in a grim city.

## Eleven more, hung by hand

The Director of Propaganda hangs these with the poster roll (they never appear by themselves). Same style, same footer. File names: `work`, `loyalty`, `informants`, `contraband`, `radio`, `illness`, `infestation`, `housing`, `vortigaunt`, `recruit`, `administrator` (`.png` or `.jpg`). The Administrator is drawn after Judith Mossman: short auburn hair with a side part, a white roll-neck sweater. Their words are in `gamemodes/livingcity/entities/entities/lc_civposter.lua`. All seventeen pictures are already drawn (`materials/livingcity/posters/`, made by `node _dev/posters/gen.js OUTDIR`).

## The Resistance's answer

Each of the seventeen has a painted-over version, `<kind>_x` (a spray can on the poster shows it): words struck out or sprayed across by hand in white and orange paint (every line at its own tilt, uneven letters, runs), with a lambda. And four paste-ups of their own, rough sprayed and painted by hand on scrap paper, with a typed line under: `rebel_watch` (SHE WATCHES. WE SEE.), `rebel_leash` (THE RATION IS THE LEASH), `rebel_water` (DON'T DRINK THE WATER), `rebel_home` (THIS IS NOT YOUR HOME). All drawn by `_dev/posters/art3.js`.

## The posters that hint at dreams

Some plain curfew posters show a dream's poster instead (`docs/features/dream-posters.md`). Same style, with "SLEEP WELL, CITIZEN" where the others say "CIVIL NOTICE". File names: `dream_<codeword>` (`.png` or `.jpg`), `dream` for any dream without its own, `dream_x` painted over ("WAKE UP"). Their words are `LC.DreamPosterHints` in `sv_livingcity_dreamposters.lua`. The small words are one sentence. Drawn (`_dev/posters/dreams.js` to `dreams7.js`): every dream you play (46), and `dream_forecast`, the melons' one, which hangs only inside that dream, never in the city.

## Her slogan

`neighbour` (and `neighbour_x`, painted over: HATE THE TRAITOR struck out and HATE THE ADMINISTRATOR sprayed under it, the owner's wording): **LOVE YOUR NEIGHBOUR, HATE THE TRAITOR**, the owner's own slogan (14 November), with no smaller words. Two neighbours with calm faces: a younger man hands an older woman a framed portrait of the Administrator, a red heart above it between them (the owner's idea, 14 November; no handshake, no drawn smiles); beside them, in the dark, a Resistance face struck out in red. It is on the Director of Propaganda's poster roll with the eleven above. Drawn by `_dev/posters/slogan.js`.

## Their eye

`unseen` (and `unseen_x`, painted over: the eye shut with one stroke of black, BLIND THEM sprayed under it): **NOTHING IS UNSEEN**, with "Cameras and scanners keep your block safe. Only traitors cover their face." (the second sentence is the owner's wording, 4 December). The eye is the owner's own picture (made on Copilot; `_dev/posters/eye_art.png`, its white paper keyed out), set on the night ground over a skyline. It is on the Director of Propaganda's poster roll, third. Drawn by `_dev/posters/eye.js`.

## More, since 5 December

The owner asked for more propaganda and more posters (5 December). Each batch is a file, `_dev/posters/more1.js`, `more2.js` and so on (`gen.js` reads them all): the art, the words, what the Resistance paints over it, and any new paste-up. On the Director's roll after the eleven, each with its `_x`:

- `benefactors`: **OUR BENEFACTORS PROVIDE**. The Citadel against a red sun, the city looking up at it. Painted over: NO MASTERS. NO BENEFACTORS.
- `rumours`: **RUMOURS ARE LIES**. Two neighbours with their heads together under the city's loudspeaker. Painted over: SHE LIES.
- `enough`: **YOUR RATION IS ENOUGH**. One ration packet on a clean plate, a knife and fork set for a feast. Painted over: WE ARE HUNGRY.

And the Resistance's: `rebel_name`, **YOU HAVE A NAME** (a face with a barcode across it, struck out).

## How the owner words them (read before writing any poster's words)

The owner corrected 21 posters' words on 14 November ("all of these have awkward AI English and I need to correct you") and asked on 15 November and again on 5 December that every new one match. What their corrections did (`git show 0014d680 -- gamemodes/livingcity/gamemode/modules/server/sv_livingcity_dreamposters.lua` shows each before and after):

- **The heading is short and plain**: a command or a phrase people already know (HOLD THE LINE, DUCK AND COVER, GOOD NEWS, WE ARE ONE). "YOUR" rather than "THE" (GREET YOUR LIBERATORS). It never describes the picture.
- **The small words are a plain notice an office would really print**: one sentence, two at most. No ", so ..." or ", for ..." joined on the end. Two halves are joined with a semicolon ("Stand with her soldiers; the traitors are coming."). Contractions are fine (they're, it's, wouldn't).
- **No winks and no poetry**: nothing ominous said with a smile ("You will not get far; you never do." became "Only traitors run, and they do not get far."). Say the consequence flat: "Ignoring authority leads to punishment.", "wrong answers are noted", "Viewing is mandatory."
- **The enemy is always "traitors"**, by that word, and the blame is theirs ("one of them" became "a traitor"; "Report cracks and traitor-sabotaged infrastructure.").
- **The Administrator is at the centre**: what she does for you, and what you owe her. Guilt and gratitude ("it's the least you can do", "surely you can spare a single flower?", "You wouldn't want to disappoint her", "trust Her to count it for you").
- **Borrow what real propaganda and safety notices say**: proverbs and stock phrases ("Waste not, want not.", "can run, but they cannot hide", "an injury is just a fall away", "Thank you for helping keep everyone safe."), a touch of newspeak ("double good"), a civil defence film's cheer ("When the siren sounds, so does your training!").
- **Never reword one of the owner's own** (the 21 dream posters, LOVE YOUR NEIGHBOUR HATE THE TRAITOR, the eye's second sentence).


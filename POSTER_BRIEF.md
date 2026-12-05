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
- `search`: **STOP WHEN TOLD**. A unit points, a citizen has their hands up. Painted over: RUN.
- `sleep`: **EARLY TO BED**. The city asleep, a scanner at the window. Painted over: STAY AWAKE.
- `equipment`: **HANDS OFF CITY EQUIPMENT**. A hand reaching for the city's wiring. Painted over: CUT THE WIRES.
- `papers`: **HAVE YOUR PAPERS READY**. A hand holds a card up to a unit. Painted over: BURN THEM.
- `unit`: **YOUR UNIT IS YOUR FRIEND**. A unit with a hand on a citizen's shoulder. Painted over: NO FRIEND OF OURS.
- `thanks`: **THANK YOUR ADMINISTRATOR**. Her portrait over a row of citizens. Painted over: FOR NOTHING.
- `listen`: **WHEN SHE SPEAKS, LISTEN**. Her face on a screen, heads turned up to it. Painted over: STOP LISTENING.
- `strangers`: **DON'T TALK TO STRANGERS**. A figure in a red-lit doorway, a citizen walking past. Painted over: TALK TO US.
- `canals`: **STAY OUT OF THE CANALS**. A tunnel mouth behind a striped barrier. Painted over: THIS WAY OUT.
- `inspect`: **INSPECTIONS ARE ROUTINE**. A gloved fist knocking at door 27. Painted over: BOLT THE DOOR.
- `uniform`: **MAKE DO AND MEND**. A needle mending a blue jacket. Painted over: PRISON BLUES.
- `credits`: **CREDITS ARE EARNED**. Tokens dropped into a worker's open hand. Painted over: STEAL IT BACK.
- `moving`: **KEEP MOVING**. Citizens walking under an arrow, a unit watching. Painted over: STAND YOUR GROUND.
- `volunteer`: **VOLUNTEER TODAY**. One worker steps out of the line with a hand up. Painted over: NEVER.
- `reading`: **APPROVED READING ONLY**. Old books dropped into the city's bin. Painted over: READ EVERYTHING.
- `past`: **DON'T LOOK BACK**. A citizen walking to the lit city. Painted over: REMEMBER.
- `hoarding`: **HOARDING IS THEFT**. A torch on a stash under the floorboards. Painted over: THEY HOARD IT ALL.
- `hands`: **NOW WASH YOUR HANDS**. Two hands under a tap. Painted over: THEIRS ARE BLOODY.
- `plate`: **CLEAN YOUR PLATE**. An empty plate, a spoon, a ration packet. Painted over: IT ISN'T EVEN FOOD.
- `smiling`: **KEEP SMILING**. Rows of smiling faces; the one that isn't is ringed. Painted over: NOTHING TO SMILE ABOUT.
- `counted`: **STAND UP AND BE COUNTED**. Citizens in ranks under their numbers, a clipboard in front. Painted over: COUNT US OUT.
- `worker`: **WORKER OF THE WEEK**. A worker's portrait with a rosette, an empty frame beside it. Painted over: SLAVE OF THE WEEK.
- `weapon`: **FOUND A WEAPON?**. A pistol in a chalk ring, a hand pulled back. Painted over: KEEP IT. USE IT.
- `walls`: **THE WALLS KEEP YOU SAFE**. The wall from inside, red eyes beyond it. Painted over: THEY KEEP YOU IN.
- `citadel`: **OUR CITADEL, OUR PRIDE**. The Citadel over the roofs. Painted over: TEAR IT DOWN.
- `relocation`: **RELOCATION IS A FRESH START**. A citizen boards a train, a unit at the door. Painted over: NOBODY COMES BACK.
- `makeway`: **MAKE WAY FOR CIVIL PROTECTION**. Units down the middle of the street, citizens flat against the walls. Painted over: PUT THEM IN THE GROUND (the owner's, 5 December: TRIP THEM was "so dorky"; what is painted over a poster about units is a call for violence against them).
- `journey`: **IS YOUR JOURNEY NECESSARY?** A checkpoint's bar down across the street, a unit behind it, the queue's heads in front. Painted over: ESCAPE THE CITY (the owner's; the question is left standing).
- `model`: **BE A MODEL CITIZEN**. The bar raised for a citizen with a rosette, a unit standing by. Painted over: BE FREE (the owner's).

And the Resistance's (thirteen): `rebel_name`, **YOU HAVE A NAME** (a face with a barcode across it, struck out); `rebel_fear`, **THEY FEAR YOU** (raised fists, one orange); `rebel_count`, **THEY COUNTED WRONG** (rows of tallies, the last orange); `rebel_vort`, **FREE THE VORTIGAUNTS** (a vortigaunt from the side, both arms up, the chain between its cuffs snapped); `rebel_dream`, **DON'T DREAM THEIR DREAMS** (a sleeper, the city's mark in their dream); `rebel_way`, **THERE IS A WAY OUT** (a tunnel and an arrow); `rebel_mask`, **TAKE OFF THE MASK** (half a mask, half a face); `rebel_slow`, **WORK SLOW** (a wrench in the gears); `rebel_seven`, **REMEMBER THE SEVEN HOURS** (a clock stopped at seven); `rebel_side`, **WHICH SIDE ARE YOU ON?** (a mask and a fist); `rebel_mother`, **SHE IS NOT YOUR MOTHER** (her portrait as a cut stencil, a cracked halo round her head; the owner: half her face kind, as the city paints her, the other half red and cruel); `rebel_alone`, **YOU ARE NOT ALONE** (a trail of lambdas into the distance, one of us waiting by each; its small words are the owner's: "Follow the lambdas."); `rebel_feed`, **FEED A STRANGER** (one of us hands a steaming bowl to someone smaller; the small words as the owner joined them: "They want us hungry and alone; be neither.").

**Written by the same rules, not drawn** (the owner stopped the run on 5 December: "let's stop on whatever batch you are on"); ready if more are wanted (the owner had five of the list drawn the same day, `more11.js`, with their own paint-overs; the painted-over words left here were written before their note on TRIP THEM and are weak by it, DON'T ASK most of all):

- `fit`: KEEP FIT FOR YOUR SHIFT, "A strong body serves the city; exercise every morning." (FIT TO FIGHT)
- `power`: SWITCH IT OFF, "The city's power is not yours to waste; lights off when you leave the room." (LIGHTS OUT FOR THEM)
- `ask`: IF IN DOUBT, ASK A UNIT, "Civil Protection is here to help; unusual questions are noted." (DON'T ASK)
- `sweep`: A CLEAN BLOCK IS A SAFE BLOCK, "Litter attracts vermin; put your rubbish in the bin." (SWEEP THEM OUT)
- The Resistance's: SAY NOTHING ("Whatever they ask, you saw nothing."), BREAK THEIR EYES ("A scanner is only a camera. A brick will do."), IT WILL FALL ("Everything they built can be broken."), THESE HANDS BUILT THE CITY ("They can stop it too."), ANYTHING IS A WEAPON ("A pipe. A brick. A bottle. You."), WE HAVE MEDICINE ("No papers. No questions.").

**What the owner corrected in these (5 December):**

- **A vortigaunt is drawn whole and from the side**, never as a round head seen from the front on a man's shoulders ("looks absolutely ridiculous ... his silhouette/face doesn't look like a vort at all"). The head low and forward of a humped back, one great eye and three small above it, the small arm on the chest, two-fingered claws, legs that bend backward; and lean ("just needs to be a bit skinnier in the torso"). `more4.js`, `rebel_vort`.
- **What is painted over a poster about units is a call for violence, not a prank**: TRIP THEM on `makeway` was "so dorky"; it is PUT THEM IN THE GROUND, the owner's words.

**Drawing a batch with helpers:** each helper writes only its own `more<N>.js` and pictures (`LC_MORE=N node _dev/posters/gen.js OUT names` renders that file alone); the words are given to it, letter for letter; the chat wires the kinds into `lc_civposter.lua` and `LC.CivPosterTips`, tests and pushes.

## How the owner words them (read before writing any poster's words)

The owner corrected 21 posters' words on 14 November ("all of these have awkward AI English and I need to correct you") and asked on 15 November and again on 5 December that every new one match. What their corrections did (`git show 0014d680 -- gamemodes/livingcity/gamemode/modules/server/sv_livingcity_dreamposters.lua` shows each before and after):

- **The heading is short and plain**: a command or a phrase people already know (HOLD THE LINE, DUCK AND COVER, GOOD NEWS, WE ARE ONE). "YOUR" rather than "THE" (GREET YOUR LIBERATORS). It never describes the picture.
- **The small words are a plain notice an office would really print**: one sentence, two at most. No ", so ..." or ", for ..." joined on the end. Two halves are joined with a semicolon ("Stand with her soldiers; the traitors are coming."). Contractions are fine (they're, it's, wouldn't).
- **No winks and no poetry**: nothing ominous said with a smile ("You will not get far; you never do." became "Only traitors run, and they do not get far."). Say the consequence flat: "Ignoring authority leads to punishment.", "wrong answers are noted", "Viewing is mandatory."
- **The enemy is always "traitors"**, by that word, and the blame is theirs ("one of them" became "a traitor"; "Report cracks and traitor-sabotaged infrastructure.").
- **The Administrator is at the centre**: what she does for you, and what you owe her. Guilt and gratitude ("it's the least you can do", "surely you can spare a single flower?", "You wouldn't want to disappoint her", "trust Her to count it for you").
- **Borrow what real propaganda and safety notices say**: proverbs and stock phrases ("Waste not, want not.", "can run, but they cannot hide", "an injury is just a fall away", "Thank you for helping keep everyone safe."), a touch of newspeak ("double good"), a civil defence film's cheer ("When the siren sounds, so does your training!").
- **Never reword one of the owner's own** (the 21 dream posters, LOVE YOUR NEIGHBOUR HATE THE TRAITOR, the eye's second sentence).


"""Source of storyboard.json for episode 001 (edit here, then: python storyboard_src.py > storyboard.json).
Beat = one narration paragraph (spoken by Walt) + its shots, in order.
Shot: D(prompt, cast, place) = drawn frame (Gemini, cast passports + place as references); S(query) = free stock video.
The planner (scripts/plan.py) cuts every beat into 4-6 s slots; extra slots reuse the beat's frames with another camera move/crop."""
import json

def D(prompt, cast=(), place=None, fx=None, move=None):
    s = {"kind": "draw", "prompt": prompt, "cast": list(cast)}
    if place: s["place"] = place
    if fx: s["fx"] = fx
    if move: s["move"] = move
    return s

def S(query, fx=None):
    s = {"kind": "stock", "query": query}
    if fx: s["fx"] = fx
    return s

def T(text):
    return {"kind": "title", "text": text}

B = []
def beat(part, text, *shots, pause=0.5):
    B.append({"part": part, "text": text, "shots": list(shots), "pause_after": pause})

# ---------------- HOOK ----------------
beat("hook", "The will said Ray Carver signed it on a Tuesday afternoon, at 2:30, in a notary's office forty minutes from here.",
     D("Extreme close-up of a typed last will and testament lying on a diner table, a coffee ring stain over the signature line, teal neon light flickering across the paper, the words on the page are blurred and unreadable", place="diner", fx=["neon", "rain"]),
     S("rain on window night neon"))
beat("hook", "I knew that was a lie the second I read it. Not because of the ink. Not because of the lawyer.",
     D("Walt sits alone in the diner booth at night, reading a document, his eyes narrowed, amber lamp light on his face, rain on the window behind him", ["walt"], "diner", fx=["rain", "neon"]),
     D("Close-up of an old man's weathered hand rolling a green casino chip across his knuckles above a diner table", ["walt"], "diner"))
beat("hook", "Because for twenty years, every Tuesday at 2:30, Ray Carver was sitting at my table.",
     D("Memory scene: Ray Carver sits at a green-felt blackjack table in the casino pit, two cards face up in front of him, grinning, warm amber haze", ["ray"], "blackjack_pit"),
     S("playing cards dealing blackjack table"), pause=0.8)
# opening: studio card, then the film's title (after the hook, so the first seconds are story, not logos)
B.append({"part": "hook", "text": "", "shots": [{"kind": "intro", "studio": "RAINKEEP FILMS", "series": "THE PIT BOSS MYSTERIES", "text": "THE WILL"}],
          "pause_after": 0, "silent": 6.0})

# ---------------- CLIENT ----------------
beat("client", "My name is Walt Kessler. For thirty-one years I was a pit boss at the Silver Anchor, the biggest casino in Harbor Point. You stand on a casino floor that long, you learn one thing. Cards don't lie. People do. And everybody, sooner or later, shows you how.",
     D("Establishing shot of the Silver Anchor casino on the boardwalk at night in light rain", place="anchor_ext", fx=["rain", "neon"]),
     D("Younger-looking memory of Walt in a dark suit standing watch over a busy casino table-games pit, arms folded, observing players, amber chandeliers", ["walt"]),
     S("ocean waves night"),
     D("Close-up of Walt's calm grey eyes in the diner booth, half of his face lit by teal neon", ["walt"], "diner", fx=["neon"]),
     S("neon lights reflection wet street night"))
beat("client", "I retired two years ago. Now people find me here, at the Lucky Seven, third booth from the door. They bring me the kind of trouble the police call \"a family matter.\" If that sounds like your kind of story, pull up a stool. Hit subscribe and ring the bell, so you know when the next one walks through that door.",
     D("The Lucky Seven diner exterior at night in the rain", place="diner_ext", fx=["rain", "neon"]),
     D("Walt sitting in the third booth from the door of the diner, coffee in front of him, looking toward the door", ["walt"], "diner", fx=["rain"]),
     S("coffee pour cup diner"))
beat("client", "Emily Carver came in on a Thursday. She didn't order. She just put the folder on the table and said, {emily|You knew my father.}",
     D("Emily, rain drops on her trench coat, standing in the diner doorway holding a manila folder against her chest", ["emily"], "diner", fx=["rain"]),
     D("Emily sitting across from Walt in the diner booth, putting a manila folder on the table, serious face", ["emily", "walt"], "diner"))
beat("client", "I did. Ray Carver. Retired machinist. Bad knees, good jokes. Played five-dollar blackjack at my table every Tuesday from one to six, and tipped the dealers like a gentleman even when he lost.",
     D("Memory scene: Ray Carver laughing at a blackjack table, telling a joke to other players seen from behind", ["ray"], "blackjack_pit"),
     D("Memory scene: Ray Carver placing a tip chip for the dealer next to his bet, dealer's face out of frame, gentlemanly smile", ["ray"], "blackjack_pit"),
     S("blackjack cards table close up"))
beat("client", "Ray died in March. Two weeks after the funeral, Emily's older brother Kevin walked into the family lawyer's office with a will nobody had ever seen. Dated last spring. Signed, stamped, witnessed. It left everything to Kevin. The house on Bay Street. The savings. Even Ray's old truck.",
     S("rain cemetery umbrella"),
     D("Kevin walking confidently into a lawyer's office holding a document, gold watch on his wrist", ["kevin"], "lawyer_office"),
     D("Close-up of a will on a dark wood table with a notary stamp and signatures, text unreadable", place="lawyer_office"),
     D("A modest family house on a quiet street at dusk", fx=["rain"]),
     D("An old faded pickup truck parked in a driveway at night under a street lamp", fx=["rain"]))
beat("client", "She told me about the reading. The lawyer's office, the rain, the folding chairs. Kevin sat by the window in a new suit and never once looked at her. When the lawyer finished, Emily asked him one thing. {emily|Kevin. When did Dad sign this?} He didn't even turn around. {kevin|Dad made his choice, Em. Don't make this ugly.}",
     D("A small lawyer's office during a will reading in the rain: Emily on a folding chair looking at her brother, Kevin by the window in a new dark suit, turned away", ["emily", "kevin"], "lawyer_office", fx=["rain"]),
     D("Kevin by the rainy window, back half turned, cold, speaking over his shoulder", ["kevin"], "lawyer_office", fx=["rain"]) | {"talk": "kevin"},
     S("rain on office window grey day"))
beat("client", "The will before that one, written in 2019, split it all down the middle.",
     D("Two documents side by side on a table, one older and yellowed, a hand drawing a line down the middle of a sheet with a pencil", place="lawyer_office"))
beat("client", "Then she told me about the last three years. Every Wednesday she drove her father to the heart doctor in Bayview. Forty minutes each way. He made her stop for a lemon donut on the way home, every single time, and every single time he told her not to tell the doctor. Kevin came by when he needed something. Thanksgiving, if there was pie. Otherwise, when he needed to borrow the truck.",
     D("Memory: Emily driving an old car on a coastal road on a grey morning, her father Ray in the passenger seat laughing, holding a paper bag from a donut shop", ["emily", "ray"]),
     D("Memory: Ray and Emily in a small hospital waiting room, Ray making a face at a magazine, Emily smiling despite herself", ["emily", "ray"]),
     S("coastal road driving cloudy morning"),
     D("Memory: a family Thanksgiving table, Kevin arriving late at the door with his car keys in hand, Ray at the head of the table", ["kevin", "ray"]))
beat("client", "{emily|Kevin says Dad changed his mind,} Emily told me. {emily|He says I didn't visit enough.} She looked at her hands. {emily|I drove him to every doctor's appointment for three years.}",
     D("Emily in the diner booth looking down at her hands on the table, hurt and tired", ["emily"], "diner"),
     D("Memory: Emily helping her elderly father Ray out of a car in a hospital parking lot", ["emily", "ray"]),
     S("car driving rain windshield wipers"))
beat("client", "I asked her the only question that matters at the start. \"What do you want, Emily? The money?\"",
     D("Walt leaning forward in the booth, chip still between his fingers, asking a question", ["walt"], "diner"))
beat("client", "She thought about it. Most people don't.",
     D("Emily looking out the rain-streaked diner window, teal neon on her face, thinking", ["emily"], "diner", fx=["rain", "neon"]))
beat("client", "{emily|I want to know if my father really did this to me.}",
     D("Close-up of Emily looking straight at Walt, eyes wet but determined, speaking", ["emily"], "diner") | {"talk": "emily"})
beat("client", "That's a question I can answer.",
     D("Walt flipping the green casino chip into his palm and closing his hand, a faint confident smile", ["walt"], "diner"), pause=0.8)

beat("client", "People think reading a liar is some kind of magic. It isn't. It's paying attention for a living. A man with a good hand sits still. A man with a bad hand gets busy. He straightens his chips, checks his watch, touches his face. The body knows the truth before the mouth decides what to say. Thirty-one years, I watched hands. Hands are honest, even when people aren't.",
     D("Memory: a row of players' hands on a blackjack table seen from the dealer's side: one hand still, one fidgeting with chips, one touching a watch", place="blackjack_pit"),
     D("Close-up of Walt's eyes in the shadow of the diner booth, watching, teal neon reflection", ["walt"], "diner", fx=["neon"]),
     S("hands stacking casino chips close up"))
# ---------------- CLUES ----------------
beat("clues", "First, I read the will. Not the words, the details. Signed Tuesday, March 4th of last year, 2:30 in the afternoon. Notarized by a man named Dale Pruitt, in an office in Millbrook.",
     D("Walt's index finger stopping on the date line of a typed will under a diner lamp, text blurred", ["walt"], "diner"),
     D("Close-up of a round notary seal embossed on paper next to a signature, unreadable text"),
     S("highway night driving lights"))
beat("clues", "Millbrook is forty minutes from the Silver Anchor. And Tuesday at 2:30 was the one hour of the week you could set your watch by Ray Carver.",
     D("A stylized road map drawn in ink with two small towns connected by a winding coastal road, no readable labels"),
     S("clock ticking close up"))
beat("clues", "But a feeling is not proof. In my old job, you don't accuse a man of cheating because you have a feeling. You go to the tape.",
     D("Memory: a casino surveillance room with many monitors showing table games, glowing teal in the dark, no readable text", fx=["neon"]),
     S("security camera ceiling"))
beat("clues", "So that night I walked the boardwalk to the back of the Silver Anchor. Rico was waiting under the loading-dock light, the way he used to wait for me at the end of a double shift. Twenty years he ran security at the Anchor. Now he runs a small security company and drinks my coffee.",
     D("Walt walking alone along a wet boardwalk at night toward the back of a big casino, neon glow, light rain", ["walt"], "anchor_ext", fx=["rain", "neon"]),
     D("Rico leaning against a wall under a single loading-dock lamp behind the casino, arms folded, rain falling through the light", ["rico"], fx=["rain"]),
     S("boardwalk night lights rain"))
beat("clues", "{rico|You know I can't pull tapes for you anymore, Walt.} I know, I told him. I'm not asking for tapes. I'm asking what they keep. {rico|Video, a few months. Player ratings, years. Every card, every table, every minute.}",
     D("Rico talking to Walt under the loading-dock light, calm, rain behind them", ["rico", "walt"], fx=["rain"]) | {"talk": "rico"},
     D("Walt listening with a faint smile, hands in his coat pockets", ["walt"], fx=["rain"]))
beat("clues", "That was all I needed to hear. A man can lie to a lawyer, a notary and his own sister. He can't lie to a rating slip.",
     D("Close-up of Walt rolling the green chip across his knuckles in the rain, the casino neon behind him", ["walt"], "anchor_ext", fx=["rain", "neon"]))
beat("clues", "Second, I met Kevin.",
     D("Walt ringing the doorbell of Kevin's small house in the rain at dusk, porch light on", ["walt"], "kevin_house", fx=["rain"]))
beat("clues", "He invited me in like a man with nothing to hide. Nice watch. New one. He made coffee and talked about his father for ten minutes. How close they'd gotten at the end. How Dad worried Emily's husband would \"waste it all.\"",
     D("Kevin opening the front door with a broad welcoming smile", ["kevin"], "kevin_house"),
     D("Close-up of a shiny new gold wristwatch on Kevin's wrist as he pours coffee", ["kevin"]),
     D("Kevin talking expansively in his living room, Walt listening quietly on the sofa, framed family photos on the wall", ["kevin", "walt"]),
     S("coffee steam cup dark"))
beat("clues", "Then I asked him something simple. \"Where did your dad spend his Tuesday afternoons?\"",
     D("Walt asking a question, calm and still, holding a coffee mug, seen over Kevin's shoulder", ["walt", "kevin"]))
beat("clues", "{kevin|Home, mostly,} Kevin said. {kevin|He liked his shows.}",
     D("Kevin answering with a too-easy smile, glancing slightly away, speaking", ["kevin"], "kevin_house") | {"talk": "kevin"})
beat("clues", "And his right hand went up and tugged at his collar.",
     D("Close-up of Kevin's right hand tugging at the collar of his light-blue shirt", ["kevin"]))
beat("clues", "I'd seen that move before. A thousand times. On his father. Until Martha passed, eight years back, Ray's phone rang every Tuesday at half past two. Every Tuesday, he told her he was at the hardware store. And every Tuesday, his right hand went up and tugged at his collar. Twenty years at my table, and he never once knew he was doing it.",
     D("Memory: Ray at the blackjack table holding a flip phone to his ear, tugging his shirt collar with his right hand, sheepish grin", ["ray"], "blackjack_pit"),
     D("Split composition: Kevin on the left and Ray on the right making the same collar-tugging gesture", ["kevin", "ray"]),
     S("casino chips stack dark"))
beat("clues", "Tells run in families, the same as noses.",
     D("Walt in the diner booth with a dry little smile, rolling the chip across his knuckles", ["walt"], "diner", fx=["neon"]))
beat("clues", "Third, the notary.",
     D("A small strip mall at night, one office lit, a sign reading only NOTARY PUBLIC", fx=["rain", "neon"]))
beat("clues", "Dale Pruitt had a strip-mall office between a vape shop and a tax preparer. He showed me his logbook before I even asked. {dale|Everything's in order, Mr. Kessler. Everything's always in order here.} He said it twice. Honest men say things once. There it was: March 4th, 2:30, Raymond Carver, signature, driver's license number.",
     D("Dale behind his metal desk, nervously opening a thick logbook for Walt, talking too fast", ["dale", "walt"], "notary_office") | {"talk": "dale"},
     D("Close-up of a handwritten notary logbook page with columns of entries, handwriting illegible, one line highlighted by a lamp", place="notary_office"),
     S("old documents papers desk lamp"))
beat("clues", "Everything in order. Too much in order. The ink on that one line was darker than the lines around it. Like it was written on a different day, with a different pen.",
     D("Extreme close-up of a logbook line written in noticeably darker ink than the faded lines above and below it, illegible handwriting", place="notary_office"),
     S("fountain pen writing ink close up"))
beat("clues", "And on the wall behind Dale's desk was a photo of a high-school football team. Dale in the front row. Number 22. Next to him, number 17.",
     D("A framed old high-school football team photo on a wood-panel wall, young players in jerseys, two in the front row wearing numbers 22 and 17", place="notary_office"),
     D("Close-up of the team photo: a young chubby player with number 22 next to a young broad-shouldered player with number 17 who has Kevin's face", ["kevin", "dale"]))
beat("clues", "Kevin Carver.",
     D("Walt's face in shadow, eyes narrowing, a slow realization", ["walt"], "notary_office", fx=["neon"]), pause=0.9)

beat("clues", "Back at the Lucky Seven, Dot topped off my coffee without asking. She's been pouring for me for eleven years. She knew Ray too. Everybody on this side of Harbor Point knew Ray.",
     D("Dot pouring coffee into Walt's cup at the diner counter at night", ["dot", "walt"], "diner", fx=["neon"]),
     S("coffee pouring into cup slow motion"))
beat("clues", "{dot|He sat right there in February, Walt. Ordered the rhubarb pie and didn't eat it.} I asked if he'd said anything. {dot|Said Kevin came by again. Wanting money for some boat. Said, Dot, I gave that boy a down payment, a used car and a second chance. I'm all out of chances.}",
     D("Dot leaning on the counter, talking to Walt in a low voice, a coffee pot in her hand", ["dot"], "diner") | {"talk": "dot"},
     D("Memory: Ray alone at the diner counter in winter, an untouched slice of pie in front of him, tired", ["ray"], "diner"),
     D("A shiny new speedboat on a trailer in a driveway at night, a price tag hanging from it, no readable text", fx=["rain"]))
beat("clues", "She wiped a counter that didn't need wiping. {dot|A man who talks like that doesn't leave the boy everything, honey.} Dot was right. But Dot isn't evidence either.",
     D("Dot wiping the diner counter, looking at Walt over her cat-eye glasses", ["dot"], "diner"))
# ---------------- FALSE LEAD ----------------
beat("false", "Now, here's where it got messy.",
     S("storm clouds night"))
beat("false", "Emily's husband, Josh, had been pushing her hard to fight the will. Too hard, she said. And two nights after I took the case, Rico, who was keeping an eye on things for me, sent me a photo. Josh and Kevin. In a parking lot. Talking like old friends.",
     D("Josh arguing passionately with Emily in a small kitchen at night", ["josh", "emily"]),
     D("Rico sitting in a parked car at night, rain on the windshield, holding up a phone", ["rico"], fx=["rain"]),
     D("Night, a supermarket parking lot in light rain: Josh and Kevin standing by a car talking, seen from far away like a surveillance photo", ["josh", "kevin"], "parking_lot", fx=["rain"]),
     S("car headlights rain night"))
beat("false", "Emily went white when I showed her. If her own husband was in on something with Kevin...",
     D("Emily in the diner booth staring at a phone screen held by Walt, her face pale with shock", ["emily", "walt"], "diner"))
beat("false", "That night she went home and asked him. I wasn't there, but she told me later. Their kitchen, the dishwasher running, the kids asleep upstairs. {emily|Were you with Kevin the other night?} Josh didn't answer right away. And that, she said, was the longest second of her marriage.",
     D("A small family kitchen at night, Emily standing by the counter with her arms folded, Josh at the table looking up, a single warm lamp", ["emily", "josh"]),
     D("Close-up of Emily, hurt and afraid, waiting for an answer", ["emily"]) | {"talk": "emily"},
     S("kitchen night dishwasher light"))
beat("false", "So I sat Josh down at the Lucky Seven. Dot brought pie. Josh didn't touch it.",
     D("Dot setting a slice of cherry pie in front of Josh in the diner booth, Walt opposite", ["dot", "josh", "walt"], "diner"),
     D("Close-up of an untouched slice of pie and a fork on a diner table", place="diner"))
beat("false", "I asked him straight. He answered straight. No hands to the face. No collar. Eyes didn't slide away. His voice went up when he talked about Emily, not down. Liars get quiet. Josh got loud.",
     D("Josh speaking with open hands, looking Walt straight in the eye, emotional", ["josh"], "diner"),
     D("Walt watching closely, perfectly still, studying Josh", ["walt"], "diner"),
     D("Dot behind the diner counter pausing with a coffee pot, glancing at the booth", ["dot"], "diner"))
beat("false", "{josh|I went to beg him,} Josh said. {josh|I told Kevin he could have the house, just give Emily something so she'd stop crying at night. He laughed at me.}",
     D("Close-up of Josh with wet eyes, jaw clenched, speaking", ["josh"], "diner") | {"talk": "josh"},
     D("Memory: Kevin laughing in Josh's face in the rainy parking lot", ["kevin", "josh"], "parking_lot", fx=["rain"]))
beat("false", "Josh wasn't the problem. Josh was just a man who loved his wife and didn't know what to do about it.",
     D("Josh and Emily embracing on their small porch at night under a porch light", ["josh", "emily"], fx=["rain"]))
beat("false", "Which brought me back to Kevin. But before I tell you how it ended, do an old man a favor. If you've ever had a Kevin in your family, hit like, and subscribe with the bell on if you haven't yet. And tell me in the comments: did you see it coming?",
     D("Kevin alone in his living room at night, admiring his new gold watch, smug", ["kevin"]), pause=0.8)

# ---------------- REVEAL ----------------
beat("reveal", "Here's something most people don't know about casinos. When you sit down at a blackjack table and hand over your player's club card, the supervisor in the pit enters your session into the system. Card number. Table. Time in. Time out. Average bet.",
     D("The Silver Anchor casino at night, neon reflected in wet pavement", place="anchor_ext", fx=["rain", "neon"]),
     D("Close-up of a plain player's club card with no logo resting on green blackjack felt next to stacks of chips", place="blackjack_pit"),
     D("Memory: Walt as a pit boss typing on a terminal at a podium in the pit, screen glowing teal, text unreadable", ["walt"], fx=["neon"]),
     S("computer keyboard typing dark"))
beat("reveal", "It's how the casino decides who gets a free buffet. It's also a record, down to the minute, of where you were.",
     D("A lavish casino buffet table under warm lights, no people", ),
     S("clock second hand close up"))
beat("reveal", "For twenty years, my pit entered Ray Carver's Tuesdays. Half the time, I typed them in myself.",
     D("Memory: Walt in his pit boss suit nodding to Ray Carver who is taking a seat at a blackjack table", ["walt", "ray"], "blackjack_pit"))
beat("reveal", "I can't just walk in and ask for those records. I don't work there anymore. But Emily's lawyer can. One subpoena later, a printout arrived from the Silver Anchor.",
     D("Walt standing outside the casino entrance at night in the rain, hands in his coat pockets, not going in", ["walt"], "anchor_ext", fx=["rain", "neon"]),
     D("A lawyer's hands, face out of frame, signing a legal form under a green banker's lamp", place="lawyer_office"),
     S("printer printing paper"))
beat("reveal", "Tuesday, March 4th. Raymond Carver. Blackjack, pit two, table six. In at 1:04 PM. Out at 5:41.",
     {"kind": "card", "lines": ["CARVER, RAYMOND", "BLACKJACK  PIT 2  TABLE 6", "IN 1:04 PM  OUT 5:41 PM", "TUESDAY, MARCH 4"]},
     D("Close-up of a printout sheet with one line highlighted in yellow marker, text blurred", place="lawyer_office"))
beat("reveal", "At 2:30 that afternoon, when Ray was supposedly signing his life away in Millbrook, he was forty minutes away, sitting on a hard sixteen against a dealer's ten and complaining about the air conditioning. And the eye in the sky, the cameras over every table, had him too.",
     D("Memory: Ray at the blackjack table frowning at his cards, a ten and a six, fanning himself with his flat cap, grumbling", ["ray"], "blackjack_pit"),
     D("Close-up of blackjack cards on green felt: a ten and a six in front of the player, the dealer showing a ten", place="blackjack_pit"),
     D("A black ceiling camera dome above blackjack tables, a faint teal glow", place="blackjack_pit", fx=["neon"]),
     S("air conditioner vent"))
beat("reveal", "We met in the lawyer's office. Kevin brought Dale.",
     D("Lawyer's office: Kevin and Dale sitting on one side of the conference table, Emily and Walt on the other, tense", ["kevin", "dale", "emily", "walt"], "lawyer_office", fx=["rain"]))
beat("reveal", "The lawyer read the printout out loud. Then he slid it across the table.",
     D("A hand sliding a printout across a dark wood table toward Kevin", ["kevin"], "lawyer_office"))
beat("reveal", "Kevin laughed. Said the casino's computer must be wrong. Said his dad must have left his card with a friend.",
     D("Kevin laughing dismissively, leaning back in his chair", ["kevin"], "lawyer_office"),
     D("Dale beside him sweating, staring at the table", ["dale"], "lawyer_office"))
beat("reveal", "And he tugged his collar.",
     D("Close-up of Kevin's hand tugging at his shirt collar", ["kevin"], "lawyer_office"))
beat("reveal", "I leaned across the table. \"Kevin,\" I said, \"I watched your father lie to your mother about the hardware store for twenty years. He was a lot better at it than you.\"",
     D("Walt leaning across the conference table toward Kevin, calm, eyes locked", ["walt", "kevin"], "lawyer_office"),
     D("Walt placing a green casino chip on the table in front of Kevin", ["walt"], "lawyer_office"))
beat("reveal", "Everybody has a tell.",
     D("Dramatic close-up of Walt's face half in amber light, half in teal shadow", ["walt"], "lawyer_office", fx=["neon"]), pause=1.0)
beat("reveal", "Dale broke first. Notaries can lose their commission for stamping a signature they didn't watch someone sign, and Dale knew it. He said Kevin brought him the paper already signed. Said it was just a favor between old teammates. Said he never thought anyone would check.",
     D("Dale taking off his glasses and rubbing his eyes, defeated", ["dale"], "lawyer_office"),
     D("Close-up of a notary stamp and ink pad on a desk", place="notary_office"),
     D("Kevin turning to stare at Dale in shock and anger", ["kevin", "dale"], "lawyer_office"))

# ---------------- JUSTICE ----------------
beat("justice", "The judge threw out the new will. The 2019 will stood. Half to Emily, half to Kevin.",
     D("Courthouse steps under a grey sky with sun breaking through the clouds", place="courthouse"),
     S("gavel judge wood"))
beat("justice", "Emily could have pushed for more. Her lawyer told her she had a case. She said no.",
     D("Emily on the courthouse steps shaking her head gently, sunlight on her face", ["emily"], "courthouse"))
beat("justice", "{emily|Dad wanted us to split it,} she said. {emily|So we split it.}",
     D("Emily and Josh walking down the courthouse steps together, calm and relieved", ["emily", "josh"], "courthouse"))
beat("justice", "Kevin kept his half. But he had to sit in that courtroom while a stranger read out loud exactly what he'd done to his own sister. For a man like Kevin, that cost more than the house ever would. And the district attorney started asking Dale Pruitt a lot of questions about his logbook.",
     D("Kevin sitting alone on a courtroom bench, head lowered, everyone else blurred", ["kevin"]),
     D("Courtroom interior seen from the back benches, wooden railings, tall windows, no faces visible"),
     D("Dale sitting nervously across a desk from an official whose face is out of frame, the logbook on the desk", ["dale"]))
beat("justice", "Outside, on the courthouse steps, Kevin stopped next to his sister. For a second I thought he'd apologize. Instead he looked at the sky. {kevin|He'd have laughed at all this, you know.} {emily|No,} Emily said. {emily|He'd have been ashamed. Of both of us, for letting it get this far.}",
     D("Kevin and Emily standing a step apart on the courthouse steps, not looking at each other", ["kevin", "emily"], "courthouse"),
     D("Emily turning to her brother, quiet and firm, speaking", ["emily"], "courthouse") | {"talk": "emily"})
beat("justice", "Then she did something I didn't expect. She took a set of keys out of her purse and put them in her brother's hand. {emily|Dad's truck. You always wanted it. Take my half too. I've got his jacket.}",
     D("Close-up of Emily placing an old truck key on a worn leather keychain into Kevin's open palm", ["emily", "kevin"], "courthouse"),
     S("old pickup truck parked sunset"))
beat("justice", "Kevin stood there holding those keys a long time after she walked away. I've seen men hold a losing hand like that. Trying to work out how they ever thought it was a winner.",
     D("Kevin alone on the courthouse steps holding the keys, the sun coming out behind him, his shadow long", ["kevin"], "courthouse"))
beat("justice", "A week later, Emily came back to the Lucky Seven. She'd found something in her father's old jacket. A five-dollar Silver Anchor chip from 1996. The first chip Ray ever won at my table.",
     D("Emily sliding into the diner booth across from Walt in daylight, a small smile", ["emily", "walt"], "diner"),
     D("Close-up of a faded red five-dollar casino chip with an anchor emblem on a diner table", place="diner"))
beat("justice", "He used to flip it and tell me, {ray|This one goes to whichever of my kids never asked me for a dime.}",
     D("Memory: Ray flipping a red chip into the air at the blackjack table, winking", ["ray"], "blackjack_pit"))
beat("justice", "It was in the pocket of the jacket he left to Emily.",
     D("Emily holding an old brown corduroy jacket, finding the chip in the pocket", ["emily"]))
beat("justice", "She'd taken it from the house on Bay Street the day after the funeral. Quiet rooms. Ray's reading glasses still on the windowsill. His jacket on the hook by the door, where it had hung for thirty years. It was the only thing she took.",
     D("A quiet, modest family living room in soft afternoon light, an empty armchair, a pair of reading glasses on the windowsill", ),
     D("An old brown corduroy jacket hanging on a hook by a front door, sunlight on it", ),
     D("Emily standing in the empty hallway, reaching for her father's jacket", ["emily"]))
beat("justice", "Ray knew. Ray always knew.",
     D("Walt looking at the chip in Emily's palm, a quiet warm smile, amber light", ["walt", "emily"], "diner"),
     S("sunrise ocean calm"), pause=1.2)

beat("justice", "That night I did something I don't do often enough. I called Annie. My daughter. Thirty years old, two states away, and still the best thing I ever did. She calls me every Sunday. I never call first. She picked up on the second ring and asked what was wrong. Nothing, I told her. Just your dad. She was quiet a second. Then she laughed and said it was the strangest thing I'd ever said to her. We talked for an hour.",
     D("Walt alone in his small apartment above a laundromat at night, sitting on the edge of the bed, an old phone to his ear, the neon of the street through the blinds", ["walt"], fx=["neon"]),
     D("Close-up of an old cell phone on a nightstand next to a green casino chip, screen glowing: calling", fx=["neon"]),
     S("night window blinds city light"))
beat("justice", "People ask me why I still do this. Retired men are supposed to fish. But thirty-one years on a casino floor teach you that most people aren't crooks. They're just scared. And somewhere along the way, somebody decided the scared ones should lose to the liars. I never liked those odds. If you want to be here when the next one sits down in my booth, subscribe and ring the bell. And if this story stayed with you, leave a like. It tells me to keep the coffee on.",
     D("Walt alone in his diner booth at dawn, the first daylight on the wet street outside, chip resting on the table", ["walt"], "diner"),
     S("empty street dawn after rain"))
# ---------------- TEASER ----------------
beat("teaser", "A few nights later, the bell over the door rang before my coffee got cold.",
     D("Close-up of a small brass bell above a diner door, swinging", place="diner", fx=["neon"]))
beat("teaser", "A man in a good coat. Wedding ring he kept twisting.",
     D("Silhouette of a man in an expensive long coat standing in the diner doorway at night, rain behind him, face in shadow", place="diner", fx=["rain", "neon"]),
     D("Close-up of a man's hands twisting a gold wedding ring", ))
beat("teaser", "{stranger|Mr. Kessler,} he said. {stranger|Every Friday, my wife goes to the Silver Anchor. And every Friday she loses exactly five hundred dollars.}",
     D("Silhouette of the stranger standing by Walt's booth, his face in shadow under the brim of the light, only his mouth lit, speaking", place="diner") | {"talk": "stranger"},
     D("Walt looking up from his coffee toward the door, intrigued", ["walt"], "diner"),
     D("The Silver Anchor casino at night in the rain", place="anchor_ext", fx=["rain", "neon"]))
beat("teaser", "Not four ninety. Not five ten. Exactly five hundred.",
     D("Five neat stacks of casino chips on green felt, perfectly even, amber light", place="blackjack_pit"))
beat("teaser", "Nobody loses exactly.",
     D("Walt rolling the green chip across his knuckles, eyes narrowed, teal neon on his face", ["walt"], "diner", fx=["neon", "rain"]), pause=0.6)
B.append({"part": "teaser", "text": "", "shots": [T("NEXT CASE: SHE LOST EXACTLY $500 EVERY FRIDAY")], "pause_after": 0, "silent": 4.0})

# Atmosphere stock (no faces, no readable signs/brands) used to replace reused frames until stock is ~1/3 of the time.
AMBIENT = {
 "hook": ["neon sign rain night bokeh", "rain drops glass night city lights"],
 "client": ["boardwalk night ocean lights", "diner counter coffee night", "rain street lamp night", "waves pier night", "city lights blur car window rain", "old photographs on table"],
 "clues": ["suburban street rain night", "windshield wipers rain night driving", "strip mall night parking", "desk lamp papers night", "rain gutter puddle night", "office fluorescent light flicker"],
 "false": ["parking lot night rain", "phone screen dark room", "cherry pie slice", "rain window reflection", "night traffic lights rain"],
 "reveal": ["roulette wheel spinning closeup", "casino chips falling slow motion", "paper documents stack", "rain on window night", "ocean night moon"],
 "justice": ["sunlight through clouds", "morning city street sun", "coffee cup morning light window", "seagulls ocean sunrise"],
 "teaser": ["neon light flicker night", "rain night street lamp"]
}

if __name__ == "__main__":
    print(json.dumps({"episode": "001-the-will", "ambient": AMBIENT, "beats": B}, indent=1, ensure_ascii=False))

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
     D("Memory scene: Ray Carver sits at a green-felt poker table in a casino poker room, cards in hand, grinning, a wall clock behind him showing 2:30, warm amber haze", ["ray"], "poker_room"),
     S("playing cards shuffle dark table"), pause=0.8)
B.append({"part": "hook", "text": "", "shots": [T("THE PIT BOSS MYSTERIES")], "pause_after": 0, "silent": 3.5})

# ---------------- CLIENT ----------------
beat("client", "My name is Walt Kessler. For thirty-one years I was a pit boss at the Silver Anchor, the biggest casino in Harbor Point. You stand on a casino floor that long, you learn one thing. Cards don't lie. People do. And everybody, sooner or later, shows you how.",
     D("Establishing shot of the Silver Anchor casino on the boardwalk at night in light rain", place="anchor_ext", fx=["rain", "neon"]),
     D("Younger-looking memory of Walt in a dark suit standing watch over a busy casino table-games pit, arms folded, observing players, amber chandeliers", ["walt"]),
     S("ocean waves night"),
     D("Close-up of Walt's calm grey eyes in the diner booth, half of his face lit by teal neon", ["walt"], "diner", fx=["neon"]),
     S("neon lights reflection wet street night"))
beat("client", "I retired two years ago. Now people find me here, at the Lucky Seven, third booth from the door. They bring me the kind of trouble the police call \"a family matter.\"",
     D("The Lucky Seven diner exterior at night in the rain", place="diner_ext", fx=["rain", "neon"]),
     D("Walt sitting in the third booth from the door of the diner, coffee in front of him, looking toward the door", ["walt"], "diner", fx=["rain"]),
     S("coffee pour cup diner"))
beat("client", "Emily Carver came in on a Thursday. She didn't order. She just put the folder on the table and said, \"You knew my father.\"",
     D("Emily, rain drops on her trench coat, standing in the diner doorway holding a manila folder against her chest", ["emily"], "diner", fx=["rain"]),
     D("Emily sitting across from Walt in the diner booth, putting a manila folder on the table, serious face", ["emily", "walt"], "diner"))
beat("client", "I did. Ray Carver. Retired machinist. Bad knees, good jokes. Played seven-card stud every Tuesday from one to six, and tipped the dealers like a gentleman even when he lost.",
     D("Memory scene: Ray Carver laughing at a poker table, telling a joke to other players seen from behind", ["ray"], "poker_room"),
     D("Memory scene: Ray Carver sliding a tip chip toward a dealer whose face is out of frame, gentlemanly smile", ["ray"], "poker_room"),
     S("poker cards table close up"))
beat("client", "Ray died in March. Two weeks after the funeral, Emily's older brother Kevin walked into the family lawyer's office with a will nobody had ever seen. Dated last spring. Signed, stamped, witnessed. It left everything to Kevin. The house on Bay Street. The savings. Even Ray's old truck.",
     S("rain cemetery umbrella"),
     D("Kevin walking confidently into a lawyer's office holding a document, gold watch on his wrist", ["kevin"], "lawyer_office"),
     D("Close-up of a will on a dark wood table with a notary stamp and signatures, text unreadable", place="lawyer_office"),
     D("A modest family house on a quiet street at dusk", fx=["rain"]),
     D("An old faded pickup truck parked in a driveway at night under a street lamp", fx=["rain"]))
beat("client", "The will before that one, written in 2019, split it all down the middle.",
     D("Two documents side by side on a table, one older and yellowed, a hand drawing a line down the middle of a sheet with a pencil", place="lawyer_office"))
beat("client", "\"Kevin says Dad changed his mind,\" Emily told me. \"He says I didn't visit enough.\" She looked at her hands. \"I drove him to every doctor's appointment for three years.\"",
     D("Emily in the diner booth looking down at her hands on the table, hurt and tired", ["emily"], "diner"),
     D("Memory: Emily helping her elderly father Ray out of a car in a hospital parking lot", ["emily", "ray"]),
     S("car driving rain windshield wipers"))
beat("client", "I asked her the only question that matters at the start. \"What do you want, Emily? The money?\"",
     D("Walt leaning forward in the booth, chip still between his fingers, asking a question", ["walt"], "diner"))
beat("client", "She thought about it. Most people don't.",
     D("Emily looking out the rain-streaked diner window, teal neon on her face, thinking", ["emily"], "diner", fx=["rain", "neon"]))
beat("client", "\"I want to know if my father really did this to me.\"",
     D("Close-up of Emily looking straight at Walt, eyes wet but determined", ["emily"], "diner"))
beat("client", "That's a question I can answer.",
     D("Walt flipping the green casino chip into his palm and closing his hand, a faint confident smile", ["walt"], "diner"), pause=0.8)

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
beat("clues", "Second, I met Kevin.",
     D("Walt ringing the doorbell of Kevin's small house in the rain at dusk, porch light on", ["walt"], "kevin_house", fx=["rain"]))
beat("clues", "He invited me in like a man with nothing to hide. Nice watch. New one. He made coffee and talked about his father for ten minutes. How close they'd gotten at the end. How Dad worried Emily's husband would \"waste it all.\"",
     D("Kevin opening the front door with a broad welcoming smile", ["kevin"], "kevin_house"),
     D("Close-up of a shiny new gold wristwatch on Kevin's wrist as he pours coffee", ["kevin"]),
     D("Kevin talking expansively in his living room, Walt listening quietly on the sofa, framed family photos on the wall", ["kevin", "walt"]),
     S("coffee steam cup dark"))
beat("clues", "Then I asked him something simple. \"Where did your dad spend his Tuesday afternoons?\"",
     D("Walt asking a question, calm and still, holding a coffee mug, seen over Kevin's shoulder", ["walt", "kevin"]))
beat("clues", "\"Home, mostly,\" Kevin said. \"He liked his shows.\"",
     D("Kevin answering with a too-easy smile, glancing slightly away", ["kevin"]))
beat("clues", "And his right hand went up and tugged at his collar.",
     D("Close-up of Kevin's right hand tugging at the collar of his light-blue shirt", ["kevin"]))
beat("clues", "I'd seen that move before. Five thousand times. On his father. Ray Carver tugged his collar every time he bluffed. Thirty years at my table, and he never once knew he was doing it.",
     D("Memory: Ray at the poker table tugging his shirt collar while pushing chips forward in a bluff", ["ray"], "poker_room"),
     D("Split composition: Kevin on the left and Ray on the right making the same collar-tugging gesture", ["kevin", "ray"]),
     S("poker chips stack dark"))
beat("clues", "Tells run in families, the same as noses.",
     D("Walt in the diner booth with a dry little smile, rolling the chip across his knuckles", ["walt"], "diner", fx=["neon"]))
beat("clues", "Third, the notary.",
     D("A small strip mall at night, one office lit, a sign reading only NOTARY PUBLIC", fx=["rain", "neon"]))
beat("clues", "Dale Pruitt had a strip-mall office between a vape shop and a tax preparer. He showed me his logbook. There it was: March 4th, 2:30, Raymond Carver, signature, driver's license number.",
     D("Dale behind his metal desk, nervously opening a thick logbook for Walt", ["dale", "walt"], "notary_office"),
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

# ---------------- FALSE LEAD ----------------
beat("false", "Now, here's where it got messy.",
     S("storm clouds night"))
beat("false", "Emily's husband, Josh, had been pushing her hard to fight the will. Too hard, she said. And two nights after I took the case, Rico, he ran security at the Anchor for twenty years, now he helps me out, sent me a photo. Josh and Kevin. In a parking lot. Talking like old friends.",
     D("Josh arguing passionately with Emily in a small kitchen at night", ["josh", "emily"]),
     D("Rico sitting in a parked car at night, rain on the windshield, holding up a phone", ["rico"], fx=["rain"]),
     D("Night, a supermarket parking lot in light rain: Josh and Kevin standing by a car talking, seen from far away like a surveillance photo", ["josh", "kevin"], "parking_lot", fx=["rain"]),
     S("car headlights rain night"))
beat("false", "Emily went white when I showed her. If her own husband was in on something with Kevin...",
     D("Emily in the diner booth staring at a phone screen held by Walt, her face pale with shock", ["emily", "walt"], "diner"))
beat("false", "So I sat Josh down at the Lucky Seven. Dot brought pie. Josh didn't touch it.",
     D("Dot setting a slice of cherry pie in front of Josh in the diner booth, Walt opposite", ["dot", "josh", "walt"], "diner"),
     D("Close-up of an untouched slice of pie and a fork on a diner table", place="diner"))
beat("false", "I asked him straight. He answered straight. No hands to the face. No collar. Eyes didn't slide away. His voice went up when he talked about Emily, not down. Liars get quiet. Josh got loud.",
     D("Josh speaking with open hands, looking Walt straight in the eye, emotional", ["josh"], "diner"),
     D("Walt watching closely, perfectly still, studying Josh", ["walt"], "diner"),
     D("Dot behind the diner counter pausing with a coffee pot, glancing at the booth", ["dot"], "diner"))
beat("false", "\"I went to beg him,\" Josh said. \"I told Kevin he could have the house, just give Emily something so she'd stop crying at night. He laughed at me.\"",
     D("Close-up of Josh with wet eyes, jaw clenched", ["josh"], "diner"),
     D("Memory: Kevin laughing in Josh's face in the rainy parking lot", ["kevin", "josh"], "parking_lot", fx=["rain"]))
beat("false", "Josh wasn't the problem. Josh was just a man who loved his wife and didn't know what to do about it.",
     D("Josh and Emily embracing on their small porch at night under a porch light", ["josh", "emily"], fx=["rain"]))
beat("false", "Which brought me back to Kevin.",
     D("Kevin alone in his living room at night, admiring his new gold watch, smug", ["kevin"]), pause=0.8)

# ---------------- REVEAL ----------------
beat("reveal", "Here's something most people don't know about casinos. When you play at a table with your player's club card, the pit boss enters your session into the system. Card number. Table. Time in. Time out. Average bet.",
     D("The Silver Anchor casino at night, neon reflected in wet pavement", place="anchor_ext", fx=["rain", "neon"]),
     D("Close-up of a plain player's club card with no logo resting on green felt next to stacks of chips", place="poker_room"),
     D("Memory: Walt as a pit boss typing on a terminal at a podium in the pit, screen glowing teal, text unreadable", ["walt"], fx=["neon"]),
     S("computer keyboard typing dark"))
beat("reveal", "It's how the casino decides who gets a free buffet. It's also a record, down to the minute, of where you were.",
     D("A lavish casino buffet table under warm lights, no people", ),
     S("clock second hand close up"))
beat("reveal", "For twenty years, I was the one entering Ray Carver's Tuesdays.",
     D("Memory: Walt in his pit boss suit nodding to Ray Carver who is taking a seat at a poker table", ["walt", "ray"], "poker_room"))
beat("reveal", "I can't just walk in and ask for those records. I don't work there anymore. But Emily's lawyer can. One subpoena later, a printout arrived from the Silver Anchor.",
     D("Walt standing outside the casino entrance at night in the rain, hands in his coat pockets, not going in", ["walt"], "anchor_ext", fx=["rain", "neon"]),
     D("A lawyer's hands, face out of frame, signing a legal form under a green banker's lamp", place="lawyer_office"),
     S("printer printing paper"))
beat("reveal", "Tuesday, March 4th. Raymond Carver. Poker room, table six. In at 1:04 PM. Out at 5:41.",
     {"kind": "card", "lines": ["CARVER, RAYMOND", "POKER ROOM  TABLE 6", "IN 1:04 PM  OUT 5:41 PM", "TUESDAY, MARCH 4"]},
     D("Close-up of a printout sheet with one line highlighted in yellow marker, text blurred", place="lawyer_office"))
beat("reveal", "At 2:30 that afternoon, when Ray was supposedly signing his life away in Millbrook, he was forty minutes away, holding a pair of jacks and complaining about the air conditioning. The cameras in the poker room had him too.",
     D("Memory: Ray at the poker table looking at two jacks in his hand, fanning himself with his flat cap, grumbling", ["ray"], "poker_room"),
     D("Close-up of two jack playing cards in an old man's hand on green felt", place="poker_room"),
     D("A black ceiling camera dome above poker tables, a faint teal glow", place="poker_room", fx=["neon"]),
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
beat("reveal", "I leaned across the table. \"Kevin,\" I said, \"I watched your father bluff for twenty years. He was a lot better at it than you.\"",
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
beat("justice", "\"Dad wanted us to split it,\" she said. \"So we split it.\"",
     D("Emily and Josh walking down the courthouse steps together, calm and relieved", ["emily", "josh"], "courthouse"))
beat("justice", "Kevin kept his half. But he had to sit in that courtroom while a stranger read out loud exactly what he'd done to his own sister. For a man like Kevin, that cost more than the house ever would. And the district attorney started asking Dale Pruitt a lot of questions about his logbook.",
     D("Kevin sitting alone on a courtroom bench, head lowered, everyone else blurred", ["kevin"]),
     D("Courtroom interior seen from the back benches, wooden railings, tall windows, no faces visible"),
     D("Dale sitting nervously across a desk from an official whose face is out of frame, the logbook on the desk", ["dale"]))
beat("justice", "A week later, Emily came back to the Lucky Seven. She'd found something in her father's old jacket. A five-dollar Silver Anchor chip from 1989. The first chip Ray ever won at my table.",
     D("Emily sliding into the diner booth across from Walt in daylight, a small smile", ["emily", "walt"], "diner"),
     D("Close-up of a faded red five-dollar casino chip with an anchor emblem on a diner table", place="diner"))
beat("justice", "He used to flip it and tell me, \"This one goes to whichever of my kids never asked me for a dime.\"",
     D("Memory: Ray flipping a red chip into the air at the poker table, winking", ["ray"], "poker_room"))
beat("justice", "It was in the pocket of the jacket he left to Emily.",
     D("Emily holding an old brown corduroy jacket, finding the chip in the pocket", ["emily"]))
beat("justice", "Ray knew. Ray always knew.",
     D("Walt looking at the chip in Emily's palm, a quiet warm smile, amber light", ["walt", "emily"], "diner"),
     S("sunrise ocean calm"), pause=1.2)

# ---------------- TEASER ----------------
beat("teaser", "The bell over the door rang again before Emily's coffee got cold.",
     D("Close-up of a small brass bell above a diner door, swinging", place="diner", fx=["neon"]))
beat("teaser", "A man in a good coat. Wedding ring he kept twisting.",
     D("Silhouette of a man in an expensive long coat standing in the diner doorway at night, rain behind him, face in shadow", place="diner", fx=["rain", "neon"]),
     D("Close-up of a man's hands twisting a gold wedding ring", ))
beat("teaser", "\"Mr. Kessler,\" he said. \"Every Friday, my wife goes to the Silver Anchor. And every Friday she loses exactly five hundred dollars.\"",
     D("Walt looking up from his coffee toward the door, intrigued", ["walt"], "diner"),
     D("The Silver Anchor casino at night in the rain", place="anchor_ext", fx=["rain", "neon"]))
beat("teaser", "Not four ninety. Not five ten. Exactly five hundred.",
     D("Five neat stacks of casino chips on green felt, perfectly even, amber light", place="poker_room"))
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

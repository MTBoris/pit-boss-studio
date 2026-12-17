"""Source of storyboard.json for 001-the-will-photo (photoreal film, LOOK=photo). Edit here, then:
python storyboard_src.py > storyboard.json

Rules (Boris 2026-12-17): live-looking people, bright and varied places, no casino, no constant rain;
EVERY shot shows exactly what its sentence says. So beats are short (one or two sentences) and carry their own shots.
Narrator: Emily (voice emily_n). {who|...} = a character's own line.
P(prompt, cast, place) = photoreal frame (Gemini, cast passports + place as references). No filler stock.
"""
import json


def P(prompt, cast=(), place=None, move=None, sound=None, talk=None):
    s = {"kind": "draw", "prompt": prompt, "cast": list(cast)}
    if place: s["place"] = place
    if move: s["move"] = move
    if sound: s["sound"] = sound
    if talk: s["talk"] = talk
    return s


B = []


def beat(part, text, *shots, pause=0.45):
    B.append({"part": part, "text": text, "shots": list(shots), "pause_after": pause})


# ---------------- HOOK ----------------
beat("hook", "The will said my father signed it on a Wednesday afternoon, at two-thirty, in a notary's office in Millbrook.",
     P("Close-up: a woman's hands holding a typed last will on a bright kitchen table, the date line in focus, the words soft and unreadable, morning sunlight", ["emily"], "emily_kitchen"))
beat("hook", "I knew it was a lie the second I read it.",
     P("Emily sitting at her kitchen table in morning light, reading a document, her face going very still", ["emily"], "emily_kitchen", move="in"))
beat("hook", "Because every Wednesday at two-thirty, for three years, my father was in the passenger seat of my car.",
     P("Flashback on a sunny day: Emily driving an old silver sedan on a coastal road, her father Ray in the passenger seat laughing, seen through the windshield", ["emily", "ray"], "coastal_road",
       sound="car interior, soft road noise"), pause=0.8)
B.append({"part": "hook", "text": "", "shots": [{"kind": "intro", "studio": "RAINKEEP FILMS", "series": "A FAMILY DRAMA", "text": "THE WILL", "bg": "bay_street_house"}],
          "pause_after": 0, "silent": 6.0})

# ---------------- FAMILY ----------------
beat("family", "My name is Emily Carver. This is the story of how my brother tried to take everything our father left, and how one lemon donut brought it all down.",
     P("Emily standing on her front porch on a bright autumn day, looking into the camera as if about to tell a story, a faint sad smile", ["emily"], "emily_house"),
     P("Close-up of a single lemon-glazed donut in a small paper bag on a car dashboard, sunlight", place="bakery"))
beat("family", "If you like stories where the truth finally catches up, hit subscribe and turn on the bell, so you don't miss the next one.",
     P("Emily on the porch swing, relaxed, sunlight through orange autumn leaves", ["emily"], "emily_house", sound="birds, light breeze"))
beat("family", "My dad, Ray Carver, was a machinist for forty years. Bad knees. Good jokes.",
     P("Flashback: Ray at about 55 years old in a small machine shop, wiping his hands on a rag and grinning at a coworker out of frame, warm light", ["ray"]),
     P("Ray at 74 laughing at his own joke at a family kitchen table, slapping his knee", ["ray"], "bay_street_living"))
beat("family", "The kind of man who fixed the neighbor's lawnmower and refused to take a dime for it.",
     P("Ray kneeling next to an old lawnmower on a sunny front lawn with a wrench, waving away a neighbor's money with a smile, the neighbor seen only from behind", ["ray"], "bay_street_house",
       sound="suburban street, birds"))
beat("family", "He died in March.",
     P("A small funeral in a green cemetery under spring trees, a few people in dark clothes, Emily holding a white flower, soft light", ["emily"], sound="quiet wind, birds"), pause=0.8)
beat("family", "Two weeks after the funeral, my older brother Kevin walked into the family lawyer's office with a will none of us had ever seen.",
     P("Kevin walking confidently into a bright lawyer's office holding a folder, a shiny gold watch on his wrist", ["kevin"], "lawyer_office"),
     P("The lawyer Tom Reyes looking up from his desk, surprised, as a folder is put in front of him", ["lawyer"], "lawyer_office"))
beat("family", "Signed. Stamped. Witnessed. It left everything to Kevin.",
     P("Close-up: the last page of a will on a wooden desk, a signature and a round embossed notary stamp, all text unreadable", place="lawyer_office"))
beat("family", "The house on Bay Street. The savings. Even Dad's old truck.",
     P("Ray's modest white house on Bay Street on a sunny afternoon", place="bay_street_house", move="in"),
     P("An old faded blue pickup truck parked in the driveway, sunlight on the hood", place="bay_street_house"))

# ---------------- THE READING ----------------
beat("reading", "I remember the reading. Folding chairs. The lawyer's voice. Kevin stood by the window in that new suit and never once looked at me.",
     P("Lawyer's office: Emily sitting on a folding chair looking at her brother, Kevin standing by the big window with his back half turned, the lawyer at the desk", ["emily", "kevin", "lawyer"], "lawyer_office"))
beat("reading", "{emily|Kevin. When did Dad sign this?}",
     P("Close-up of Emily on the chair, quiet, asking a question", ["emily"], "lawyer_office", talk="emily"))
beat("reading", "{kevin|Dad made his choice, Em. Don't make this ugly.}",
     P("Kevin by the window, not turning around, speaking over his shoulder, cold", ["kevin"], "lawyer_office", talk="kevin"))
beat("reading", "The will before that one, from 2019, split everything down the middle. Half to me. Half to Kevin.",
     P("Two documents side by side on a desk, an older one slightly yellowed, a hand drawing a pencil line down the middle of a blank sheet", place="lawyer_office"))

# ---------------- WEDNESDAYS ----------------
beat("wednesdays", "For three years, every Wednesday, I drove Dad to the heart doctor in Bayview. Forty minutes each way.",
     P("Flashback, sunny morning: Emily helping Ray into the passenger seat of her car in front of the Bay Street house", ["emily", "ray"], "bay_street_house"),
     P("The silver sedan driving along the coastal road, the ocean sparkling", place="coastal_road", sound="car passing, sea"))
beat("wednesdays", "And every Wednesday, on the way home, he made me stop for a lemon donut. Every single time, he said the same thing.",
     P("Flashback: Ray in a cozy bakery pointing at a tray of lemon-glazed donuts, Emily beside him rolling her eyes and smiling", ["ray", "emily"], "bakery"))
beat("wednesdays", "{ray|Don't tell the doctor.}",
     P("Ray in the passenger seat holding a paper bag, winking at the camera, sunlight", ["ray"], talk="ray"))
beat("wednesdays", "Kevin came by when he needed something. Thanksgiving, if there was pie. Otherwise, when he needed to borrow the truck.",
     P("Flashback: a warm Thanksgiving table at Ray's house, Kevin arriving late at the door with car keys in his hand, Ray at the head of the table", ["kevin", "ray"], "bay_street_living"),
     P("Kevin taking the truck keys from a hook by the door without looking at his father", ["kevin"], "bay_street_living"))
beat("wednesdays", "And now Kevin was telling everyone that Dad changed his mind. That I hadn't visited enough.",
     P("Emily alone at her kitchen table in the evening under a warm lamp, the will in front of her, hands over her mouth", ["emily"], "emily_kitchen"))

# ---------------- FIRST CLUE ----------------
beat("clue", "That night I took out Dad's kitchen calendar. The one he kept by the fridge.",
     P("Emily at her kitchen table opening an old paper wall calendar, every Wednesday circled in pen", ["emily"], "emily_kitchen"))
beat("clue", "The will was dated Wednesday, March 5th, last year. Two-thirty in the afternoon.",
     P("Close-up: a finger stopping on one circled Wednesday in a paper calendar, handwriting illegible", place="emily_kitchen"))
beat("clue", "Then I opened my phone and scrolled back.",
     P("Close-up: Emily scrolling through a photo gallery on her phone, thumbnails of family photos, no readable text", ["emily"], "emily_kitchen"))
beat("clue", "There he was. March 5th. The Bayview Heart Center waiting room. Making a face at a golf magazine.",
     P("Ray in a bright clinic waiting room making a silly face over a magazine, as if photographed on a phone", ["ray"], "clinic"))
beat("clue", "And one more, an hour later. Dad, in my passenger seat, with sugar on his chin.",
     P("Ray in a car passenger seat holding a lemon donut, powdered sugar on his chin, laughing, as if photographed on a phone", ["ray"]))
beat("clue", "But a photo on my phone is not proof. Kevin would say I changed the date. I needed something nobody could argue with.",
     P("Emily's face in warm lamplight, hope turning into doubt, she puts the phone down", ["emily"], "emily_kitchen", move="in"))

# ---------------- NOTARY ----------------
beat("notary", "So I went to Millbrook. To the notary on the will. A man named Dale Pruitt.",
     P("A small strip mall in bright daylight, Emily walking toward a small office door", ["emily"], "notary_office", sound="parking lot, distant traffic"))
beat("notary", "He showed me his logbook before I even asked.",
     P("Dale behind a metal desk quickly opening a thick logbook toward Emily, nervous", ["dale"], "notary_office"))
beat("notary", "{dale|Everything's in order, Ms. Carver. Everything's always in order here.}",
     P("Dale talking too fast, sweating a little, pushing up his glasses", ["dale"], "notary_office", talk="dale"))
beat("notary", "He said it twice. Honest people say things once.",
     P("Close-up of Emily, noticing, eyes narrowing slightly", ["emily"], "notary_office"))
beat("notary", "March 5th. Two-thirty. Raymond Carver. And the ink on that one line was darker than every line around it. Like it was written on a different day, with a different pen.",
     P("Extreme close-up: a handwritten logbook page, one line written in noticeably darker ink than the faded lines around it, handwriting illegible", place="notary_office"))
beat("notary", "And on the wall behind him, a high-school football photo. Dale in the front row. Number 22. Next to him, number 17.",
     P("A framed old high-school football team photo on a wood-panel wall, two front-row players wearing jersey numbers 22 and 17", place="notary_office"))
beat("notary", "My brother.",
     P("Close-up of the old team photo: teenage number 17 with a young Kevin's face", ["kevin"], "notary_office", move="in"), pause=0.8)

# ---------------- THE TELL ----------------
beat("tell", "The next day I went to see Kevin. He let me in like a man with nothing to hide. Made coffee. New watch.",
     P("Kevin opening his front door with a big welcoming smile", ["kevin"], "kevin_living"),
     P("Close-up: Kevin pouring coffee, a shiny new gold watch on his wrist", ["kevin"], "kevin_living"))
beat("tell", "He talked about how close he and Dad got at the end. How Dad worried my husband would waste the money.",
     P("Kevin on his big grey sofa talking easily, gesturing, Emily listening with a mug in her hands", ["kevin", "emily"], "kevin_living"))
beat("tell", "Then I asked him something simple. {emily|Where was Dad on Wednesday afternoons?}",
     P("Emily holding a coffee mug, calm, asking a question, seen over Kevin's shoulder", ["emily", "kevin"], "kevin_living", talk="emily"))
beat("tell", "{kevin|Home, mostly. He liked his shows.}",
     P("Kevin answering with an easy smile, his eyes sliding away", ["kevin"], "kevin_living", talk="kevin"))
beat("tell", "And his right hand went up and tugged at his collar.",
     P("Close-up: Kevin's right hand tugging at the collar of his light-blue shirt", ["kevin"], "kevin_living"))
beat("tell", "I'd seen that a thousand times. On our father. Every time Dad told Mom he was just at the hardware store, his hand went to his collar.",
     P("Flashback: Ray in a hallway on an old phone, tugging his shirt collar with his right hand, sheepish smile", ["ray"], "bay_street_living"))
beat("tell", "Kevin got Dad's nose. And Dad's tell.",
     P("Emily looking at Kevin, very still, understanding", ["emily"], "kevin_living", move="in"))

# ---------------- FALSE LEAD ----------------
beat("false", "Now here's where it got hard.",
     P("Emily walking into her bright kitchen; her husband Josh on the phone turns away from her", ["emily", "josh"], "emily_kitchen"))
beat("false", "My husband, Josh, had been pushing me to fight the will. Too hard, I thought. And then my friend Dot showed me a photo her nephew took in the grocery store parking lot.",
     P("Emily and her friend Dot at a cafe table by a window, Dot sliding a phone across to her", ["emily", "dot"], "cafe"))
beat("false", "Josh and Kevin. Together. Talking like old friends.",
     P("A daylight grocery store parking lot seen from far away, Josh and Kevin standing by a car talking", ["josh", "kevin"], sound="parking lot, distant cars"))
beat("false", "If my own husband was in on something with my brother...",
     P("Close-up of Emily at the cafe table going pale", ["emily"], "cafe", move="in"))
beat("false", "That night I asked him. The kids were asleep upstairs. {emily|Were you with Kevin the other night?}",
     P("Evening kitchen under a warm lamp, Emily standing with her arms folded, Josh at the table looking up", ["emily", "josh"], "emily_kitchen", talk="emily"))
beat("false", "He didn't answer right away. It was the longest second of my marriage.",
     P("Josh at the kitchen table, silent, looking at his hands", ["josh"], "emily_kitchen", move="in"))
beat("false", "{josh|I went to beg him. I told him he could have the house. Just give you something, so you'd stop crying at night. He laughed at me.}",
     P("Close-up of Josh with wet eyes, jaw tight, speaking", ["josh"], "emily_kitchen", talk="josh"))
beat("false", "Josh wasn't the problem. Josh was just a man who loved his wife and didn't know what to do.",
     P("Emily and Josh holding each other in the kitchen", ["emily", "josh"], "emily_kitchen"))
beat("false", "Which brought me back to Kevin. And before I tell you how it ended, do me a favor. If you've ever had a Kevin in your family, hit like, and subscribe with the bell on. And tell me in the comments: did you see it coming?",
     P("Kevin alone in his living room admiring his new gold watch, smug", ["kevin"], "kevin_living"),
     P("Emily on her porch looking into the camera, a small knowing smile", ["emily"], "emily_house"))

# ---------------- THE DOCTOR ----------------
beat("proof", "Here's what Kevin forgot. Heart doctors keep records. Down to the minute.",
     P("A bright cardiology clinic reception, a printer pushing out a sheet of paper", place="clinic"))
beat("proof", "My lawyer asked the Bayview Heart Center for Dad's records. And his doctor, Dr. Helen Marsh, said she would come and tell it herself.",
     P("Dr. Helen Marsh in her white coat at the clinic, nodding firmly while on the phone", ["doctor"], "clinic"))

# ---------------- THE MEETING ----------------
beat("meeting", "We met in the lawyer's office. Kevin brought Dale.",
     P("Lawyer's conference table in daylight: Kevin and Dale on one side, Emily and the lawyer on the other, Dr. Marsh sitting at the end", ["kevin", "dale", "emily", "lawyer", "doctor"], "lawyer_office"))
beat("meeting", "{doctor|Wednesday, March 5th. Raymond Carver checked in at one fifty-two. At two-fifteen I put him on a treadmill for a stress test. He complained the whole time that my room was cold. He left at three twenty-four.}",
     P("Dr. Marsh speaking calmly, a printed record in her hand", ["doctor"], "lawyer_office", talk="doctor"))
beat("meeting", "At two-thirty, when Dad was supposedly signing his life away in Millbrook, he was forty minutes away, with wires on his chest, complaining about the cold.",
     P("Flashback: Ray on a treadmill in a bright clinic room with heart monitor wires on his chest, grumbling, Dr. Marsh beside him smiling", ["ray", "doctor"], "clinic"))
beat("meeting", "Kevin laughed. Said the clinic's computer must be wrong. And he tugged his collar.",
     P("Kevin leaning back in his chair laughing it off, his right hand going to his shirt collar; Dale beside him sweating", ["kevin", "dale"], "lawyer_office"))
beat("meeting", "{emily|Kevin, Dad lied to Mom about the hardware store for twenty years. He was a lot better at it than you.}",
     P("Emily leaning forward across the table, calm, looking her brother in the eye", ["emily"], "lawyer_office", talk="emily"))
beat("meeting", "Dale broke first. A notary can lose his license for stamping a signature he didn't watch someone sign. He said Kevin brought the paper already signed. A favor between old teammates.",
     P("Dale taking off his glasses and rubbing his eyes, defeated", ["dale"], "lawyer_office"),
     P("Kevin turning to stare at Dale in shock and anger", ["kevin"], "lawyer_office"))

# ---------------- JUSTICE ----------------
beat("justice", "The judge threw out the new will. The 2019 will stood. Half to me. Half to Kevin.",
     P("A small-town courthouse on a sunny day", place="courthouse", move="up"))
beat("justice", "My lawyer said I could push for more. I said no. {emily|Dad wanted us to split it. So we split it.}",
     P("Emily and Josh walking down the courthouse steps together in the sun, relieved", ["emily", "josh"], "courthouse"))
beat("justice", "Kevin kept his half. But he had to sit in that courtroom while a stranger read out loud what he'd done to his own sister. And the district attorney started asking Dale Pruitt a lot of questions.",
     P("Kevin sitting alone on a courtroom bench, head down, everyone else blurred", ["kevin"]),
     P("Dale sitting nervously across a desk from an official whose face is out of frame", ["dale"]))
beat("justice", "Outside, Kevin stopped next to me. {kevin|He'd have laughed at all this, you know.}",
     P("On the courthouse steps Kevin stops next to Emily, looking at the sky, not at her", ["kevin", "emily"], "courthouse", talk="kevin"))
beat("justice", "{emily|No. He'd have been ashamed. Of both of us, for letting it get this far.}",
     P("Emily turning to her brother, quiet and firm", ["emily"], "courthouse", talk="emily"))
beat("justice", "Then I put Dad's truck keys in his hand. {emily|You always wanted it. Take my half too. I've got his jacket.}",
     P("Close-up: Emily putting an old truck key on a worn leather keychain into Kevin's open palm", ["emily", "kevin"], "courthouse"))
beat("justice", "I left him standing there. I think he held those keys a long time.",
     P("Kevin alone on the courthouse steps holding the keys, the sun behind him, a long shadow", ["kevin"], "courthouse"))

# ---------------- THE JACKET ----------------
beat("jacket", "The day after the funeral, I'd taken only one thing from Dad's house. His old brown jacket. It hung by that door for thirty years.",
     P("Ray's quiet living room in afternoon light: an empty armchair, reading glasses on the windowsill", place="bay_street_living"),
     P("An old brown corduroy jacket hanging on a hook by the front door, sunlight on it", place="bay_street_living"))
beat("jacket", "A week after court, I finally put it on. There was something in the pocket.",
     P("Emily at home putting on the big brown corduroy jacket, finding a folded paper napkin in the pocket", ["emily"], "emily_kitchen"))
beat("jacket", "A napkin from the donut shop in Bayview. In Dad's handwriting.",
     P("Close-up: a bakery paper napkin with a short handwritten note in shaky pen, illegible", place="emily_kitchen"))
beat("jacket", "{ray|For Em. The one who drove. Don't tell the doctor.}",
     P("Flashback: Ray in the car writing on a napkin with a pen, smiling to himself", ["ray"]))
beat("jacket", "Dad knew. Dad always knew.",
     P("Emily laughing and crying at the same time, holding the napkin to her chest", ["emily"], "emily_kitchen", move="in"), pause=0.9)
beat("jacket", "People ask me why I fought so hard for a house I didn't even want. It was never about the house. It was about who gets to tell the story of your father. If this story stayed with you, leave a like, subscribe, and turn on the bell. More family stories are coming.",
     P("Emily on her porch at golden hour wearing her father's jacket, looking into the camera", ["emily"], "emily_house"),
     P("The silver sedan driving away on the coastal road at sunset", place="coastal_road"))

AMBIENT = {}  # no filler stock: every shot must match its sentence

if __name__ == "__main__":
    print(json.dumps({"episode": "001-the-will-photo", "look": "photo", "narrator": "emily_n", "ambient": AMBIENT, "beats": B},
                     indent=1, ensure_ascii=False))

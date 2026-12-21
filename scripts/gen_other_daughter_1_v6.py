"""The Other Daughter, part 1, v6 (final for approval): chains of clips.

v6 = v5 + Boris's anchoring rule in every clip + a HANDS line (who holds what at the start) + fixes from the 21.12 re-check.
A clip starts from the previous clip's last frame ONLY when it continues the same action without a cut (start="prev");
a new angle or a new scene starts from its own drawn frame.

Each chain starts from one drawn anchor frame (or the last frame of a kept clip).
Every next clip in a chain starts from the LAST FRAME of the previous clip, so people,
light and objects carry over. A person may speak or move in a clip only if he or she
is visible in that clip's start frame (otherwise the video model invents a new face).
Lines follow script v5 (01-story-and-part1.md). Nothing here spends money.
"""
import json, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# ---------- wardrobe (one outfit per person for the whole evening) ----------
W = {
 "emily": "warm coral silk blouse with long sleeves, cream tailored trousers, a small delicate silver necklace, small silver earrings, a thin silver bracelet on her right wrist, long golden blonde hair loose with soft waves",
 "kevin": "midnight-blue suit, white shirt, dark navy tie, gold mechanical watch on his left wrist, short dark brown hair gray at the temples, small pale vertical scar just below the center of his lower lip",
 "kevin_coat": "midnight-blue suit, white shirt, dark navy tie, gold mechanical watch on his left wrist, over the suit a long dark charcoal wool overcoat, short dark brown hair gray at the temples, small pale vertical scar just below the center of his lower lip",
 "josh": "brown wool jacket over a navy crew-neck sweater and a light-blue collared shirt, dark trousers, medium-brown hair slightly thinning at the front, short slightly uneven beard",
 "henry": "charcoal-gray suit with the jacket buttoned, white shirt, dark tie, bare hands with no gloves, polished black shoes, dark-gray hair neatly combed to the side, very straight posture",
 "margaret": "dark practical trousers, a light cream blouse, a navy cardigan, a plain white cotton apron tied at the waist, dark blonde hair with gray in a neat low bun, a small mole near the right side of her jaw",
 "claire": "dark green wool coat buttoned, cream knit sweater at the collar, dark jeans, a worn brown leather bag on a strap across her body (strap over her left shoulder, bag at her right hip), shoulder-length straight reddish dark-blonde hair, an old tan paper envelope in her hands",
}
NAME = {"emily": "Emily", "kevin": "Kevin", "kevin_coat": "Kevin", "josh": "Josh", "henry": "Henry", "margaret": "Margaret", "claire": "Claire", "richard": "Richard"}

VOICE = {
 "emily": "Emily: warm, soft, clear American female voice of a 39-year-old woman, medium pitch, educated and gentle, a little breathy when moved",
 "kevin": "Kevin: smooth, confident, deep-medium American male voice of a 44-year-old executive, measured pace, polished and slightly guarded",
 "josh": "Josh: relaxed, friendly, slightly husky American male voice of a 42-year-old man, dry humor, easy unhurried pace",
 "henry": "Henry: calm, precise, low male voice of a 58-year-old butler with a light refined British accent, unhurried and very polite",
 "margaret": "Margaret: warm, slightly husky American female voice of a 61-year-old woman, motherly and plain-spoken, a little tired",
 "claire": "Claire: clear young American female voice of a 28-year-old woman, medium-high pitch, nervous but determined, a slight tremble",
}

NOBODY = ("Only the people named above are in the frame: no cooks, no guests, no other staff, no extra people "
          "in the background or in doorways, no reflections of extra people; every person appears exactly once.")

SET = {
 "kitchen": "KITCHEN (fixed layout): a large cream-colored mansion kitchen. A long white marble island runs across the middle of the frame. Behind the island on the LEFT: a wide window with white mullions showing a deep-blue dusk garden. Behind the island on the RIGHT: a professional range with copper pots hanging above it and a copper hood. At the far right edge: the open doorway to the hall. Two brass pendant lamps hang over the island. On the island: a finished lemon tart on a wire cooling rack, a wooden cutting board, a white bowl of lemons, a folded white kitchen towel, and a small copper saucepan of gravy on a trivet.",
 "porch_in": "FRONT DOOR SEEN FROM INSIDE THE HALL (fixed): cream wall paneling; a tall dark-wood front door opened inward on the right; a narrow glass side window on the left with a brass lantern glowing outside; through the open doorway the limestone porch, glass candle lanterns on the steps, autumn shrubs and trees against a deep-blue dusk sky.",
 "porch_out": "FRONT PORCH OUTSIDE (fixed): pale limestone facade of the mansion, wide limestone steps, a tall dark-wood front door with a narrow glass side window, two brass lanterns glowing warm on either side of the door, glass candle lanterns on the steps, a small round brass doorbell button set in the stone to the right of the door frame, trimmed boxwood and autumn shrubs, deep-blue dusk sky.",
 "hall": "GRAND HALL (fixed layout, described as seen from the middle of the hall facing the staircase wall): pale marble floor with a dark red Persian runner; cream wall paneling; a crystal chandelier. On the LEFT wall: the tall dark-wood front door (closed) with a narrow glass side window showing blue dusk; beside the door a small round walnut table with a tall crystal vase. In the CENTER background: a wide curved staircase with a white banister and dark wooden handrail. On the wall at the foot of the staircase hangs ONE large oil portrait in a gold frame: the family's late mother, an elegant blonde woman about 55 in a navy dress. On the RIGHT wall: a wide open doorway to the dining room with warm candlelight beyond it. There are NO flowers anywhere in the hall except the one bouquet of white lilies Kevin brings; every other table, console and shelf stays as it is, with no vases of flowers.",
 "dining": "DINING ROOM (fixed layout): a long dark walnut table completely covered by a white linen tablecloth that hangs over the edges (no bare wood visible), tall white candles in silver candlesticks and low arrangements of orange and cream autumn flowers. KEVIN sits alone on the fireplace side of the table (a white marble fireplace with a low fire and two gold-framed oil landscapes above it behind him). EMILY and JOSH sit side by side opposite him with their backs to tall white French windows showing a deep-blue dusk lawn and the sea; Emily sits directly opposite Kevin, Josh sits to Emily's right. At the head of the table the late father's tall carved chair stands EMPTY and pushed in, with no place setting. Behind the head of the table: a walnut sideboard with crystal decanters, exactly ONE bottle of white wine (the only wine bottle in the room; when Henry holds it, the sideboard has no bottle), a silver gravy boat and covered silver serving bowls, next to the open double doorway to the hall. At the opposite end, behind the foot of the table: a tall walnut china cabinet with white porcelain between two brass wall sconces. No mirrors in the room. Only these three places are set; all other chairs are empty.",
}
TABLE = {
 "before": "TABLE STATE: before the meal - three clean white plates, polished silver cutlery, crystal glasses with water, white wine being poured, candles lit, no food on the plates yet.",
 "during": "TABLE STATE: in the middle of the meal - each of the three plates has sliced turkey, mashed potatoes, green beans and gravy, partly eaten; the carved turkey on its silver platter in the middle; bowls of potatoes and green beans; a silver gravy boat; glasses of white wine half full; napkins on laps.",
 "late": "TABLE STATE: late in the meal - plates mostly eaten with leftovers and used cutlery laid across them, crumbs on the linen, the carved turkey mostly gone, glasses with a little white wine left, one napkin crumpled beside a plate.",
}
LIGHT = {
 "kitchen": "warm evening light from the brass pendants, deep-blue dusk in the window, a little steam rising from the saucepan",
 "hall": "early evening: warm chandelier and wall-lamp light, deep-blue dusk in the door glass",
 "dining": "warm candlelight and soft chandelier light, deep-blue dusk in the French windows",
 "porch": "dusk: deep-blue sky, warm light from the brass lanterns and the glowing windows, damp stone",
}

FRAMES = {}
def frame(fid, chain, place, set_, light, people, composition, table=None, refs=None, note=""):
    FRAMES[fid] = dict(id=fid, chain=chain, place=place, set=SET.get(set_, ""), light=LIGHT[light], table=TABLE.get(table, ""),
                       people=people, composition=composition, refs=refs or [p for p in people], note=note)

CLIPS = []
def clip(cid, chain, start, sec, camera, timeline, lines=(), people=(), end="", sound="quiet room tone", objects="", script="", kind="omni"):
    CLIPS.append(dict(id=cid, chain=chain, start=start, seconds=sec, kind=kind, camera=camera, timeline=timeline,
                      lines=[list(x) for x in lines], people=list(people), end=end, sound=sound, objects=objects, script=script))

# ======================= CHAIN 1: KITCHEN (frame K1) =======================
frame("K1", 1, "kitchen", "kitchen", "kitchen", ["margaret", "henry"],
 "Medium-wide shot at eye level, 35 mm, camera standing in front of the island looking across it. MARGARET stands behind the island, left of center, in three-quarter view facing right, stirring the small copper saucepan of gravy on its trivet on the marble with a wooden spoon in her right hand. HENRY has just come in from the hall doorway on the right and stands at the right end of the island, two steps from Margaret, holding a bottle of white wine by the neck in his right hand, facing her. Both are seen from the thighs up, both faces clearly visible. The lemon tart on its cooling rack sits on the island between them. " + NOBODY)

clip("K1a", 1, "frame:K1", 6, "Static camera.",
 "0-2 s: Henry takes two calm steps along the island toward Margaret and sets the one wine bottle he is holding down on the marble next to the bowl of lemons, letting go of it; from now on his hands are empty. Margaret keeps stirring, eyes on the saucepan. 2-6 s: Henry straightens up, clasps his empty hands behind his back, looks at Margaret and says his line dryly; on 'Early' Margaret's spoon stops moving.",
 [("henry", "Mr. Kevin called. He's coming. Early, he said.")], ["margaret", "henry"],
 "Margaret behind the island left of center holding the wooden spoon still in the saucepan, looking at the pot; Henry at the island right of center, empty hands behind his back, looking at her; exactly ONE wine bottle standing on the island next to the bowl of lemons.",
 "soft kitchen sounds, a saucepan simmering", objects="exactly one wine bottle in the whole kitchen: Henry's hand -> the island; no second wine bottle ever appears (the small dark oil bottle on the back counter is not a wine bottle and stays where it is)", script="K2")
clip("K1b", 1, "prev", 7, "Very slow push in toward Margaret, Henry stays at the right edge of the frame.",
 "0-1 s: Margaret turns her head to Henry in disbelief, the wooden spoon still in her right hand. 1-5.5 s: she says her line, raising her eyebrows and giving one short laugh on 'Thirty years'; Henry does not move, hands behind his back, perfectly straight face. 5.5-7 s: Margaret shakes her head with a small smile, lays the wooden spoon down across the top of the saucepan and lets go of it; from here both her hands are empty and rest on the edge of the island. The wine bottle Henry set down never moves.",
 [("margaret", "Early? Kevin? Thirty years, that boy was never early for anything.")], ["margaret", "henry"],
 "Medium two-shot: Margaret in the center-left facing Henry, smiling, both hands empty on the edge of the island, the wooden spoon lying across the saucepan; Henry at the right edge in three-quarter profile, hands behind his back.",
 "soft kitchen sounds", script="K3")
clip("K2a", 1, "prev", 6, "The camera slowly arcs a little to the right around the end of the island so Henry's face turns more toward the camera; Margaret stays in frame on the left.",
 "0-3 s: Henry says his line with a perfectly straight face, looking at Margaret. 3-6 s: Margaret bursts out laughing and puts her right hand flat on her chest; Henry allows the corner of his mouth to move a millimeter.",
 [("henry", "Then I'll count the silver twice.")], ["margaret", "henry"],
 "Two-shot across the island corner: Margaret on the left laughing, hand on her chest; Henry on the right, three-quarter to camera; the lemon tart on its rack between them in the foreground.",
 "soft kitchen sounds, Margaret's laugh", script="K4")
clip("K2b", 1, "prev", 8, "Static camera: keep the same two-shot across the island corner, both faces visible the whole time.",
 "0-2 s: Margaret's laugh fades; she lowers her hand from her chest and looks down at the lemon tart on the cooling rack between them. 2-3 s: she touches the edge of the rack with two fingers of her right hand. 3-8 s: she says her line softly and slowly, not looking at Henry, with a short pause after 'Richard'; her eyes get wet. Henry, in three-quarter view on the right, listens with his mouth closed and his face softening.",
 [("margaret", "First Thanksgiving without Richard... I made his lemon tart anyway.")], ["margaret", "henry"],
 "The same two-shot: Margaret on the left looking down at the tart, two fingers on the rack; Henry on the right in three-quarter view, his face clearly visible, looking at her.",
 "quiet kitchen, the gravy saucepan simmering", script="K5")
clip("K3", 1, "prev", 8, "Very slow push in toward Henry; Margaret stays in the left part of the frame.",
 "0-1 s: Henry looks at the tart, then at Margaret. 1-6 s: he nods gently and says his line warmly, quietly and unhurriedly. 6-8 s: Margaret turns away toward the window behind the island on the left (deep-blue dusk outside), her back to the camera, and wipes her eyes with the back of her right hand; Henry looks aside, pretending not to see.",
 [("henry", "Good. Somebody in this house should still do what he liked.")], ["henry", "margaret"],
 "Henry in three-quarter view looking aside; Margaret on the left with her back to the camera, facing the window.",
 "quiet kitchen, the gravy saucepan simmering", script="K6-K7")
# ======================= CHAIN 2: KEVIN ARRIVES (frames H2, H3) =======================
frame("H2", 2, "front_porch", "porch_in", "porch", ["henry", "kevin_coat"],
 "Medium-wide shot from inside the hall, 35 mm, exactly the same camera position and composition as the shot where Henry later opens the door to Claire: HENRY stands inside on the right, in three-quarter profile facing left, one hand on the edge of the open door. KEVIN stands OUTSIDE on the porch on the left half of the frame, on the doormat just beyond the threshold, facing Henry and the camera three-quarter, wearing a long dark charcoal overcoat over his suit, holding a bouquet of white lilies wrapped in cream paper in front of his chest with both hands, a little awkwardly. Both seen from the knees up, both faces clearly visible. " + NOBODY,
 note="Same composition as the kept clip c2, so the door looks the same both times.")
clip("H2a", 2, "frame:H2", 8, "Static camera.",
 "0-1 s: Henry gives a slight bow of the head. 1-7 s: Henry says his line slowly and politely, with a small pause after 'Mr. Kevin' and after 'Happy Thanksgiving', and on 'May I take your coat?' he gestures with his free hand toward Kevin's coat. Kevin listens with his mouth closed, smiles politely and nods once, holding the lilies with both hands. 7-8 s: both still.",
 [("henry", "Good evening, Mr. Kevin. Happy Thanksgiving. May I take your coat?")], ["henry", "kevin_coat"],
 "Kevin still outside on the doormat holding the lilies with both hands; Henry inside, his free hand lowered again.",
 "cool evening air through the open door, distant sea", script="H2-H2b")
clip("H2b", 2, "prev", 6, "Static camera.",
 "0-2 s: Kevin steps over the threshold into the hall and stops one step from Henry. 2-5 s: looking at Henry with a friendly half-smile, he says his line. Henry answers only with a slight bow, mouth closed. 5-6 s: both still; Kevin still holds the lilies with both hands.",
 [("kevin", "Henry. You haven't aged a day.")], ["henry", "kevin_coat"],
 "Kevin still on the doormat just outside the open door in his charcoal overcoat, holding the lilies with both hands, facing Henry; Henry inside beside the open door.",
 "footsteps on marble", script="H2c")
clip("H2c", 2, "prev", 8, "Static camera.",
 "0-2 s: Kevin steps over the threshold from the doormat into the hall and stops one step from Henry, inside the house; Henry steps aside to let him in. 2-3 s: Henry steps behind Kevin and takes the overcoat by the collar. 3-5 s: Kevin takes the lilies into his left hand only and slips his right arm out of the sleeve. 5-7 s: Kevin moves the lilies to his free right hand and slips his left arm out. 7-8 s: Henry folds the overcoat over his left forearm. Nobody speaks.",
 [], ["henry", "kevin_coat"],
 "Kevin inside the hall in his midnight-blue suit (no overcoat), the lilies in his right hand; Henry beside him holding the folded charcoal overcoat over his left forearm; the door still open behind them.",
 "a coat rustling", objects="overcoat: on Kevin -> over Henry's forearm; lilies: left hand -> right hand", script="H2c (coat)")
frame("H3", 2, "grand_hall", "hall", "hall", ["kevin", "emily", "josh"],
 "Medium-wide side view of the hall, 35 mm, camera at chest height: the closed front door on the far LEFT; beside it the small round walnut table with an EMPTY tall crystal vase half filled with water. KEVIN stands left of center in his midnight-blue suit (no overcoat), facing right in three-quarter view, holding the white lilies in cream paper in his right hand. EMILY stands right of center about one meter from him, facing him in three-quarter view, her hands empty and loosely clasped in front of her. JOSH stands farther back on the right, near the open doorway to the dining room, both hands in his trouser pockets, watching. The mother's gold-framed portrait hangs in the center background, clearly visible. Henry has already left with the coat. All three faces clearly visible. " + NOBODY)
clip("H3a", 2, "frame:H3", 8, "Very slow push in toward Kevin and Emily.",
 "0-2 s: Kevin holds the lilies out toward Emily, unsure of himself, glancing at the flowers and then at her face. 2-8 s: he says his line with a nervous half-smile, pausing after 'These are...', slightly lifting his shoulders on 'So, lilies'. Emily watches him without moving. In the background Josh stays on the right near the dining room doorway, hands in his pockets, watching.",
 [("kevin", "These are... I didn't know what you like anymore. So, lilies.")], ["kevin", "emily", "josh"],
 "Kevin holding the lilies out; Emily facing him, hands still clasped; Josh in the background on the right near the dining room doorway.",
 "quiet hall, a clock ticking", script="H3")
clip("H3b", 2, "prev", 8, "Almost static camera: only a very slight slow push in toward Emily; the framing stays almost the same as the start image, Kevin stays at the left, Josh stays in the background on the right, and no new part of the hall comes into view.",
 "0-2 s: Emily takes the lilies with both hands and holds them in front of her. 2-5 s: she looks down at the flowers and says 'I hate lilies. Mom loved them.' flatly. 5-6 s: a short pause; she looks up at Kevin. 6-8 s: she gives a small warm smile and says 'Thank you, Kevin.' Josh in the background does not move.",
 [("emily", "I hate lilies. Mom loved them. ... Thank you, Kevin.")], ["emily", "kevin", "josh"],
 "Emily holding the lilies in both hands, smiling at Kevin; Kevin at the left edge; Josh in the background on the right near the dining room doorway.",
 "quiet hall, paper rustling", objects="lilies: Kevin -> Emily", script="H4")
clip("H4a", 2, "prev", 7, "The camera slowly pans right past Emily to Josh near the dining room doorway; Kevin and Emily stay in the left part of the frame.",
 "0-3 s: Emily turns to the round walnut table and puts the lilies, still in their paper, into the empty crystal vase. At the same time Kevin turns toward Josh, nods once formally and says only the one word 'Josh.', then stays silent. 3-7 s: only after a short pause, Josh answers dryly without taking his hands out of his pockets, one eyebrow slightly raised; Emily, beside the vase, glances at Josh with a warning look.",
 [("kevin", "Josh."), ("josh", "Kevin. You're early. That's new.")], ["kevin", "emily", "josh"],
 "Wider shot: Kevin on the left facing right, Josh on the right near the dining room doorway, Emily between them a little back, beside the walnut table with the lilies now in the crystal vase.",
 "quiet hall", script="H5-H6")
clip("H4b", 2, "prev", 8, "Static camera.",
 "0-1 s: Kevin smiles easily and shrugs. 1-7 s: he answers lightly and naturally, with one small open-hand gesture on 'you know'. Josh keeps a flat expression and finally gives a short nod. Emily smiles a little, relieved. 7-8 s: Josh takes his hands out of his pockets.",
 [("kevin", "Left the city at noon. Traffic on ninety-five on Thanksgiving. You know.")], ["kevin", "emily", "josh"],
 "Kevin on the left, Josh on the right near the dining room doorway, Emily between them; everyone calm.",
 "quiet hall", script="H7")
clip("H5", 2, "prev", 5, "Very slow push in on Kevin's face; the portrait stays visible in the background.",
 "0-2 s: Kevin's eyes lift to the portrait of his mother on the wall in the background. 2-4 s: his easy smile fades for a second; he swallows. 4-5 s: he lowers his eyes and turns his head toward the dining room doorway on the right. Nobody speaks.",
 [], ["kevin", "emily", "josh"],
 "Medium close-up of Kevin looking down, the portrait soft in the upper right of the frame.",
 "quiet hall, a clock ticking", script="H8")

# ======================= CHAIN 3: DINNER (frames D1, D6, D10) =======================
frame("D1", 3, "dining_room", "dining", "dining", ["kevin", "emily", "josh", "henry", "margaret"],
 "Wide shot, 28 mm, camera at the foot of the table looking along it toward the head of the table: KEVIN seated on the LEFT side (fireplace behind him); on the RIGHT side of the table two people sit: EMILY in the seat NEARER the camera (directly opposite Kevin) and JOSH in the next seat FARTHER from the camera, closer to the head of the table, so Emily appears larger and Josh smaller and deeper in the room; the French windows behind them; the father's carved chair empty at the head of the table; behind it the sideboard and the open doorway to the hall. HENRY stands on the RIGHT side of the table, just behind Emily's chair, pouring white wine into Emily's glass (not Kevin's). The bottle in Henry's hand is the ONLY wine bottle in the room: there is NO bottle standing on the table and none on the sideboard. MARGARET walks in from the sideboard toward the table carrying a whole roast turkey on a silver platter with both hands. Exactly five people, all faces visible. No lilies in this room. " + NOBODY,
 table="before")
clip("D1", 3, "frame:D1", 6, "Very slow push in along the table.",
 "0-2 s: Henry finishes pouring white wine into Emily's glass and lifts the bottle; Emily nods to him. 2-4 s: Margaret sets the turkey platter down in the middle of the three places. 4-6 s: Henry and Margaret step back to the sideboard behind the empty chair; Henry sets the wine bottle down on the sideboard and lets go of it; both stand still with empty hands. Josh and Kevin sit still. Candle flames flicker. Nobody speaks.",
 [], ["kevin", "emily", "josh", "henry", "margaret"],
 "The three seated at the table with the whole turkey in the middle and clean empty plates; Henry and Margaret standing still at the sideboard in the background with empty hands, the wine bottle standing on the sideboard.",
 "soft clinking of glass and silver", objects="table: before -> turkey on the table", script="D1")
clip("D2a", 3, "prev", 6, "Slow push in toward Emily; Josh beside her and Kevin's shoulder on the left stay in frame.",
 "0-2 s: Emily stands up at her place with her glass of white wine in her right hand. 2-6 s: she looks across at Kevin, then at Josh, and says her line with a warm, slightly emotional smile; Josh smiles up at her; Kevin, seen in three-quarter, listens.",
 [("emily", "Dad hated speeches, so I'll be quick.")], ["emily", "josh", "kevin", "henry", "margaret"],
 "Emily standing with the glass raised a little; Josh and Kevin seated; Henry and Margaret still at the sideboard in the background.",
 "quiet dining room", script="D2")
clip("D2b", 3, "prev", 5, "Static camera, then a slight tilt down to the glasses over the turkey.",
 "0-2 s: Emily raises her glass higher, glances for a moment at the empty chair at the head of the table, and says her line, her eyes shining. 2-4 s: Kevin and Josh raise their glasses, still seated, and the three glasses clink over the candles; Henry and Margaret at the sideboard lower their heads slightly. 4-5 s: Emily sits down; all three set their glasses back down on the table beside their plates and let go of them. When Emily sits down, HENRY is revealed standing behind her chair: the same Henry (58, dark-gray combed hair, charcoal suit), the ONLY man standing in the room. MARGARET stands at the sideboard. Exactly five people in the room the whole time: Kevin, Emily, Josh, Henry and Margaret; no one else, no second Henry, no older bearded man.",
 [("emily", "To Dad. And to Wednesdays.")], ["emily", "josh", "kevin", "henry", "margaret"],
 "Emily seated again; the three glasses standing on the table beside the plates; the turkey still whole.",
 "crystal glasses clinking", script="D2-D3")
clip("D3a", 3, "prev", 8, "The camera slowly moves to a two-shot of Josh and Emily; Kevin stays at the left edge.",
 "0-1 s: Josh stands up and picks up the carving knife and fork from the platter. 1-2 s: he cuts one slice of turkey and lays it on the platter. 2-8 s: grinning at the memory, he says his line at an easy pace, pointing the carving fork briefly at the turkey on 'laser measure'; Emily starts to laugh; Kevin grins.",
 [("josh", "Remember the year he decided to carve it himself? With the shipyard laser measure?")], ["josh", "emily", "kevin", "henry", "margaret"],
 "Josh standing with the carving knife and fork; one carved slice on the platter; Emily laughing.",
 "a carving knife on the platter, soft laughter", objects="table: carving starts, one slice cut", script="D4")
clip("D3b", 3, "prev", 8, "Static camera.",
 "0-6 s: Emily laughs and answers while laughing, holding up two fingers on 'two centimeters'. Josh keeps carving, chuckles with his mouth closed, and lays slices on Emily's plate and on his own plate. 6-8 s: Josh lays the carving knife and fork back on the platter and sits down at his place; at the same time Margaret comes from the sideboard and sets a bowl of mashed potatoes and a bowl of green beans on the table. Henry stays at the sideboard.",
 [("emily", "Every slice exactly two centimeters. Took him forty minutes. Everything was cold.")], ["emily", "josh", "kevin", "margaret", "henry"],
 "Turkey slices on Emily's and Josh's plates, Kevin's plate still empty, bowls of potatoes and green beans on the table, Josh sitting down, Margaret walking back toward the sideboard.",
 "carving, laughter", objects="table: before -> during (food on Emily's and Josh's plates)", script="D5")
clip("D4a", 3, "prev", 8, "The camera slowly drifts a little to the left so Kevin is larger in the left half of the frame; Emily and Josh stay visible on the right, Henry and the sideboard stay in the background.",
 "0-2 s: Kevin lifts a slice of turkey from the platter onto his empty plate with the serving fork and adds a spoon of mashed potatoes. 2-8 s: he laughs sincerely for the first time tonight, shakes his head and says his line, tapping the table once with his fingers. At the same time, during the last three seconds of his line, in the background Margaret picks up the silver gravy boat from the sideboard and walks to Kevin's side; Emily spoons green beans onto her plate; Josh eats.",
 [("kevin", "And he made us say it was the best turkey of our lives.")], ["kevin", "emily", "josh", "margaret", "henry"],
 "Kevin laughing at his place in the left half, food on his plate; Margaret arriving at his side holding the gravy boat; Emily and Josh on the right; Henry at the sideboard.",
 "laughter, silver on china", objects="table: during", script="D6")
clip("D4b", 3, "prev", 7, "Static camera.",
 "0-1 s: Margaret leans in beside Kevin and sets the gravy boat on the table next to his plate. 1-6 s: she straightens up and says her line deadpan and unhurried, looking across the table at Emily. 6-7 s: Kevin bursts out laughing and looks up at her; Emily and Josh laugh on the right; Henry at the sideboard keeps a straight face.",
 [("margaret", "It was terrible. I made a second one in the kitchen.")], ["margaret", "kevin", "emily", "josh", "henry"],
 "Margaret standing at Kevin's side, hands folded on her apron; Kevin laughing; the gravy boat by his plate; Emily and Josh laughing on the right; Henry at the sideboard.",
 "laughter", objects="table: during", script="D7")
clip("D5", 3, "prev", 5, "Slow pull back to a wide shot of the whole table.",
 "0-5 s: everyone laughs: Emily leans against Josh's shoulder, Kevin wipes the corner of his eye with a knuckle, Josh shakes his head; Margaret walks back to the sideboard; Henry at the sideboard allows himself a tiny smile and looks down. Nobody says words.",
 [], ["emily", "josh", "kevin", "margaret", "henry"],
 "Wide: the three at the table with food on their plates; Henry and Margaret at the sideboard.",
 "warm laughter", objects="table: during", script="D8")

frame("D6", 3, "dining_room", "dining", "dining", ["kevin", "margaret", "emily", "josh"],
 "Medium shot, 40 mm, a few minutes later, camera standing beside the father's empty chair at the head of the table and looking down the table toward its foot (so the walnut china cabinet and the brass sconces are in the background, NOT the sideboard): KEVIN seated on the RIGHT side of the frame in three-quarter view facing left across the table, his plate with turkey and potatoes in front of him and his black phone lying FACE UP on the linen on Kevin's own LEFT side of his plate (the side nearer the camera), his wine glass on his own RIGHT side of the plate (farther from the camera). MARGARET stands at Kevin's side nearer the camera, leaning in, setting a small separate silver dish of stuffing beside his plate. On the LEFT side of the frame, across the table, JOSH (nearer the camera) and EMILY (farther, directly opposite Kevin) sit in three-quarter view facing right, eating, the French windows with dusk on the left edge. Henry is not in this shot. Four people, all faces visible. " + NOBODY,
 table="during")
clip("D6a", 3, "frame:D6", 7, "Static camera.",
 "0-1 s: Margaret sets the small silver dish of stuffing down beside Kevin's plate. 1-2 s: Kevin looks at it, then up at her, surprised and touched. 2-7 s: he says his line with a boyish smile. Across the table Emily and Josh keep eating and glance at Kevin with mild amusement.",
 [("kevin", "Still no onions in mine? You remember that?")], ["kevin", "margaret", "emily", "josh"],
 "Margaret straightening up at Kevin's shoulder, looking down at him; Kevin smiling up at her.",
 "silver on china, quiet talk", objects="table: during; phone face up", script="D9")
clip("D6b", 3, "prev", 8, "Very slow push in on Margaret and Kevin.",
 "0-5 s: Margaret answers quietly and slowly, looking straight at Kevin and holding his gaze a moment too long. 5-6 s: Kevin's smile freezes for a split second; he looks down at his plate and picks up his fork. 6-8 s: Margaret turns and walks unhurriedly out of the frame past the camera toward the hall. Emily and Josh, across the table, eat and notice nothing.",
 [("margaret", "I remember everything that ever happened in this house, Mr. Kevin.")], ["margaret", "kevin", "emily", "josh"],
 "Kevin with his fork, looking down; Margaret at the right edge of the frame, walking out to the right; Emily and Josh across the table.",
 "quiet dining room, footsteps leaving", objects="table: during", script="D10")
clip("D7a", 3, "prev", 8, "Static camera, the same framing as the start image the whole time. JOSH (bearded man in a brown jacket) stays in his seat on the left nearest the camera and stays Josh; EMILY (blonde woman in a coral blouse) stays in her seat farther away beside him; there is only ONE Emily and ONE Josh at all times.",
 "0-1 s: Margaret, at the right edge of the frame, finishes walking out of the frame to the right and does not come back. 0-2 s: Kevin looks up at Emily across the table. 2-8 s: he asks his question with real interest, tilting his head; Emily puts down her fork and listens, her face brightening; Josh keeps eating.",
 [("kevin", "So how's the foundation? Dad said you wanted to build a children's sailing school.")], ["kevin", "emily", "josh", "margaret"],
 "Emily across the table on the left, fork down, smiling; Josh beside her; Kevin at the right edge.",
 "quiet dining room", objects="table: during", script="D11")
clip("D7b", 3, "prev", 8, "Slow push in on Emily.",
 "0-8 s: Emily lights up and answers with passion, her right hand drawing a small horizon in the air on 'the ocean'; Josh beside her smiles at her proudly; Kevin, at the right edge, nods slightly.",
 [("emily", "Next summer. Twelve boats. Kids who've never even seen the ocean from a deck.")], ["emily", "josh", "kevin"],
 "Emily smiling, hand back on the table; Josh smiling at her; Kevin at the right edge.",
 "quiet dining room", objects="table: during", script="D12")
clip("D8", 3, "prev", 8, "The camera slowly drifts back right and settles on Kevin, with Emily and Josh soft on the left.",
 "0-1 s: Kevin leans back in his chair and spreads one hand casually. 1-6 s: he says his line lightly, as if it were nothing. 6-8 s: he picks up his wine glass, takes one small sip and sets it back down on the linen to the right of his plate. Across the table Emily stares at him, surprised; Josh stops chewing.",
 [("kevin", "Carver Marine could donate the boats. I'll bring it to the board.")], ["kevin", "emily", "josh"],
 "Kevin seated, his glass back on the table to the right of his plate, his fork beside the plate; Emily and Josh across the table; the phone face up on the left of Kevin's plate.",
 "quiet dining room", objects="table: during; phone face up; Kevin's glass back on the table", script="D13")
clip("D9", 3, "prev", 5, "The camera slowly tilts down to the table beside Kevin's plate; Emily and Josh across the table naturally leave the top of the frame as the camera tilts down.",
 "0-1 s: Kevin's black phone lies face up on the linen to the left of his plate; his wine glass stands to the right of the plate. 1-2 s: the phone screen lights up with a new message (only a soft glow, nothing readable). 2-4 s: Kevin's LEFT hand, with the gold watch on the wrist, calmly turns the phone face down without him looking at it. 4-5 s: his left hand moves back to the edge of his plate. Nobody speaks.",
 [], ["kevin", "emily", "josh"],
 "Close on the table: the phone face down to the left of Kevin's half-eaten plate, his left hand with the gold watch beside the plate, the glass on the right.",
 "a soft phone vibration on the table", objects="phone: face up -> face down", script="D14")
frame("D10", 3, "dining_room", "dining", "dining", ["emily", "josh", "kevin", "henry"],
 "Medium shot, 40 mm, from behind Kevin's LEFT shoulder: Kevin's shoulder in the midnight-blue suit and the back of his dark hair soft in the RIGHT foreground, his black phone lying FACE DOWN by his plate. Across the table, facing the camera three-quarter: EMILY right of center (directly opposite Kevin) and JOSH left of center beside her, their half-eaten plates in front of them, glasses of white wine; only the tall French windows with dusk behind them (the fireplace is behind the camera and is NOT visible in this shot). At the LEFT edge, in the soft background: the head of the table with the father's empty carved chair, and behind it HENRY standing at the sideboard holding a wine bottle, next to the open doorway to the hall. Margaret is not in the room. Four people. " + NOBODY,
 table="during")
clip("D10", 3, "frame:D10", 7, "Static camera.",
 "0-4 s: Emily, touched, looks across the table at Kevin (toward the camera) and asks her question softly. 4-7 s: Josh, beside her, stops chewing, narrows his eyes and looks at Kevin with quiet suspicion; Emily does not notice. Henry stands still at the sideboard in the background.",
 [("emily", "You'd do that?")], ["emily", "josh", "kevin", "henry"],
 "Emily looking at Kevin, moved; Josh watching Kevin suspiciously; Henry at the sideboard.",
 "quiet dining room", objects="table: during; phone face down", script="D15")
clip("D11a", 3, "prev", 8, "A very slight slow push in toward Emily; Kevin's shoulder stays in the foreground and Henry stays visible at the left edge.",
 "0-1 s: Kevin lowers his head a little (seen from behind). 1-7 s: Kevin says his line quietly; his mouth is not visible. Emily listens, her eyes filling with tears; Josh glances down at his plate. 7-8 s: silence.",
 [("kevin", "I miss him too, Em. I just never knew how to say it.")], ["emily", "josh", "kevin", "henry"],
 "Emily close to tears, looking at Kevin; Josh looking down; Henry soft at the sideboard.",
 "quiet dining room, candles", objects="table: during", script="D16")
clip("D11b", 3, "prev", 7, "Static camera.",
 "0-2 s: Kevin's LEFT hand (gold watch on the wrist) slides forward on the linen to the middle of the table; Emily leans forward and reaches across with her right hand (coral sleeve, silver bracelet) and puts it on Kevin's hand in the middle of the table; both stay in their chairs. 2-7 s: she says her line warmly with a small smile; Kevin's hand turns and squeezes hers back.",
 [("emily", "Then stay for dessert. Margaret made his lemon tart.")], ["emily", "josh", "kevin", "henry"],
 "Emily's hand on Kevin's hand in the middle of the table; Emily smiling; Josh beside her.",
 "quiet dining room", objects="table: during, unchanged - the plates stay exactly as they are", script="D17")
clip("D12", 3, "prev", 8, "Static camera.",
 "0-1 s: Emily takes her hand back while Josh raises his glass of white wine with a playful grin. 1-7 s: he says his line at an easy pace, glancing at Emily, then at Kevin. 7-8 s: Emily laughs and clinks her glass against Josh's.",
 [("josh", "To the lemon tart. The only thing in this family nobody fights over.")], ["josh", "emily", "kevin", "henry"],
 "Josh and Emily with their glasses raised and laughing; the plates exactly as before, half eaten; Henry at the sideboard holding the wine bottle.",
 "glasses clinking, laughter", objects="table: during, unchanged", script="D18")
clip("D13", 3, "prev", 5, "Static camera.",
 "0-1 s: Emily and Josh set their glasses down on the table. 1-5 s: all three laugh: Emily covers her mouth with her hand, Josh leans back laughing, Kevin's shoulders shake with laughter in the foreground; Henry at the sideboard on the left smiles faintly, holding the wine bottle. Nobody says words.",
 [], ["emily", "josh", "kevin", "henry"],
 "Everyone laughing; Emily's and Josh's glasses standing on the table; Henry at the sideboard holding the wine bottle.",
 "warm laughter", objects="table: during, unchanged", script="D19")
clip("D20", 3, "prev", 5, "Static camera.",
 "0-1 s: a doorbell chime sounds from the hall; the laughter dies down; Emily and Josh turn their heads toward the hall doorway on the left. 1-2 s: Henry sets the wine bottle down on the sideboard. 2-3 s: he says his line toward the table with a small bow. 3-5 s: he walks out through the open doorway to the hall and disappears.",
 [("henry", "Excuse me.")], ["emily", "josh", "kevin", "henry"],
 "Emily, Josh and Kevin at the table looking toward the empty doorway; Henry gone.",
 "a doorbell chime from the hall, laughter fading", objects="table: during, unchanged; the wine bottle: Henry's hand -> the sideboard", script="D20")

# ======================= CHAIN 4: CLAIRE ON THE PORCH (frame C0) =======================
frame("C0", 4, "front_porch", "porch_out", "porch", ["claire"],
 "Medium shot from the side of the porch, 40 mm, camera at the left end of the top step looking along the facade: CLAIRE stands on the top step on the right third of the frame, in profile facing right toward the door, the old tan paper envelope held against her chest in her left hand. Behind her: the pale limestone facade with a glowing brass lantern, boxwood and the dusk garden. The door itself is only a narrow strip at the right edge of the frame and does NOT fill the background; the round brass doorbell button is visible on the stone at the right edge, at her shoulder height. " + NOBODY)
clip("C0", 4, "frame:C0", 8, "Very slow push in toward her face.",
 "0-2 s: Claire takes a deep breath and closes her eyes for a moment. 2-6 s: she opens her eyes and whispers her line to herself, barely moving her lips. 6-8 s: she holds the envelope in her left hand only, reaches out with her right hand and presses the round brass doorbell button on the stone at the right edge; she keeps her finger on it for half a second.",
 [("claire", "Come on, Claire. Four hours. Don't turn around now.")], ["claire"],
 "Claire with her hand coming down from the doorbell, the envelope at her chest, looking at the door.",
 "quiet evening outside, distant sea, then a doorbell chime inside the house", script="C0 (also the teaser)")

# ======================= CHAIN 5: THE DOOR (kept clip c2, then its last frame) =======================
clip("C2a", 5, "last:c2", 7, "Static camera (same as c2).",
 "0-1 s: Claire takes a breath, both hands on the envelope. 1-6.5 s: she says her line quickly and nervously, glancing past Henry into the house. Henry listens with his mouth closed, his hand on the door. 6.5-7 s: a short pause.",
 [("claire", "I'm sorry, I know it's a holiday. I need to see Emily Carver.")], ["claire", "henry"],
 "Claire on the porch looking at Henry, envelope in both hands; Henry inside with his hand on the door.",
 "quiet evening outside", script="C3")
clip("C2b", 5, "prev", 8, "Static camera.",
 "0-3 s: Henry asks his question politely and unhurriedly; Claire listens silently and swallows. 3-4 s: silence; Henry has finished and stays silent; Claire hesitates and looks down at the envelope. 4-8 s: she looks up at Henry and says her line softly, with a pause after 'tell her'. Henry stays silent and only listens.",
 [("henry", "May I ask who is calling, miss?"), ("claire", "Please just tell her... it's about her father.")], ["claire", "henry"],
 "Claire on the porch looking at Henry; Henry inside with his hand on the door, studying her face.",
 "quiet evening outside", script="C4-C5")
clip("C2c", 5, "prev", 5, "Static camera.",
 "0-2 s: Henry steps back and opens the door wider, with a small gesture of his free hand inviting her in. 2-5 s: Claire steps over the threshold into the hall and stops just inside the door, the envelope in both hands. Nobody speaks.",
 [], ["claire", "henry"],
 "Claire just inside the hall by the door, envelope in both hands; Henry beside the open door.",
 "a step on marble", script="C5 (enters)")
# ======================= CHAIN 6: HENRY FETCHES EMILY (frame C3) =======================
frame("C3", 6, "dining_room", "dining", "dining", ["emily", "josh", "kevin", "henry"],
 "Medium shot, 35 mm, from the foot of the table looking toward the head (the empty carved chair and the sideboard in the soft background): EMILY seated on the RIGHT side facing left in three-quarter view, JOSH seated to her right (a little farther from the camera), his glass of white wine in front of him; HENRY stands bent down at Emily's side nearer the camera, his head close to her ear; on the LEFT side, KEVIN seated in profile facing them across the table. The French windows with dusk behind Emily and Josh. Exactly four people, all faces visible. " + NOBODY,
 table="late")
clip("C3a", 6, "frame:C3", 7, "Static camera.",
 "0-6 s: Henry speaks quietly into Emily's ear; Emily listens and her smile fades; Josh looks up at Henry; Kevin turns his head toward them. 6-7 s: Henry straightens up.",
 [("henry", "Miss Emily. A young lady at the door. She says it's about your father.")], ["henry", "emily", "josh", "kevin"],
 "Henry standing straight beside Emily; the three at the table looking at each other.",
 "quiet dining room", objects="table: late", script="C6")
clip("C3b", 6, "prev", 7, "The camera tilts up a little as the people stand.",
 "0-2 s: Emily, Josh and Kevin exchange looks. 2-3 s: Emily puts her napkin on the table and stands up. 3-4 s: Josh stands up too and takes his glass of white wine with him. 4-7 s: Kevin stands up quickly on the left, buttons his jacket and says his line, already turning toward the hall doorway at the far end.",
 [("kevin", "I'll come with you.")], ["emily", "josh", "kevin", "henry"],
 "All four standing; Josh holding his wine glass; everyone turning toward the hall.",
 "chairs moving on the carpet", objects="Josh takes his wine glass", script="C7-C8")

# ======================= CHAIN 7: THE HALL WITH CLAIRE (frames C4, C7) =======================
frame("C4", 7, "grand_hall", "hall", "hall", ["claire", "henry", "emily", "kevin", "josh"],
 "Medium-wide side view of the hall, 35 mm: on the LEFT, CLAIRE stands just inside the closed front door in her buttoned green coat, holding the envelope with both hands, the bag at her hip; HENRY stands beside her on her right, facing the family, hands at his sides; beside the door the round walnut table with the white lilies in the crystal vase. From the RIGHT, coming from the dining room doorway, EMILY (front), KEVIN (just behind her right shoulder) and JOSH (behind them, holding a glass of white wine) have just stopped about two meters from Claire, facing her in three-quarter view. The staircase and the mother's portrait in the soft center background. Exactly five people, every face clearly visible, every person appears once. " + NOBODY)
clip("C4a", 7, "frame:C4", 6, "Static camera.",
 "0-2 s: everyone stands still; Claire looks at Emily. 2-6 s: Henry turns to Claire and gestures politely toward her coat with his open hand, asking his question.",
 [("henry", "Miss, may I take your coat?")], ["claire", "henry", "emily", "kevin", "josh"],
 "Henry's hand toward Claire's coat; the family standing on the right.",
 "quiet hall", script="C9")
clip("C4b", 7, "prev", 6, "Static camera.",
 "0-1 s: Claire shakes her head and keeps her coat on, both hands on the envelope. 1-4.5 s: she answers Henry politely, calling him by name. 4.5-6 s: Emily turns her head slightly toward Henry, a tiny frown; Henry lowers his hand.",
 [("claire", "No, thank you, Henry. I won't stay long.")], ["claire", "henry", "emily", "kevin", "josh"],
 "Claire with her coat on; Henry beside her; Emily looking at Henry.",
 "quiet hall", script="C10")
clip("C5a", 7, "prev", 6, "Static camera, the same framing as the start image. All five people stay in the frame the whole time: JOSH stays standing exactly where he is in the background holding his glass and never leaves or disappears; Kevin and Henry also stay where they are.",
 "0-6 s: Emily takes one step toward Claire and speaks kindly but carefully, studying her face, her hands loosely together. Claire looks back at her.",
 [("emily", "I'm Emily. Do we... know each other?")], ["emily", "claire", "henry", "kevin", "josh"],
 "Emily and Claire facing each other about one meter apart; the others at the edges.",
 "quiet hall", script="C11")
clip("C5b", 7, "prev", 8, "Static camera, then a very slow push in on Emily's face; Kevin and Josh stay visible behind her.",
 "0-2 s: Claire breathes in and says 'No. Not yet.' 2-4 s: a pause; she holds Emily's gaze. 4-7 s: she says 'Richard Carver was my father.' 7-8 s: Emily's face goes completely still.",
 [("claire", "No. Not yet. ... Richard Carver was my father.")], ["claire", "emily", "henry", "kevin", "josh"],
 "Emily frozen; Claire facing her; Kevin and Josh behind Emily.",
 "quiet hall, a clock ticking", script="C12")
clip("C6", 7, "prev", 5, "The camera slowly drifts right to Emily, with Kevin and Josh behind her; Claire and Henry naturally leave the frame on the left as the camera drifts.",
 "0-5 s: silence. Emily stares, barely breathing. Behind her Josh slowly lowers his glass of white wine and looks at Emily. Kevin does not move. Nobody speaks.",
 [], ["emily", "josh", "kevin"],
 "Emily frozen; Josh with the glass lowered at his side; Kevin beside them.",
 "silence, a clock ticking", script="C13")

frame("C7", 7, "grand_hall", "hall", "hall", ["claire", "emily", "kevin", "josh", "henry"],
 "Medium shot, 40 mm. In this shot the camera stands near the dining room doorway and looks the other way, toward the front door: the closed front door and the walnut table with the lilies are in the background center, the foot of the staircase with the mother's portrait at the RIGHT edge. CLAIRE on the left, facing right in three-quarter view, holding the envelope with both hands; EMILY on the right, facing her in three-quarter view; KEVIN just behind Emily's right shoulder, one step forward, face visible; JOSH at the right edge behind them holding his lowered glass of white wine. In the background between them, beside the closed front door, HENRY stands alone, hands at his sides, next to the walnut table with the white lilies in the crystal vase. Exactly five people, every face visible, Henry appears once. " + NOBODY)
clip("C7a", 7, "frame:C7", 8, "Static camera.",
 "0-1 s: Kevin, who stays on the RIGHT side of Emily, takes one small step forward so he stands level with Emily's right shoulder; he does NOT cross in front of Emily and does NOT walk to the center of the hall, so Henry by the front door in the background stays fully visible between Claire and Emily the whole time. 1-8 s: he speaks calmly and coolly, like at a board meeting, one hand slightly raised, palm down; on 'Leave your number with Henry' he nods toward Henry by the door. Claire does not look at him; she keeps looking at Emily.",
 [("kevin", "Miss, it's a family holiday. Leave your number with Henry. Our lawyer will call you.")], ["kevin", "claire", "emily", "josh", "henry"],
 "Kevin level with Emily's right shoulder; Claire looking at Emily; Henry fully visible in the background by the front door.",
 "quiet hall", script="C14")
clip("C7b", 7, "prev", 8, "A very slight slow push in toward Claire; all five people, including Henry in the background by the door, stay in the frame.",
 "0-8 s: Claire ignores Kevin and answers looking only at Emily, her voice trembling but firm. Kevin's jaw tightens. Emily listens without moving.",
 [("claire", "I didn't come for lawyers. I came to you. Everyone says you're the fair one.")], ["claire", "kevin", "emily", "josh", "henry"],
 "Claire on the left looking at Emily; Emily and Kevin on the right, Kevin tense; Josh at the right edge; Henry in the background by the door; all five in the frame.",
 "quiet hall", script="C15")
clip("C8", 7, "prev", 7, "Very slow push in toward Henry in the background; Claire stays on the left, Emily and Kevin stay on the right, all still in the frame.",
 "0-1 s: Emily narrows her eyes. 1-5 s: she says her line slowly, looking at Claire. 5-7 s: in the background Henry keeps a perfectly still face, but his eyes drop to the floor. Claire and Kevin do not move their lips. There is only ONE Henry.",
 [("emily", "Wait. You called him Henry. Nobody told you his name.")], ["emily", "claire", "henry", "kevin", "josh"],
 "A little closer than before: Claire on the left, Emily and Kevin on the right, Josh at the right edge, Henry in the background by the door with his eyes down.",
 "quiet hall", script="C16")
clip("C9a", 7, "prev", 7, "Static camera.",
 "0-1 s: Claire's eyes flick to Kevin for a split second. 1-2 s: she looks back at Emily. 2-7 s: she says her line quietly, with a pause after 'My mom'. Kevin swallows.",
 [("claire", "My mom... told me everything about this house.")], ["claire", "kevin", "emily", "josh", "henry"],
 "Claire on the left facing Emily; Emily and Kevin on the right; Josh at the right edge; Henry in the background by the door, eyes down.",
 "quiet hall", script="C17")
clip("C9b", 7, "prev", 7, "Static camera.",
 "0-6 s: Emily answers firmly, lifting her chin; Claire holds her gaze. 6-7 s: Kevin glances at Emily.",
 [("emily", "My father had two children. Kevin and me.")], ["emily", "claire", "kevin", "josh", "henry"],
 "Emily and Claire facing each other; Kevin and Josh on the right; Henry in the background by the door.",
 "quiet hall", script="C18")
clip("C10", 7, "prev", 8, "Static camera.",
 "0-3 s: Claire opens the envelope and takes out ONE old photograph; the empty envelope stays in her left hand. 3-8 s: she holds the photo out toward Emily with a slightly shaking right hand, its back toward the camera but too small and blurred to read anything, and says her line.",
 [("claire", "Then tell me who this baby is. And look at the back.")], ["claire", "emily", "kevin", "josh", "henry"],
 "Claire holding the photo out; Emily looking at it; Kevin and Josh on the right; Henry in the background by the door.",
 "quiet hall, paper", objects="photo out of the envelope", script="C19")
clip("C11", 7, "prev", 6, "Slow push in on Emily's face; Claire, Kevin, Josh and Henry naturally leave the frame as the camera moves in.",
 "0-2 s: Emily takes the photo from Claire with her right hand (coral sleeve, silver bracelet). 2-6 s: she looks down at it, held low below the frame; her breath catches; her eyes fill with tears. The photo's picture side is NOT shown. Nobody speaks.",
 [], ["emily", "claire", "kevin", "josh", "henry"],
 "Close-up of Emily looking down at the photo below the frame.",
 "silence", objects="photo now in Emily's hand", script="C20 (reaction)")

# ======================= CHAIN 8: THE PHOTO (frame C12f) =======================
frame("C12f", 8, "grand_hall", "", "hall", ["richard"],
 "Close insert, 85 mm: an old faded color photograph from 1998 in HORIZONTAL landscape format (6 x 4 inches, wider than tall, white border), slightly bent at the upper right corner, held by its left edge in a woman's fingers (coral silk sleeve, thin silver bracelet on the right wrist). In the photo: a younger Richard Carver, about 44, in a plaid shirt, outdoors near a harbor, smiling warmly and openly while holding a newborn baby wrapped in a white blanket. The hall soft and out of focus behind. No other people in the shot except inside the photo.",
 refs=["richard"], note="Richard's passport is used as the reference so the face matches.")
clip("C12f", 8, "frame:C12f", 5, "Slow zoom in on the still image, done in editing (no video model).",
 "The drawn still image of the photo; a slow 5% zoom in over 5 s. Nothing moves or changes.",
 [], [], "The same still, slightly closer.", "silence", script="C20", kind="still")
frame("C12b", 8, "grand_hall", "", "hall", [],
 "Close insert, 85 mm: the BACK of the same old photograph (HORIZONTAL landscape format 6 x 4 inches, same size, same slightly bent corner) held in the same woman's fingers (coral silk sleeve, thin silver bracelet): faded handwriting in blue ink that cannot be read, and the year 1998 written clearly in the lower right corner. This handwriting and 1998 are the only writing in the image. The hall soft behind. No people.")
clip("C12b", 8, "frame:C12b", 5, "Slow zoom in on the still image, done in editing (no video model).",
 "The drawn still image of the back of the photo with 1998; a slow 5% zoom in over 5 s. Nothing moves or changes.",
 [], [], "The same still, slightly closer.", "silence", script="C21", kind="still")
# ======================= CHAIN 9: MARGARET (frame C13) =======================
frame("C13", 9, "grand_hall", "hall", "hall", ["margaret", "emily"],
 "Medium shot, 50 mm, camera standing beside the front door and looking across the hall toward the open dining room doorway: in the RIGHT foreground, soft, EMILY in three-quarter view, head bowed, holding the old photograph low in her right hand with its back (the side with the handwriting and 1998) facing up. Behind Emily, in the middle distance, MARGARET has just come through the dining room doorway carrying a silver tray with the whole lemon tart and three small plates, facing the camera, still smiling; she is seen FULL LENGTH from head to feet, with the pale marble floor in front of her clearly visible. On the left, beside the front door, the round walnut table with the white lilies in the crystal vase (the only vase there). Kevin, Josh, Claire and Henry stand just outside the frame. Only Margaret and Emily are in this shot. " + NOBODY)
clip("C13a", 9, "frame:C13", 6, "Static camera.",
 "0-2 s: in the foreground Emily slowly turns the photo over in her hand so the picture side faces up again (the picture stays small and soft); at the same time Margaret walks two unhurried steps into the hall with the tray, smiling. 2-4 s: over Emily's shoulder Margaret sees the picture on the photo and stops dead. 4-6 s: her smile disappears and her face goes pale; she stares at the photo; the tray trembles slightly in her hands. Nobody speaks.",
 [], ["margaret", "emily"],
 "Margaret standing still in the middle distance, seen full length from head to feet with the marble floor in front of her, pale, holding the tray with the lemon tart, staring at the photo; Emily soft in the right foreground holding the photo picture side up.",
 "quiet hall", script="C22")
clip("C13b", 9, "prev", 6, "Static for the first 3 s with Margaret seen full length from head to feet and the marble floor in front of her in the frame, so the tray is clearly seen falling and hitting the floor; then a slow push in to a close-up of her face, and the floor leaves the frame.",
 "0-2 s: the tray slips from Margaret's hands and falls all the way down to the marble floor in front of her feet; the lemon tart breaks on the floor and the small plates clatter, all clearly visible in the frame. 2-3 s: Margaret does not look down; she keeps staring at the photo. 3-6 s: the camera moves in on her face and she whispers one word.",
 [("margaret", "Anna...")], ["margaret", "emily"],
 "Close-up of Margaret's pale face, staring at the photo; the floor and the broken tart are below the frame.",
 "a silver tray clattering on marble, then silence", objects="tray falls, tart on the floor (seen only while falling)", script="C23 (hook)")

# ---------- v6: who holds what at the START of each clip (so nothing appears, vanishes or doubles) ----------
HANDS = {
 "K1a": "Henry: ONE bottle of white wine held upright in one hand in front of his chest, exactly as in the start image; his other hand empty. Margaret: the wooden spoon in her right hand, left hand empty.",
 "K1b": "Henry: both hands empty, clasped behind his back. Margaret: the wooden spoon in her right hand, left hand empty. The wine bottle stands on the island where Henry set it.",
 "K2a": "Margaret: both hands empty (the spoon lies across the saucepan). Henry: both hands empty, behind his back.",
 "K2b": "Margaret: right hand flat on her chest, left hand empty. Henry: both hands empty, behind his back.",
 "K3": "Margaret: two fingers of her right hand touching the cooling rack. Henry: both hands empty, behind his back.",
 "H2a": "Kevin: the lilies held in front of his chest with both hands. Henry: one hand on the door handle, the other hand free at his side.",
 "H2b": "Kevin: the lilies held with both hands. Henry: one hand on the door handle or at his side, the other hand free.",
 "H2c": "Kevin: the lilies held with both hands. Henry: both hands empty.",
 "H3a": "Kevin: the lilies in his RIGHT hand. Emily: both hands empty, loosely clasped. Josh: both hands in his trouser pockets.",
 "H3b": "Kevin: the lilies held out in his RIGHT hand. Emily: both hands empty. Josh: both hands in his pockets.",
 "H4a": "Emily: the lilies in both hands. Kevin: both hands empty. Josh: both hands in his pockets.",
 "H4b": "Emily: hands empty (the lilies are in the vase). Kevin: hands empty. Josh: both hands in his pockets.",
 "H5": "Everybody's hands are empty; Josh's hands are out of his pockets.",
 "D1": "Henry: the ONE wine bottle in his right hand, pouring. Margaret: the turkey platter in both hands. Kevin, Emily, Josh: hands empty.",
 "D2a": "Everybody's hands are empty; the wine bottle stands on the sideboard; the glasses stand on the table.",
 "D2b": "Emily: her wine glass in her right hand. Everybody else: hands empty.",
 "D3a": "Everybody's hands are empty; the carving knife and fork lie on the platter; the glasses stand on the table.",
 "D3b": "Josh: the carving knife in his right hand, the carving fork in his left hand. Everybody else: hands empty.",
 "D4a": "Everybody's hands are empty; the serving fork lies on the platter; Margaret and Henry stand at the sideboard.",
 "D4b": "Margaret: the silver gravy boat in both hands. Kevin, Emily, Josh: hands empty or holding a fork while eating.",
 "D5": "Margaret: hands folded on her apron. Everybody else: hands empty or holding a fork.",
 "D6a": "Margaret: the small silver dish of stuffing in both hands. Kevin: hands empty. Emily and Josh: forks in their right hands.",
 "D6b": "Margaret: hands empty. Kevin: hands empty. Emily and Josh: forks in their right hands.",
 "D7a": "Kevin: his fork in his right hand. Emily and Josh: forks in their right hands. Margaret: hands empty, leaving.",
 "D7b": "Kevin: his fork in his right hand. Emily: her fork lying on her plate, hands empty. Josh: his fork in his right hand.",
 "D8": "Kevin: hands empty (his fork lies beside his plate). Emily: hands empty. Josh: his fork in his right hand.",
 "D9": "Kevin: hands empty beside his plate; the phone lies face up on his left side of the plate, the glass on his right side.",
 "D10": "Henry: the ONE wine bottle in his right hand (the sideboard has no bottle now). Emily: hands empty. Josh: his fork in his right hand.",
 "D11a": "Henry: the wine bottle in his right hand. Emily: hands empty on the table. Josh: his fork in his right hand.",
 "D11b": "Henry: the wine bottle in his right hand. Emily and Kevin: hands empty on the table. Josh: hands empty.",
 "D12": "Emily: her right hand on Kevin's left hand in the middle of the table. Josh: hand next to his glass. Henry: the wine bottle in his right hand.",
 "D13": "Emily and Josh: their glasses raised in their right hands. Henry: the wine bottle in his right hand.",
 "D20": "Henry: the wine bottle in his right hand. Emily, Josh, Kevin: hands empty; all glasses on the table.",
 "C0": "Claire: the envelope held in front of her chest as in the start image.",
 "C2a": "Claire: the envelope in both hands. Henry: one hand on the door exactly as in the start image.",
 "C2b": "Claire: the envelope in both hands. Henry: one hand on the door exactly as in the start image.",
 "C2c": "Claire: the envelope in both hands. Henry: one hand on the door.",
 "C3a": "Everybody's hands are empty; the glasses stand on the table.",
 "C3b": "Everybody's hands are empty; Josh's wine glass stands on the table in front of him.",
 "C4a": "Claire: the envelope in both hands. Josh: his glass of white wine in his right hand. Henry, Emily, Kevin: hands empty.",
 "C4b": "Claire: the envelope in both hands. Henry: right hand held out toward her coat. Josh: his glass in his right hand.",
 "C5a": "Claire: the envelope in both hands. Josh: his glass in his right hand. Others: hands empty.",
 "C5b": "Claire: the envelope in both hands. Josh: his glass in his right hand. Others: hands empty.",
 "C6": "Josh: his glass in his right hand, raised to chest height. Emily, Kevin: hands empty.",
 "C7a": "Claire: the envelope in both hands. Josh: his glass lowered in his right hand. Henry, Emily, Kevin: hands empty.",
 "C7b": "Claire: the envelope in both hands. Josh: his glass lowered in his right hand. Kevin: hands empty. Henry, Emily: hands empty.",
 "C8": "Claire: the envelope in both hands. Josh: his glass lowered in his right hand. Others: hands empty.",
 "C9a": "Claire: the envelope in both hands. Josh: his glass lowered in his right hand. Others: hands empty.",
 "C9b": "Claire: the envelope in both hands. Josh: his glass lowered in his right hand. Others: hands empty.",
 "C10": "Claire: the closed envelope in both hands. Josh: his glass lowered in his right hand. Others: hands empty.",
 "C11": "Claire: the photo held out in her right hand, the empty envelope in her left hand. Emily: hands empty. Josh: his glass in his right hand.",
 "C13a": "Emily: the photo in her right hand, back side up. Margaret: the silver tray with the lemon tart and three small plates in both hands.",
 "C13b": "Margaret: the silver tray in both hands. Emily: the photo in her right hand, picture side up.",
}
# objects that must never move by themselves, per set (Boris's rule is added to every clip in the renderer)
ANCHOR = {
 1: "the marble island, the wine bottle (once set down), the small dark oil bottle on the back counter by the range, the lemon tart on its cooling rack, the cutting board, the bowl of lemons, the folded towel, the copper saucepan on its trivet, the hanging copper pots",
 2: "the front door, the round walnut table, the crystal vase (and the lilies once in it), the staircase, the mother's portrait, the chandelier",
 3: "the table and every plate, glass, candlestick, flower arrangement, bowl and platter on it, the empty carved chair, the sideboard and everything on it",
 4: "the door, the brass doorbell button, the lanterns, the steps",
 5: "the front door, the door frame, the lanterns",
 6: "the table and every plate, glass, candlestick and flower arrangement on it, the empty carved chair, the sideboard",
 7: "the front door, the round walnut table, the crystal vase with the lilies, the staircase, the mother's portrait",
 9: "the front door, the doorway to the dining room, the staircase, the portrait",
}
for c in CLIPS:
    if c["kind"] == "omni":
        assert c["id"] in HANDS, c["id"]
        c["hands"] = HANDS[c["id"]]; c["anchor"] = ANCHOR[c["chain"]]

KEPT = {"h1b": "Josh at the window: Kevin's car arrives. JOSH: \"He's here. Early.\" (kept from the draft)",
        "c2": "Henry opens the door to Claire (kept from the draft, no new money)"}
ORDER = ["C0(teaser)", "K1a", "K1b", "K2a", "K2b", "K3", "h1b", "H2a", "H2b", "H2c", "H3a", "H3b", "H4a", "H4b", "H5",
         "D1", "D2a", "D2b", "D3a", "D3b", "D4a", "D4b", "D5", "D6a", "D6b", "D7a", "D7b", "D8", "D9",
         "D10", "D11a", "D11b", "D12", "D13", "C0", "D20", "c2", "C2a", "C2b", "C2c", "C3a", "C3b",
         "C4a", "C4b", "C5a", "C5b", "C6", "C7a", "C7b", "C8", "C9a", "C9b", "C10", "C11", "C12f", "C12b", "C13a", "C13b"]

CHAINS = {1: "Кухня", 2: "Приезд Кевина", 3: "Ужин", 4: "Клэр на крыльце", 5: "Генри и Клэр у двери",
          6: "Генри зовёт Эмили", 7: "Холл с Клэр", 8: "Фото", 9: "Маргарет роняет поднос"}

if __name__ == "__main__":
    out = dict(title="The Other Daughter, part 1 (v6, final for approval)", wardrobe=W, voices=VOICE, sets=SET, table=TABLE,
               light=LIGHT, nobody=NOBODY, frames=FRAMES, clips=CLIPS, kept=KEPT, order=ORDER, chains=CHAINS)
    json.dump(out, open(os.path.join(ROOT, "scenes/other-daughter-1-v6.json"), "w"), ensure_ascii=False, indent=1)
    secs = [c["seconds"] for c in CLIPS]
    print(len(FRAMES), "frames", len(CLIPS), "clips", sum(secs), "s", min(secs), max(secs))

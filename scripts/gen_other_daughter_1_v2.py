import json
W_EM="warm coral silk blouse, cream tailored trousers, small delicate silver necklace and earrings, long golden hair loose"
W_KE="midnight-blue suit, white shirt, dark navy tie, gold mechanical watch on the left wrist"
W_KE_COAT=W_KE+", over it a long dark charcoal wool overcoat"
W_JO="navy crew-neck sweater over a light-blue collared shirt, brown wool jacket"
W_HE="charcoal suit with dark waistcoat, white shirt, dark tie, bare hands (no gloves)"
W_HE_G="charcoal suit with dark waistcoat, white shirt, dark tie, white cotton serving gloves"
W_MA="dark gray formal staff dress with a white collar, hair in a neat low bun"
W_CL="dark green wool coat buttoned, cream knit sweater under it, dark jeans, worn brown leather bag on her right shoulder"
NOBODY="Nobody else is in the frame or in the room: no cooks, no guests, no other staff, no extra people in the background, every person appears only once."

SET={
"kitchen":"KITCHEN LAYOUT (fixed for the whole scene): large cream-colored mansion kitchen. One side: a wide window with white mullions showing a deep-blue dusk garden, a marble island in front of it. Opposite side: a professional range with copper pots hanging above it and a copper hood. Pendant brass lamps over the island. On the island: a finished lemon tart on a cooling rack, a cutting board, a bowl of lemons. Only Margaret and Henry work here tonight.",
"hall_door":"HALL, CAMERA LOOKING TOWARD THE FRONT DOOR (fixed): tall dark-wood double front door with narrow glass side windows; through the glass a deep-blue dusk and two warm brass lanterns outside; to the left of the door a small round walnut table with a crystal vase; pale marble floor with a dark red runner rug; white wall paneling. No staircase, no large painting in this direction.",
"hall_stairs":"HALL, CAMERA LOOKING TOWARD THE STAIRCASE (fixed): a wide curved staircase with a dark wooden banister and a red-patterned stair runner; on the wall beside the foot of the stairs hangs ONE large oil portrait in a gold frame of the family's late mother: an elegant blonde woman about 55 in a navy dress. Pale marble floor, white wall paneling, a crystal chandelier above.",
"dining_kevin":"DINING ROOM, CAMERA LOOKING AT KEVIN'S SIDE (fixed): behind Kevin a white marble fireplace with a low fire and two gold-framed oil landscapes above it; long dark walnut table with white linen; only three place settings are used, at the near end of the table; the rest of the table is empty linen with candlesticks and low autumn flowers, all other chairs empty.",
"dining_emily":"DINING ROOM, CAMERA LOOKING AT EMILY AND JOSH'S SIDE (fixed): behind Emily and Josh tall white French windows with a deep-blue dusk view of the lawn and the sea; Emily sits on the left, Josh on the right; long dark walnut table with white linen; only three place settings are used, at this end of the table; all other chairs empty.",
"dining_wide":"DINING ROOM, WIDE (fixed seating): long dark walnut table with white linen and candles. Kevin sits alone on the fireplace side; Emily (left) and Josh (right) sit side by side opposite him with their backs to the tall French windows; only these three seats are used, at the end of the table nearest the camera; all other chairs are empty and the rest of the table holds only candlesticks and low autumn flowers. A sideboard with crystal decanters stands by the open door to the hall.",
"porch":"FRONT PORCH (fixed): pale limestone facade of the mansion, wide limestone steps, a tall dark-wood double front door, two brass lanterns glowing warm on either side of the door, a small brass doorbell button on the stone to the right of the door frame; trimmed boxwood and a deep-blue dusk garden behind.",
}
TABLE={"before":"TABLE STATE: before the meal — clean white plates, polished silver, glasses with water and white wine, candles lit, a whole roast turkey on a platter.",
"during":"TABLE STATE: in the middle of the meal — plates with turkey, mashed potatoes, green beans and gravy, half eaten; carved turkey on the platter; glasses half full; used napkins on laps.",
"after":"TABLE STATE: end of the meal — plates with leftovers and used cutlery laid across them, crumbs on the linen, crumpled napkins, glasses with a little wine left, the carved turkey mostly gone."}
L_KIT="warm evening kitchen light from the brass pendants, blue dusk in the window, a little steam from one pot"
L_HALL="early evening: warm chandelier and lamp light, deep-blue dusk in the windows"
L_DIN="warm candlelight and soft chandelier light, deep-blue dusk in the French windows"
L_POR="dusk: deep-blue sky, warm light from the two brass lanterns and the glowing windows"

S=[]
def shot(id,sec,cast,place,set_,light,wear,frame,move,action,lines=None,table=None,sound="quiet room tone",keep=False):
    S.append(dict(id=id,seconds=sec,cast=cast,place=place,set=SET.get(set_,""),light=light,wardrobe=wear,frame=frame,
                  table=TABLE.get(table,""),move=move,action=action,lines=lines or [],sound=sound,keep=keep))
# KITCHEN
shot("K1",12,["margaret","henry"],"kitchen","kitchen",L_KIT,{"margaret":W_MA,"henry":W_HE},
 "Wide shot at eye level from the kitchen doorway, 35 mm. Margaret stands at the marble island on the left third of the frame, stirring a saucepan, in three-quarter profile facing right. Henry has just entered on the right third, holding a bottle of red wine in his right hand, facing Margaret. Both full body to the knees, both faces clearly visible. Window with blue dusk in the background between them. "+NOBODY,
 "Static camera, then a very slow push in toward the two of them.",
 "Henry walks two steps to the island and sets the wine bottle down, then speaks dryly. Margaret stops stirring and turns her head to him in disbelief, the spoon still in her hand.",
 [["henry","Mr. Kevin called. He's coming. Early, he said."],["margaret","Early? Kevin? Thirty years, that boy was never early for anything."]],sound="soft kitchen sounds, a pot simmering")
shot("K2",10,["margaret","henry"],"kitchen","kitchen",L_KIT,{"margaret":W_MA,"henry":W_HE},
 "Medium over-the-shoulder shot, 50 mm: Henry's right shoulder and the back of his head soft in the right foreground; Margaret faces the camera three-quarter in the center, waist up, standing at the island; the lemon tart on a cooling rack in front of her on the marble. Behind her the window with blue dusk. "+NOBODY,
 "Static camera.",
 "Henry speaks with a perfectly straight face (he is seen from behind, his mouth not visible). Margaret laughs, then her smile fades as she looks down at the lemon tart and speaks softly.",
 [["henry","Then I'll count the silver twice."],["margaret","First Thanksgiving without Richard... I made his lemon tart anyway."]],sound="soft kitchen sounds")
shot("K3",8,["henry","margaret"],"kitchen","kitchen",L_KIT,{"margaret":W_MA,"henry":W_HE},
 "Reverse medium over-the-shoulder shot, 50 mm: Margaret's left shoulder and gray-blonde bun soft in the left foreground; Henry faces the camera three-quarter, waist up, right of center. Behind him the range with hanging copper pots and the copper hood (NOT the window). "+NOBODY,
 "Static camera.",
 "Henry looks at the tart, nods gently and speaks. Then Margaret turns away from him toward the range and quickly wipes her eyes with the back of her hand; Henry pretends not to see.",
 [["henry","Good. Somebody in this house should still do what he liked."]],sound="soft kitchen sounds")
# HALL arrival
shot("h1b",5,["josh"],"grand_hall","",L_HALL,{"josh":W_JO},"(kept from the draft)","","",[["josh","He's here. Early."]],keep=True)
shot("H2",10,["henry","kevin"],"front_porch","porch",L_POR,{"henry":W_HE,"kevin":W_KE_COAT},
 "Medium shot from just inside the open front door, looking OUT: Henry's back and right shoulder in the left foreground holding the open door; Kevin stands OUTSIDE on the top limestone step, facing the camera three-quarter, in a long dark charcoal overcoat over his suit, holding a bouquet of white lilies wrapped in paper in his left hand. Behind Kevin the lanterns and the blue dusk garden. "+NOBODY,
 "Static camera.",
 "Henry bows his head slightly and speaks. Kevin steps over the threshold into the house, smiling politely, keeps the lilies in his left hand while Henry helps him out of his overcoat from behind, and answers.",
 [["henry","Good evening, Mr. Kevin. Happy Thanksgiving. May I take your coat?"],["kevin","Henry. You haven't aged a day."]],sound="cool evening air, the door, footsteps on stone")
shot("H3",12,["kevin","emily"],"grand_hall","hall_door",L_HALL,{"kevin":W_KE,"emily":W_EM},
 "Medium two-shot, 40 mm, camera looking toward the front door: Kevin on the left in his suit (no overcoat), facing right in three-quarter, holding the white lilies out a little awkwardly; Emily on the right facing him in three-quarter, about one meter away, her hands empty. Both waist up, both faces visible. The closed front door with lanterns behind the glass in the background between them. "+NOBODY,
 "The camera starts centered on Kevin and slowly drifts right to settle on Emily while she answers.",
 "Kevin offers the lilies, unsure of himself. Emily takes the flowers, pauses, then gives a small warm smile.",
 [["kevin","These are... I didn't know what you like anymore. So, lilies."],["emily","I hate lilies. Mom loved them. Thank you, Kevin."]])
shot("H4",10,["kevin","josh"],"grand_hall","hall_stairs",L_HALL,{"kevin":W_KE,"josh":W_JO},
 "Medium over-the-shoulder shot, 50 mm, camera looking toward the staircase: Kevin's right shoulder and the back of his head soft in the left foreground; Josh stands at the foot of the staircase facing the camera three-quarter, waist up, hands in his pockets. The portrait of the mother is NOT in this frame (it is further left, out of frame). "+NOBODY,
 "Static camera.",
 "Kevin nods once, formally. Josh answers dryly without taking his hands out of his pockets. Kevin shrugs and answers easily.",
 [["kevin","Josh."],["josh","Kevin. You're early. That's new."],["kevin","Left the city at noon. Traffic on ninety-five, you know."]])
shot("H5",5,["kevin"],"grand_hall","hall_stairs",L_HALL,{"kevin":W_KE},
 "Medium shot, 50 mm: Kevin alone in profile on the left, looking up at the large gold-framed oil portrait of his late mother hanging on the wall beside the staircase on the right of the frame (elegant blonde woman about 55 in a navy dress). "+NOBODY,
 "Very slow push in.","Kevin's polite smile fades for a moment as he looks at the portrait. Nobody speaks.",sound="quiet hall, a clock ticking")
# DINING
shot("D1",6,["emily","josh","kevin","henry","margaret"],"dining_room","dining_wide",L_DIN,{"emily":W_EM,"josh":W_JO,"kevin":W_KE,"henry":W_HE_G,"margaret":W_MA},
 "Wide shot, 28 mm, from the far end of the table: Kevin seated on the left side (fireplace side), Emily and Josh seated on the right side with the windows behind them; Henry stands behind Emily pouring white wine into her glass; Margaret sets the whole roast turkey on its platter in the middle of the three place settings. Exactly five people. No lilies in this room (they stay in the hall). "+NOBODY,
 "Very slow push in.","Henry pours; Margaret sets down the turkey; candle flames flicker. Nobody speaks.",table="before",sound="soft clinking of glass and silver")
shot("D2",10,["emily","kevin","josh"],"dining_room","dining_emily",L_DIN,{"emily":W_EM,"josh":W_JO,"kevin":W_KE},
 "Medium shot, 40 mm: Emily stands at her place at the table holding up a glass of white wine, facing the camera three-quarter; Josh seated to her right looking up at her; in the left foreground Kevin's shoulder and his raised glass, soft. Windows with blue dusk behind Emily and Josh. "+NOBODY,
 "Static, then the camera slowly tilts down to the glasses as all three clink them over the candles.",
 "Emily raises her glass with a warm, slightly emotional smile and speaks; then Kevin and Josh raise their glasses and all three clink glasses.",
 [["emily","Dad hated speeches, so I'll be quick. To Dad. And to Wednesdays."]],table="before",sound="glasses clinking")
shot("D3",12,["josh","emily"],"dining_room","dining_emily",L_DIN,{"emily":W_EM,"josh":W_JO},
 "Medium two-shot, 40 mm: Josh stands at the table carving the turkey on its platter with a carving knife and fork, grinning; Emily sits beside him on the left, looking up at him and starting to laugh. Both faces visible. Windows behind them. "+NOBODY,
 "Static camera.",
 "Josh carves and grins at the memory while he talks. Emily laughs and answers while she laughs.",
 [["josh","Remember the year he decided to carve it himself? With the shipyard laser measure?"],["emily","Every slice exactly two centimeters. Forty minutes. Everything was cold."]],table="during",sound="carving knife, soft laughter")
shot("D4",10,["kevin","margaret","emily"],"dining_room","dining_kevin",L_DIN,{"kevin":W_KE,"margaret":W_MA,"emily":W_EM},
 "Medium over-the-shoulder shot, 50 mm: Emily's left shoulder and golden hair soft in the right foreground; Kevin seated facing the camera three-quarter, laughing; Margaret stands just behind Kevin's left shoulder holding a silver gravy boat. Fireplace and landscapes behind them. "+NOBODY,
 "Static camera.",
 "Kevin laughs sincerely and shakes his head while he talks. Margaret sets the gravy boat on the table and confesses with a straight face.",
 [["kevin","And he made us say it was the best turkey of our lives."],["margaret","It was terrible. I made a second one in the kitchen."]],table="during")
shot("D5",5,["emily","josh","kevin","henry"],"dining_room","dining_wide",L_DIN,{"emily":W_EM,"josh":W_JO,"kevin":W_KE,"henry":W_HE_G},
 "Wide shot, 28 mm, from the sideboard corner: the three at the near end of the table laughing — Kevin on the fireplace side, Emily and Josh opposite; Henry by the sideboard in the background allowing himself a tiny smile. Exactly four people. "+NOBODY,
 "Static camera.","Everyone laughs; Henry almost smiles. Nobody speaks words.",table="during",sound="warm laughter")
shot("D6",12,["kevin","margaret"],"dining_room","dining_kevin",L_DIN,{"kevin":W_KE,"margaret":W_MA},
 "Medium two-shot, 40 mm: Kevin seated facing the camera three-quarter; Margaret standing at his left, leaning in, putting a slice of turkey on his plate with silver serving tongs; both faces clearly visible. Fireplace behind them. "+NOBODY,
 "Static, then a very slow push in on Kevin's face during Margaret's line.",
 "Kevin looks at his plate, then up at Margaret, surprised and touched, and speaks. Margaret answers quietly and holds his gaze a moment too long. Kevin's smile freezes for a split second, then he looks down at his plate.",
 [["kevin","Still no onions in mine? You remember that?"],["margaret","I remember everything that ever happened in this house, Mr. Kevin."]],table="during")
shot("D7",12,["emily","kevin"],"dining_room","dining_emily",L_DIN,{"emily":W_EM,"kevin":W_KE},
 "Medium over-the-shoulder shot, 50 mm: Kevin's right shoulder and dark hair soft in the left foreground; Emily seated facing the camera three-quarter, waist up, her plate in front of her; windows with dusk behind her. Josh's chair is just out of frame on the right. "+NOBODY,
 "Static camera.",
 "Kevin asks with interest (seen from behind). Emily lights up and answers with passion, gesturing slightly with one hand.",
 [["kevin","So how's the foundation? Dad said you want to build a sailing school for kids."],["emily","Next summer. Twelve boats. Kids who've never even seen the ocean from a deck."]],table="during")
shot("D8",8,["kevin","emily"],"dining_room","dining_kevin",L_DIN,{"kevin":W_KE,"emily":W_EM},
 "Reverse medium over-the-shoulder shot, 50 mm: Emily's left shoulder and golden hair soft in the right foreground; Kevin seated facing the camera three-quarter, leaning back in his chair, his plate in front of him; fireplace behind him. "+NOBODY,
 "Static camera.","Kevin offers it casually, like it's nothing, with a generous open gesture.",
 [["kevin","Carver Marine could donate the boats. I'll bring it to the board."]],table="during")
shot("D9",5,["kevin"],"dining_room","dining_kevin",L_DIN,{"kevin":W_KE},
 "Close shot at table height, 50 mm: on the white linen beside Kevin's plate with half-eaten turkey lies his black phone face up; Kevin's right hand with the gold watch rests near it; his body in the midnight-blue suit soft on the right edge. In the soft background, across the table, the edge of a used plate and a half-full glass. "+NOBODY,
 "Static camera.","The phone screen lights up with a new message (no readable text); Kevin's hand calmly turns the phone face down without looking at it. Nobody speaks.",table="during",sound="a soft phone vibration on the table")
shot("D10",8,["emily","josh"],"dining_room","dining_emily",L_DIN,{"emily":W_EM,"josh":W_JO},
 "Medium two-shot, 40 mm: Emily seated on the left, Josh seated on the right beside her, both facing the camera three-quarter, both waist up, their half-eaten plates in front of them; windows with dusk behind them. Exactly two people, each appears once. "+NOBODY,
 "Static camera.",
 "Emily asks, touched, looking across the table. Josh, beside her, narrows his eyes and looks across the table at Kevin with quiet suspicion.",
 [["emily","You'd really do that?"]],table="during")
shot("D11",10,["kevin","emily"],"dining_room","dining_kevin",L_DIN,{"kevin":W_KE,"emily":W_EM},
 "Medium shot, 50 mm: Kevin seated facing the camera three-quarter, candlelight on his face, his right hand resting on the table; Emily's left arm in the coral silk sleeve enters from the right foreground across the table. Fireplace behind him. "+NOBODY,
 "Static, a very slow push in.",
 "Kevin speaks quietly and looks down. Emily's hand reaches across the table and squeezes his hand; Kevin looks up at her; she answers warmly from off screen.",
 [["kevin","I miss him too, Em. I just never knew how to say it."],["emily","Then stay for dessert. Margaret made his tart."]],table="during")
shot("D12",8,["josh","emily"],"dining_room","dining_emily",L_DIN,{"emily":W_EM,"josh":W_JO},
 "Medium two-shot, 40 mm: Josh seated on the right raising his wine glass with a playful grin; Emily seated on the left beside him, smiling; plates almost empty with used cutlery laid across them; windows with dusk behind. "+NOBODY,
 "Static camera.","Josh raises his glass jokingly and speaks; Emily laughs.",
 [["josh","To the lemon tart. The only thing this family never fights over."]],table="after",sound="warm laughter")
# PORCH / DOOR
shot("C0",8,["claire"],"front_porch","porch",L_POR,{"claire":W_CL},
 "Medium shot from the side of the porch, 40 mm, camera at the left end of the top step looking along the facade: Claire stands on the top step on the right third, in profile facing the door, an old paper envelope in her left hand. The background behind her is the open view of the limestone facade, a lantern, boxwood and the dusk garden — the door is at the right edge of the frame, not filling the background. "+NOBODY,
 "Very slow push in toward her face.",
 "Claire whispers to herself, takes a breath, then reaches out with her right hand and presses the small brass doorbell button on the stone beside the door.",
 [["claire","Come on, Claire. Four hours. Don't turn around now."]],sound="quiet evening outside, distant sea, then a doorbell chime")
shot("D13",5,["henry"],"dining_room","dining_wide",L_DIN,{"henry":W_HE_G},
 "Medium shot, 40 mm: Henry at the sideboard by the open door to the hall, facing the camera three-quarter, holding a wine bottle; behind him, soft, the end of the dining table after the meal with used plates and glasses. The family's chairs are out of frame. "+NOBODY,
 "Static camera.","Henry hears the doorbell, puts down the wine bottle, says the line toward the table (off screen) and walks out through the door to the hall.",
 [["henry","Excuse me."]],table="after",sound="a distant doorbell chime")
shot("c2",5,["henry","claire"],"front_porch","",L_POR,{},"(kept from the draft)","","",keep=True)
shot("C2",12,["claire","henry"],"front_porch","porch",L_POR,{"claire":W_CL,"henry":W_HE},
 "Medium over-the-shoulder shot from inside the doorway, 50 mm: Henry's left shoulder and dark-gray hair soft in the right foreground holding the open door; Claire stands OUTSIDE on the top step facing the camera three-quarter, waist up, the envelope held close to her chest; behind her the lanterns, the steps and the dusk garden (NOT the hall). "+NOBODY,
 "Static camera.",
 "Claire speaks quickly and nervously. Henry asks politely (seen from behind). Claire hesitates, then speaks softly.",
 [["claire","I'm sorry, I know it's a holiday. I need to see Emily Carver."],["henry","May I ask who is calling, miss?"],["claire","Please just tell her... it's about her father."]],sound="quiet evening outside")
shot("C3",12,["henry","emily","kevin"],"dining_room","dining_emily",L_DIN,{"henry":W_HE,"emily":W_EM,"kevin":W_KE},
 "Medium shot, 35 mm: Emily seated at her place facing the camera three-quarter; Henry bends down at her right side to speak into her ear; in the left foreground, soft, Kevin seated with his back half to camera. Plates after the meal. Windows with dusk behind. "+NOBODY,
 "Static, then the camera follows Kevin as he stands up.",
 "Henry speaks quietly into Emily's ear. Emily puts down her napkin and stands. Kevin stands up quickly, buttons his jacket and speaks.",
 [["henry","Miss Emily. A young lady at the door. She says it's about your father."],["kevin","I'll come with you."]],table="after")
shot("C4",10,["claire","henry","emily","kevin","josh"],"grand_hall","hall_door",L_HALL,{"claire":W_CL,"henry":W_HE,"emily":W_EM,"kevin":W_KE,"josh":W_JO},
 "Medium wide shot, 35 mm, camera looking toward the front door: Claire stands just inside the closed door in her buttoned green coat, holding the envelope; Henry stands beside her on the left, facing her; in the foreground, seen from behind and soft, Emily (left), Kevin (center) and Josh (right) walk toward them. Exactly five people, each appears once. The vase with the white lilies on the round table by the door. "+NOBODY,
 "Static camera.",
 "Henry gestures politely toward Claire's coat. Claire shakes her head and keeps her coat on, holding the envelope with both hands, and answers him.",
 [["henry","Miss, may I take your coat?"],["claire","No, thank you, Henry. I won't stay long."]])
shot("C5",12,["emily","claire"],"grand_hall","hall_stairs",L_HALL,{"emily":W_EM,"claire":W_CL},
 "Medium over-the-shoulder shot, 50 mm, camera looking toward the staircase: Claire's right shoulder in the green coat and her dark-blonde hair soft in the left foreground; Emily faces the camera three-quarter, waist up, in front of the staircase; the mother's portrait is out of frame. "+NOBODY,
 "Static, then a slow push in on Emily's face during Claire's line.",
 "Emily speaks kindly but carefully. Claire (seen from behind) pauses, breathes in, then says it. Emily's face goes still.",
 [["emily","I'm Emily. Do we... know each other?"],["claire","No. Not yet. Richard Carver was my father."]])
shot("C6",4,["emily","josh"],"grand_hall","hall_door",L_HALL,{"emily":W_EM,"josh":W_JO},
 "Medium two-shot, 40 mm, camera looking toward the front door side of the hall: Emily frozen on the left, Josh on the right holding a glass of white wine; both facing the camera three-quarter; the door is behind them. "+NOBODY,
 "Static camera.","Silence. Emily stares; Josh slowly lowers his glass. Nobody speaks.")
shot("C7",12,["kevin","claire"],"grand_hall","hall_door",L_HALL,{"kevin":W_KE,"claire":W_CL},
 "Medium two-shot, 40 mm, camera looking toward the front door: Kevin on the right steps forward, facing Claire in three-quarter, calm and polite like at a board meeting; Claire on the left in her green coat holding the envelope, facing the camera three-quarter. Both faces visible. "+NOBODY,
 "Static camera.",
 "Kevin speaks calmly and coolly. Claire ignores him and answers looking past him toward the camera, at Emily who is off screen.",
 [["kevin","Miss, it's a family holiday. Leave your number with Henry. Our lawyer will call you."],["claire","I didn't come for lawyers. I came to you. Everyone says you're the fair one."]])
shot("C8",8,["emily","henry"],"grand_hall","hall_door",L_HALL,{"emily":W_EM,"henry":W_HE},
 "Medium two-shot, 40 mm, camera looking toward the front door: Emily on the left facing the camera three-quarter, narrowing her eyes; Henry stands alone by the door on the right, in three-quarter profile, hands at his sides. Henry appears only once. "+NOBODY,
 "The camera starts on Emily and slowly pans right to settle on Henry's face.",
 "Emily notices something and speaks slowly. Henry keeps a perfectly still face, but his eyes drop to the floor.",
 [["emily","Wait. You called him Henry. Nobody told you his name."]])
shot("C9",10,["claire","kevin","emily"],"grand_hall","hall_stairs",L_HALL,{"claire":W_CL,"kevin":W_KE,"emily":W_EM},
 "Medium shot, 40 mm, camera looking toward the staircase: Claire in the center facing the camera three-quarter, holding the envelope; Kevin on the right edge in three-quarter profile, his face visible; Emily's left shoulder and golden hair soft in the left foreground. "+NOBODY,
 "Static camera.",
 "Claire's eyes flick to Kevin for a split second, then back to Emily as she speaks; Kevin's jaw tightens. Emily answers firmly (seen from behind).",
 [["claire","My mom... told me everything about this house."],["emily","My father had two children. Kevin and me."]])
shot("C10",8,["claire"],"grand_hall","hall_stairs",L_HALL,{"claire":W_CL},
 "Medium shot, 50 mm: Claire facing the camera three-quarter, waist up, holding the old paper envelope with both hands; staircase behind her. "+NOBODY,
 "Static camera.",
 "Claire takes one old photograph out of the envelope, keeps the empty envelope in her left hand, and holds the photo out toward the camera with a slightly shaking right hand while she speaks.",
 [["claire","Then tell me who this baby is. And look at the back."]])
shot("C11",6,["richard"],"grand_hall","hall_stairs",L_HALL,{},
 "Close insert, 85 mm: an old faded color photograph held in a woman's fingers with coral silk sleeves and a thin silver bracelet: in the photo a younger Richard Carver, about 44, in a plaid shirt, smiling warmly while holding a newborn baby. The hall soft and out of focus behind. "+NOBODY,
 "Very slow push in.","The fingers hold the photo still, a slight tremble. Nobody speaks.",sound="silence")
shot("C12",3,[],"grand_hall","hall_stairs",L_HALL,{},
 "Close insert, 85 mm: the back of the same old photograph held in the same woman's fingers with coral silk sleeves: faded handwriting in blue ink, unreadable, and the year 1998 written clearly. The hall soft behind. "+NOBODY,
 "Static camera.","The photo stays still; it is not turned over again. Nobody speaks.",sound="silence")
shot("C13",8,["margaret","emily"],"grand_hall","hall_stairs",L_HALL,{"margaret":W_MA,"emily":W_EM},
 "Medium shot from behind Emily, 40 mm: Emily's back and golden hair soft in the right foreground; Margaret in the middle distance coming from the dining room doorway carrying a silver tray with the lemon tart, facing the camera. "+NOBODY,
 "Static, then a slow push in on Margaret's face.",
 "Margaret stops dead, stares at the photo, goes pale; the tray slips from her hands and falls; she whispers one word.",
 [["margaret","Anna..."]],sound="a silver tray clattering on marble")
json.dump({"title":"The Other Daughter, part 1 (v2)","shots":S},open("/home/claude/pit-boss-studio/scenes/other-daughter-1-v2.json","w"),ensure_ascii=False,indent=1)
print(len(S), sum(s["seconds"] for s in S if not s["keep"]), sum(1 for s in S if not s["keep"]))

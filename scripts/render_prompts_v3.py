import json
f=json.load(open("/home/claude/pit-boss-studio/scenes/other-daughter-1-v3.json"))
cast=json.load(open("/home/claude/pit-boss-studio/characters_photo/cast.json"))
N={k:v["name"].split()[0] for k,v in cast["characters"].items()}
V=f["voices"]
def frame_prompt(s):
    p=[s["frame"]]
    if s["set"]: p.append(s["set"])
    if s["table"]: p.append(s["table"])
    p.append("LIGHT: "+s["light"]+".")
    if s["wardrobe"]: p.append("CLOTHING IN THIS SHOT: "+"; ".join(f"{N[c]}: {w}" for c,w in s["wardrobe"].items())+".")
    return "\n".join(p)
def clip_prompt(s,p,i):
    t=[]
    if i>0: t.append("This shot continues directly from the previous shot: the start frame is its last frame.")
    t.append("CAMERA: "+p["move"])
    t.append("TIMELINE: "+p["timeline"])
    if p["lines"]:
        t.append("DIALOGUE in English, in exactly this order, with a short natural pause between lines and clear natural lip sync for whoever is facing the camera: "+" ".join(f'{k+1}) {N[w]}: "{l}"' for k,(w,l) in enumerate(p["lines"]))+" Nobody else speaks.")
        sp=[]
        for w,_ in p["lines"]:
            if w not in sp: sp.append(w)
        t.append("VOICES: "+"; ".join(V[w] for w in sp)+".")
    else:
        t.append("Nobody speaks.")
    t.append("Keep exactly the same people, faces, outfits, place, furniture and lighting as the start frame. Nobody new enters the frame, no person appears twice, objects in hands and on the table stay as they are unless the timeline says so. One continuous shot, no cuts.")
    t.append(f"SOUND: no music, no narration, only natural sound ({s['sound']}). No text on screen.")
    return "\n".join(t)
clips=[(s,p) for s in f["shots"] if not s["keep"] for p in s["parts"]]
tot=sum(p["seconds"] for _,p in clips)
out=["# «The Other Daughter», отрывок 1: подробные промпты v3 (20.12.2026)","",
"Здесь ровно те тексты, которые уйдут в модели.",
"- **КАДР** уходит в модель картинок (nano-banana 2.1). Программа сама добавляет к нему общий стиль (фотореализм, кино, 16:9), приметы героев из паспортов вместе с портретами-образцами, фото места и стоп-список (без текста, логотипов и реальных людей).",
"- **КЛИП** уходит в Omni вместе с кадром. В каждом клипе 5–8 секунд и посекундная раскладка: кто куда смотрит, что делает руками, что делают остальные в кадре. У каждой реплики описан голос говорящего.",
"- **Длинная сцена делится на клипы по 5–8 с.** Следующий клип начинается с последнего кадра предыдущего, поэтому люди, свет и предметы не меняются при переходе. Отдельная картинка для такого клипа не рисуется и денег не стоит.",
"- **Голоса.** Описание голоса задаёт манеру и интонацию. Сам тембр у каждого героя потом закрепляется одним и тем же голосом ElevenLabs: Эмили — Bella, Кевин — Eric, Джош — Chris, Генри — George, Маргарет — Matilda, Клэр — Jessica. Поэтому во всех сценах один герой звучит одинаково.","",
"## Голоса героев (одинаковые во всех промптах)","```"]+[V[k] for k in V]+["```","",
f"Новых планов {sum(1 for s in f['shots'] if not s['keep'])}, клипов {len(clips)}, всего {tot} с. Из черновика оставлены только h1b (Джош у окна) и c2 (Генри открывает дверь Клэр).","",
"Цена:",
f"- клипы {tot} с × $0,07 = ${tot*0.07:.2f};",
"- 33 кадра × $0,05 = $1,65, плюс перерисовка неудачных около $0,50;",
f"- запас на неудачные дубли 30%: около ${tot*0.07*0.3:.2f}.",
f"**Итого около ${tot*0.07*1.3+2.15:.2f}.** Omni снимает не больше 40 клипов в сутки, поэтому съёмка займёт 2 дня.",""]
for s in f["shots"]:
    if s["keep"]:
        out+=[f"## {s['id']}: оставлен из черновика",""]; continue
    sp=", ".join(N[c] for c in s["cast"]) or "без людей"
    out+=[f"## {s['id']}, в кадре: {sp}","","**КАДР**","```",frame_prompt(s),"```"]
    for i,p in enumerate(s["parts"]):
        name=s["id"]+("abc"[i] if len(s["parts"])>1 else "")
        out+=[f"**КЛИП {name}, {p['seconds']} с**","```",clip_prompt(s,p,i),"```"]
    out.append("")
open("/mnt/project-files/pit-boss/photo-version/other-daughter/part1-prompts-v3.md","w").write("\n".join(out))
print(tot, round(tot*0.07,2), round(tot*0.07*1.3+2.15,2))

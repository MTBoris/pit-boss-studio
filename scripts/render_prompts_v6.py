"""Render scenes/other-daughter-1-v4.json into the exact prompt texts (frames + clips) for review."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = json.load(open(os.path.join(ROOT, "scenes/other-daughter-1-v6.json")))
W, V, F, C = f["wardrobe"], f["voices"], f["frames"], f["clips"]
NAME = {"emily": "Emily", "kevin": "Kevin", "kevin_coat": "Kevin", "josh": "Josh", "henry": "Henry",
        "margaret": "Margaret", "claire": "Claire", "richard": "Richard"}
OMNI, IMG = 0.07, 0.0504
VERTEX = {"720p": 5792 * 17.5e-6, "1080p": 8688 * 17.5e-6, "4K": 17376 * 17.5e-6}
SHORT = {
 "emily": "39, long golden blonde hair, coral silk blouse, CREAM tailored trousers (never black or dark), silver bracelet on her right wrist",
 "kevin": "44, dark brown hair gray at the temples, small scar under his lower lip, midnight-blue suit, gold watch on his left wrist",
 "kevin_coat": "44, dark brown hair gray at the temples, small scar under his lower lip, long charcoal overcoat over a midnight-blue suit",
 "josh": "42, short beard, brown wool jacket over a navy sweater",
 "henry": "58, butler, dark-gray combed hair, charcoal suit, no gloves",
 "margaret": "61, housekeeper, gray-blonde low bun, navy cardigan, white apron",
 "claire": "28, shoulder-length reddish dark-blonde hair, dark green coat, brown crossbody bag, old tan envelope",
}
# Boris, 21.12.2026, verbatim - in every clip
ANCHOR_RULE = ("All stationary objects must remain physically anchored in their exact positions, with unchanged size, shape and orientation. "
               "Objects may move only through direct, visible physical interaction. No spontaneous sliding, rotation, resizing or morphing. "
               "Camera movement must preserve correct spatial relationships.")
FN = lambda cid: f"OD1-{cid}.mp4"
LAST = lambda cid: f"OD1-{cid}-last.png"
FR = lambda fid: f"OD1-frame-{fid}.png"
m = lambda x: f"${x:.2f}".replace(".", ",")


def frame_prompt(fr):
    p = [fr["composition"]]
    if fr["set"]: p.append(fr["set"])
    if fr["table"]: p.append(fr["table"])
    p.append("LIGHT: " + fr["light"] + ".")
    wear = [f"{NAME[w]}: {W[w]}" for w in fr["people"] if w in W]
    if wear: p.append("CLOTHING AND LOOK: " + "; ".join(wear) + ".")
    return "\n".join(p)


def clip_prompt(c, prev):
    t = []
    if c["start"] == "prev":
        t.append("START: this clip continues the same action of the previous clip without any cut: its first frame is exactly the start image, which is the last frame of the previous clip. Continue from that exact image with no jump in people, objects, light or camera position. At the start: " + prev["end"])
    elif c["start"].startswith("last:"):
        t.append("START: this clip continues the same action of the previous shot without any cut: its first frame is exactly the start image, which is the last frame of that shot. At the start: Henry has just opened the front door to Claire, who stands on the porch.")
    else:
        t.append("START: a new shot. Its first frame is exactly the start image; everything visible in it stays as it is unless the action says otherwise.")
    if c["people"]:
        t.append("PEOPLE (exactly as in the start image, each appears once, same face, height and build): " + "; ".join(f"{NAME[w]} ({SHORT[w]})" for w in c["people"]) + ".")
    if c.get("hands"):
        t.append("HANDS AT THE START: " + c["hands"] + " Nobody picks up, drops or holds anything that the action does not mention.")
    t.append("CAMERA: " + c["camera"])
    # no quotation marks in the prompt (Google: quotes make the model draw text); cue words become plain words
    act = re.sub(r"(?<![A-Za-z])'([^']+?)'(?![A-Za-z])", r"the words \1", c["timeline"])
    act = re.sub(r"(\d+(?:\.\d+)?)-(\d+(?:\.\d+)?) s:", r"[\1-\2s]", act)  # timecodes in the form Google's Omni guide uses
    t.append("ACTION: " + act)
    if c["lines"]:
        t.append("DIALOGUE in English, in this order, at a natural unhurried pace with natural pauses: "
                 + " ".join(f"{k + 1}) {NAME[w]} says: {l}" for k, (w, l) in enumerate(c["lines"]))
                 + (" The lines are spoken one after another, never at the same time: each character speaks only his or her own line, waits silently while the other speaks, and never repeats or mouths the other character's words." if len({w for w, _ in c["lines"]}) > 1 else "")
                 + " Only the designated speaker delivers dialogue. Other characters remain silent and perform their specified natural nonverbal actions and emotional reactions. No unintended dialogue or lip synchronization.")
        sp = []
        for w, _ in c["lines"]:
            if w not in sp: sp.append(w)
        t.append("VOICES: " + "; ".join(V[w] for w in sp) + ".")
    else:
        t.append("Nobody speaks any words. Characters perform only their specified nonverbal actions; laughter and breathing are allowed where the action says so. No dialogue or lip synchronization.")
    if c.get("objects"):
        t.append("OBJECTS: " + c["objects"] + ".")
    t.append("END: " + c["end"])
    if c.get("anchor"):
        t.append("FIXED OBJECTS: " + c["anchor"] + ". " + ANCHOR_RULE)
    t.append("Keep the faces, ages, heights, body proportions, hair, clothes, jewelry, room, furniture sizes and light exactly as in the start image. Nobody new enters, no person appears twice, no extra reflections, no extra objects. One continuous shot, no cuts, realistic natural movement.")
    t.append(f"SOUND: natural sound only ({c['sound']}), no music, no narration. No subtitles, captions, logos or any on-screen text.")
    return "\n".join(t)


def main(out_path):
    om = [c for c in C if c["kind"] == "omni"]
    secs = sum(c["seconds"] for c in om)
    n_fr = len(F)
    clips_usd = secs * OMNI
    fr_usd = n_fr * IMG
    reserve = clips_usd * 0.3
    total = clips_usd + fr_usd + 0.5 + reserve
    film = sum(c["seconds"] for c in C) + 5 + 5 + 8
    KEEP = {"K1a", "C2b"}
    todo = [c for c in om if c["id"] not in KEEP]
    tsec = sum(c["seconds"] for c in todo)
    fr_new = n_fr - 1  # K1 is already drawn
    p720 = tsec * OMNI + fr_new * IMG
    p1080 = tsec * 0.104 + fr_new * IMG
    L = ["# «The Other Daughter», отрывок 1: окончательная версия v6 на утверждение (21.12.2026)", "",
         "Ничего не снято и не потрачено после теста. Сюжет и реплики те же, что в v5.", "",
         "## Что нового в v6", "",
         "1. **Ваше правило о неподвижных предметах** стоит дословно в каждом из 53 промптов клипов. Перед ним в каждом клипе перечислено, какие именно предметы в этой сцене не двигаются (на кухне бутылка, пирог, доска и т. д., за ужином тарелки, бокалы, телефон).",
         "2. **В каждом клипе строка «что у кого в руках в начале»** (HANDS AT THE START). Так модели не из чего выдумать вторую бутылку, лишний бокал или пропавший конверт.",
         "3. **С последнего кадра начинается только продолжение того же действия.** Новый ракурс или новая сцена начинается со своего нарисованного кадра. Это уже так было устроено в v5, я перепроверил программой все 41 клип-продолжение: ни один не переходит в другую сцену. В тексте каждого промпта это теперь сказано прямо.", "",
         "## Что я нашёл при повторной проверке и исправил", "",
         "| Клип | Ошибка в v5 | Исправление в v6 |", "|---|---|---|",
         "| K1b | В тесте Маргарет не положила ложку, хотя так было написано | Действие расписано точнее и раньше: кладёт ложку поперёк кастрюли и отпускает, руки пустые |",
         "| K1b | Отрезки времени накладывались (1–6 с и 6–7 с, при этом ложку кладёт в 5,5 с) | Отрезки 0–1, 1–5,5, 5,5–7 с без наложений |",
         "| K1a, K1b | На кадре K1 у плиты стоит маленькая тёмная бутылка масла, а в промпте «ровно одна бутылка» — модель могла её убрать или спутать | Сказано: одна бутылка вина, бутылка масла у плиты — не вино, стоит на месте |",
         "| D4a | Две подписи времени (2–8 с и 5–8 с) — модель могла понять как два разных эпизода | Действие Маргарет на заднем плане описано как «в это же время, в последние 3 секунды реплики» |",
         "| K3 | «Тёмное окно» — на кухне окно с синими сумерками | Названо то же окно, что в описании кухни: слева за островом |",
         "| D1 → D2a | Генри после разлива уходил к буфету с бутылкой или без — не сказано | Генри ставит бутылку на буфет, руки пустые |",
         "| Столовая | На буфете в описании стоит бутылка, а Генри потом держит ещё одну — могло стать две | В комнате ровно одна бутылка вина: когда она у Генри, на буфете бутылки нет |",
         "| D2b | Бокалы «опущены», но не сказано куда | Все трое ставят бокалы на стол |",
         "| D3b | В конце Джош «садится», а в действии этого нет | Джош кладёт нож и вилку на блюдо и садится |",
         "| D6, D9 | «Слева от тарелки» — непонятно, от кого слева | Телефон с левой стороны от Кевина (ближе к камере), бокал справа от него |",
         "| D11b | Эмили дотягивается до руки Кевина через широкий стол — так не бывает | Кевин сам двигает левую руку (с часами) к середине стола, Эмили наклоняется навстречу |",
         "| D11b → D12 | Тарелки внутри одного непрерывного плана вдруг становились «почти пустыми» | Тарелки не меняются до конца ужина; «поздний» стол только в новом кадре C3, через несколько минут |",
         "| D13 → D20 | Бокалы оставались в руках у Эмили и Джоша | В начале D13 они ставят бокалы на стол |",
         "| C12f / C12b | Лицевая и оборотная сторона могли получиться разными фотографиями | Оборот: та же фотография, того же размера, с тем же загнутым уголком |", "",
         "## Тест 21.12 (потрачено $2,44 из $5)", "",
         "- **K1b начинался с последнего кадра K1a.** Я сравнил кадры: разница между последним кадром K1a и первым K1b меньше, чем между двумя соседними кадрами внутри клипа (3,1 против 3,3). Бутылка уехала сама уже внутри K1a, после того как Генри её поставил, и немного доехала в K1b. Ровно от этого ваше правило.",
         "- **Маска (бесплатно).** В K1a бутылка теперь стоит на месте всё время, следов не видно: test-v5/K1a-voiced-masked.mp4. В K1b маска оставляет следы: камера там наезжает, и Генри заходит в зону маски, поэтому видно край пиджака и размытый край стола. Чисто это не исправить.",
         f"- **Поэтому предлагаю:** K1a оставить с маской, K1b переснять в общей съёмке с последнего кадра исправленного K1a и с новым правилом ({m(7 * OMNI)} в 720p).",
         "- **C2b** (Генри и Клэр) оставляем как есть.", "",
         "## Объём и цена полной съёмки", "",
         f"- Видеоклипов всего {len(om)} ({secs} с). Уже есть K1a и C2b, снимать {len(todo)} клип, {tsec} с.",
         f"- Нарисовать {fr_new} кадров (K1 уже есть), по $0,05.",
         "- Вставки с фото (лицо и оборот) — неподвижные картинки с приближением при монтаже, бесплатно.",
         f"- **720p:** {m(p720)} без переделок, с запасом 30% на дубли — до {m(p720 + tsec * OMNI * 0.3)}.",
         f"- **1080p:** {m(p1080)} без переделок, с запасом 30% — до {m(p1080 + tsec * 0.104 * 0.3)}. Цена $0,104 за секунду посчитана из вашей цифры $12 за миллион токенов; Google публикует только цену 720p, так что 1080p я не подтвердил.",
         "- Голоса ElevenLabs идут по вашей подписке, в лимит Gemini не входят.",
         "- **На декабрь осталось $27,42 из $100.** Полная съёмка с запасом в него не помещается. Варианты: начать 1 января (лимит снова $100) или поднять лимит декабря — это только по вашему «да».",
         f"- Omni даёт 40 клипов в сутки, а нужно {len(todo)}, поэтому съёмка займёт 2 дня.",
         f"- Длина отрывка без заставки и «Previously» около {film // 60}:{film % 60:02d}.", "",
         "## Как я проверяю каждый клип при съёмке", "",
         "- После каждого клипа вырезаю последний кадр и смотрю его в полном размере.",
         "- Сверяю с пунктом END: кто где стоит, что у кого в руках, сколько бутылок и бокалов, на месте ли предметы.",
         "- Если что-то не так, следующий клип не снимаю, пока не поправлю.", "",
         "## Как читать промпты", "",
         "Каждый промпт клипа идёт по порядку: START (с какой картинки начинается) → PEOPLE (кто в кадре) → HANDS AT THE START (что у кого в руках) → CAMERA → ACTION по секундам → DIALOGUE и VOICES (или «никто не говорит») → OBJECTS → END → FIXED OBJECTS с вашим правилом → общие правила → SOUND.", "",
         ]
    L += ["## Голоса героев (не менялись)", "```"] + [V[k] for k in V] + ["```", "",
         "## Порядок съёмки", "",
         "Снимаем по цепочкам, внутри цепочки строго по порядку: следующий клип ждёт, пока я проверю последний кадр предыдущего. Сначала рисуются все 13 кадров, и я показываю их вам.", ""]
    chains = {}
    for c in C: chains.setdefault(c["chain"], []).append(c)
    for ch, cl in chains.items():
        L.append(f"{ch}. {f['chains'][str(ch)]}: " + " → ".join(c["id"] for c in cl))
    L += ["", "## Порядок в фильме", "", " → ".join(f["order"]), ""]
    prev = None
    for ch, cl in chains.items():
        L += [f"## Цепочка {ch}. {f['chains'][str(ch)]}", ""]
        for c in cl:
            if c["start"].startswith("frame:"):
                fr = F[c["start"][6:]]
                who = ", ".join(NAME[p] for p in fr["people"]) or "без людей"
                L += [f"### КАДР {fr['id']} → файл {FR(fr['id'])} (рисуется, в кадре: {who})", ""]
                if fr.get("note"): L += [fr["note"], ""]
                L += ["```", frame_prompt(fr), "```", ""]
            if c["start"] == "prev":
                src = f"{LAST(prev['id'])} — последний кадр принятого клипа {FN(prev['id'])}"
            elif c["start"].startswith("last:"):
                src = "OD1-c2-last.png — последний кадр оставленного клипа c2 (рисовать не нужно)"
            else:
                src = FR(c["start"][6:])
            if c["kind"] == "still":
                L += [f"### ВСТАВКА {c['id']}, {c['seconds']} с (сценарий: {c['script']}) — без видеомодели", "",
                      f"Картинка {src}, медленное приближение на 5% при монтаже. Денег не стоит.", ""]
            else:
                done = " — УЖЕ СНЯТ В ТЕСТЕ, не снимаем" if c["id"] in ("K1a", "C2b") else ""
                L += [f"### КЛИП {c['id']}, {c['seconds']} с, 720p (сценарий: {c['script']}){done}", "",
                      f"- Начальный кадр: {src}.", f"- Результат: {FN(c['id'])}; его последний кадр {LAST(c['id'])} — начало следующего клипа цепочки." , "",
                      "```", clip_prompt(c, prev), "```", ""]
            prev = c
    L += ["## Где я отошёл от сценария и библии (без изменений с v4)", "",
          "- **Костюм Кевина** тёмно-синий, а по библии угольный, как у Генри. Так их не спутать.",
          "- **Маргарет** одета по библии: брюки, блузка, синий кардиган. Плюс белый фартук на весь вечер.",
          "- **Волосы Клэр** рыжевато-русые, как в оставленном клипе c2. По библии они тёмно-русые.",
          "- **Генри весь вечер без перчаток**, как в c2.",
          "- **Поваров в кухне нет**, хотя они есть в сценарии K1. Это ваше правило: никаких лишних людей.",
          "- **Сокращения и добавленные действия.** Убраны H1 и C1. Добавлены только действия без новых реплик: лилии в вазу, Генри впускает Клэр, гарнир и соусник, лицо Эмили перед фото.", ""]
    open(out_path, "w").write("\n".join(L))
    print(out_path, len(om), secs, round(clips_usd, 2), round(total, 2), film)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/pit-boss/photo-version/other-daughter/part1-prompts-v6.md")

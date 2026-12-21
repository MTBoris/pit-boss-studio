"""Render scenes/other-daughter-1-v4.json into the exact prompt texts (frames + clips) for review."""
import json, os, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = json.load(open(os.path.join(ROOT, "scenes/other-daughter-1-v5.json")))
W, V, F, C = f["wardrobe"], f["voices"], f["frames"], f["clips"]
NAME = {"emily": "Emily", "kevin": "Kevin", "kevin_coat": "Kevin", "josh": "Josh", "henry": "Henry",
        "margaret": "Margaret", "claire": "Claire", "richard": "Richard"}
OMNI, IMG = 0.07, 0.0504
VERTEX = {"720p": 5792 * 17.5e-6, "1080p": 8688 * 17.5e-6, "4K": 17376 * 17.5e-6}
SHORT = {
 "emily": "39, long golden blonde hair, coral silk blouse, silver bracelet on her right wrist",
 "kevin": "44, dark brown hair gray at the temples, small scar under his lower lip, midnight-blue suit, gold watch on his left wrist",
 "kevin_coat": "44, dark brown hair gray at the temples, small scar under his lower lip, long charcoal overcoat over a midnight-blue suit",
 "josh": "42, short beard, brown wool jacket over a navy sweater",
 "henry": "58, butler, dark-gray combed hair, charcoal suit, no gloves",
 "margaret": "61, housekeeper, gray-blonde low bun, navy cardigan, white apron",
 "claire": "28, shoulder-length reddish dark-blonde hair, dark green coat, brown crossbody bag, old tan envelope",
}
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
        t.append("START: this clip continues the previous clip without a cut, from its last frame. At the start: " + prev["end"])
    elif c["start"].startswith("last:"):
        t.append("START: this clip continues the previous shot without a cut, from its last frame: Henry has just opened the front door to Claire.")
    else:
        t.append("START: the start image.")
    if c["people"]:
        t.append("PEOPLE (exactly as in the start image, each appears once, same face, height and build): " + "; ".join(f"{NAME[w]} ({SHORT[w]})" for w in c["people"]) + ".")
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
    t.append("Keep the faces, ages, heights, body proportions, hair, clothes, jewelry, room, furniture sizes and light exactly as in the start image. Nobody new enters, no person appears twice, no extra reflections. Objects stay where they are unless the action says so. One continuous shot, no cuts, realistic natural movement.")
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
    L = ["# «The Other Daughter», отрывок 1: промпты v5 после двух аудитов (21.12.2026)", "",
         "Ничего не снято и не потрачено. Сюжет, реплики сценария v5 и оставленные клипы h1b и c2 не менялись.", "",
         "## Повторный аудит v5 (21.12): что исправлено", "",
         "| Замечание | Верно? | Что сделано |", "|---|---|---|",
         "| C8 → C9a: Генри пропадает | Да | Генри есть в C9a, C9b и C10 на заднем плане у двери, в описании конца каждого клипа он назван |",
         "| C7b: приближение уводит людей из кадра | Да | Приближение очень слабое, все пятеро вместе с Генри остаются в кадре |",
         "| D8 → D9: Эмили и Джош исчезают | Да | Они есть в списке людей D9, и сказано, что они уходят за верх кадра, когда камера наклоняется к столу. То же объяснение добавлено в C6 (Клэр и Генри) и C11 (все, кроме Эмили) |",
         "| C11: губы приоткрыты против «губы закрыты» | Да | Вместо этого «у неё перехватывает дыхание» |",
         "| C12b → C13a: Маргарет видит оборот | Да | В начале C13a Эмили переворачивает фото снова лицом вверх, и Маргарет видит снимок через её плечо |",
         "| C13b: лицо крупно и пирог у ног одновременно | Да | Первые 3 с камера стоит и видно, как падает поднос, потом наезд на лицо. В конце пирог ниже кадра |",
         "| C12f: Ричарду 44 или 46 | Проверил: 44 верно | По библии Ричарду 72 сейчас, значит в 1998 году ему было 44. Клэр 28 лет, она родилась в 1998-м. В v4 стояло 46 — это была моя ошибка |",
         "| Общая фраза про неговорящих | Да | Во всех клипах ваша формулировка. В клипах без слов: «никто не говорит, смех и дыхание там, где написано в действии» |",
         "| Формат 16:9 | Уже так | Кадры рисуются в 16:9 (config/style_photo.json), видео заказывается в 16:9 (scripts/omni_talk.py) |",
         "", "**Что я не смог подтвердить:**", "",
         "- **Цена Omni 1.2 ($12 за миллион токенов).** В копии страницы цен, которую я получил, есть только строка «Gemini Omni Flash, Gemini Omni 1.1 Flash» по $17,50. Строки Omni 1.2 там нет. Возможно, у меня устаревшая копия. Если ваша цифра верна, расчёт сходится: 365 с в 720p — $25,37, это почти наши $0,07 в секунду ($25,55).",
         "- **Seed.** В доступной мне части страницы «видео из картинки» параметра seed нет. Есть ли он в нашем Gemini API, можно узнать только запросом к API. Без вашего «да» я его не делаю.",
         "- **Тест замены голосов** на клипе с двумя говорящими — согласен, что он нужен до съёмки. Жду вашего «да».", "",
         "## Ответ на первый аудит, по пунктам", "",
         "Каждое замечание я проверил по файлу v4. Почти все верны, и я их исправил. С двумя я согласен частично, это помечено.", "",
         "| Клип | Замечание | Верно? | Что сделано в v5 |", "|---|---|---|---|",
         "| K2b → K3 | В конце K2b видно только плечо Генри | Да | K2b стал неподвижным планом на двоих, лицо Генри видно весь клип |",
         "| K3 | 11 слов за 3 с | Да | На реплику 5 с, Маргарет отворачивается после неё |",
         "| H2a | Приветствие за 4 с | Да | Клип 8 с, реплика 6 с с паузами |",
         "| H2b | Слишком много действий за 7 с | Да | Разделён: H2b — вход и реплика (6 с), H2c — снимают пальто, без слов (7 с) |",
         "| H3b | Поставить лилии за 1 с | Да | В H3b Эмили только берёт цветы и говорит. В вазу ставит в начале H4a, за 3 с |",
         "| D1 | Пятеро делают много сразу | Частично | Действия упрощены: Джош и Кевин сидят, Генри и Маргарет по одному действию |",
         "| D3a | Отрезан один кусок, а в конце два | Да | В конце один кусок |",
         "| D3b → D4a | Откуда индейка у Кевина | Да | В D3b индейка только у Эмили и Джоша; в D4a Кевин сам кладёт себе кусок |",
         "| D6b | Маргарет уходит за 1 с | Да | Клип 8 с, на уход 2 с |",
         "| D8 → D9 | Куда делся бокал | Да | В D8 Кевин ставит бокал справа от тарелки, в D9 он там и стоит |",
         "| D9 | Часы на правой руке | Да, моя ошибка | Телефон переворачивает левая рука с часами, как в библии |",
         "| D12 | 13 слов за 4 с | Да | На реплику 6 с, клип 8 с |",
         "| D20 | Неясно, с какого кадра | Да | У каждого клипа теперь указан файл начального кадра. D20 начинается с последнего кадра D13 |",
         "| C2a | Две реплики за 8 с | Да | Три клипа: C2a реплика Клэр, C2b вопрос Генри и ответ Клэр, C2c Клэр входит |",
         "| C8 → C9a | Камера уходит на Генри, лица остальных пропадают | Да | Камера только чуть приближается, Генри виден на заднем плане, все остаются в кадре. C9a без панорамы |",
         "| C12b | Запрет текста против надписи 1998 | Да | Оборот фото — неподвижная картинка с приближением при монтаже, без видеомодели (как советует аудит про CapCut). В промпте картинки надпись разрешена |",
         "| C12b → C13 | Фото снова лицом вверх без причины | Да | В C13 Эмили держит фото оборотом вверх, как в C12b |",
         "| C13 | Слишком много за 8 с | Да | Два клипа: C13a Маргарет видит фото и бледнеет, C13b поднос падает, «Anna…» |",
         "", "**Общие правила аудита:**", "",
         "- **Реплики без кавычек.** Верно: это прямо написано в рекомендациях Google (после имени двоеточие, кавычки не ставить). Сделано во всех клипах.",
         "- **Не описывать заново всю картинку.** Частично. Полные описания одежды из клипов убрал. Оставил короткую примету каждого героя (возраст, волосы, главное в одежде), чтобы модель не путала людей. Страница Google про видео из картинки при проверке не открылась целиком, поэтому эту часть я сверил не с ней, а с вашими правилами.",
         "- **Говорит только тот, чья реплика.** Добавлено в каждый клип (формулировка из повторного аудита).",
         "- **Темп речи.** Проверил программой все клипы: на реплику везде отведено не меньше 0,4 с на слово (не больше 2,5 слова в секунду, это спокойная речь).",
         "- **Последний кадр брать из реального клипа.** Согласен, так и будет. После каждого клипа я вырезаю его последний кадр, смотрю его в полном размере и сверяю с пунктом END. Если модель сделала иначе, сначала правлю промпт следующего клипа, потом снимаю.",
         "- **Тот же seed.** Есть ли seed у Omni в нашем API, я не проверял. Проверю по документации до съёмки и напишу.",
         "- **Голоса.** Тембр закрепляется заменой голоса через ElevenLabs: длительность и паузы она сохраняет. Клип, где говорят двое, нужно сначала разрезать на реплики. Эту часть программы я ещё не сделал. Проверю её на одном клипе, прежде чем снимать все.",
         "- **Начальный и конечный кадр сразу.** Не используем: конечных кадров до съёмки нет, а рисовать их — значит рисковать двумя разными лицами в одном клипе.", "",
         "## Цена: где аудит расходится с фактами", "",
         "- **Мы снимаем через Gemini API** (ключ в GitHub, запуск в Actions). Цена Omni 1.2 Flash там 720p — $0,07 за секунду, по блогу Google от 5 ноября 2026. Наш счётчик расходов считает по ней.",
         "- **На странице цен Vertex AI**, которую дал аудит, есть только Gemini Omni Flash и Omni 1.1 Flash, Omni 1.2 там нет. Цена указана в токенах. Если пересчитать, выходит примерно $0,10 за секунду 720p, $0,15 — 1080p и $0,30 — 4K.",
         "- **Цифры аудита** ($36,80 за 1080p и $73,61 за 4K) не совпадают ни с одной из этих цен. Откуда они, я не нашёл.",
         f"- **Если вы снимаете сами в Cloud Studio**, стоимость может считаться по Vertex: 720p около {m(secs*VERTEX['720p'])}, 1080p около {m(secs*VERTEX['1080p'])}, 4K около {m(secs*VERTEX['4K'])}. Это без дублей.",
         "- **Лимит 40 клипов в сутки** мы сами получили в нашем проекте (ошибка 429 «per day» 18 и 19 декабря). Для вашего проекта в Vertex он может быть другим, я его не проверял.", "",
         "## Объём и бюджет (через наш API, 720p)", "",
         f"- Кадров нарисовать: {n_fr}, по $0,05: {m(fr_usd)}. Перерисовка неудачных — около $0,50.",
         f"- Видеоклипов Omni: {len(om)}, все по 5–8 с, всего {secs} с: {m(clips_usd)}.",
         "- Ещё 2 вставки с фото (лицо и оборот) — неподвижные картинки с приближением при монтаже, бесплатно.",
         f"- Запас 30% на неудачные дубли: {m(reserve)}.",
         f"- **Итого до {m(total)}.** Без переделок {m(clips_usd + fr_usd)}.",
         "- На декабрь осталось $29,86 из $100. С 1 января лимит снова $100.",
         f"- Omni даёт 40 клипов в сутки, а нужно {len(om)}. Поэтому съёмка займёт 2 дня.",
         f"- Длина отрывка без заставки и «Previously» около {film // 60}:{film % 60:02d}. Сюда входят старые h1b и c2 и тизер C0.", "",
         "## Голоса героев (не менялись)", "```"] + [V[k] for k in V] + ["```", "",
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
                L += [f"### КЛИП {c['id']}, {c['seconds']} с, 720p (сценарий: {c['script']})", "",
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
    main(sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/pit-boss/photo-version/other-daughter/part1-prompts-v5.md")

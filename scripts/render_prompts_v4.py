"""Render scenes/other-daughter-1-v4.json into the exact prompt texts (frames + clips) for review."""
import json, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
f = json.load(open(os.path.join(ROOT, "scenes/other-daughter-1-v4.json")))
W, V, F, C = f["wardrobe"], f["voices"], f["frames"], f["clips"]
NAME = {"emily": "Emily", "kevin": "Kevin", "kevin_coat": "Kevin", "josh": "Josh", "henry": "Henry",
        "margaret": "Margaret", "claire": "Claire", "richard": "Richard"}
OMNI, IMG = 0.07, 0.0504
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
        t.append("START: this clip begins exactly on the last frame of the previous clip and continues it without a cut. At the start: " + prev["end"])
    elif c["start"].startswith("last:"):
        t.append("START: this clip begins exactly on the last frame of the previous shot (Henry has just opened the front door to Claire) and continues it without a cut.")
    else:
        t.append("START: the start image.")
    if c["people"]:
        t.append("PEOPLE IN THE SHOT (each appears once): " + "; ".join(f"{NAME[w]} ({W[w]})" for w in c["people"]) + ".")
    t.append("CAMERA: " + c["camera"])
    t.append("TIMELINE: " + c["timeline"])
    if c["lines"]:
        t.append("DIALOGUE in English, in exactly this order, with natural pauses and clear lip sync for whoever faces the camera: "
                 + " ".join(f'{k + 1}) {NAME[w]}: "{l}"' for k, (w, l) in enumerate(c["lines"])) + " Nobody else speaks.")
        sp = []
        for w, _ in c["lines"]:
            if w not in sp: sp.append(w)
        t.append("VOICES: " + "; ".join(V[w] for w in sp) + ".")
    else:
        t.append("Nobody speaks.")
    t.append("END OF THE CLIP: " + c["end"])
    t.append("Keep exactly the same faces, hair, clothes, room, furniture and light as in the start image. Nobody new enters the frame, no person appears twice, "
             "objects in hands and on the table stay as they are unless the timeline says so. One continuous shot, no cuts. Realistic natural movement.")
    t.append(f"SOUND: no music, no narration, only natural sound ({c['sound']}). No text, captions or logos on screen.")
    return "\n".join(t)


def main(out_path):
    secs = sum(c["seconds"] for c in C)
    n_fr = len(F)
    clips_usd = secs * OMNI
    fr_usd = n_fr * IMG
    reserve = clips_usd * 0.3
    total = clips_usd + fr_usd + 0.5 + reserve
    L = ["# «The Other Daughter», отрывок 1: промпты v4 по цепочкам (20.12.2026)", "",
         "Ничего не снято и не потрачено. Это ровно те тексты, которые уйдут в модели.", "",
         "## Как устроено", "",
         "- **Цепочка** начинается с одного нарисованного кадра. Каждый следующий клип начинается с последнего кадра предыдущего (как у вас с Халимом), поэтому склейки не видно, а люди, одежда, свет и предметы не меняются.",
         "- **Новый кадр рисуется только при смене угла камеры.** Так лица не «уплывают».",
         "- **Говорит и двигается только тот, кто виден в начале клипа.** Если человека нет в начальном кадре, модель придумывает новое лицо, поэтому в промптах камера ведёт только к тем, кто уже в кадре.",
         "- **В каждом клипе:** с чего начинается; кто в кадре и во что одет; движение камеры; посекундно, кто куда смотрит и что делает руками; что делают люди на заднем плане; реплики по порядку; голос каждого говорящего; чем клип заканчивается.",
         "- **Голоса.** Описание голоса в промпте задаёт манеру. Тембр потом закрепляется голосом ElevenLabs: Эмили — Bella, Кевин — Eric, Джош — Chris, Генри — George, Маргарет — Matilda, Клэр — Jessica.",
         "- **КАДР** уходит в модель картинок вместе с паспортными портретами героев. **КЛИП** уходит в Omni вместе с начальным кадром.", "",
         "## Что я сверил перед отправкой", "",
         "- **Реплики.** Каждая реплика сверена программой со сценарием v5 (01-story-and-part1.md): все на месте, лишних нет. «He's here. Early.» звучит в оставленном клипе h1b. Отличия только для произношения: «95» написано словами, тире заменены паузами.",
         "- **Кто в кадре.** Программа проверила, что каждый говорящий есть в своём клипе и что никто не появляется из ниоткуда в продолжении цепочки.",
         "- **Места за столом.** Кевин один со стороны камина, Эмили напротив него, Джош справа от Эмили (ближе к пустому стулу отца). В каждом кадре стороны расписаны с учётом, откуда смотрит камера.",
         "- **Предметы и состояние:**",
         "  - Лилии: Кевин приносит их → Эмили ставит их в вазу у входной двери → в сценах с Клэр они стоят в той же вазе. В столовой лилий нет.",
         "  - Пальто Кевина Генри снимает у двери. Дальше Кевин везде без пальто.",
         "  - Телефон Кевина лежит экраном вверх, загорается, Кевин его переворачивает. В следующем кадре он лежит экраном вниз.",
         "  - Стол: сначала чистые тарелки → еда на тарелках → под конец объедки и приборы поперёк тарелок. Чистых тарелок после еды нет.",
         "  - Джош берёт бокал вина из-за стола в холл и в холле медленно опускает его (сценарий C13).",
         "  - Генри весь вечер без перчаток, как в оставленном клипе c2.",
         "- **Посторонние.** В каждом кадре прямо сказано, кто в нём есть и что больше никого нет. Поваров тоже нет, хотя в сценарии K1 они были (ваше правило). Зеркал в столовой нет, чтобы не появлялись отражения.", "",
         "## Где я отошёл от сценария и библии (скажите, если не так)", "",
         "- **Костюм Кевина.** По библии он угольно-серый, как и у Генри. Я оставил тёмно-синий из черновика, чтобы их не путали.",
         "- **Маргарет.** В черновике было форменное платье. Теперь по библии: тёмные брюки, светлая блузка, синий кардиган, плюс белый фартук на весь вечер.",
         "- **Волосы Клэр.** По библии они тёмно-русые, а в оставленном клипе c2 рыжевато-русые. Описал как в c2, чтобы она не менялась от клипа к клипу.",
         "- **Сокращения.** Общий план холла (H1) и проход Генри к двери (C1) убраны. K7 (Маргарет вытирает глаза) вошёл в клип K3, C22 и C23 сняты одним клипом.",
         "- **Добавлены только действия, без новых реплик.** Эмили ставит лилии в вазу. Генри впускает Клэр в холл. Маргарет приносит гарнир и соусник. Перед фото — крупно лицо Эмили, которая смотрит на снимок.",
         "- **Фото.** Лицевая сторона фото рисуется отдельным кадром по паспорту Ричарда, а не придумывается моделью в клипе. Оборот с «1998» тоже отдельный кадр, без переворота.", "",
         "## Объём и цена", "",
         f"- Кадров для рисования: {n_fr}. Клипов: {len(C)}, все по 5–8 с, всего {secs} с.",
         "- Из черновика без новых денег: h1b (Джош у окна), c2 (Генри открывает Клэр), C0 повторяется как тизер в начале.",
         f"- Клипы: {secs} с × $0,07 = {m(clips_usd)}.",
         f"- Кадры: {n_fr} × $0,05 = {m(fr_usd)}. Перерисовка неудачных: около $0,50.",
         f"- Запас 30% на неудачные дубли: {m(reserve)}.",
         f"- **Итого до {m(total)}.** Без переделок около {m(clips_usd + fr_usd)}.",
         "- Omni снимает не больше 40 клипов в сутки, поэтому съёмка займёт 2 дня.",
         "- На декабрь осталось $29,86 из $100. Лимита декабря хватает на съёмку без переделок, но не на весь запас, а в январе лимит снова $100.", "",
         "## Голоса героев (одинаковые во всех клипах)", "```"] + [V[k] for k in V] + ["```", "",
         "## Порядок в фильме", "",
         " → ".join(f["order"]), ""]
    chains = {}
    for c in C: chains.setdefault(c["chain"], []).append(c)
    prev = None
    for ch, clips in chains.items():
        L += [f"## Цепочка {ch}. {f['chains'][str(ch)]}", ""]
        for c in clips:
            if c["start"].startswith("frame:"):
                fr = F[c["start"][6:]]
                who = ", ".join(NAME[p] for p in fr["people"]) or "без людей"
                L += [f"### КАДР {fr['id']} (рисуется, в кадре: {who})", ""]
                if fr.get("note"): L += [fr["note"], ""]
                L += ["```", frame_prompt(fr), "```", ""]
            if c["start"].startswith("last:"):
                L += ["### Начало: последний кадр оставленного клипа c2 (рисовать не нужно)", ""]
            L += [f"### КЛИП {c['id']}, {c['seconds']} с (сценарий: {c['script']})", "", "```", clip_prompt(c, prev), "```", ""]
            prev = c
    open(out_path, "w").write("\n".join(L))
    print(out_path, secs, round(clips_usd, 2), round(total, 2))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/mnt/project-files/pit-boss/photo-version/other-daughter/part1-prompts-v4.md")

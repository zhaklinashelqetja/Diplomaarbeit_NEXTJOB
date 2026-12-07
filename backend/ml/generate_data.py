"""
generate_data.py - builds training_reviews.csv: synthetic Albanian reviews.

Every review is put together from short sentences of the phrase bank below:
    optional opener + 0-3 topic sentences + optional neutral sentence
    + optional closer
Only the topic sentences give labels. Openers, closers and neutral
sentences carry no category on purpose: the model has to learn that
"Shume mire!" or "Erdhi per bojlerin" alone is not one of the 10 categories.

Run from backend/:   python3 -m ml.generate_data
Output:              ml/training_reviews.csv   (columns: text, labels)
                     labels = categories joined with "|", e.g. "punctual|rude"
"""
import csv
import os
import random

from ml.common import TOPICS

random.seed(42)
N_REVIEWS = 3000
OUT = os.path.join(os.path.dirname(__file__), "training_reviews.csv")

# topic -> (sentences saying it is good, sentences saying it is bad)
PHRASES = {
    "price": ([
        "Çmimi ishte i drejtë.",
        "Çmim i arsyeshëm.",
        "Çmim shumë i mirë për punën që bëri.",
        "Mori aq sa kishim lënë.",
        "Nuk kërkoi asnjë lek më shumë.",
        "Pagesa ishte korrekte.",
        "I lirë krahasuar me të tjerët.",
        "Më doli më lirë se sa e prisja.",
        "Ia vlente çdo lek.",
        "Çmimi ishte i ndershëm.",
        "Nuk ishte i shtrenjtë.",
        "S'na mori shumë para.",
        "Oferta ishte e qartë që në fillim dhe e mbajti.",
        "Çmim i mirë fort.",
        "Na bëri edhe një zbritje.",
        "Pagesë e drejtë, pa surpriza.",
        "Çmimi qe në rregull.",
        "Asht i lirë dhe korrekt me paret.",
        "Materialet i llogariti me çmimin e dyqanit.",
        "Nuk na e fryu çmimin.",
        "Korrekt me lekët.",
        "Çmim i volitshëm.",
    ], [
        "Shumë i shtrenjtë.",
        "Çmimi ishte tepër i lartë.",
        "Kërkoi shumë para për një punë të vogël.",
        "Në fund kërkoi më shumë se sa kishim folur.",
        "Na mori para shtesë pa na pyetur.",
        "Çmim i fryrë.",
        "Nuk ia vlente aq para.",
        "Pagova dyfish nga sa duhej.",
        "Shtrenjtë fort për atë që bëri.",
        "Na faturoi edhe gjëra që nuk i bëri.",
        "Çmimi ndryshoi kur mbaroi puna.",
        "E paguam shumë shtrenjtë.",
        "Nuk ishte aspak i lirë.",
        "Kërkoi 10 mijë lekë për gjysmë ore punë.",
        "Çmimi s'ishte i drejtë.",
        "Tepër para për kaq pak punë.",
        "Na vodhi me çmimin.",
        "Ma futi kot me paret.",
        "I kushtueshëm pa arsye.",
        "Na shtoi para për materiale që s'i pamë.",
        "Çmim i kripur.",
    ]),
    "punctuality": ([
        "Erdhi në kohë.",
        "Erdhi saktë në orën e caktuar.",
        "Ishte i përpiktë.",
        "Shumë i saktë me orarin.",
        "Erdhi edhe pak minuta para orës.",
        "Nuk u vonua fare.",
        "Pa asnjë minutë vonesë.",
        "Mbajti fjalën për orarin.",
        "E mbaroi punën brenda afatit.",
        "Erdhi në orën që u morëm vesh.",
        "Respektoi orarin e lënë.",
        "Gjithmonë në orar.",
        "Fiks në kohë.",
        "Ishte aty në orën tetë siç tha.",
        "E përfundoi në ditën që premtoi.",
        "Nuk na la me pritë.",
        "Asnjëherë s'u vonua.",
        "Erdh në orar.",
        "E përpiktë dhe e saktë.",
    ], [
        "U vonua shumë.",
        "Erdhi me vonesë.",
        "Erdhi dy orë më vonë.",
        "Na la të prisnim gjithë ditën.",
        "Nuk erdhi në kohë.",
        "Vonesë e madhe pa lajmëruar.",
        "E shtyu disa herë takimin.",
        "Tha që vjen në dhjetë dhe erdhi në drekë.",
        "Nuk e mbajti orarin.",
        "Puna zgjati shumë më tepër se sa tha.",
        "Nuk e mbaroi në afat.",
        "Gjithmonë me vonesë.",
        "Nuk erdhi fare në ditën e caktuar.",
        "Pritëm me orë të tëra.",
        "I papërpiktë me orarin.",
        "U vonua pa dhënë asnjë shpjegim.",
        "Erdhi tre ditë më vonë.",
        "Na la me pritë.",
        "Tha që vjen nesër, por erdhi pas disa ditësh.",
        "Vonoi gati një orë.",
        "Vonoi pa lajmëruar.",
    ]),
    "quality": ([
        "Punë shumë e mirë.",
        "Punë e pastër.",
        "Punoi me shumë kujdes.",
        "Gjithçka funksionon perfekt.",
        "Punë profesionale.",
        "E zgjidhi problemin që herën e parë.",
        "Mjeshtër i vërtetë.",
        "Puna doli shumë e bukur.",
        "Cilësi e lartë.",
        "E dinte mirë zanatin.",
        "Gjithçka u bë si duhet.",
        "Asnjë problem pas punës.",
        "Punë e mirë fort.",
        "Rezultati ishte i shkëlqyer.",
        "E gjeti defektin menjëherë.",
        "Pastroi pas vetes dhe gjithçka punon.",
        "Punë cilësore.",
        "Nuk ka më asnjë rrjedhje.",
        "I zoti në punën e tij.",
        "Nuk kemi pasur asnjë problem që atëherë.",
    ], [
        "Punë e keqe.",
        "Puna u bë keq.",
        "Problemi u përsërit pas disa ditësh.",
        "Nuk e rregulloi siç duhet.",
        "Punë e nxituar dhe e pakujdesshme.",
        "La pluhur dhe mbeturina kudo.",
        "Prapë kemi të njëjtin problem.",
        "U desh të thërrisnim dikë tjetër.",
        "Nuk dinte çfarë bënte.",
        "Punë e dobët.",
        "Prishi më shumë se sa rregulloi.",
        "Defekti nuk u zgjidh.",
        "Cilësi shumë e ulët.",
        "Gjithçka doli shtrembër.",
        "Nuk funksionon ende.",
        "Punë amatore.",
        "Iku pa e mbaruar punën.",
        "Pas një jave u prish prapë.",
        "Nuk ishte punë profesionale.",
    ]),
    "response": ([
        "U përgjigj shpejt.",
        "Më ktheu përgjigje brenda pak minutash.",
        "Erdhi po atë ditë që e thirra.",
        "Reagoi menjëherë.",
        "U përgjigj menjëherë në mesazh.",
        "E hapi telefonin që në herën e parë.",
        "Shumë i shpejtë në komunikim.",
        "Brenda një ore ishte këtu.",
        "Erdhi të nesërmen në mëngjes pasi i shkrova.",
        "Gjithmonë i gatshëm kur e thërrisja.",
        "Ktheu përgjigje edhe në darkë vonë.",
        "Komunikim i shpejtë dhe i qartë.",
        "Erdhi menjëherë për urgjencën.",
        "Nuk na la pa përgjigje.",
        "Reagim i shpejtë.",
        "Ma ktheu telefonin pas pak minutash.",
    ], [
        "U përgjigj shumë vonë.",
        "Nuk përgjigjej në telefon.",
        "Mezi e gjeta në telefon.",
        "Nuk ktheu përgjigje për disa ditë.",
        "Mesazhet i linte pa përgjigje.",
        "Iu deshën dy ditë për të më shkruar.",
        "Komunikim shumë i ngadaltë.",
        "E thirra disa herë dhe nuk ma ktheu.",
        "Shumë vështirë për ta kapur.",
        "Nuk reagoi fare.",
        "Pritëm një javë për një përgjigje.",
        "Asnjëherë nuk e hapte telefonin.",
        "Ofertën e dërgoi pas shumë ditësh.",
        "Nuk ishte i shpejtë në përgjigje.",
        "Mesazhin ma lexoi dhe s'u përgjigj.",
    ]),
    "manner": ([
        "Shumë i sjellshëm.",
        "Njeri shumë i mirë.",
        "I qetë dhe i durueshëm.",
        "Na shpjegoi gjithçka me durim.",
        "Shumë miqësor.",
        "Na foli me respekt.",
        "I edukuar dhe korrekt.",
        "Djalë fort i mirë.",
        "I buzëqeshur dhe i dashur.",
        "U soll shumë mirë me fëmijët.",
        "Na dha edhe këshilla të dobishme.",
        "I respektueshëm me të moshuarit.",
        "E sjellshme dhe shumë e mirë.",
        "Nuk ishte aspak i vrazhdë.",
        "Mirësjellje e rrallë.",
        "Na shpjegoi qartë çfarë duhej bërë.",
    ], [
        "Shumë i vrazhdë.",
        "I pasjellshëm.",
        "Foli ashpër.",
        "Na bërtiti.",
        "Nuk kishte fare durim.",
        "Sillej keq me ne.",
        "U nevrikos pa arsye.",
        "Arrogant dhe i pasjellshëm.",
        "Foli me zë të lartë.",
        "Nuk na respektoi.",
        "Tallej kur e pyesnim.",
        "Nuk ishte i sjellshëm.",
        "I ftohtë dhe pa respekt.",
        "Përdori fjalë të rënda.",
        "Sjellje shumë e keqe.",
    ]),
}

# sentences about the job itself: no opinion, so no category
NEUTRAL = [
    "Erdhi për të ndërruar bojlerin.",
    "E thirra për një problem me rrymën.",
    "Kishim një rrjedhje te lavamani.",
    "Punoi në banjë dhe në kuzhinë.",
    "Çmimin e caktuam në telefon.",
    "I dërgova foto të problemit në mesazh.",
    "Puna zgjati rreth dy orë.",
    "Ndërroi prizat dhe çelësat e dritave.",
    "Erdhi bashkë me një ndihmës.",
    "Materialet i blemë ne.",
    "Pagesën e bëmë me para në dorë.",
    "Lyejti dy dhoma.",
    "Montoi kondicionerin në dhomën e gjumit.",
    "E gjetëm në NextJob.",
    "Ishte hera e parë që e thërrisja.",
    "Riparoi derën e ballkonit.",
    "Puna ishte në katin e katërt.",
    "Erdhi të shtunën.",
]

# general mood, no category
OPENERS = {
    "good": ["Shumë i kënaqur.", "Përvojë e mirë.", "Shumë mirë!", "Super!",
             "Bravo!", "Jam shumë e kënaqur.", "Gjithçka në rregull."],
    "bad":  ["Zhgënjim.", "Përvojë e keqe.", "Nuk jam i kënaqur.",
             "Keq fare.", "Nuk e prisja këtë."],
}
CLOSERS = {
    "good": ["E rekomandoj!", "Do ta thërras prapë.", "Faleminderit!",
             "Ju faleminderit për punën.", "Shumë faleminderit."],
    "bad":  ["Nuk e rekomandoj.", "Nuk do ta thërras më.",
             "Kujdes me këtë.", "Mos e thirrni."],
}


def strip_end(s):
    return s.rstrip(".!")


def join(parts):
    """Join sentences the way people write: ". ", ", ", " dhe " or " por "."""
    text = strip_end(parts[0][0])
    for (sent, mood), (_, prev_mood) in zip(parts[1:], parts):
        if mood and prev_mood and mood != prev_mood:
            sep = random.choice([". ", ", por ", " por "])
        else:
            sep = random.choice([". ", ". ", ", ", " dhe "])
        text += sep + strip_end(sent)
    return text + random.choice([".", ".", "!", ""])


def make_review():
    mood = random.choices(["good", "bad", "mixed"], weights=[60, 25, 15])[0]
    n_topics = random.choices([0, 1, 2, 3], weights=[12, 38, 33, 17])[0]

    parts, labels = [], []
    for topic in random.sample(list(TOPICS), n_topics):
        if mood == "mixed":
            side = random.choice(["good", "bad"])
        else:
            side = mood if random.random() < 0.9 else ("bad" if mood == "good" else "good")
        good, bad = PHRASES[topic]
        parts.append((random.choice(good if side == "good" else bad), side))
        labels.append(TOPICS[topic][0 if side == "good" else 1])

    tone = mood if mood != "mixed" else random.choice(["good", "bad"])
    if random.random() < 0.25:
        parts.insert(random.randint(0, len(parts)), (random.choice(NEUTRAL), None))
    if random.random() < 0.4 or not parts:
        parts.insert(0, (random.choice(OPENERS[tone]), tone))
    if random.random() < 0.4:
        parts.append((random.choice(CLOSERS[tone]), tone))
    return join(parts), "|".join(sorted(labels))


def main():
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["text", "labels"])
        for _ in range(N_REVIEWS):
            w.writerow(make_review())
    print(f"{N_REVIEWS} reviews written to {OUT}")


if __name__ == "__main__":
    main()

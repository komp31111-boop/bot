# KOD 1. Soha, muammolar va o'quv murojaatlari
# Dastlab True rejimida kodni sinang. Keyin False qilib o'z sohangizni kiriting.
NAMUNA_REJIMI = True

if NAMUNA_REJIMI:
    SOHA = "Oliy ta'lim (EduAI)"
    TOIFALAR = {
        "jadval": {
            "muammo": "Dars jadvali va vaqtlari",
            "tavsiya": "Guruhingizni tanlang va «Bugungi darslarim» yoki «Haftalik jadval» bo'limini tekshiring.",
            "misollar": [
                "bugun nechta para dars bor",
                "dars qachon boshlanadi",
                "haftalik dars jadvalini kormoqchiman",
                "qaysi xonada dars boladi",
                "bugungi darslarimni korsat",
                "ikkinchi para vaqti necha"
            ]
        },
        "guruh": {
            "muammo": "Guruhni tanlash yoki almashtirish",
            "tavsiya": "«Guruhni almashtirish» tugmasini bosib, o'zingizga mos guruhni tanlang.",
            "misollar": [
                "guruhimni almashtirmoqchiman",
                "boshqa guruhni tanlash kerak",
                "guruh notogri tanlangan",
                "guruhni qanday ozgartiraman",
                "yangi guruh qoshildimi",
                "guruhni saqlay olmayapman"
            ]
        },
        "yordam": {
            "muammo": "Bot bo'limlari va o'quv savollari",
            "tavsiya": "Kerakli bo'limni tanlang yoki savolingizni aniqroq yozib qoldiring.",
            "misollar": [
                "ai yordamchi qanday ishlaydi",
                "imtihonlar qachon boladi",
                "eslatmalar bolimi bormi",
                "nazorat ishi haqida malumot kerak",
                "botga qanday murojaat qilaman",
                "savolimga javob topa olmadim"
            ]
        }
    }
else:
    SOHA = input("Sohangiz nomi: ").strip()
    TOIFALAR = {}
    for i in range(3):
        nom = input(f"{i+1}-toifa kodi (masalan: bron): ").strip().lower()
        muammo = input("Muammo tavsifi: ").strip()
        tavsiya = input("Tasdiqlangan xavfsiz tavsiya: ").strip()
        misollar = [input(f"  {j+1}-murojaat: ").strip() for j in range(6)]
        TOIFALAR[nom] = {"muammo": muammo, "tavsiya": tavsiya, "misollar": misollar}

NAMUNALAR = [(m, t) for t, d in TOIFALAR.items() for m in d["misollar"]]
assert len(TOIFALAR) == 3 and len(NAMUNALAR) >= 18
assert all(len(d["misollar"]) >= 6 and d["tavsiya"] for d in TOIFALAR.values())
print("Soha:", SOHA, "| Toifalar:", list(TOIFALAR), "| Murojaatlar:", len(NAMUNALAR))
# KOD 2. 9-amaliy: tanish TF-IDF + Logistic Regression
import re
from sklearn.pipeline import make_pipeline
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression

def normallash(matn):
    matn = re.sub(r"[`ʻʼ‘’]", "'", matn.lower().strip())
    return re.sub(r"\s+", " ", matn)

matnlar = [m for m, t in NAMUNALAR]
toifalar = [t for m, t in NAMUNALAR]
klassifikator = make_pipeline(
    TfidfVectorizer(preprocessor=normallash,
                    analyzer="char_wb", ngram_range=(2, 4)),
    LogisticRegression(max_iter=1000, class_weight="balanced")
)
klassifikator.fit(matnlar, toifalar)

def nlp_tahlil(matn, chegara=0.43, farq_min=0.06):
    eht = klassifikator.predict_proba([matn])[0]
    tartib = eht.argsort()[::-1]
    kod = klassifikator.classes_[tartib[0]]
    eng = float(eht[tartib[0]])
    farq = float(eht[tartib[0]] - eht[tartib[1]])
    if eng < chegara or farq < farq_min:
        return {"toifa": "aniqlashtirish", "ball": round(eng, 3),
                "tavsiya": "Muammoni aniqlashtirish uchun operatorga murojaat qiling."}
    return {"toifa": kod, "ball": round(eng, 3),
            "tavsiya": TOIFALAR[kod]["tavsiya"]}

for m in [matnlar[0], matnlar[6], matnlar[12]]:
    print(m, "->", nlp_tahlil(m))

# KOD 3. ATT modeli uchun savol-javob matnlari va harf-tokenlar
# Bu yerda klassifikator emas, GENERATIV model o'qitiladi.
yozuvlar = []
for matn, toifa in NAMUNALAR:
    tavsiya = TOIFALAR[toifa]["tavsiya"]
    javob = "Assalomu alaykum. " + tavsiya
    yozuvlar.append(
        f"Murojaat: {normallash(matn)}\nToifa: {toifa}\n"
        f"Javob: {javob}\n###\n"
    )

korpus = "".join(yozuvlar) * 8  # kichik o'quv korpusini takrorlaymiz
belgilar = sorted(set(korpus))
belgi_id = {b: i for i, b in enumerate(belgilar)}
id_belgi = {i: b for b, i in belgi_id.items()}

def kodla(matn):
    # O'quv tokenizeri: yangi, lug'atda yo'q belgilarni bo'sh joyga almashtiradi.
    return [belgi_id.get(b, belgi_id[" "]) for b in matn]

def och(ids):
    return "".join(id_belgi[int(i)] for i in ids)

print("Korpus uzunligi:", len(korpus), "| Lug'at (harf-tokenlar):", len(belgilar))
print("Namuna:\n", yozuvlar[0][:180])
print("'salom' token IDlari:", kodla("salom"))

# KOD 4. O'zimiz yaratgan causal Transformer (ATT modeli)
import torch
from torch import nn
import torch.nn.functional as F

torch.manual_seed(42)
if not torch.cuda.is_available():
    torch.set_num_threads(2)
QURILMA = "cuda" if torch.cuda.is_available() else "cpu"
KONTEKST = 128
OLCHAM = 64

class TransformerBlok(nn.Module):
    def __init__(self):
        super().__init__()
        self.norm1 = nn.LayerNorm(OLCHAM)
        self.attention = nn.MultiheadAttention(OLCHAM, num_heads=4, batch_first=True)
        self.norm2 = nn.LayerNorm(OLCHAM)
        self.ff = nn.Sequential(nn.Linear(OLCHAM, 4 * OLCHAM),
                                nn.ReLU(), nn.Linear(4 * OLCHAM, OLCHAM))

    def forward(self, x):
        vaqt = x.size(1)
        # True: kelajakdagi tokenni ko'rish TAQIQLANGAN.
        niqob = torch.triu(torch.ones(vaqt, vaqt, device=x.device,
                                      dtype=torch.bool), diagonal=1)
        z = self.norm1(x)
        x = x + self.attention(z, z, z, attn_mask=niqob,
                               need_weights=False)[0]
        return x + self.ff(self.norm2(x))

class ATT(nn.Module):
    def __init__(self, lugat_soni):
        super().__init__()
        self.token = nn.Embedding(lugat_soni, OLCHAM)
        self.pozitsiya = nn.Embedding(KONTEKST, OLCHAM)
        self.bloklar = nn.Sequential(TransformerBlok(), TransformerBlok())
        self.norm = nn.LayerNorm(OLCHAM)
        self.chiqish = nn.Linear(OLCHAM, lugat_soni)

    def forward(self, ids):
        n, t = ids.shape
        x = self.token(ids) + self.pozitsiya(torch.arange(t, device=ids.device))
        return self.chiqish(self.norm(self.bloklar(x)))

att_model = ATT(len(belgilar)).to(QURILMA)
print("Qurilma:", QURILMA)
print("Parametrlar:", sum(p.numel() for p in att_model.parameters()))
print("Bu ATT modeli, KATTA til modeli (LLM) emas.")

# KOD 5. Keyingi HARF-tokenni bashorat qilib modelni o'qitamiz
barcha = torch.tensor(kodla(korpus), dtype=torch.long, device=QURILMA)
assert len(barcha) > KONTEKST + 1
opt = torch.optim.AdamW(att_model.parameters(), lr=0.002)
QADAMLAR = 650  # Colab GPU uchun 1000; tez sinov uchun 200
PAKET = 12

att_model.train()
for qadam in range(QADAMLAR):
    joylar = torch.randint(0, len(barcha) - KONTEKST - 1,
                           (PAKET,), device=QURILMA)
    X = torch.stack([barcha[j:j+KONTEKST] for j in joylar])
    y = torch.stack([barcha[j+1:j+KONTEKST+1] for j in joylar])
    bashorat = att_model(X)
    yoqotish = F.cross_entropy(bashorat.reshape(-1, len(belgilar)), y.reshape(-1))
    opt.zero_grad()
    yoqotish.backward()
    opt.step()
    if qadam in [0, 100, 300, QADAMLAR-1]:
        print(f"Qadam {qadam+1:4d} | Train loss = {yoqotish.item():.3f}")

att_model.eval()
print("O'qitish tugadi. Train loss pasayishi yangi matnda sifat kafolati emas.")

# KOD 6. Faqat MATN yozamiz; NLP muammoni topadi, ATT modeli javob yaratadi.
@torch.no_grad()
def mini_javob(matn, toifa, temperatura=0.65, uzunlik=150):
    boshlanish = f"Murojaat: {normallash(matn)}\nToifa: {toifa}\nJavob:"
    ids = torch.tensor([kodla(boshlanish)], device=QURILMA)
    hosil = ""
    for _ in range(uzunlik):
        logits = att_model(ids[:, -KONTEKST:])[:, -1, :]
        p = F.softmax(logits / temperatura, dim=-1)
        yangi_id = torch.multinomial(p, num_samples=1)
        ids = torch.cat([ids, yangi_id], dim=1)
        belgi = id_belgi[int(yangi_id.item())]
        if belgi == "\n" or hosil.endswith("###"):
            break
        hosil += belgi
    return hosil.strip()

def tekshir(matn):
    holat = nlp_tahlil(matn)
    print("\nMurojaat:", matn)
    print("NLP toifasi:", holat["toifa"], "| ball:", holat["ball"])
    print("Tasdiqlangan tavsiya:", holat["tavsiya"])
    if holat["toifa"] == "aniqlashtirish":
        print("ATT javobi: o'tkazib yuborildi (operator kerak).")
    else:
        print("ATT yangi matni:",
              mini_javob(matn, holat["toifa"]) or "[Matn hosil bo'lmadi]")
        print("ESLATMA: hosil qilingan matn tekshirilmasdan yuborilmaydi.")

# Avval tanish, keyin yangi va noaniq matnni tekshiring.
for m in [NAMUNALAR[0][0], "bugun nechta para dars bor", "bugun oshxona ochiqmi"]:
    tekshir(m)

# Endi istalgan yangi murojaatni o'zingiz kiriting (katakni qayta bajarish mumkin).
xabar = input("O'zingizning murojaatingiz (bo'sh = o'tkazish): ").strip()
if xabar:
    tekshir(xabar)

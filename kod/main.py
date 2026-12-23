import sys

from ayristirici import ALFABE, ayristir, agaci_yazdir
from nfa import thompson, EPS
from dfa import alt_kume_yapisi
from minimize import hopcroft
from simulasyon import simule_et
from cizim import cizimleri_kaydet   # isteğe bağlı Graphviz çizimi

# Windows konsolunda ε, δ gibi karakterler bozuk çıkmasın diye
try:
    sys.stdout.reconfigure(encoding='utf-8')
except Exception:
    pass


def tablo_yazdir(basliklar, satirlar):
    """Basit hizalı tablo yazdırır."""
    genislik = [len(b) for b in basliklar]
    for s in satirlar:
        for i, hucre in enumerate(s):
            genislik[i] = max(genislik[i], len(hucre))
    cizgi = '+' + '+'.join('-' * (g + 2) for g in genislik) + '+'
    print(cizgi)
    print('| ' + ' | '.join(b.ljust(genislik[i]) for i, b in enumerate(basliklar)) + ' |')
    print(cizgi)
    for s in satirlar:
        print('| ' + ' | '.join(h.ljust(genislik[i]) for i, h in enumerate(s)) + ' |')
    print(cizgi)


def baslik(metin):
    print()
    print('=' * 60)
    print(metin)
    print('=' * 60)


def nfa_yazdir(nfa):
    baslik("ADIM 1: THOMPSON ε-NFA")
    print("Durum sayısı:", nfa.durum_sayisi)
    print("Başlangıç durumu: %d    Kabul durumu: %d" % (nfa.baslangic, nfa.kabul))
    satirlar = []
    for d in range(nfa.durum_sayisi):
        isaret = ''
        if d == nfa.baslangic:
            isaret += '->'
        if d == nfa.kabul:
            isaret += '*'
        satir = [isaret + str(d)]
        for sembol in ALFABE + [EPS]:
            hedefler = sorted(h for (s, h) in nfa.gecisler[d] if s == sembol)
            satir.append('{' + ','.join(map(str, hedefler)) + '}' if hedefler else '-')
        satirlar.append(satir)
    tablo_yazdir(['Durum'] + ALFABE + ['ε'], satirlar)
    print("(-> başlangıç, * kabul)")


def dfa_yazdir(dfa):
    baslik("ADIM 2: ALT KÜME YAPISI İLE DFA")
    print("Durum sayısı:", len(dfa.durumlar))
    satirlar = []
    for d in dfa.durumlar:
        isaret = ('->' if d == dfa.baslangic else '') + ('*' if d in dfa.kabuller else '')
        kume = dfa.nfa_kumesi[d]
        kume_str = '{' + ','.join(map(str, sorted(kume))) + '}' if kume else '∅ (tuzak)'
        satir = [isaret + 'D%d' % d, kume_str]
        for harf in ALFABE:
            satir.append('D%d' % dfa.gecis[(d, harf)])
        satirlar.append(satir)
    tablo_yazdir(['DFA durumu', 'NFA durum kümesi'] + ALFABE, satirlar)
    print("(-> başlangıç, * kabul)")


def min_dfa_yazdir(m):
    satirlar = []
    for d in m.durumlar:
        isaret = ('->' if d == m.baslangic else '') + ('*' if d in m.kabuller else '')
        eski = '{' + ','.join('D%d' % x for x in sorted(m.grup[d])) + '}'
        if d == m.tuzak:
            eski += ' tuzak'
        satir = [isaret + 'q%d' % d, eski]
        for harf in ALFABE:
            satir.append('q%d' % m.gecis[(d, harf)])
        satirlar.append(satir)
    tablo_yazdir(['Durum', 'DFA durumları'] + ALFABE, satirlar)
    print("(-> başlangıç, * kabul)")
    print("MİNİMUM DFA DURUM SAYISI (tuzak dahil): %d" % len(m.durumlar))


def calistir(ifade, kelimeler=None):
    print("Düzenli ifade:", ifade if ifade.strip() else 'ε (boş)')
    agac = ayristir(ifade)
    print("Ayrıştırılmış hali:", agaci_yazdir(agac))

    nfa = thompson(agac)
    nfa_yazdir(nfa)

    dfa = alt_kume_yapisi(nfa)
    dfa_yazdir(dfa)

    baslik("ADIM 3: HOPCROFT İLE MİNİMİZASYON")
    m = hopcroft(dfa, adimlari_yazdir=True)
    print()
    min_dfa_yazdir(m)

    # İsteğe bağlı: NFA, DFA ve minimum DFA'yı Graphviz dosyası olarak kaydet.
    # Çizimde bir hata olsa bile programın asıl işi devam etsin diye try içinde.
    try:
        print()
        cizimleri_kaydet(nfa, dfa, m)
    except Exception as hata:
        print("Çizim kaydedilemedi:", hata)

    baslik("ADIM 4: KELİME SİMÜLASYONU")
    if kelimeler is not None:
        for k in kelimeler:
            simule_et(m, k)
            print()
        return
    print("Kelime girin (boş bırakmak = ε, çıkmak için 'q'):")
    while True:
        try:
            k = input("Kelime> ")
        except EOFError:
            break
        if k.strip().lower() == 'q':
            break
        simule_et(m, k)
        print()


def main():
    if len(sys.argv) >= 2:
        # Komut satırında "" verilirse ifade ε, kelime olarak "" verilirse ε olur
        ifade = sys.argv[1]
        kelimeler = sys.argv[2:]
    else:
        ifade = input("Düzenli ifadeyi girin (alfabe a,b,c; boş = ε): ")
        kelimeler = None    # kelimeler simülasyon adımında tek tek sorulur
    try:
        calistir(ifade, kelimeler)
    except ValueError as hata:
        print("Hatalı ifade:", hata)


if __name__ == '__main__':
    main()

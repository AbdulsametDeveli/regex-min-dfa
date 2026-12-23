from ayristirici import ALFABE
from nfa import EPS


def eps_kapanis(nfa, kume):
    """Verilen kümeden ε-geçişleriyle ulaşılan tüm durumlar (yığın ile DFS)."""
    sonuc = set(kume)
    yigin = list(kume)
    while yigin:
        d = yigin.pop()
        for sembol, hedef in nfa.gecisler[d]:
            if sembol == EPS and hedef not in sonuc:
                sonuc.add(hedef)
                yigin.append(hedef)
    return frozenset(sonuc)  # frozenset: sözlükte anahtar olarak kullanabilmek için


def hareket(nfa, kume, harf):
    """Kümedeki durumlardan 'harf' ile doğrudan gidilen durumlar."""
    sonuc = set()
    for d in kume:
        for sembol, hedef in nfa.gecisler[d]:
            if sembol == harf:
                sonuc.add(hedef)
    return sonuc


class DFA:
    def __init__(self):
        self.durumlar = []      # durum isimleri sırayla: 0, 1, 2, ...
        self.nfa_kumesi = {}    # DFA durumu -> karşılık gelen NFA durum kümesi
        self.gecis = {}         # (durum, harf) -> durum
        self.baslangic = 0
        self.kabuller = set()


def alt_kume_yapisi(nfa):
    dfa = DFA()
    kume_to_no = {}   # NFA kümesi -> DFA durum numarası

    bas = eps_kapanis(nfa, {nfa.baslangic})
    kume_to_no[bas] = 0
    dfa.durumlar.append(0)
    dfa.nfa_kumesi[0] = bas

    islenecek = [bas]   # Kuyruk: geçişleri henüz hesaplanmamış kümeler
    while islenecek:
        K = islenecek.pop(0)
        k_no = kume_to_no[K]
        for harf in ALFABE:
            Y = eps_kapanis(nfa, hareket(nfa, K, harf))
            if Y not in kume_to_no:
                yeni_no = len(dfa.durumlar)
                kume_to_no[Y] = yeni_no
                dfa.durumlar.append(yeni_no)
                dfa.nfa_kumesi[yeni_no] = Y
                islenecek.append(Y)
            dfa.gecis[(k_no, harf)] = kume_to_no[Y]

    for d in dfa.durumlar:
        if nfa.kabul in dfa.nfa_kumesi[d]:
            dfa.kabuller.add(d)
    return dfa

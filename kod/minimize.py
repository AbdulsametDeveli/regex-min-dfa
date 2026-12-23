from ayristirici import ALFABE


def ulasilabilir_durumlar(dfa):
    gorulen = {dfa.baslangic}
    yigin = [dfa.baslangic]
    while yigin:
        d = yigin.pop()
        for harf in ALFABE:
            h = dfa.gecis[(d, harf)]
            if h not in gorulen:
                gorulen.add(h)
                yigin.append(h)
    return gorulen


def hopcroft(dfa, adimlari_yazdir=False):
    Q = ulasilabilir_durumlar(dfa)
    F = frozenset(d for d in Q if d in dfa.kabuller)
    QF = frozenset(Q - F)

    # Başlangıç bölümü: boş olan grubu eklemiyoruz
    P = [g for g in (F, QF) if len(g) > 0]
    if len(F) == 0 or len(QF) == 0:
        W = list(P)
    else:
        W = [F if len(F) <= len(QF) else QF]

    if adimlari_yazdir:
        print("  Başlangıç bölümü:", bolum_metni(P))

    while W:
        A = W.pop()
        for harf in ALFABE:
            # X: 'harf' ile A grubuna giden durumlar
            X = set(d for d in Q if dfa.gecis[(d, harf)] in A)
            yeni_P = []
            for Y in P:
                Y1 = Y & X
                Y2 = Y - X
                if len(Y1) > 0 and len(Y2) > 0:
                    # Y bölünüyor
                    Y1 = frozenset(Y1)
                    Y2 = frozenset(Y2)
                    yeni_P.append(Y1)
                    yeni_P.append(Y2)
                    if Y in W:
                        W.remove(Y)
                        W.append(Y1)
                        W.append(Y2)
                    else:
                        W.append(Y1 if len(Y1) <= len(Y2) else Y2)
                    if adimlari_yazdir:
                        print("  '%s' harfi ile %s bölündü -> %s ve %s"
                              % (harf, kume_metni(Y), kume_metni(Y1), kume_metni(Y2)))
                else:
                    yeni_P.append(Y)
            P = yeni_P

    if adimlari_yazdir:
        print("  Son bölüm:      ", bolum_metni(P))
    return min_dfa_kur(dfa, P)


def kume_metni(k):
    return '{' + ','.join('D%d' % d for d in sorted(k)) + '}'


def bolum_metni(P):
    return '  '.join(kume_metni(g) for g in sorted(P, key=min))


class MinDFA:
    def __init__(self):
        self.durumlar = []     # 0, 1, 2, ... (q0, q1, ... diye yazdırılır)
        self.gecis = {}        # (durum, harf) -> durum
        self.baslangic = 0
        self.kabuller = set()
        self.grup = {}         # min DFA durumu -> eski DFA durumlarının kümesi
        self.tuzak = None      # tuzak durumun numarası (yoksa None)


def min_dfa_kur(dfa, P):
    """Her grubu tek bir duruma çevirir. Durumları başlangıçtan BFS sırasıyla numaralar."""
    hangi_grup = {}
    for g in P:
        for d in g:
            hangi_grup[d] = g

    m = MinDFA()
    no = {}
    bas_grup = hangi_grup[dfa.baslangic]
    no[bas_grup] = 0
    kuyruk = [bas_grup]
    while kuyruk:
        g = kuyruk.pop(0)
        temsilci = min(g)  # grubun herhangi bir elemanı yeterli, hepsi aynı davranır
        for harf in ALFABE:
            hedef_grup = hangi_grup[dfa.gecis[(temsilci, harf)]]
            if hedef_grup not in no:
                no[hedef_grup] = len(no)
                kuyruk.append(hedef_grup)
            m.gecis[(no[g], harf)] = no[hedef_grup]

    for g, n in no.items():
        m.durumlar.append(n)
        m.grup[n] = g
        if temsilci_kabul(dfa, g):
            m.kabuller.add(n)
    m.durumlar.sort()

    # Tuzak durum: kabul değil ve her harfle kendine dönüyor
    for d in m.durumlar:
        if d not in m.kabuller and all(m.gecis[(d, h)] == d for h in ALFABE):
            m.tuzak = d
    return m


def temsilci_kabul(dfa, g):
    return min(g) in dfa.kabuller

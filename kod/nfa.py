EPS = None  # ε-geçişini None ile gösteriyoruz


class NFA:
    def __init__(self):
        self.durum_sayisi = 0
        self.gecisler = {}
        self.baslangic = None
        self.kabul = None   # Thompson NFA'sında tek bir kabul durumu vardır

    def yeni_durum(self):
        d = self.durum_sayisi
        self.durum_sayisi += 1
        self.gecisler[d] = []
        return d

    def gecis_ekle(self, kaynak, sembol, hedef):
        self.gecisler[kaynak].append((sembol, hedef))


def thompson(agac):
    """Ağacı alır, Thompson NFA'sını döndürür."""
    nfa = NFA()

    def kur(dugum):
        # Her çağrı (baslangic, kabul) ikilisi döndürür, yani bir NFA parçası
        tur = dugum[0]

        if tur == 'harf':
            s = nfa.yeni_durum()
            f = nfa.yeni_durum()
            nfa.gecis_ekle(s, dugum[1], f)
            return s, f

        if tur == 'eps':
            s = nfa.yeni_durum()
            f = nfa.yeni_durum()
            nfa.gecis_ekle(s, EPS, f)
            return s, f

        if tur == 'artarda':
            a_bas, a_son = kur(dugum[1])
            b_bas, b_son = kur(dugum[2])
            nfa.gecis_ekle(a_son, EPS, b_bas)
            return a_bas, b_son

        if tur == 'birlesim':
            s = nfa.yeni_durum()
            a_bas, a_son = kur(dugum[1])
            b_bas, b_son = kur(dugum[2])
            f = nfa.yeni_durum()
            nfa.gecis_ekle(s, EPS, a_bas)
            nfa.gecis_ekle(s, EPS, b_bas)
            nfa.gecis_ekle(a_son, EPS, f)
            nfa.gecis_ekle(b_son, EPS, f)
            return s, f

        if tur == 'yildiz':
            s = nfa.yeni_durum()
            a_bas, a_son = kur(dugum[1])
            f = nfa.yeni_durum()
            nfa.gecis_ekle(s, EPS, a_bas)
            nfa.gecis_ekle(s, EPS, f)          # hiç okumadan geçme (0 tekrar)
            nfa.gecis_ekle(a_son, EPS, a_bas)  # tekrar başa dön
            nfa.gecis_ekle(a_son, EPS, f)
            return s, f

        if tur == 'arti':
            s = nfa.yeni_durum()
            a_bas, a_son = kur(dugum[1])
            f = nfa.yeni_durum()
            nfa.gecis_ekle(s, EPS, a_bas)
            nfa.gecis_ekle(a_son, EPS, a_bas)  # tekrar başa dön
            nfa.gecis_ekle(a_son, EPS, f)
            return s, f

        if tur == 'soru':
            s = nfa.yeni_durum()
            a_bas, a_son = kur(dugum[1])
            f = nfa.yeni_durum()
            nfa.gecis_ekle(s, EPS, a_bas)
            nfa.gecis_ekle(s, EPS, f)          # A'yı hiç okumadan geç
            nfa.gecis_ekle(a_son, EPS, f)
            return s, f

        raise ValueError("Bilinmeyen düğüm: %s" % tur)

    nfa.baslangic, nfa.kabul = kur(agac)
    return nfa

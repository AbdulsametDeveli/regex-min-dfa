ALFABE = ['a', 'b', 'c']


class Ayristirici:
    def __init__(self, ifade):
        # Boşlukları siliyoruz, kullanıcı "a | b" yazsa da çalışsın
        self.ifade = ifade.replace(' ', '')
        self.konum = 0  # Şu an okuduğumuz karakterin indeksi

    def bak(self):
        """Sıradaki karakteri döndürür ama ilerlemez. İfade bittiyse None."""
        if self.konum < len(self.ifade):
            return self.ifade[self.konum]
        return None

    def ilerle(self):
        """Sıradaki karakteri döndürür ve bir adım ilerler."""
        k = self.ifade[self.konum]
        self.konum += 1
        return k

    def ayristir(self):
        agac = self.birlesim()
        # Her şeyi okuduktan sonra hâlâ karakter kaldıysa ifade hatalıdır
        # (örnek: fazladan kapanan parantez)
        if self.bak() is not None:
            raise ValueError("Beklenmeyen karakter: '%s' (konum %d)" % (self.bak(), self.konum))
        return agac

    # --- En düşük öncelik: birleşim ---
    def birlesim(self):
        sol = self.artarda()
        while self.bak() == '|':
            self.ilerle()              # '|' karakterini geç
            sag = self.artarda()
            sol = ('birlesim', sol, sag)
        return sol

    # --- Orta öncelik: art arda yazma ---
    def artarda(self):
        parcalar = []
        # '|' veya ')' gelene ya da ifade bitene kadar parça oku
        while self.bak() is not None and self.bak() not in '|)':
            parcalar.append(self.sonek())
        if len(parcalar) == 0:
            # Hiç parça yoksa boş kelime demektir. Örnek: "(a|)" ifadesinde '|' sonrası
            return ('eps',)
        agac = parcalar[0]
        for p in parcalar[1:]:
            agac = ('artarda', agac, p)
        return agac

    # --- En yüksek öncelik: *, +, ? ---
    def sonek(self):
        agac = self.atom()
        while self.bak() is not None and self.bak() in '*+?':
            isaret = self.ilerle()
            if isaret == '*':
                agac = ('yildiz', agac)
            elif isaret == '+':
                agac = ('arti', agac)
            else:
                agac = ('soru', agac)
        return agac

    # --- Temel parça: harf, ε veya parantezli ifade ---
    def atom(self):
        k = self.bak()
        if k is None:
            raise ValueError("İfade beklenmedik şekilde bitti")
        if k == '(':
            self.ilerle()
            ic = self.birlesim()
            if self.bak() != ')':
                raise ValueError("Kapanmayan parantez var")
            self.ilerle()
            return ic
        if k in ALFABE:
            self.ilerle()
            return ('harf', k)
        if k == 'ε':
            self.ilerle()
            return ('eps',)
        if k in '*+?':
            # Son ek işlemin önünde uygulanacağı bir parça yok. Örnek: "*a" veya "(|*)"
            raise ValueError("'%s' işleminin önünde ifade yok (konum %d)" % (k, self.konum))
        raise ValueError("Geçersiz karakter: '%s' (alfabe sadece a, b, c)" % k)


def ayristir(ifade):
    """Dışarıdan çağrılan fonksiyon: metni alır, ağacı döndürür."""
    return Ayristirici(ifade).ayristir()


def agaci_yazdir(agac):
    """Ağacı tekrar okunabilir metne çevirir (kontrol için)."""
    tur = agac[0]
    if tur == 'harf':
        return agac[1]
    if tur == 'eps':
        return 'ε'
    if tur == 'birlesim':
        return '(' + agaci_yazdir(agac[1]) + '|' + agaci_yazdir(agac[2]) + ')'
    if tur == 'artarda':
        return agaci_yazdir(agac[1]) + '·' + agaci_yazdir(agac[2])
    isaret = {'yildiz': '*', 'arti': '+', 'soru': '?'}[tur]
    return '(' + agaci_yazdir(agac[1]) + ')' + isaret

from ayristirici import ALFABE


def durum_adi(m, d):
    return 'q%d' % d


def simule_et(m, kelime):
    kelime = kelime.strip()
    if kelime == 'ε':
        kelime = ''
    for harf in kelime:
        if harf not in ALFABE:
            print("  Hata: '%s' alfabede yok (alfabe: a, b, c) -> RED" % harf)
            return False

    gosterim = kelime if kelime else 'ε'
    print("  Kelime: %s" % gosterim)
    d = m.baslangic
    yol = [d]   # geçilen durumları sırayla tutuyoruz
    print("  Başlangıç: %s" % durum_adi(m, d))
    for i, harf in enumerate(kelime):
        yeni = m.gecis[(d, harf)]
        ek = "  (tuzak)" if yeni == m.tuzak else ""
        print("  Adım %d: δ(%s, %s) = %s%s" % (i + 1, durum_adi(m, d), harf, durum_adi(m, yeni), ek))
        d = yeni
        yol.append(d)

    print("  Geçilen durumlar: " + ' -> '.join(durum_adi(m, s) for s in yol))

    if d in m.kabuller:
        print("  Son durum %s kabul durumu.  SONUÇ: KABUL" % durum_adi(m, d))
        return True
    print("  Son durum %s kabul durumu değil.  SONUÇ: RED" % durum_adi(m, d))
    return False

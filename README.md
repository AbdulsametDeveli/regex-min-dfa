# Düzenli İfadeden Minimum DFA'ya

Verilen bir düzenli ifadeyi adım adım **ε-NFA**, **DFA** ve **minimum DFA**'ya
dönüştüren, ardından girilen kelimeleri minimum DFA üzerinde simüle eden Python
programı. `re` dahil hiçbir düzenli ifade veya otomat kütüphanesi kullanılmadı;
ayrıştırıcı ve bütün algoritmalar sıfırdan yazıldı.

```
düzenli ifade ──► sözdizim ağacı ──► ε-NFA ──► DFA ──► minimum DFA ──► KABUL / RED
             özyinelemeli       Thompson   alt küme   Hopcroft     simülasyon
                iniş                        yapısı
```

## Örnek

`(aab)*(a?|c+)` ifadesi için 18 durumlu NFA, 6 durumlu DFA'ya, o da 5 durumlu
minimum DFA'ya iner:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> q0
    q0 --> q1: a
    q0 --> q2: b
    q0 --> q3: c
    q1 --> q4: a
    q1 --> q2: b, c
    q4 --> q0: b
    q4 --> q2: a, c
    q3 --> q3: c
    q3 --> q2: a, b
    q2 --> q2: a, b, c
```

Kabul durumları `q0`, `q1` ve `q3`; `q2` tuzak durumdur. Programın çıktısından:

```
+-------+---------------+----+----+----+
| Durum | DFA durumları | a  | b  | c  |
+-------+---------------+----+----+----+
| ->*q0 | {D0,D5}       | q1 | q2 | q3 |
| *q1   | {D1}          | q4 | q2 | q2 |
| q2    | {D2} tuzak    | q2 | q2 | q2 |
| *q3   | {D3}          | q2 | q2 | q3 |
| q4    | {D4}          | q2 | q0 | q2 |
+-------+---------------+----+----+----+

Kelime: aabaab
Geçilen durumlar: q0 -> q1 -> q4 -> q0 -> q1 -> q4 -> q0
Son durum q0 kabul durumu.  SONUÇ: KABUL
```

## Çalıştırma

Python 3.7 veya üzeri yeterlidir, ek kurulum gerekmez.

```bash
cd kod
python main.py                                  # ifadeyi ve kelimeleri sorar
python main.py "(aab)*(a?|c+)" aabaab aabc aa   # komut satırından
python main.py "(a|b)*" ""                      # "" boş kelimedir (ε)
```

Etkileşimli kullanımda boş bırakılan kelime ε kabul edilir, `q` ile çıkılır.

## Düzenli ifade söz dizimi

| Öğe | Açıklama |
|---|---|
| `a` `b` `c` | Alfabe |
| `*` `+` `?` | Sıfır veya daha fazla, bir veya daha fazla, isteğe bağlı |
| `ab` | Art arda yazma |
| `a\|b` | Birleşim |
| `( )` | Gruplama |
| `ε` veya boş | Boş kelime, örneğin `(a\|)` = `(a\|ε)` |

Öncelik sırası: `*` `+` `?`, sonra art arda yazma, en son `|`. Hatalı ifadelerde
(kapanmayan parantez, alfabe dışı karakter vb.) program açıklayıcı bir hata verir.

## Nasıl çalışır?

1. **Ayrıştırma.** Özyinelemeli iniş yöntemiyle ifade, işlem önceliklerine uygun
   bir sözdizim ağacına çevrilir.
2. **Thompson yapısı.** Ağacın her düğümü için küçük bir NFA parçası kurulur ve
   parçalar ε-geçişleriyle bağlanır.
3. **Alt küme yapısı.** ε-kapanışları kullanılarak NFA durum kümeleri DFA
   durumlarına dönüştürülür. Boş küme tuzak durumdur.
4. **Hopcroft algoritması.** Birbirinden ayırt edilemeyen durumlar birleştirilir.
   Her bölünme, sebep olan harfle birlikte ekrana yazılır.
5. **Simülasyon.** Kelime minimum DFA üzerinde harf harf okunur, geçilen durumlar
   ve sonuç yazdırılır.

Minimum DFA tamdır (complete): gerekirse eklenen tuzak durum, durum sayısına dahildir.

## Çizimler

Program her çalıştığında `kod/cizimler/` klasörüne `nfa.dot`, `dfa.dot` ve
`min_dfa.dot` dosyalarını yazar. [Graphviz](https://graphviz.org/download/)
kuruluysa aynı çizimler `.png` olarak da üretilir. Kurulu değilse dosya içeriği
[Graphviz Online](https://dreampuf.github.io/GraphvizOnline) ile görüntülenebilir.

## Proje yapısı

```
kod/
  main.py          giriş noktası, tablolar
  ayristirici.py   düzenli ifade -> sözdizim ağacı
  nfa.py           Thompson yapısı
  dfa.py           ε-kapanışı ve alt küme yapısı
  minimize.py      Hopcroft minimizasyonu
  simulasyon.py    kelime simülasyonu
  cizim.py         Graphviz çıktısı
```

## Geliştirenler

[Abdulsamet Develi](https://github.com/AbdulsametDeveli), [Furkan Kılıç](https://github.com/Furkannkilic)
ve [Enes Çatalca](https://github.com/EnesCatalca).
BIL 305 Biçimsel Diller ve Otomatlar dersi için grup projesi olarak hazırlandı.

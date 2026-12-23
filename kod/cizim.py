import os
import shutil
import subprocess

from ayristirici import ALFABE
from nfa import EPS


def _dot_metni(ad, durumlar, kabuller, baslangic, kenarlar):
    """kenarlar: {(kaynak, hedef): [etiketler]}. Aynı iki durum arasındaki
    etiketleri tek okta birleştiriyoruz (örnek: "a,b")."""
    satirlar = ['digraph %s {' % ad, '  rankdir=LR;',
                '  bos [shape=point];']   # başlangıç okunun çıktığı görünmez nokta
    for d in durumlar:
        sekil = 'doublecircle' if d in kabuller else 'circle'
        satirlar.append('  "%s" [shape=%s];' % (d, sekil))
    satirlar.append('  bos -> "%s";' % baslangic)
    for (k, h), etiketler in kenarlar.items():
        satirlar.append('  "%s" -> "%s" [label="%s"];' % (k, h, ','.join(etiketler)))
    satirlar.append('}')
    return '\n'.join(satirlar) + '\n'


def nfa_dot(nfa):
    kenarlar = {}
    for d in range(nfa.durum_sayisi):
        for sembol, hedef in nfa.gecisler[d]:
            etiket = 'ε' if sembol == EPS else sembol
            kenarlar.setdefault((d, hedef), []).append(etiket)
    return _dot_metni('NFA', range(nfa.durum_sayisi), {nfa.kabul}, nfa.baslangic, kenarlar)


def dfa_dot(dfa):
    ad = lambda d: 'D%d' % d
    kenarlar = {}
    for d in dfa.durumlar:
        for harf in ALFABE:
            kenarlar.setdefault((ad(d), ad(dfa.gecis[(d, harf)])), []).append(harf)
    return _dot_metni('DFA', [ad(d) for d in dfa.durumlar],
                      {ad(d) for d in dfa.kabuller}, ad(dfa.baslangic), kenarlar)


def min_dfa_dot(m):
    ad = lambda d: 'q%d' % d
    kenarlar = {}
    for d in m.durumlar:
        for harf in ALFABE:
            kenarlar.setdefault((ad(d), ad(m.gecis[(d, harf)])), []).append(harf)
    return _dot_metni('MinDFA', [ad(d) for d in m.durumlar],
                      {ad(d) for d in m.kabuller}, ad(m.baslangic), kenarlar)


def cizimleri_kaydet(nfa, dfa, m, klasor=None):
    # Program hangi klasörden çalıştırılırsa çalıştırılsın çizimler kod/cizimler/ içine gitsin
    if klasor is None:
        klasor = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'cizimler')
    os.makedirs(klasor, exist_ok=True)
    dosyalar = {'nfa': nfa_dot(nfa), 'dfa': dfa_dot(dfa), 'min_dfa': min_dfa_dot(m)}
    dot_var = shutil.which('dot') is not None   # Graphviz kurulu mu?
    for isim, metin in dosyalar.items():
        yol = os.path.join(klasor, isim + '.dot')
        with open(yol, 'w', encoding='utf-8') as f:
            f.write(metin)
        if dot_var:
            subprocess.run(['dot', '-Tpng', yol, '-o', os.path.join(klasor, isim + '.png')])
    if dot_var:
        print("Çizimler '%s' klasörüne kaydedildi (.dot ve .png)." % klasor)
    else:
        print("Çizimler '%s' klasörüne .dot olarak kaydedildi." % klasor)
        print("Graphviz kurulu değil. .dot içeriğini https://dreampuf.github.io/GraphvizOnline sitesine yapıştırarak görebilirsiniz.")

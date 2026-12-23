"""Builds index.html (English) and es/index.html (Spanish) from _src/site.html.
Edit _src/site.html, then run:  python3 _src/build.py   (needs: pip install lxml)
Elements with class "en" / "es" go only to that language's page; data-es holds Spanish alt text."""
import os, re, json
import lxml.html as H
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = 'https://www.quintasierras.com/'
ES = {
 'title': 'Quinta Sierras — Villa privada con pileta · Sierras de Córdoba',
 'description': 'Casa privada en alquiler con pileta y vistas panorámicas al valle en las Sierras de Córdoba, Argentina. Hasta 4 huéspedes · mínimo 3 noches.',
 'og': 'Villa privada con pileta y vistas panorámicas al valle en las Sierras de Córdoba. 2 dormitorios · 4 huéspedes · mínimo 3 noches.',
 'ld': 'Casa privada en la ladera con pileta y vistas panorámicas al valle en las Sierras de Córdoba, Argentina. 2 dormitorios, 2 baños, hasta 4 huéspedes, mínimo 3 noches.',
 'price': 'USD 140–210 por noche', 'pets': 'Con aviso previo',
 'amen': ['Pileta privada', 'Wi-Fi', 'Cocina completa', 'Parrilla a gas', 'Estufa a leña', 'Estacionamiento para 2 autos'],
}
src = open(os.path.join(ROOT, '_src/site.html'), encoding='utf-8').read()
def build(lang):
    d = H.document_fromstring(src.encode(), parser=H.HTMLParser(encoding='utf-8'))
    other = 'es' if lang == 'en' else 'en'
    for e in d.xpath(f'//body//*[contains(concat(" ",normalize-space(@class)," ")," {other} ")]'): e.drop_tree()
    for e in d.xpath(f'//body//*[contains(concat(" ",normalize-space(@class)," ")," {lang} ")]'):
        e.set('class', ' '.join(c for c in e.get('class').split() if c not in (lang, 'flex', 'grid', 'block')))
        if not e.get('class'): del e.attrib['class']
    for e in d.xpath('//*[@data-es]'):
        t = e.attrib.pop('data-es')
        if lang == 'es': e.set('alt', t)
    for e in d.xpath('//*[@data-l]'):
        if e.attrib.pop('data-l') == lang: e.set('class', 'lang-btn active'); e.set('aria-current', 'page')
    d.set('lang', lang); url = BASE + ('es/' if lang == 'es' else '')
    head = d.find('head'); can = d.xpath('//link[@rel="canonical"]')[0]; can.set('href', url)
    for hl, u in (('x-default', BASE), ('es', BASE + 'es/'), ('en', BASE)):
        l = H.Element('link', rel='alternate', hreflang=hl, href=u); l.tail = '\n'; can.addnext(l)
    d.xpath('//meta[@property="og:url"]')[0].set('content', url)
    if lang == 'es':
        d.find('.//title').text = ES['title']
        for x, v in (('@name="description"', ES['description']), ('@property="og:title"', ES['title']), ('@property="og:description"', ES['og']), ('@name="twitter:title"', ES['title']), ('@name="twitter:description"', ES['og'])):
            d.xpath(f'//meta[{x}]')[0].set('content', v)
        s = d.xpath('//script[@type="application/ld+json"]')[0]; j = json.loads(s.text)
        j.update(url=url, description=ES['ld'], priceRange=ES['price'], petsAllowed=ES['pets'])
        for a, n in zip(j['amenityFeature'], ES['amen']): a['name'] = n
        s.text = '\n' + json.dumps(j, ensure_ascii=False, indent=1) + '\n'
    out = H.tostring(d, doctype='<!DOCTYPE html>', encoding='unicode')
    out = re.sub(r"lang: document\.body\.classList\.contains\('lang-es'\) \? 'es' : 'en'", f"lang: '{lang}'", out)
    out = re.sub(r'/\* ── LANGUAGE ── \*/.*?(?=@media)', '', out, flags=re.S)
    p = os.path.join(ROOT, 'es/index.html' if lang == 'es' else 'index.html'); os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, 'w', encoding='utf-8').write(out + '\n'); print(p, len(out))
build('en'); build('es')

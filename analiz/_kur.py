# -*- coding: utf-8 -*-
"""sablon.html + veri.json -> foto-paneli.html"""
import io, os
s = io.open('analiz/sablon.html', encoding='utf-8').read()
v = io.open('analiz/veri.json', encoding='utf-8').read()
assert '__VERI__' in s, 'sablonda __VERI__ yer tutucusu yok'
io.open('foto-paneli.html', 'w', encoding='utf-8').write(
    s.replace('__VERI__', v.replace('</script>', '<' + chr(92) + '/script>')))
print('foto-paneli.html  %.1f MB' % (os.path.getsize('foto-paneli.html') / 1048576))

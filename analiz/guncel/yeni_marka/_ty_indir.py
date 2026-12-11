# -*- coding: utf-8 -*-
# Trendyol ilan fotograflarini indirir (26.10.2026): Frudia ve Mizon.
import os, urllib.request
L = {
 'frudia/ty_00.jpg': 'ty1799/prod/QC_ENRICHMENT/20251211/17/b3db7c90-1d9f-3f51-911d-5f8dedc61ff4/1_org_zoom.jpg',
 'frudia/ty_03.jpg': 'ty1799/prod/QC_ENRICHMENT/20251211/17/dc0c729f-45da-334f-a222-4ce7eb3d22cd/1_org_zoom.jpg',
 'frudia/ty_05.jpg': 'ty1799/prod/QC_ENRICHMENT/20251211/17/5b24c0f3-b481-329c-a7f0-9dd1f61db96d/1_org_zoom.jpg',
 'frudia/ty_07.jpg': 'ty1576/prod/QC/20240930/14/dc3a5ceb-332f-374e-890d-380e71e8cac7/1_org_zoom.jpg',
 'frudia/ty_08.jpg': 'ty1575/prod/QC/20240930/14/b0fa875f-9aa3-37d5-9149-46c788cd68a4/1_org_zoom.jpg',
 'frudia/ty_10.jpg': 'ty1798/prod/QC_ENRICHMENT/20251211/17/744015cb-8c26-317c-8cfa-1d8d400589de/1_org_zoom.jpg',
 'frudia/ty_11.jpg': 'ty1799/prod/QC_ENRICHMENT/20251211/17/744315cd-1f58-3932-9c7c-a706878b4ce6/1_org_zoom.jpg',
 'frudia/ty_15.jpg': 'ty1798/prod/QC_ENRICHMENT/20251211/17/491406f1-f72f-355c-85d3-77bb492d22a7/1_org_zoom.jpg',
 'frudia/ty_16.jpg': 'ty1798/prod/QC_ENRICHMENT/20251211/17/d892e8b8-9e08-3dd4-8fc6-eb55cc885ae7/1_org_zoom.jpg',
 'frudia/ty_17.jpg': 'ty1624/prod/QC/20250112/19/bcdb5ee6-a42e-3222-b7ec-48065ba54631/1_org_zoom.jpg',
 'mizon/ty_18.jpg': 'ty1976/prod/QC_ENRICHMENT/20261013/10/4899130f-ac81-3f37-9418-88c6c1a783db/1_org_zoom.jpg',
 'mizon/ty_19.jpg': 'ty1828/prod/QC_ENRICHMENT/20260219/12/9faaf31d-388d-3d19-90da-0e0871482b64/1_org_zoom.jpg',
 'mizon/ty_22.jpg': 'ty1481/product/media/images/prod/QC/20240813/15/6ce15a20-3d38-3ccb-b32f-eadb134aee66/1_org_zoom.jpg',
 'mizon/ty_24.jpg': 'ty1622/prod/QC/20250110/10/f030eeab-9531-3611-98fe-a0b23a610bbd/1_org_zoom.jpg',
}
for f, u in L.items():
    p = 'analiz/guncel/yeni_marka/' + f
    os.makedirs(os.path.dirname(p), exist_ok=True)
    r = urllib.request.Request('https://cdn.dsmcdn.com/' + u, headers={'User-Agent': 'Mozilla/5.0', 'Referer': 'https://www.trendyol.com/'})
    try:
        open(p, 'wb').write(urllib.request.urlopen(r, timeout=40).read())
        print('ok', f)
    except Exception as e:
        print('ERR', f, e)

# Street-level context around each public stop (2.5 km radius): streets, parks, water. Only stop coordinates are sent.
import json,urllib.request,urllib.parse,collections
C=json.load(open('coords.json'))
skip={'hb_room','hb_am','greer','springhill','church','brookline'}
pts=[v for k,v in C.items() if k not in skip]+[(37.6152,-122.39),(42.7483,-73.8017),(41.9786,-87.9048),(34.1617,-118.0528),(33.6603,-117.9992),(42.3420,-71.1212)]
def around(sel):
    return ''.join(f'{sel}(around:2500,{la},{lo});' for la,lo in pts)
q='[out:json][timeout:600];('+around('way["highway"~"^(primary|secondary|tertiary)$"]')+around('way["leisure"~"^(park|nature_reserve|golf_course)$"]')+around('way["natural"="water"]')+around('relation["natural"="water"]')+around('way["landuse"="cemetery"]')+');out geom;'
r=urllib.request.urlopen(urllib.request.Request('https://overpass-api.de/api/interpreter',data=urllib.parse.urlencode({'data':q}).encode(),headers={'User-Agent':'trip-map-script/1.0'}),timeout=700)
open('osm/local.json','wb').write(r.read())
d=json.load(open('osm/local.json'));c=collections.Counter()
for e in d['elements']:
    t=e.get('tags',{});c[(e['type'],t.get('highway') or t.get('leisure') or t.get('natural') or t.get('landuse'))]+=1
print(dict(c))

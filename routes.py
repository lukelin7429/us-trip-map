# Driving geometry between public stops via the public OSRM demo server (only these coordinates are sent).
import json,urllib.request,time,os
C=json.load(open('coords.json'))
A={  # city-level anchors (no lodging coordinates are sent or drawn)
 'alb_airport':(42.7483,-73.8017),'cohoes':(42.7743,-73.7001),'brookline':(42.3420,-71.1212),
 'sm_center':(34.1617,-118.0528),'hb_center':(33.6603,-117.9992),'lax':(33.9425,-118.4081),'egb':tuple(C['egb']),
 'hollywood_blvd':(34.1016,-118.3400),'pch_sm':(34.0290,-118.5200),'pasadena_dinner':(34.1501,-118.0784)}
def pt(k): return tuple(C[k]) if k in C else A[k]
ROUTES={
 'd2':['lakegeorge','prospect','congress','ccc_latham'],
 'alb_lg':['alb_airport','lakegeorge'],
 'd3k':['tower','kayak'],
 'd4a':['thacher','schuyler','slater'],
 'd5':['troy_river','emma'],
 'd6':['rexford','bare','ccc_class','ccc_latham'],
 'd7':['egb','brookline'],'d7b':['brookline','malden1'],
 'd9':['bn','malden2'],
 'd10':['lax','sm_center'],
 'd11':['sm_center','arbor','pasadena_dinner'],
 'd12':['pas_wf','pcc','field','hollywood_blvd','pch','myvegan','springhill'],
 'd13':['kersting','pacific','npier','balboa','crystal','laguna','topworld','fv665'],
 'd14':['scccc','ics','uci','bolsa','tptea'],
 'd15':['fvhs','fulton','courreges','hcp'],
 'd16':['lb','lax'],
}
os.makedirs('routes',exist_ok=True)
out={}
for k,seq in ROUTES.items():
    f=f'routes/{k}.json'
    if not os.path.exists(f):
        cs=';'.join(f'{pt(s)[1]},{pt(s)[0]}' for s in seq)
        u=f'https://router.project-osrm.org/route/v1/driving/{cs}?overview=full&geometries=geojson'
        r=urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'trip-map-script/1.0'}),timeout=60).read()
        open(f,'wb').write(r); time.sleep(1.2)
    d=json.load(open(f))
    rt=d['routes'][0]
    out[k]={'wp':[pt(s) for s in seq],'coords':[(la,lo) for lo,la in rt['geometry']['coordinates']],'km':round(rt['distance']/1000,1),'legs':[round(l['distance']/1000,1) for l in rt['legs']]}
    print(k,out[k]['km'],out[k]['legs'],len(out[k]['coords']))
json.dump({'anchors':A,'routes':out},open('routes.json','w'))

import json, urllib.parse, urllib.request, time, difflib, os
UA='AeroGrove-research/1.0 (mailto:mersif.storage4@gmail.com)'
def rec_of(it, key, score=1.0):
    a=it.get('author') or []
    return dict(key=key, match=round(score,2), title=(it.get('title') or [''])[0], authors=[(x.get('family',''),x.get('given','')) for x in a],
        journal=(it.get('container-title') or [''])[0], volume=it.get('volume',''), issue=it.get('issue',''), pages=it.get('page','') or it.get('article-number',''),
        year=(it.get('issued',{}).get('date-parts') or [[None]])[0][0], doi=it.get('DOI',''), type=it.get('type',''), publisher=it.get('publisher',''))
refs=json.load(open('paper/refs.json',encoding='utf-8'))
for k in ('foldvary2018','dedear1998','mora2017','ljung1983','ibrahim2003','schiano2017','sharma2015','fanger1970'): refs.pop(k,None)
for key,doi in (('foldvary2018','10.1016/j.buildenv.2018.06.022'),('mora2017','10.1038/nclimate3322'),('sharma2015','10.1016/j.conbuildmat.2015.01.077')):
    it=json.load(urllib.request.urlopen(urllib.request.Request('https://api.crossref.org/works/'+doi,headers={'User-Agent':UA})))['message']
    refs[key]=rec_of(it,key); r=refs[key]; print('DOI',key,r['year'],r['title'][:70],'|',r['journal'][:35],r['volume'],r['pages'])
S=[('ceramic_evap','porous ceramic evaporative cooler performance'),('clay_evap','clay pot evaporative cooling performance'),
   ('terracotta_evap','terracotta evaporative cooling'),('coir_pad','coconut coir evaporative cooling pad'),
   ('uhi_jakarta','urban heat island Jakarta land surface temperature'),('uhi_indonesia','urban heat island Indonesia cities'),
   ('uhi_surakarta','Surakarta land surface temperature'),('bamboo_thermal','thermal conductivity bamboo'),
   ('lavender_anx','lavender aromatherapy anxiety randomized controlled trial'),('pv_bus','solar powered bus shelter'),
   ('evap_outdoor','outdoor evaporative cooling pedestrian thermal comfort'),('green_wall_tropic','vertical greenery tropical Singapore temperature reduction'),
   ('ashrae55','thermal comfort tropical climate field study neutral temperature')]
for key,q in S:
    url='https://api.crossref.org/works?'+urllib.parse.urlencode({'query.bibliographic':q,'rows':5,'filter':'type:journal-article','select':'DOI,title,author,container-title,volume,issue,page,issued,type,article-number,publisher,is-referenced-by-count','sort':'relevance'})
    d=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':UA})))
    print('==',key)
    for it in d['message']['items']:
        print('   ',(it.get('issued',{}).get('date-parts') or [[None]])[0][0],'|',(it.get('title') or [''])[0][:85],'|',(it.get('container-title') or [''])[0][:30],it.get('volume',''),it.get('page','') or it.get('article-number',''),'| cit',it.get('is-referenced-by-count'),'|',it.get('DOI'))
    time.sleep(.3)
json.dump(refs,open('paper/refs.json','w',encoding='utf-8'),indent=1,ensure_ascii=False)
print(len(refs),'refs kept')

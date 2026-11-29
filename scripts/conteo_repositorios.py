import json,re,urllib.request,urllib.parse,time
repos={'RIA':'https://ria.utn.edu.ar','RDU':'https://rdu.unc.edu.ar'}
terms={'Arduino':r'arduino','ESP32':r'\besp[- ]?32','Raspberry Pi':r'raspberry','STM32':r'\bstm[- ]?32','EDU-CIAA / CIAA':r'\b(edu-)?ciaa\b','LPC (17xx/43xx)':r'\blpc ?(17|43)\d\d','Kinetis / FRDM-K':r'kinetis|\bfrdm\b|\bk64f\b','FreeRTOS':r'free ?rtos'}
queries={'EDU-CIAA / CIAA':['CIAA'],'LPC (17xx/43xx)':['LPC1769','LPC4337'],'Kinetis / FRDM-K':['Kinetis','FRDM']}
for n,b in repos.items():
    for name,rx in terms.items():
        hits={}; capped=False; err=''
        for q in queries.get(name,[name]):
            page=0
            while page<4:
                u=b+'/server/api/discover/search/objects?'+urllib.parse.urlencode({'query':'"%s"'%q,'dsoType':'item','size':100,'page':page})
                try: r=json.load(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'research-client','Accept':'application/json'}),timeout=60))['_embedded']['searchResult']
                except Exception as e: err=str(e); break
                for o in r['_embedded']['objects']:
                    it=o['_embedded']['indexableObject']; md=it.get('metadata',{})
                    txt=' '.join(v['value'] for k,l in md.items() if re.match(r'dc\.(title|description|subject)',k) for v in l)
                    if re.search(rx,txt,re.I):
                        hits[it['uuid']]=(md.get('dc.date.issued',[{'value':'????'}])[0]['value'][:4],it.get('name','')[:100],it.get('handle',''))
                page+=1
                if page>=r['page']['totalPages']: break
                if page==4: capped=True
                time.sleep(0.5)
        rec=sum(1 for y,_,_ in hits.values() if y>='2022')
        print(f'{n} | {name:18} | {len(hits):4} | desde 2022: {rec:4} {"| tope alcanzado" if capped else ""} {err}',flush=True)
        if name in ('Kinetis / FRDM-K','STM32'):
            for y,t,h in sorted(hits.values(),reverse=True)[:5]: print('      ',y,t,h,flush=True)

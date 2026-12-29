"""Downloads the models, textures and sky for the meadow from Poly Haven (CC0, about 225 MB) into meadow_assets/.

build_car.py runs it by itself when the folder is missing. By hand: python3 scripts/get_meadow_assets.py
"""
import json,os,urllib.request,hashlib
from concurrent.futures import ThreadPoolExecutor
R=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','meadow_assets')
def get(u):
 return urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'blender-scene-builder'}),timeout=120).read()
jobs=[]
def add(path,e):
 if not (os.path.exists(path) and os.path.getsize(path)==e['size']):jobs.append((path,e))
for a,res in dict(grass_medium_02='1k',wild_rooibos_bush='1k',searsia_lucida='1k',island_tree_02='2k',namaqualand_stones_01='1k',dry_branches_medium_01='1k',barrel_03='1k').items():
 f=json.loads(get('https://api.polyhaven.com/files/'+a))['blend'][res]['blend']
 add(f'{R}/{a}/{a}.blend',f)
 for k,e in f['include'].items():add(f'{R}/{a}/{k}',e)
for a in ('dry_ground_rocks','withered_grass','rusty_corrugated_iron','weathered_planks'):
 f=json.loads(get('https://api.polyhaven.com/files/'+a))
 for k,ext in (('Diffuse','jpg'),('nor_gl','jpg'),('Rough','jpg'),('Displacement','jpg')):
  if k in f:add(f'{R}/{a}/{a}_{k}.jpg',f[k]['2k'][ext])
f=json.loads(get('https://api.polyhaven.com/files/syferfontein_1d_clear_puresky'))['hdri']['4k']['hdr'];add(f'{R}/syferfontein_1d_clear_puresky_4k.hdr',f)
print(len(jobs),'files to download,',round(sum(e['size'] for _,e in jobs)/1e6),'MB')
def one(j):
 p,e=j;os.makedirs(os.path.dirname(p),exist_ok=True);d=get(e['url']);assert hashlib.md5(d).hexdigest()==e['md5'],p;open(p,'wb').write(d)
with ThreadPoolExecutor(6) as ex:list(ex.map(one,jobs))

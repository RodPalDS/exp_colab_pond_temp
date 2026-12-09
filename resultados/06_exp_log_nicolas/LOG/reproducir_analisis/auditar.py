import tarfile,json,hashlib,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parent
ARCHIVES={'EXP_FINAL':'respaldo_FINAL_EXP_20261130T041743Z.tar.gz','LOG_FINAL':'respaldo_FINAL_LOG_20261130T043210Z.tar.gz','EXP_ORIGINAL':'respaldo_EXP_20261129T141941Z.tar.gz'}
report={}
for key,name in ARCHIVES.items():
 dest=ROOT/'fuentes'/key;dest.mkdir(parents=True,exist_ok=True)
 hashes={};sizes={}
 with tarfile.open(ROOT.parent.parent/'upload'/name) as t:
  for m in t:
   if not m.isfile():continue
   parts=Path(m.name).parts[1:]
   if parts and parts[0]=='archivos':parts=parts[1:]
   if not parts or '..' in parts:raise ValueError(m.name)
   rel='/'.join(parts);p=dest/rel;p.parent.mkdir(parents=True,exist_ok=True)
   data=t.extractfile(m).read();p.write_bytes(data);hashes[rel]=hashlib.sha256(data).hexdigest();sizes[rel]=len(data)
 manifest=json.loads((dest/'MANIFIESTO.json').read_text())
 if isinstance(manifest,dict):
  errors=[]
  for row in manifest['verified']:
   if hashes.get(row['relative'])!=row['sha256']:errors.append(row['relative'])
  assert not errors,errors
  report[key]={'source':name,'files':len(hashes),'verified':len(manifest['verified']),'bytes':sum(sizes.values()),'complete':manifest['complete'],'errors':manifest['errors'],'excluded':len(manifest['excluded_modelito']),'hashes':hashes}
 else:
  assert all(hashes.get(row['ruta'])==row['sha256'] for row in manifest)
  report[key]={'source':name,'files':len(hashes),'bytes':sum(sizes.values()),'hashes':hashes}
 print(key,len(hashes),round(sum(sizes.values())/2**20,1),'MiB')
old=report['EXP_ORIGINAL']['hashes'];new=report['EXP_FINAL']['hashes']
report['integration']={'same':[p for p in old if p in new and old[p]==new[p]],'changed':[p for p in old if p in new and old[p]!=new[p]],'old_only':[p for p in old if p not in new],'new_only':[p for p in new if p not in old]}
(ROOT/'auditoria.json').write_text(json.dumps(report,indent=2))
print('INTEGRATION', {k:len(v) for k,v in report['integration'].items()})
print('OLD ONLY',report['integration']['old_only'])
print('CHANGED',report['integration']['changed'])

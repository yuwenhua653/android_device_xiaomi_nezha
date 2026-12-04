#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Check local source paths and generated metadata, not Android compilation or runtime ABI."""
import argparse,ast,collections,json,re,subprocess,xml.etree.ElementTree as ET
from pathlib import Path
p=argparse.ArgumentParser(description=__doc__);p.add_argument('--dump',type=Path,required=True);p.add_argument('--common',type=Path,required=True);p.add_argument('--hardware',type=Path,required=True);p.add_argument('--generated-vendor',type=Path);p.add_argument('--output',type=Path);a=p.parse_args();device=Path(__file__).resolve().parents[1]
errors=[];counts={};destinations={};hmi={}
for name,listfile in [('nezha',device/'proprietary-files.txt'),('sm8850-common',a.common/'proprietary-files-nezha-stock307.txt')]:
 count=0
 for line in listfile.read_text().splitlines():
  if not line or line.startswith('#'):continue
  spec=line.split('|')[0].split(';')[0].lstrip('-');fields=spec.split(':');src,dst=fields[0],fields[-1];source=a.dump/src
  if src.startswith('system/') and (a.dump/'system/system').is_dir():source=a.dump/'system'/src
  if not source.is_file():errors.append('Missing source: '+src)
  if dst in destinations:errors.append('Duplicate destination: '+dst)
  destinations[dst]=name;count+=1
 counts[name]=count
for tree in [device,a.common,a.hardware]:
 for f in tree.rglob('*.py'):
  try:ast.parse(f.read_text(),filename=str(f))
  except Exception as e:errors.append(str(e))
 for f in tree.rglob('*.xml'):
  try:ET.parse(f)
  except Exception as e:errors.append(str(f)+': '+str(e))
for n in ['qcom_us','goodix_us2']:
 f=a.dump/'odm/lib64/hw'/('fingerprint.'+n+'.so')
 r=subprocess.run(['readelf','-Ws',str(f)],capture_output=True,text=True)
 hmi[n]=r.returncode==0 and bool(re.search(r'\bOBJECT\s+GLOBAL\s+DEFAULT\s+\d+\s+HMI\b',r.stdout))
 if not hmi[n]:errors.append('Missing exported HMI: '+n)
if 'QCOM_ULTRASONIC,true' not in (device/'device.mk').read_text():errors.append('Fingerprint opt-in missing')
if 'XIAOMI_FP_QCOM_ULTRASONIC' not in (a.hardware/'aidl/fingerprint/Fingerprint.cpp').read_text():errors.append('Hardware patch missing')
if 'TARGET_SCREEN_DENSITY := 480' not in (device/'BoardConfig.mk').read_text():errors.append('Stock density mismatch')
modules={}
if a.generated_vendor:
 sets={}
 for name in counts:
  f=a.generated_vendor/name/'Android.bp';names=re.findall(r'^    name: "([^"]+)"',f.read_text(),re.M);duplicates=[k for k,v in collections.Counter(names).items() if v>1]
  modules[name]={'count':len(names),'duplicates':duplicates};sets[name]=set(names)
  errors.extend('Duplicate Soong module: '+x for x in duplicates)
 errors.extend('Cross-tree Soong module collision: '+x for x in sets['nezha']&sets['sm8850-common'])
result={'source_path_counts':counts,'fingerprint_HMI_exports':hmi,'generated_metadata_modules':modules,'errors':errors,'android_build_tested':False,'hardware_cpp_compiled':False,'runtime_tested':False,'note':'Metadata generator used read-only links to unpatched stock files; does not validate blob fixups, linker symbols, VINTF or SELinux.'}
text=json.dumps(result,indent=2)+'\n'
if a.output:a.output.write_text(text)
print(text,end='');raise SystemExit(bool(errors))

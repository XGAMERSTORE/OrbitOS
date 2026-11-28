#!/usr/bin/env python3
"""Prepare a NEW system tree for review. Does not create or flash an image."""
import argparse, hashlib, json, pathlib, re, shutil, zipfile

MODELS = ('A1602', 'A1612')
def props_at(root):
    return dict(line.split('=', 1) for line in (root / 'build.prop').read_text(errors='replace').splitlines() if '=' in line and not line.lstrip().startswith('#'))

def prepare(stock, apk, out, model):
    stock, apk, out = [pathlib.Path(x).resolve() for x in (stock, apk, out)]
    manifest_path = out.with_name(out.name + '-orbit-manifest.json')
    if model not in MODELS: raise ValueError('Unsupported model')
    if out.exists() or manifest_path.exists() or stock == out or stock in out.parents: raise ValueError('Output must be new and outside stock tree')
    if not (stock / 'build.prop').is_file() or not (stock / 'app').is_dir() or (stock / 'app').is_symlink(): raise ValueError('Expected unpacked /system tree')
    props = props_at(stock)
    models = {props.get(k) for k in ('ro.build.huami.model', 'ro.product.model')}
    if model not in models or any(m in MODELS and m != model for m in models): raise ValueError('Stock model not verified or inconsistent')
    if not any(props.get(k, '').startswith('mips') for k in ('ro.product.cpu.abi', 'ro.product.cpu.abilist')): raise ValueError('Stock MIPS architecture not verified')
    if props.get('ro.build.version.sdk') not in ('21', '22'): raise ValueError('Unexpected Android API; stop for review')
    if (stock / 'app/OrbitHome').exists(): raise ValueError('OrbitHome already exists in stock')
    if not apk.is_file() or not zipfile.is_zipfile(apk): raise ValueError('APK missing/invalid')
    with zipfile.ZipFile(apk) as z:
        if not {'AndroidManifest.xml', 'classes.dex'}.issubset(z.namelist()) or z.testzip() is not None: raise ValueError('APK structure invalid')
    shutil.copytree(stock, out, symlinks=True)
    dest = out / 'app/OrbitHome'
    dest.mkdir(); shutil.copyfile(apk, dest / 'OrbitHome.apk'); (dest / 'OrbitHome.apk').chmod(0o644); dest.chmod(0o755)
    manifest = {'model': model, 'stock_build': props.get('ro.build.fingerprint', props.get('ro.build.display.id', 'unknown')), 'apk_sha256': hashlib.sha256(apk.read_bytes()).hexdigest(), 'status': 'UNPACKED TREE ONLY; no flash image', 'required_review': ['APK identity and signature', 'stock image hash and recovery backup', 'original filesystem metadata/SELinux', 'default HOME integration', 'partition format and size', 'boot and hardware testing']}
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    return manifest

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--stock',required=True);p.add_argument('--apk',required=True);p.add_argument('--out',required=True);p.add_argument('--confirmed-model',choices=MODELS,required=True)
    a=p.parse_args()
    try: prepare(a.stock,a.apk,a.out,a.confirmed_model)
    except (ValueError,OSError,zipfile.BadZipFile) as e: p.error(str(e))
    print('Prepared',a.out,'— NOT flashable.')
if __name__=='__main__':main()

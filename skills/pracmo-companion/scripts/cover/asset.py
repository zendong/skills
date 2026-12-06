#!/usr/bin/env python3
"""Normalize, validate and hand publication covers to the installed Pracmo CLI."""
import argparse, hashlib, io, json, os, re, subprocess, sys, warnings
from pathlib import Path
from urllib.parse import urlsplit

MAX_BYTES=262_144
FORMATS={'PNG':'.png','JPEG':'.jpg','WEBP':'.webp'}
KINDS=('workbook','action','checklist','explore-collection')
SIZES=((1080,1440),(960,1280),(864,1152),(768,1024),(720,960))

def open_image(path, limit=32*1024*1024):
    from PIL import Image, ImageOps
    if path.stat().st_size>limit: raise ValueError('图片文件超过当前步骤大小限制')
    Image.MAX_IMAGE_PIXELS=25_000_000
    with warnings.catch_warnings():
        warnings.simplefilter('error', Image.DecompressionBombWarning)
        with Image.open(path, formats=list(FORMATS)) as raw:
            if getattr(raw, 'n_frames', 1)!=1: raise ValueError('练场封面仅支持静态图')
            fmt=raw.format
            image=ImageOps.exif_transpose(raw)
            image.load()
    return image,fmt

def compress(path, out, tone, allow_crop, exact=False):
    from PIL import Image, ImageOps
    image,fmt=open_image(path)
    w,h=image.size
    if min(w,h)<480: raise ValueError('图太小，请用清晰原图重新生成')
    if w*4!=h*3 and not allow_crop: raise ValueError('不是 3:4；用原图预览构图后，显式选择 --crop 再压缩')
    base=out.with_suffix('') if out.suffix in FORMATS.values() else out
    if path.resolve() in (base.with_suffix(s).resolve() for s in FORMATS.values()):
        raise ValueError('输出名须与原图不同')
    if any(base.with_suffix(s).exists() for s in FORMATS.values()):
        raise ValueError('输出已存在，使用新的输出名（避免误上传旧图）')
    rgba=image.convert('RGBA')
    matte=Image.new('RGBA',rgba.size,'#FFFFFF')
    clean=Image.new('RGB',rgba.size)
    clean.paste(Image.alpha_composite(matte,rgba).convert('RGB'))
    if tone=='graphic':
        encodings=[('PNG',{'optimize':True}),('WEBP',{'lossless':True,'method':4}),('JPEG',{'quality':92,'subsampling':0,'optimize':True}),('JPEG',{'quality':85,'subsampling':0,'optimize':True})]
    else:
        encodings=[('JPEG',{'quality':q,'subsampling':0,'optimize':True}) for q in (90,84,78)]
    eligible=[(a,b) for a,b in SIZES if a<=w and b<=h]
    if exact:
        if SIZES[0] not in eligible:
            raise ValueError('成品要求 1080×1440，原图过小，请重新渲染，不放大补足')
        eligible=[SIZES[0]]
    if not eligible:
        mul=min(w//3,h//4)
        eligible=[(3*mul,4*mul)]
    for size in eligible:
        shot=ImageOps.fit(clean,size,method=Image.Resampling.LANCZOS)
        for fmt,options in encodings:
            buf=io.BytesIO()
            shot.save(buf,format=fmt,**options)
            if buf.tell()<MAX_BYTES:
                dest=base.with_suffix(FORMATS[fmt])
                dest.parent.mkdir(parents=True,exist_ok=True)
                with dest.open('xb') as f: f.write(buf.getvalue())
                return inspect(dest)
    raise ValueError('目标体积内没有合格压缩结果；请简化画面或重新渲染')

def inspect(path):
    n=path.stat().st_size
    if not n<MAX_BYTES: raise ValueError('必须小于 256 KiB')
    image,fmt=open_image(path,MAX_BYTES-1)
    w,h=image.size
    valid_ext={FORMATS[fmt]}|({'.jpeg'} if fmt=='JPEG' else set())
    if path.suffix.lower() not in valid_ext or w*4!=h*3:
        raise ValueError('图片扩展名须与字节格式一致，尺寸须为 3:4')
    return {'file':str(path.resolve()),'width':w,'height':h,'bytes':n,'sha256':hashlib.sha256(path.read_bytes()).hexdigest()}

def safe_url(url):
    if not isinstance(url,str): return False
    u=urlsplit(url)
    return u.scheme=='https' and bool(u.hostname) and not (u.username or u.password or '?' in url or '#' in url) and '/publication-cover/' in u.path

def submit(path, cfg):
    if not cfg.allow_public_read: raise ValueError('未获用户授权公读上传，不调用 CLI')
    if not re.fullmatch('[0-9a-f]{64}',cfg.reviewed_sha256): raise ValueError('需要已审阅成品的 SHA-256')
    if not cfg.agent.strip() or not cfg.request_id.strip(): raise ValueError('需要稳定的 agent 和请求 ID')
    if inspect(path)['sha256']!=cfg.reviewed_sha256: raise ValueError('成品已改变，必须重新审阅')
    # Use a snapshot of the exact approved bytes; never pass a mutable original to CLI.
    import tempfile
    args=['pracmocli','--env','prod','--base','https://apis.pracmo.com/open/v1','--agent',cfg.agent]
    with tempfile.TemporaryDirectory(prefix='pracmo-cover-') as tmp:
        copy=Path(tmp)/('reviewed'+path.suffix.lower())
        content=path.read_bytes()
        if hashlib.sha256(content).hexdigest()!=cfg.reviewed_sha256: raise ValueError('成品已改变，必须重新审阅')
        copy.write_bytes(content)
        if not cfg.replace:
            args+=['images','upload-cover',str(copy),cfg.request_id]
        else:
            track,kind,source=cfg.replace
            if kind not in KINDS or not track.strip() or not source.strip(): raise ValueError('换图需要已核实的目标 ID 和类型')
            args+=['publication-metadata','replace-cover',track,kind,source,str(copy),cfg.request_id]
        try:
            result=subprocess.run(args,check=False,capture_output=True,text=True,timeout=150)
        except subprocess.TimeoutExpired:
            raise ValueError('上传结果未知；保留已审阅文件和原请求 ID。换图先 get 回读，再决定是否重试') from None
    if result.returncode!=0:
        raise ValueError(f'CLI 未确认成功（退出码 {result.returncode}）；保留文件和请求 ID，换图先回读，不写封面 URL')
    try:
        receipt=json.loads(result.stdout)
        if cfg.replace:
            url=receipt['data']['publicationMetadata']['coverUrl']
        else:
            if receipt['downloadVerified'] is not True: raise ValueError('未通过匿名回读')
            url=receipt['url']
        if not safe_url(url) or not re.fullmatch(
            r'/material/[1-9][0-9]*/practice-assets/'
            + hashlib.sha256(cfg.request_id.encode('utf-8')).hexdigest()
            + r'/publication-cover/'+cfg.reviewed_sha256+r'-cover\.(png|jpg|webp)',urlsplit(url).path):
            raise ValueError('回执 URL 不符合封面约定')
    except (ValueError,KeyError,TypeError) as e:
        raise ValueError(f'没有可写入的封面 URL：{e}') from None
    return {'coverUrl':url,'requestId':cfg.request_id,'replaced':bool(cfg.replace)}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest='command',required=True)
    make=sub.add_parser('compress')
    make.add_argument('input',type=Path);make.add_argument('out',type=Path)
    make.add_argument('--tone',choices=('graphic','photo'),default='graphic')
    make.add_argument('--crop',action='store_true')
    make.add_argument('--exact',action='store_true',help='保持 1080×1440，不降分辨率')
    ck=sub.add_parser('inspect');ck.add_argument('input',type=Path)
    up=sub.add_parser('upload');up.add_argument('input',type=Path)
    up.add_argument('--env',choices=('prod',),default='prod');up.add_argument('--agent',required=True);up.add_argument('--request-id',required=True)
    up.add_argument('--reviewed-sha256',required=True);up.add_argument('--allow-public-read',action='store_true')
    up.add_argument('--replace',nargs=3,metavar=('TRACK_ID','KIND','SOURCE_ID'))
    a=p.parse_args()
    try:
        if a.command=='compress': out=compress(a.input,a.out,a.tone,a.crop,a.exact)
        elif a.command=='inspect': out=inspect(a.input)
        else: out=submit(a.input,a)
        print(json.dumps(out,ensure_ascii=False))
    except (OSError,ValueError,ImportError,RuntimeError) as e:
        p.exit(2,f'{e}\n')

if __name__=='__main__': main()

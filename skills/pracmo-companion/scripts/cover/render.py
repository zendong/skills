#!/usr/bin/env python3
"""Original cover templates. Python stdlib + Inkscape OR optional Playwright."""
from pathlib import Path
from html import escape
from xml.etree import ElementTree
import argparse, base64, io, json, re, shutil, struct, subprocess, tempfile, unicodedata
W,H=1080,1440
PALETTES={
 'explore':('#F7F2E8','#152D50','#164DCE','#E7F0FF','见闻集'),
 'workbook':('#FCD64F','#1C291E','#19553E','#FFF8D1','练习册'),
 'action':('#142822','#F3FFDF','#D0F574','#264238','行动'),
 'checklist':('#F2EDFA','#271C40','#5D35A4','#E4D9F5','清单'),
}
FAMILY="Noto Sans CJK SC, PingFang SC, Microsoft YaHei, sans-serif"
def valid(s,n,optional=False):
    if not isinstance(s,str) or len(s)>n or any(unicodedata.category(c) in ('Cc','Cf','Cs') for c in s):
        raise ValueError('字段类型、长度或字符不合法')
    s=s.strip()
    if not optional and not s: raise ValueError('内容不能为空')
    return s
def units(s): return sum(1 if unicodedata.east_asian_width(c) in 'WFA' else .66 for c in s)
LAYOUTS=('classic','number','compare','roadmap','concept','matrix','feature')

def art_data(path):
    from PIL import Image, ImageOps
    from asset import open_image
    im,_=open_image(path)
    # No asset can bring its own script, URL or image metadata into HTML.
    rgb=Image.new('RGB',im.size,'#FFFFFF')
    rgba=im.convert('RGBA')
    rgb.paste(rgba,mask=rgba.getchannel('A'))
    field=ImageOps.fit(rgb,(920,510),method=Image.Resampling.LANCZOS)
    out=io.BytesIO()
    field.save(out,'JPEG',quality=90,optimize=True)
    return 'data:image/jpeg;base64,'+base64.b64encode(out.getvalue()).decode('ascii')

def render(d, art=None):
    allowed={'kind','lines','anchor','context','motif','layout','points'}
    if set(d)-allowed: raise ValueError('未知字段')
    k=d['kind']
    if k not in PALETTES: raise ValueError('未知练法类别')
    bg,fg,acc,tint,label=PALETTES[k]
    lines=d['lines']
    if not isinstance(lines,list) or len(lines) not in (2,3): raise ValueError('标题请按语义断成 2–3 行')
    lines=[valid(s,15) for s in lines]
    if any(re.match(r'^[，。？！；：、）】》,.!?]',s) or re.search(r'[（【《]$',s) for s in lines):
        raise ValueError('请调整标题断行，避免标点落在错误一侧')
    size=int(min(136, (W-164)/max(units(s) for s in lines)))
    if d.get('layout')=='feature' and len(lines)==3: size=min(size,108)
    if size<84: raise ValueError('标题太拥挤，请重写短句，不要压小字')
    a=valid(d.get('anchor',''),7,True)
    sub=valid(d.get('context',''),16,True)
    if units(a)>6 or units(sub)>16: raise ValueError('锚点或辅助文字太长')
    motif=d.get('motif','auto')
    if motif not in ('auto','abstract','orbit','graph','steps','checks'): raise ValueError('未知图示')
    if motif=='auto': motif={'explore':'abstract','workbook':'abstract','action':'steps','checklist':'checks'}[k]
    layout=d.get('layout','classic')
    if layout not in LAYOUTS: raise ValueError('未知封面布局')
    if art and (layout!='feature' or not re.fullmatch(r'data:image/jpeg;base64,[a-zA-Z0-9+/]+=*', art)): raise ValueError('主图须是模块生成的 JPEG 数据，且只用于 feature 布局')
    points=d.get('points',[])
    require={'compare':2,'roadmap':3,'concept':3,'matrix':4}.get(layout,0)
    if not isinstance(points,list) or len(points)!=require: raise ValueError(f'{layout} 要求 {require} 个 labels')
    points=[valid(v,9) for v in points]
    if any(units(v)>7 for v in points): raise ValueError('内容标签过长，请缩短')
    number=re.fullmatch(r'([1-9][0-9]{0,2})\s*([^\d]+)',a) if layout=='number' else None
    if layout=='number' and not number: raise ValueError('数字布局需要实际核实的数字和单位，例如 3 道题')
    parts=[]
    def add(s): parts.append(s)
    def rect(x,y,w,h,fill,rx=0): add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"/>')
    def tx(x,y,s,fs,fill,weight=700): add(f'<text x="{x}" y="{y}" font-size="{fs}" fill="{fill}" font-weight="{weight}">{escape(s)}</text>')
    def path(p,stroke,width=6): add(f'<path d="{p}" fill="none" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>')
    def dot(x,y,r,fill): add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')
    rect(0,0,W,H,bg)
    rect(80,82,172,66,acc,15)
    tx(104,129,label,39,('#162822' if k=='action' else '#FFFFFF'))
    path('M 80 192 H 1000',acc,3)
    for i,s in enumerate(lines): tx(76,334+i*(size+17),s,size,fg,800)
    if layout=='classic':
        shift=0 if len(lines)==3 else -70
        rect(80,787+shift,920,400,tint,42)
        add(f'<g transform="translate(0 {shift})">')
        if motif=='orbit':
            for x in range(130,1000,70): path(f'M {x} 810 V 1164','#CFDDFC',2)
            for y in range(838,1165,58): path(f'M 99 {y} H 980','#CFDDFC',2)
            add(f'<ellipse cx="738" cy="988" rx="193" ry="120" fill="none" stroke="{acc}" stroke-width="9" transform="rotate(-24 738 988)"/>')
            dot(738,988,58,acc);dot(868,873,38,'#EBAA26')
            path('M 719 988 H 757 M 738 969 V 1007','#FFFFFF',4)
        elif motif=='graph':
            rect(568,853,376,240,acc,26)
            path('M 620 1046 H 894 M 646 1067 V 890',bg,5)
            path('M 654 1018 L 867 916',bg,10)
            dot(753,971,11,'#FFF8D1')
        elif motif=='steps':
            path('M 593 1042 H 693 V 980 H 787 V 914 H 909',acc,11)
            path('M 877 883 L 909 914 L 877 945',acc,11)
            dot(593,1042,16,acc);dot(787,980,12,acc)
        elif motif=='checks':
            for y in (864,950,1036):
                rect(586,y,54,54,('#FFFFFF' if y==1036 else acc),12)
                if y!=1036: path(f'M 599 {y+27} l 10 10 l 18 -23','#FFFFFF',5)
                path(f'M 681 {y+27} H {919 if y!=950 else 864}',acc,6)
        else:
            for i in range(3):
                rect(610+i*53,887+i*38,244,112,acc if i==2 else bg,25)
            path('M 767 1001 H 888 M 767 1030 H 854',fg,5)
        if a:
            fs=int(min(90, 365/max(units(a),1)))
            tx(126,1008,a,fs,acc,800)
        add('</g>')
    elif layout=='number':
        rect(80,765,920,411,acc,38)
        on_accent=bg if k!='action' else '#142822'
        tx(116,1085,number[1],300 if len(number[1])<3 else 225,on_accent,900)
        tx(690,1050,number[2].strip(),int(min(64,280/units(number[2].strip()))),on_accent,800)
    elif layout=='compare':
        for i,v in enumerate(points):
            x=80+i*476
            rect(x,774,444,393,acc if i else tint,26)
            ink=('#142822' if k=='action' else bg) if i else fg
            tx(x+38,873,f'0{i+1}',54,ink,800)
            tx(x+38,1010,v,int(min(67,366/units(v))),ink,800)
            path(f'M {x+39} 1064 H {x+200}',ink,5)
    elif layout=='roadmap':
        for i,v in enumerate(points):
            y=756+i*138
            rect(80,y,920,114,tint,20)
            dot(151,y+57,31,acc)
            tx(136,y+73,str(i+1),38,'#142822' if k=='action' else bg,800)
            tx(217,y+76,v,57,fg,800)
            if i<2: path(f'M 151 {y+115} V {y+137}',acc,4)
    elif layout=='concept':
        rect(80,747,920,431,tint,35)
        for i,v in enumerate(points):
            cx=249+i*291
            if i<2: path(f'M {cx+65} 948 H {cx+226}',acc,6)
            dot(cx,948,59,acc)
            dot(cx,948,23,tint)
            fs=int(min(52,243/units(v)))
            tx(int(cx-units(v)*fs/2),1081,v,fs,fg,800)
        if a: tx(127,848,a,58,acc,800)
    elif layout=='matrix':
        for i,v in enumerate(points):
            x=80+(i%2)*467; y=743+(i//2)*218
            rect(x,y,452,199,tint,22)
            path(f'M {x+35} {y+67} l 14 14 l 23 -27',acc,8)
            tx(x+36,y+145,v,min(60,int(365/units(v))),fg,800)
    else:  # image-led with text on solid paper, or clean geometry if no art
        if art:
            add(f'<image x="80" y="678" width="920" height="510" href="{art}" xmlns:xlink="http://www.w3.org/1999/xlink" xlink:href="{art}"/>')
        else:
            rect(80,678,920,510,tint,24)
            dot(699,932,168,acc)
            path('M 620 1016 L 700 823 L 790 1016 Z',bg,10)
            path('M 109 1068 H 478 M 109 1104 H 361',acc,6)
            if a: tx(112,984,a,64,fg)
    if sub: tx(80,1258,sub,46,fg,600)
    path('M 80 1354 H 1000',acc,3)
    svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="{FAMILY}" role="img" aria-label="{escape(" ".join(lines),quote=True)}">{"".join(parts)}</svg>'
    return svg
def write(d, out, engine, artwork=None):
    svg=render(d, art_data(artwork) if artwork else None)
    html=f'''<!doctype html><html lang="zh-CN"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta http-equiv="Content-Security-Policy" content="default-src 'none'; img-src data:; style-src 'unsafe-inline'"><title>练成 · 封面</title><style>body{{margin:0;background:#eee}}svg{{display:block;width:min(100vw,1080px);height:auto}}</style>{svg}</html>'''
    out.parent.mkdir(parents=True,exist_ok=True)
    out.with_suffix('.html').write_text(html,encoding='utf-8')
    if engine=='none': return
    with tempfile.TemporaryDirectory(dir=out.parent) as temp:
        p=Path(temp)/'cover.png'
        if engine=='inkscape':
            if not shutil.which('inkscape'): raise RuntimeError('需要安装 Inkscape，或使用 --engine playwright')
            # Extract only our own typed SVG from the generated HTML, not caller HTML.
            html_render=out.with_suffix('.html').read_text(encoding='utf-8')
            vector=html_render[html_render.index('<svg'):html_render.index('</svg>')+6]
            ElementTree.fromstring(vector)
            src=Path(temp)/'cover.svg'; src.write_text(vector,encoding='utf-8')
            subprocess.run(['inkscape',str(src),'--export-area-page',f'--export-filename={p}'],check=True,capture_output=True,timeout=35)
        else:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as pw:
                b=pw.chromium.launch()
                page=b.new_page(viewport={'width':W,'height':H},device_scale_factor=1)
                page.route('**/*',lambda route: route.abort() if route.request.url.startswith(('http:','https:')) else route.continue_())
                page.goto(out.with_suffix('.html').resolve().as_uri(),timeout=15000)
                page.evaluate('document.fonts.ready')
                page.locator('svg').screenshot(path=str(p),timeout=15000)
                b.close()
        with p.open('rb') as f: header=f.read(24)
        if header[:8]!=b'\x89PNG\r\n\x1a\n' or struct.unpack('>II',header[16:24])!=(W,H):
            raise RuntimeError('PNG 尺寸不符')
        p.replace(out.with_suffix('.png'))
if __name__=='__main__':
    p=argparse.ArgumentParser()
    p.add_argument('input',type=Path);p.add_argument('output',type=Path)
    p.add_argument('--engine',choices=('inkscape','playwright','none'),default='inkscape')
    p.add_argument('--art',type=Path,help='已获准使用的本地无字素材，仅 feature')
    args=p.parse_args()
    write(json.loads(args.input.read_text(encoding='utf-8')),args.output,args.engine,args.art)

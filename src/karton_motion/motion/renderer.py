from __future__ import annotations

from functools import lru_cache
import math
from PIL import Image, ImageDraw, ImageFont
from .director import AdSpec


@lru_cache(maxsize=32)
def font(path: str, size: int):
    return ImageFont.truetype(path,size)


def place_text(image,draw,xy,text,face,fill,role):
    draw.text(xy,text,font=face,fill=fill)
    box=draw.textbbox(xy,text,font=face)
    image.info["text_bounds"]=[*image.info.get("text_bounds",[]),{"role":role,"box":box}]


def child_text_bounds(parent,child,xy):
    dx,dy=xy
    translated=[{"role":item["role"],"box":(a+dx,b+dy,c+dx,d+dy)}
                for item in child.info.get("text_bounds",[]) for a,b,c,d in [item["box"]]]
    parent.info["text_bounds"]=[*parent.info.get("text_bounds",[]),*translated]


def wrap(text, face, width):
    words=text.split()
    lines=[]; current=""
    for word in words:
        proposed=(current+" "+word).strip()
        if face.getlength(proposed)>width and current:
            lines.append(current); current=word
        else:
            current=proposed
    if current: lines.append(current)
    if any(face.getlength(line)>width for line in lines):
        raise ValueError("Слово не помещается в текстовый блок")
    return lines


def panel(spec: AdSpec):
    _,_,w,h=spec.box
    layer=Image.new("RGBA",(w+40,h+40),(0,0,0,0))
    d=ImageDraw.Draw(layer)
    d.rounded_rectangle((16,20,w+32,h+34),radius=40,fill=(0,0,0,85))
    d.rounded_rectangle((0,0,w,h),radius=36,fill="#F5F3EA")
    accent=spec.accent
    dark="#17251D"
    if spec.template=="card":
        # Abstract monochrome geometry follows the supplied brand reference.
        # No balance, card digits, conversion rate, or personal screenshot pixels.
        card=Image.new("RGBA",(302,174),"#050505")
        cd=ImageDraw.Draw(card)
        cd.ellipse((-100,-95,205,270),fill="#272727")
        cd.polygon([(23,34),(180,34),(0,154)],fill="#050505")
        cd.polygon([(108,87),(156,142),(41,142)],fill="#050505")
        place_text(card,cd,(22,24),spec.brand,font(spec.font_bold,40),"white","ad-brand")
        cd.line((231,139,274,139),fill="#777777",width=3)
        mask=Image.new("L",card.size,0)
        ImageDraw.Draw(mask).rounded_rectangle((0,0,301,173),radius=22,fill=255)
        card.putalpha(mask)
        layer.alpha_composite(card,(42,34))
        child_text_bounds(layer,card,(42,34))
        if spec.logo:
            logo=Image.open(spec.logo).convert("RGBA");logo.thumbnail((190,60))
            layer.alpha_composite(logo,(380,68))
    elif spec.template=="editorial":
        d.line((42,47,w-42,47),fill=dark,width=4)
        place_text(layer,d,(42,78),spec.brand,font(spec.font_bold,62),dark,"ad-brand")
        d.ellipse((w-127,94,w-62,159),fill=accent)
    else:
        d.polygon([(0,0),(w,0),(w,120),(0,180)],fill=accent)
        place_text(layer,d,(42,44),spec.brand,font(spec.font_bold,58),dark,"ad-brand")
        d.line((w-155,145,w-65,190),fill=dark,width=10)
    face=font(spec.font_bold,58)
    lines=wrap(spec.offer,face,w-84)
    if len(lines)>2:
        raise ValueError("Оффер должен занимать не более двух строк")
    for i,line in enumerate(lines):
        place_text(layer,d,(42,246+i*76),line,face,dark,"ad-offer")
    d.rounded_rectangle((42,443,w-42,532),radius=20,fill=accent)
    cf=font(spec.font_bold,40)
    place_text(layer,d,(68,458),spec.cta,cf,dark,"ad-cta")
    legal="Реклама"+(" · "+spec.advertiser if spec.advertiser else "")
    legal_lines=wrap(legal,font(spec.font,24),w-84)
    if len(legal_lines)>2:
        raise ValueError("Сведения о рекламодателе не помещаются; нужен другой layout")
    for i,line in enumerate(legal_lines):
        place_text(layer,d,(42,550+i*28),line,font(spec.font,24),"#3D493D","ad-disclosure")
    return layer


def offset(index: int, count: int) -> int:
    if index<9:
        p=index/9
        # Small, deterministic overshoot; text becomes readable only at rest.
        ease=1+1.3*(p-1)**3+0.3*(p-1)**2
        return round((1-ease)*1100)
    if index>=count-12:
        return round(((index-(count-12))/11)**3*1100)
    return 0


def composite(base: Image.Image, spec: AdSpec, index: int, prepared=None):
    out=base.convert("RGBA")
    x,y,_,_=spec.box
    shift=offset(index,spec.frames)
    decoration=prepared if prepared is not None else panel(spec)
    out.alpha_composite(decoration,(x,y+shift))
    child_text_bounds(out,decoration,(x,y+shift))
    out.info["ad_reading_phase"]=9<=index<spec.frames-12
    return out.convert("RGB")


def draft_label(image: Image.Image, font_path: str):
    out=image.copy(); d=ImageDraw.Draw(out)
    d.rounded_rectangle((80,151,1000,240),radius=14,fill="#17251D")
    face=font(font_path,30)
    for y,text in ((162,"ЧЕРНОВИК"),(199,"НЕ ДЛЯ ПУБЛИКАЦИИ")):
        x=(1080-face.getlength(text))/2
        place_text(out,d,(x,y),text,face,"#F5F3EA","draft")
    return out

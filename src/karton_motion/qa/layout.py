"""Check actual renderer text bounds on every output frame, without OCR claims."""
def inspect_layout(image,index,safe):
    boxes=image.info.get("text_bounds",[])
    issues=[]
    for item in boxes:
        if item["role"].startswith("ad-") and not image.info.get("ad_reading_phase",False):
            continue  # Entry/exit deliberately travel outside the reading zone.
        left,top,right,bottom=item["box"]
        if left<safe.side or right>1080-safe.side or top<safe.top or bottom>1920-safe.bottom:
            issues.append({"frame":index,"reason":"text_outside_safe_zone",**item})
    captions=[b["box"] for b in boxes if b["role"]=="caption"]
    ads=[b["box"] for b in boxes if b["role"].startswith("ad-")]
    for a,b,c,d in captions:
        if any(max(a,e)<min(c,g) and max(b,f)<min(d,h) for e,f,g,h in ads):
            issues.append({"frame":index,"reason":"caption_ad_collision"})
            break
    return issues

"""Local VLM sample check; explicitly does not claim full visual/privacy acceptance."""
import base64
import io
from pathlib import Path
import cv2
from PIL import Image,ImageDraw,ImageFont
from karton_motion.config import load_config
from karton_motion.analysis.local_models import Ollama
from karton_motion.util import atomic_json,digest

config=load_config(Path("config.yaml"))
path=config.work_dir/"previews/reels/reel-01/video.mp4"
cap=cv2.VideoCapture(str(path))
times=[.5,2.8,15.05,15.4,17,19.4,24.5,26.8]
sheet=Image.new("RGB",(1080,1040),"#17251d")
for i,t in enumerate(times):
    cap.set(cv2.CAP_PROP_POS_MSEC,t*1000);ok,bgr=cap.read()
    if not ok:continue
    frame=Image.fromarray(cv2.cvtColor(bgr,cv2.COLOR_BGR2RGB));frame.thumbnail((270,480))
    x=i%4*270;y=i//4*520
    sheet.paste(frame,(x,y+30))
    ImageDraw.Draw(sheet).text((x+8,y+4),f"{t:.2f} s",fill="white",font=ImageFont.truetype(str(config.font),20))
cap.release()
buf=io.BytesIO();sheet.save(buf,format="JPEG",quality=88)
prompt=("Выборочные кадры готового черновика. Проверь только видимые проблемы: титры, рекламная плашка, "
        "обрезанные строки, перекрытия, потенциально открытые личные данные, включая имена/ФИО/профиль. "
        "НЕ ПЕРЕПИСЫВАЙ никаких имён, чисел, реквизитов или личного текста. Ответ JSON только с полями "
        "text_clipped:bool,ad_readable:bool,caption_ad_collision:bool,potential_private_data:bool, "
        "manual_review_needed:bool. Отсутствие видимых ошибок на пробах не доказывает качество всего видео.")
result,metrics=Ollama(config).generate(prompt,[base64.b64encode(buf.getvalue()).decode()])
allowed={k:result.get(k) for k in ("text_clipped","ad_readable","caption_ad_collision","potential_private_data","manual_review_needed")}
atomic_json(path.parent/"sampled_visual_qa.json",{"video_sha256":digest(path),"sample_times":times,"review":allowed,"metrics":metrics,"full_review":False})
print("Local sampled review saved; full review remains required")

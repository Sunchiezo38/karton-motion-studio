"""High resolution, single-frame QA through localhost only; never a full review."""
import argparse
from pathlib import Path
from karton_motion.config import load_config
from karton_motion.analysis.local_models import Ollama,image_at
from karton_motion.util import atomic_json,digest

parser=argparse.ArgumentParser()
parser.add_argument("--reel",default="reel-01-telegram")
parser.add_argument("--times",nargs="+",type=float,default=[.5,2.8,15.6,17,19,24.5,26.8])
args=parser.parse_args()
config=load_config(Path("config.yaml"))
path=config.work_dir/"previews/reels"/args.reel/"video.mp4"
video_sha256=digest(path)
schema={"type":"object","properties":{
    "overlay_text_clipped":{"type":"boolean"},
    "caption_ad_collision":{"type":"boolean"},
    "ad_readable":{"type":"boolean"},
    "private_regions":{"type":"array","items":{"type":"object","properties":{
        "kind":{"type":"string","enum":["profile_name","email","phone","card_details","balance","payment","qr","account_id","uncertain_small_text"]},
        "box":{"type":"array","items":{"type":"number","minimum":0,"maximum":1},"minItems":4,"maxItems":4},
        "confidence":{"type":"number","minimum":0,"maximum":1}},
        "required":["kind","box","confidence"],"additionalProperties":False}}},
    "required":["overlay_text_clipped","caption_ad_collision","ad_readable","private_regions"],"additionalProperties":False}
model=Ollama(config)
results=[]
for t in args.times:
    prompt=("Проверь один кадр готового ролика. Ответ строго по схеме. Проверяй обрезание только НОВЫХ "
            "крупных титров/субтитров/рекламы, не мелкого интерфейса монитора в исходнике. "
            "ЧЕРНОВИК — отдельный намеренный титр. Фон снят камерой. Если рекламной плашки нет, "
            "ad_readable=true и caption_ad_collision=false. Найди только реально ВИДИМЫЕ незакрытые "
            "личные данные: профиль/ФИО, email, телефоны, баланс, карты, платежи, QR. Непрозрачные "
            "тёмные прямоугольники — маски, внутри них ничего не видно. Не считай логотипы/названия "
            "сервиса, график валют, общие кнопки и пункты меню личными сведениями. "
            "Не переписывай никакого текста, имён или чисел из кадра. Координаты private_regions.box "
            "строго [x,y,width,height], нормированы 0..1 относительно всего кадра. "
            "Если данных не видно, private_regions=[].")
    result,metrics=model.generate(prompt,[image_at(path,t,max_side=1920)],schema)
    regions=result.get("private_regions",[])
    valid=True
    for region in regions:
        box=region.get("box",[])
        if len(box)!=4 or not all(isinstance(v,(int,float)) and 0<=v<=1 for v in box):
            valid=False
        elif box[0]+box[2]>1.001 or box[1]+box[3]>1.001:
            valid=False
    results.append({"time":t,"review":result,"response_valid":valid,"metrics":metrics})
    atomic_json(path.parent/"individual_frame_qa.json",{"video_sha256":video_sha256,"frames":results,"full_review":False})
    print({"time":t,"review":result},flush=True)

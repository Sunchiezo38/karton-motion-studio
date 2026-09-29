"""Create an offline gallery of existing local review artifacts."""
import html
from pathlib import Path
from karton_motion.config import load_config

config=load_config(Path("config.yaml"))
root=config.work_dir/"previews"
entries=[
    ("motion-telegram","Карта прямо в Telegram","4,5 секунды · чёрная карта по вашему референсу","motion.mp4"),
    ("reels/reel-01-telegram","Монтажная проба · Telegram","27,3 секунды · речь, музыка, субтитры и реклама","video.mp4"),
    ("motion","Оплата нейросетей рублями","4,5 секунды · основной оффер","motion.mp4"),
    ("motion-editorial","Спокойная типографика","4,5 секунды · шаблон Editorial","motion.mp4"),
    ("motion-action","Направленное движение","4,5 секунды · шаблон Action","motion.mp4"),
]
cards=[]
for folder,title,description,filename in entries:
    if not (root/folder/filename).is_file():continue
    cards.append(f'<article><h2>{html.escape(title)}</h2><p>{html.escape(description)}</p>'
                 f'<video controls playsinline preload="metadata" src="{folder}/{filename}"></video>'
                 f'<a href="{folder}/index.html">Открыть отдельно →</a></article>')
document='''<!doctype html><html lang="ru"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>Картон · просмотр</title><style>
*{box-sizing:border-box}body{margin:0;background:#141414;color:#f5f5f5;font:16px/1.5 Arial,sans-serif}
main{max-width:1300px;margin:auto;padding:36px 24px}header{max-width:820px;margin-bottom:30px}
h1{font-size:38px;letter-spacing:-1px;margin-bottom:12px}h2{font-size:21px;margin:0}
p{color:#bbb}header p{font-size:18px}.tag{font-size:12px;letter-spacing:2px;color:#aaa}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(290px,1fr));gap:22px}
article{background:#232323;border:1px solid #373737;border-radius:20px;padding:20px}
video{width:100%;max-height:630px;background:#080808;border-radius:12px;display:block;margin:18px 0}
a{color:#f5f5f5;text-decoration:underline;text-underline-offset:4px}footer{margin-top:36px;color:#bbb}
</style><main><header><div class="tag">КАРТОН · ЛОКАЛЬНЫЙ ПРОСМОТР</div>
<h1>Карта прямо в Telegram</h1>
<p>Рекламные вставки и монтажная проба по вашему видео. Всё открывается с этой машины.</p>
<p>Черновики: полный просмотр, слова субтитров и маски ещё требуют проверки.</p></header>
<div class="grid">'''+"\n".join(cards)+'''</div><footer>
Версия Telegram использует ту же историю, что и основной рилс.
Музыка создана локально; оценка звучания остаётся частью просмотра.</footer></main></html>'''
(root/"index.html").write_text(document,encoding="utf-8")
print("Local review gallery: previews/index.html")

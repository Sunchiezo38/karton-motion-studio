"""Exercise a real campaign edit: reuse ASR and masked master, create a named variant."""
from pathlib import Path
from karton_motion.config import load_config
from karton_motion.analysis.local_models import transcribe
from karton_motion.render.compositor import render_reel
from karton_motion.util import digest,atomic_json

config=load_config(Path("config.yaml"))
config.campaign.offer="Карта прямо в Telegram"
asr=transcribe(config,digest(config.source))
report=render_reel(config,variant="telegram")
assert report["master_cache_hit"], "Campaign-only edit unexpectedly rebuilt the master"
atomic_json(config.work_dir/"local/campaign_cache_test.json",{"master_cache_hit":report["master_cache_hit"],
    "asr_model_revision":asr["model_revision"],"variant":"reel-01-telegram", "offer_changed":True})

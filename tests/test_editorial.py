from karton_motion.config import Config
from karton_motion.editorial import planner
from karton_motion.util import atomic_json


def test_manual_annotation_works_without_ollama(tmp_path,monkeypatch):
    annotation=tmp_path/"manual.json"
    atomic_json(annotation,{"summary":"Provisional test", "reviewed_sample_times":[],
        "test_interval_start":0,"test_interval_end":120,"candidates":[],
        "rejection_reasons":[],"private_speech_intervals":[]})
    config=Config(source=tmp_path/"input.mp4",work_dir=tmp_path,editorial_file=annotation)
    monkeypatch.setattr(planner,"probe",lambda *a,**k:{"source_sha256":"test","format":{"duration":120}})
    monkeypatch.setattr(planner,"transcribe",lambda *a:{"segments":[]})
    monkeypatch.setattr(planner,"detect_scenes",lambda *a:[])
    def unavailable(*a,**k):
        raise AssertionError("Manual workflow contacted a model")
    monkeypatch.setattr(planner,"Ollama",unavailable)
    result=planner.analyze(config)
    assert result["needs_editorial_review"]
    assert result["model_digest"] is None

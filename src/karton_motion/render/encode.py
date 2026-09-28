from pathlib import Path
import os
import subprocess
import uuid
from ..util import run


def encode_frames(frames, output: Path, count: int, audio: Path | None=None, crf=18):
    output.parent.mkdir(parents=True,exist_ok=True)
    temp=output.with_name(output.stem+"."+uuid.uuid4().hex+".tmp.mp4")
    command=["ffmpeg","-v","error","-y","-f","rawvideo","-pixel_format","rgb24",
             "-video_size","1080x1920","-framerate","30","-i","pipe:0"]
    if audio:
        command += ["-i",str(audio),"-map","0:v:0","-map","1:a:0","-c:a","aac","-b:a","192k","-ar","48000"]
    else:
        command += ["-f","lavfi","-i","anullsrc=r=48000:cl=stereo","-map","0:v:0","-map","1:a:0","-c:a","aac","-b:a","192k"]
    command += ["-frames:v",str(count),"-t",str(count/30),"-c:v","libx264","-crf",str(crf),
                "-preset","fast","-pix_fmt","yuv420p","-r","30","-movflags","+faststart","-map_metadata","-1",str(temp)]
    process=subprocess.Popen(command,stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
    written=0
    try:
        for image in frames:
            process.stdin.write(image.convert("RGB").tobytes())
            written+=1
        process.stdin.close()
        err=process.stderr.read()
        code=process.wait(timeout=180)
        if code or written!=count:
            raise RuntimeError(f"encode failed: code={code}, frames={written}/{count}")
        os.replace(temp,output)
    finally:
        if process.poll() is None:
            process.kill();process.wait()
        temp.unlink(missing_ok=True)

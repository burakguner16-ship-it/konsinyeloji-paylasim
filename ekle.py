"""Videoyu takvime ekler.
Kullanım: python3 ekle.py <id> <video_sfx.mp4> <kapak.png> <paylasim.txt> <zaman ISO>
Videonun sonuna 0,3 sn kapak karesi eklenir, Instagram kapağı o kare olur (kapak_ms)."""
import json, os, subprocess, sys
from datetime import datetime, timedelta, timezone
from PIL import Image

FF = "/opt/homebrew/bin/ffmpeg"
FP = "/opt/homebrew/bin/ffprobe"
BASE = "https://burakguner16-ship-it.github.io/konsinyeloji-paylasim/v/"
HERE = os.path.dirname(os.path.abspath(__file__))

vid_id, video, kapak, metin, zaman = sys.argv[1:6]
out_mp4 = os.path.join(HERE, "v", vid_id + ".mp4")
out_jpg = os.path.join(HERE, "v", vid_id + ".jpg")

dur = float(subprocess.check_output([FP, "-v", "error", "-show_entries", "format=duration",
                                     "-of", "csv=p=0", video]).decode())
Image.open(kapak).convert("RGB").resize((1080, 1920)).save(out_jpg, quality=90)

EK = 0.3
subprocess.run([FF, "-y", "-v", "error", "-i", video, "-loop", "1", "-t", str(EK), "-i", out_jpg,
                "-f", "lavfi", "-t", str(EK), "-i", "anullsrc=r=48000:cl=stereo",
                "-filter_complex",
                "[0:v]fps=30,format=yuv420p,setsar=1[a];[1:v]fps=30,format=yuv420p,setsar=1[b];"
                "[0:a]aresample=48000[x];[2:a]aresample=48000[y];"
                "[a][x][b][y]concat=n=2:v=1:a=1[v][au]",
                "-map", "[v]", "-map", "[au]", "-c:v", "libx264", "-crf", "20", "-preset", "medium",
                "-c:a", "aac", "-b:a", "192k", "-movflags", "+faststart", out_mp4], check=True)

takvim_p = os.path.join(HERE, "takvim.json")
takvim = json.load(open(takvim_p, encoding="utf-8"))
takvim = [t for t in takvim if t["id"] != vid_id]
# Saati 12 saatten fazla geçmiş kayıtlar takvimden düşer (Make her kayıt için kredi harcıyor). Video dosyaları v/ içinde kalır.
sinir = datetime.now(timezone.utc) - timedelta(hours=12)
eski = [t["id"] for t in takvim if datetime.fromisoformat(t["zaman"]) < sinir]
takvim = [t for t in takvim if t["id"] not in eski]
if eski: print("takvimden düştü (paylaşıldığını kontrol et):", ", ".join(eski))
takvim.append({"id": vid_id, "zaman": zaman, "video": BASE + vid_id + ".mp4",
               "kapak": BASE + vid_id + ".jpg", "kapak_ms": int((dur + EK / 2) * 1000),
               "aciklama": open(metin, encoding="utf-8").read().strip()})
json.dump(takvim, open(takvim_p, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(vid_id, "eklendi, kapak_ms", int((dur + EK / 2) * 1000))

# Günde en fazla 1 "alacaksan dur" (kullanıcı 24.12.2026): fazlası sonraki güne kayar
import subprocess, sys as _s
subprocess.run([_s.executable, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "araclar", "cesit.py")])

#!/usr/bin/env python3
"""Ellis Knowledge Studio - full-screen Shorts (the Dec 2026 style that replaced the template reels).

    python3 shorts/make_short.py jobs/<slug>.json --out reel.mp4 [--silent] [--sheet sheet.jpg]

A job has "format":"short", a "scene" (shorts/scenes/<scene>.html), "captions" [{say, show}] and the scene's own
settings. Everything on screen is timed from the captions ("cap": 3.5 = halfway through caption 3), so one scene
works in any language: translate the captions, labels and endcard, change voice_id and lang. See shorts/README.md.
"""
import argparse, base64, json, os, shutil, subprocess, sys, tempfile
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.dirname(HERE))
def need(mod, pkg=None):
    try: return __import__(mod)
    except ImportError:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", pkg or mod], check=True); return __import__(mod)
np = need("numpy"); SR = 48000; FPS = 30

def already_hanging(chess, b, m):
    """Squares of the mover's pieces that were attacked and undefended before the mistake m, and that m does nothing about."""
    after = b.copy(); after.push(m); me = b.turn
    return {q for q, pc in b.piece_map().items() if pc.color == me and pc.piece_type not in (chess.PAWN, chess.KING) and q != m.from_square
            and b.attackers(not me, q) and not b.attackers(me, q) and after.attackers(not me, q) and not after.attackers(me, q)}

def chess_nodes(job):
    """Replays every line (so an illegal move stops the build) and works out where each piece is after each move."""
    chess = need("chess"); ids = None; out = {}
    for name, line in job["lines"].items():
        b = chess.Board(); at = {s: i for i, s in enumerate(chess.SquareSet(b.occupied))}
        sq0 = list(chess.SquareSet(b.occupied)); ids = [("w" if b.color_at(s) else "b") + b.piece_at(s).symbol().upper() for s in sq0]
        pos = [chess.square_name(s) for s in sq0]; nodes = [{"p": pos[:]}]
        ignored = set()
        for n, san in enumerate(line.split()):
            m = b.parse_san(san.rstrip("?!")); cap = m.to_square
            if b.is_en_passant(m): cap = chess.square(chess.square_file(m.to_square), chess.square_rank(m.from_square))
            if m.promotion: raise SystemExit("Promotion is not supported yet")
            if cap in at: pos[at.pop(cap)] = None
            i = at.pop(m.from_square); at[m.to_square] = i; pos[i] = chess.square_name(m.to_square)
            if b.is_castling(m):
                r = chess.square_rank(m.from_square); k = b.is_kingside_castling(m)
                f, t = chess.square(7 if k else 0, r), chess.square(5 if k else 3, r); j = at.pop(f); at[t] = j; pos[j] = chess.square_name(t)
            if ignored and m.to_square in ignored and b.is_capture(m) and not b.gives_check(m):
                raise SystemExit(f"{san} in {name} just takes a piece that was already hanging before the mistake. Club players don't miss that: pick another trap (shorts/README.md, rule 8)")
            clean = b.san(m); mark = san[len(san.rstrip("?!")):]
            ignored = already_hanging(chess, b, m) if mark == "??" else set()
            b.push(m)
            if san.rstrip("?!").endswith("#") and not b.is_checkmate(): raise SystemExit(f"{san} in {name} is not checkmate")
            nodes.append({"p": pos[:], "m": [chess.square_name(m.from_square), chess.square_name(m.to_square)], "l": f"{n//2+1}{'...' if n % 2 else '.'}{clean}{mark}"})
        for nd, e in zip(nodes, job.get("evals", {}).get(name, [])): nd["e"] = e
        out[name] = nodes
    job["nodes"], job["pieces"] = out, ids

def load(f):
    r = subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-f", "f32le", "-ac", "2", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
def lufs(x):
    p = subprocess.run(["ffmpeg", "-hide_banner", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "ebur128=framelog=quiet", "-f", "null", "-"], input=x.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    return float(p.split("I:")[-1].split("LUFS")[0])
def fx(kind, amp, seed):
    r = np.random.default_rng(seed)
    if kind == "knock":
        t = np.arange(int(.16*SR))/SR; s = np.sin(2*np.pi*178*t)*np.exp(-t*55)+.6*np.sin(2*np.pi*412*t)*np.exp(-t*90)+.35*r.normal(size=len(t))*np.exp(-t*300)
    elif kind == "boom":
        t = np.arange(int(.7*SR))/SR; s = np.sin(2*np.pi*(62*t+9*(1-np.exp(-t*18))))*np.exp(-t*6)
    elif kind == "rumble":  # earthquake: filtered noise plus a low growl, fading over 2 s
        n = 2*SR; t = np.arange(n)/SR; w = np.convolve(r.normal(size=n+600), np.hanning(601)/300, "valid")*14
        s = (w*(1+.5*np.sin(2*np.pi*11*t))+.7*np.sin(2*np.pi*46*t+2*np.sin(2*np.pi*7*t))+.35*np.sin(2*np.pi*92*t))*np.minimum(1, t*30)*np.exp(-t*1.9)
    elif kind == "pop":
        t = np.arange(int(.14*SR))/SR; s = np.sin(2*np.pi*(520*t+900*t*t))*np.exp(-t*38)
    else:  # whoosh
        n = int(.75*SR); t = np.arange(n)/n; w = np.convolve(r.normal(size=n), np.ones(40)/40, "same")*4; s = w*np.sin(np.pi*t)**2*.6
    return (amp*s)[:, None].repeat(2, 1)

def mix(voice, sounds, total, music, out):
    N = round(total*SR); V = np.zeros((N, 2), np.float32)
    if voice: v = load(voice); v *= 10**((-16-lufs(v))/20); n = min(N, len(v)); V[:n] = v[:n]
    m = load(music); m = np.tile(m, (N//len(m)+1, 1)) if len(m) < N else m; m = m[len(m)-N:]*10**((-31-lufs(m))/20)
    f = np.ones(N); a = SR//5; f[:a] = np.linspace(0, 1, a); f[-SR:] = np.linspace(1, 0, SR); X = V+m*f[:, None]
    for t, kind, amp in sounds:
        s = fx(kind, amp, int(t*100)+1); i = int(max(0, t)*SR)
        if i < N: X[i:i+len(s)] += s[:N-i]
    X *= 10**((-14.5-lufs(X))/20)
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le", "-ac", "2", "-ar", str(SR), "-i", "-", "-af", "alimiter=limit=0.78:level=false:attack=3:release=60", "-c:a", "aac", "-b:a", "192k", out], input=X.astype(np.float32).tobytes(), check=True)

def main():
    ap = argparse.ArgumentParser(); ap.add_argument("job"); ap.add_argument("--out"); ap.add_argument("--silent", action="store_true"); ap.add_argument("--sheet"); ap.add_argument("--at", help="sheet of these caption times instead, e.g. 3.5,12.9"); ap.add_argument("--site"); ap.add_argument("--bg"); a = ap.parse_args()
    import make_reel
    job = json.load(open(a.job)); tempo = job.get("tempo", 1.07); work = tempfile.mkdtemp(); mp3 = os.path.join(work, "v.mp3"); voice = None
    for c in job["captions"]:
        if len((c.get("show") or c["say"]).replace("<br>", " ")) > 90: raise SystemExit("Caption too long to read: " + c["say"])
    times = None if a.silent else make_reel.tts({**job, "captions": [c["say"] for c in job["captions"]], "pauses": job.get("pauses", []), "pause_secs": job.get("pause_secs", .3)}, mp3)
    if times is None:
        if not a.silent: raise SystemExit("No ELEVENLABS_API_KEY")
        t, times = 0, []
        for c in job["captions"]: d = max(.8, len(c["say"].split())/2.75); times.append((t, t+d)); t += d+.12
    else:
        voice = os.path.join(work, "v.wav"); subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", mp3, "-af", f"atempo={tempo}", voice], check=True)
    times = [(s/tempo, e/tempo) for s, e in times]; times[0] = (0, times[0][1]); total = times[-1][1]+job.get("tail", .7)
    if total > 59: raise SystemExit(f"Too long: {total:.0f} s")
    if job["scene"] == "chess": chess_nodes(job)
    from playwright.sync_api import sync_playwright
    exe = shutil.which("google-chrome") or shutil.which("chromium")
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=exe, args=["--no-sandbox", "--allow-file-access-from-files"]); pg = b.new_context(viewport={"width": 540, "height": 960}, device_scale_factor=2).new_page(); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://"+os.path.join(HERE, "scenes", job["scene"]+".html")); pg.evaluate("document.fonts.ready")
        info = pg.evaluate("([j,t])=>init(j,t)", [job, times]); pg.evaluate("Promise.all(['850 40px Inter','700 40px Fraunces','800 40px Baloo'].map(f=>document.fonts.load(f,'Aα')).concat([...document.images].map(i=>i.decode().catch(()=>0))))"); cdp = pg.context.new_cdp_session(pg)
        def shot(t, s=2):
            pg.evaluate("t=>{seek(t)}", t); return base64.b64decode(cdp.send("Page.captureScreenshot", dict(format="jpeg", quality=92, optimizeForSpeed=True, clip=dict(x=0, y=0, width=540, height=960, scale=s)))["data"])
        if a.sheet:
            # one tile just before the end of every caption, plus frame 0
            Image = need("PIL", "pillow") and __import__("PIL.Image", fromlist=["Image"]); import io
            ts = [times[int(x)][0]+(x%1)*(times[int(x)][1]-times[int(x)][0]) for x in map(float, a.at.split(","))] if a.at else [0]+[s+(e-s)*.8 for s, e in times]; c = 6; o = Image.new("RGB", (c*300, -(-len(ts)//c)*534))
            for i, t in enumerate(ts): o.paste(Image.open(io.BytesIO(shot(t, 1))).resize((300, 533)), (i % c*300, i//c*534))
            o.save(a.sheet, quality=88); print("Sheet", a.sheet, f"({total:.1f} s)")
        if a.out:
            vid = os.path.join(work, "v.mp4"); ff = subprocess.Popen(f"ffmpeg -v error -y -f image2pipe -c:v mjpeg -framerate {FPS} -i - -vf format=yuv420p -c:v libx264 -crf 18 -preset veryfast -color_range tv {vid}".split(), stdin=subprocess.PIPE)
            for i in range(round(total*FPS)): ff.stdin.write(shot(i/FPS))
            ff.stdin.close()
            if ff.wait(): raise SystemExit("ffmpeg failed")
        b.close()
        if errs: raise SystemExit("Page errors: "+"; ".join(errs[:3]))
    if a.out:
        m4a = os.path.join(work, "a.m4a"); mix(voice, info["sounds"], total, os.path.join(HERE, "assets", "music-chess.mp3" if job["scene"] == "chess" else "music-eks.mp3"), m4a)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", vid, "-i", m4a, "-map", "0:v", "-map", "1:a", "-c", "copy", "-movflags", "+faststart", a.out], check=True)
        json.dump({"seconds": round(total, 2), "captions": [[c["say"], round(s, 2), round(e, 2)] for c, (s, e) in zip(job["captions"], times)]}, open(a.out+".timings.json", "w"), indent=1, ensure_ascii=False); print("Made", a.out, f"{total:.1f} s")
if __name__ == "__main__": main()

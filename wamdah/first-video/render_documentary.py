#!/usr/bin/env python3
"""Render Wamdah's first long-form science video as a polished motion-graphics draft.

This pipeline intentionally uses original animated infographic artwork, not fake claims
of photorealistic 3D footage. All narration is generated at build time with Edge TTS.
"""
import math, os, re, subprocess, sys, json, textwrap, urllib.request
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter

ROOT=Path(__file__).resolve().parents[2]
OUT=Path(os.getenv("OUTPUT_DIR","output/wamdah")).resolve()
OUT.mkdir(parents=True,exist_ok=True)
W,H=1920,1080
VOICE=os.getenv("TTS_VOICE","en-US-AriaNeural")
TITLE="WHAT HAPPENS TO YOUR BRAIN WHEN YOU SLEEP?"
SECTIONS=[
("THE BRAIN NEVER SWITCHES OFF", """Every night, you close your eyes, lose awareness of the world, and your brain begins one of its most complicated jobs. It doesn't simply switch off. In some ways, it becomes busy in a completely different way.

While you sleep, brain activity changes in carefully timed patterns. Memories are processed. Emotions are recalibrated. Your body shifts into different stages of recovery. And researchers are still investigating how sleep may help the brain clear certain waste products.

So what is actually happening inside your head during those hours when you seem to be doing nothing? Let's follow your brain through a night of sleep.""","brain"),
("A NIGHT OF REPEATING CYCLES", """Sleep is not one continuous state. Your brain moves through two major types: non-rapid eye movement sleep, usually called NREM, and rapid eye movement sleep, or REM.

NREM has three stages. You move from the light transition into sleep, through a more stable stage, and then into deep sleep. After that, the brain can enter REM sleep.

This pattern repeats several times during a typical night. A cycle commonly lasts around 80 to 100 minutes, and many people experience four to six cycles.

But the cycles are not identical. Deep sleep is usually more prominent earlier in the night, while REM periods tend to become longer toward morning. Think of sleep as a changing sequence of brain states, not a single power-saving mode.""","cycles"),
("THE MOMENT YOU FALL ASLEEP", """The first stage is the doorway between waking and sleeping. Your breathing and heartbeat begin to slow. Your muscles relax. Your eye movements become slower, and your brain's electrical patterns start changing.

Then comes stage two, where you are truly asleep. Your body temperature drops, your breathing slows further, and your brain produces brief bursts of activity known as sleep spindles, along with larger patterns called K-complexes.

These signals are not random noise. They are part of the brain's organized sleep activity. Researchers have linked them to protecting sleep and to processes involved in learning and memory.

From the outside, you may look completely still. Inside, your brain is following a structured rhythm.""","waves"),
("DEEP SLEEP AND RESTORATION", """Next comes stage three: deep sleep. This is the stage associated with the slowest, largest brain waves in a typical sleep recording. It is harder to wake someone during this phase, and it is usually concentrated in the first part of the night.

Deep sleep is important for feeling restored. During this stage, heart rate and breathing generally reach lower levels. The body supports tissue repair and other maintenance processes, while the brain continues its own work.

One reason deep sleep matters is that it creates conditions that support memory processing. Information from the day does not simply sit untouched. Patterns of activity in the brain can help stabilize what you have learned.

Imagine the brain reviewing the day's experiences, strengthening useful connections while reorganizing information for the future.""","deep"),
("HOW SLEEP HELPS MEMORY", """One of sleep's most important roles is helping you learn and remember. During the day, new experiences change connections between neurons. But forming a memory is not the same as keeping it.

During sleep, patterns related to recent learning can become active again. Researchers call this memory replay. It is one part of a larger process known as memory consolidation.

The hippocampus, a structure important for forming new memories, communicates with wider networks in the brain. Over time, some memories become more stable and integrated with what you already know.

Both NREM and REM sleep appear to contribute, although their roles are complex and still being studied. That is why an all-night study session can backfire. Staying awake longer does not automatically mean remembering more. Your brain needs sleep to help process what you learned.""","memory"),
("WHY DREAMS FEEL SO REAL", """Later in the cycle, your brain may enter REM sleep. REM stands for rapid eye movement. Behind closed eyelids, the eyes move quickly. Brain activity becomes more similar to waking activity, and vivid dreams are especially common during this stage.

But something unusual happens to your muscles. Signals from brainstem circuits temporarily suppress most voluntary muscle movement. This muscle atonia helps prevent you from physically acting out many of your dreams.

Your brain can create a vivid scene, with places, people, sounds, and emotions, while your body remains mostly still. And REM is not the only time dreams happen. Dreaming can also occur during NREM sleep, although the experience may be different.

So why do we dream? The honest answer is that scientists do not have one complete explanation. Dreams may combine memory fragments, emotions, sensations, and spontaneous brain activity. Not every dream has a hidden message. Sometimes the brain is producing an experience from a complicated mix of signals.""","dream"),
("THE SCIENCE IS STILL EVOLVING", """There is another fascinating area of sleep research. Scientists are studying a system often called the glymphatic system. It involves the movement of fluid through brain tissue and may help clear certain waste products.

Experiments, especially in animals, have suggested that this process can change during sleep. Researchers are still working to understand exactly how it operates in people and how important it is for long-term brain health.

So it would be misleading to say that your brain is literally being washed clean every night. The science is more interesting than that: sleep appears to change the brain's internal environment in ways researchers are still trying to map.

By morning, your brain has moved through a series of changing states. It has helped organize memories, supported learning, processed emotions, and coordinated with the rest of your body.

Sleep is not empty time. It is an active biological process that helps prepare you for the next day. The next time you close your eyes, remember this: while the world goes quiet, your brain is still at work.""","fluid")
]
PALETTE={"bg":(5,12,29),"cyan":(56,205,255),"blue":(51,115,255),"violet":(142,104,255),"gold":(255,188,91),"white":(235,244,255),"muted":(139,163,194)}
def font(size,bold=False):
    candidates=["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if bold else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    for p in candidates:
        if Path(p).exists(): return ImageFont.truetype(p,size)
    return ImageFont.load_default()
def base():
    im=Image.new("RGB",(W,H),PALETTE["bg"]); px=im.load()
    for y in range(H):
        for x in range(W):
            glow=max(0,1-math.sqrt(((x-W*.7)/(W*.85))**2+((y-H*.42)/(H*.9))**2))
            px[x,y]=(int(5+glow*7),int(12+glow*14),int(29+glow*32))
    d=ImageDraw.Draw(im,"RGBA")
    for i in range(90):
        x=(i*197+53)%W; y=(i*113+31)%H
        d.ellipse((x,y,x+3,y+3),fill=(90,180,255,65))
    return im
def brain_art(d,kind):
    cx,cy=1370,530
    # layered lobes, neural paths and synapse nodes create an original scientific illustration
    colors=[(48,113,215,210),(61,178,235,190),(133,102,255,165)]
    for idx,(ox,oy,rx,ry) in enumerate([(-120,-20,260,210),(105,-65,245,205),(-30,105,260,190),(160,115,205,170)]):
        d.ellipse((cx+ox-rx,cy+oy-ry,cx+ox+rx,cy+oy+ry),fill=colors[idx%3],outline=(115,210,255,190),width=5)
    # curved folds
    for k in range(15):
        yy=cy-160+k*22
        d.arc((cx-310,yy-80,cx+300,yy+100),190,350,fill=(185,226,255,115),width=4)
    for k in range(35):
        x=cx-250+(k*83)%510; y=cy-180+(k*137)%370
        d.ellipse((x-7,y-7,x+7,y+7),fill=(255,194,110,220))
    if kind=="memory":
        d.ellipse((cx-110,cy-70,cx+85,cy+110),outline=PALETTE["gold"],width=18)
        d.arc((cx-170,cy-130,cx+180,cy+180),40,310,fill=PALETTE["gold"],width=10)
    if kind=="dream":
        d.arc((cx-280,cy-260,cx+280,cy+260),200,520,fill=PALETTE["gold"],width=12)
        for k in range(5):
            d.ellipse((cx+230+k*28,cy-220-k*18,cx+245+k*28,cy-205-k*18),fill=PALETTE["gold"])
def make_art(index,heading,kind):
    im=base(); d=ImageDraw.Draw(im,"RGBA")
    d.text((110,100),"WAMDAH  /  SCIENCE EXPLAINED",font=font(27,True),fill=PALETTE["cyan"])
    d.rounded_rectangle((110,190,770,202),radius=6,fill=PALETTE["blue"])
    lines=textwrap.wrap(heading,26)
    y=260
    for line in lines:
        d.text((110,y),line,font=font(67,True),fill=PALETTE["white"],stroke_width=1,stroke_fill=(20,45,75))
        y+=86
    d.text((110,560),"INSIDE THE SLEEPING BRAIN",font=font(25,True),fill=PALETTE["gold"])
    if kind in ("brain","memory","dream","fluid"): brain_art(d,kind)
    elif kind=="cycles":
        labels=["N1","N2","N3","REM"]; x=970
        for i,l in enumerate(labels):
            yy=340+(i%2)*170
            d.rounded_rectangle((x+i*205,yy,x+150+i*205,yy+110),radius=22,fill=(40+i*18,110+i*12,190+i*10,190),outline=(110,210,255,210),width=4)
            d.text((x+40+i*205,yy+28),l,font=font(45,True),fill=PALETTE["white"])
        d.line((970,580,1730,580),fill=PALETTE["cyan"],width=8)
    elif kind in ("waves","deep"):
        for k in range(7):
            pts=[]
            for x in range(900,1810,8):
                amp=45 if kind=="waves" else 90
                yy=520+math.sin((x-900)/34+k*.8)*amp*math.sin((x-900)/910*math.pi)
                pts.append((x,int(yy+k*32)))
            d.line(pts,fill=(70+k*15,175,255,200),width=5)
    # motion diagram bars
    for k in range(5):
        x=120+k*125
        d.rounded_rectangle((x,850,x+75,860),radius=5,fill=(55,160+k*12,240,150))
    return im
def run(cmd):
    subprocess.run(cmd,check=True,stdout=subprocess.DEVNULL,stderr=subprocess.PIPE)
def probe(path):
    return float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","default=noprint_wrappers=1:nokey=1",str(path)]).decode().strip())
def main():
    narration="\n\n".join(s[1] for s in SECTIONS)
    script_path=OUT/"narration.txt"; script_path.write_text(narration,encoding="utf-8")
    (OUT/"storyboard.json").write_text(json.dumps([{"section":a,"visual_style":c,"word_count":len(b.split())} for a,b,c in SECTIONS],indent=2),encoding="utf-8")
    audio=OUT/"narration.mp3"
    run([sys.executable,"-m","edge_tts","--voice",VOICE,"--rate","+2%","--text",narration,"--write-media",str(audio)])
    total=probe(audio)
    weights=[len(s[1].split()) for s in SECTIONS]; totalw=sum(weights)
    segments=[]; elapsed=0
    for i,(heading,paragraph,kind) in enumerate(SECTIONS):
        dur=total*weights[i]/totalw
        still=OUT/f"scene-{i+1}.png"; make_art(i,heading,kind).save(still)
        clip=OUT/f"scene-{i+1}.mp4"
        # Subtle animated camera push, drifting light and parallax-like movement.
        frames=max(1,int(dur*24))
        vf=f"scale=2100:1182,zoompan=z='min(zoom+0.00018,1.045)':x='iw/2-(iw/zoom/2)+sin(on/95)*10':y='ih/2-(ih/zoom/2)+cos(on/120)*7':d={frames}:s=1920x1080:fps=24,format=yuv420p"
        run(["ffmpeg","-y","-loop","1","-i",str(still),"-t",f"{dur:.3f}","-vf",vf,"-an","-c:v","libx264","-preset","ultrafast","-crf","22",str(clip)])
        segments.append(clip); elapsed+=dur
    concat=OUT/"concat.txt"; concat.write_text("".join(f"file '{p.as_posix()}'\n" for p in segments),encoding="utf-8")
    silent=OUT/"visuals.mp4"
    run(["ffmpeg","-y","-f","concat","-safe","0","-i",str(concat),"-c","copy",str(silent)])
    # Section captions timed proportionally to narration length.
    srt=[]; t=0
    for i,(heading,paragraph,kind) in enumerate(SECTIONS,1):
        dur=total*len(paragraph.split())/totalw
        def stamp(v):
            ms=int(v*1000); h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); sec,ms=divmod(ms,1000)
            return f"{h:02}:{m:02}:{sec:02},{ms:03}"
        srt.append(f"{i}\n{stamp(t)} --> {stamp(t+dur)}\n{heading}\n")
        t+=dur
    (OUT/"captions.srt").write_text("\n".join(srt),encoding="utf-8")
    final=OUT/"Wamdah_What_Happens_To_Your_Brain_When_You_Sleep.mp4"
    run(["ffmpeg","-y","-i",str(silent),"-i",str(audio),"-vf",f"subtitles={OUT/'captions.srt'}:force_style='FontName=DejaVu Sans,FontSize=24,Bold=1,Outline=2,Shadow=1,Alignment=2,MarginV=70'","-map","0:v:0","-map","1:a:0","-shortest","-c:v","libx264","-preset","medium","-crf","20","-pix_fmt","yuv420p","-c:a","aac","-b:a","192k","-movflags","+faststart",str(final)])
    manifest={"channel":"Wamdah","title":"What Happens to Your Brain While You Sleep? (The Science Explained)","duration_seconds":round(probe(final)),"resolution":"1920x1080","format":"MP4","visuals":"Original animated 2D science motion graphics; not photorealistic 3D footage","voice":VOICE,"published":False,"approval_required":True,"video":final.name}
    (OUT/"manifest.json").write_text(json.dumps(manifest,indent=2),encoding="utf-8")
    print(json.dumps(manifest,indent=2))
if __name__=="__main__":
    main()

#!/usr/bin/env python3
"""Render the single-image xiiSas GitHub profile README.

Uses an illustrated studio scene and the current weather for Utrecht.
Mode is based on Europe/Amsterdam. Weather fetches are optional and fail safely.
The script does not add visible Markdown sections to the README.
"""

import argparse
import io
import json
import math
import random
from datetime import datetime
from pathlib import Path
from urllib.request import Request, urlopen
from zoneinfo import ZoneInfo

from PIL import Image, ImageDraw, ImageFont, ImageEnhance, ImageFilter

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
PREVIEWS = ROOT / "previews"
W = 1100
H = 619
FRAMES = 10
WEATHER_URL = (
    "https://api.open-meteo.com/v1/forecast"
    "?latitude=52.0907&longitude=5.1214"
    "&current=weather_code,cloud_cover,precipitation"
    "&timezone=Europe%2FAmsterdam"
)
ZONE = ZoneInfo("Europe/Amsterdam")


def find_font(size=17):
    paths = [
        "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
    ]
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def mode_by_time(dt):
    hour = dt.hour
    if 7 <= hour < 12:
        return "morning"
    if 12 <= hour < 17:
        return "afternoon"
    if 17 <= hour < 20:
        return "sunset"
    return "night"


def classify_weather(payload):
    cur = payload.get("current", {})
    code = int(cur.get("weather_code", 0))
    cloud = float(cur.get("cloud_cover", 0))
    precip = float(cur.get("precipitation", 0))
    if 95 <= code <= 99:
        return "storm"
    if code in set(range(51, 68)) | set(range(80, 83)) or precip >= 0.2:
        return "rain"
    if code in set(range(71, 78)) | {85, 86}:
        return "snow"
    if cloud > 62 or code in {2, 3, 45, 48}:
        return "cloudy"
    return "clear"


def fetch_weather():
    try:
        req = Request(WEATHER_URL, headers={"User-Agent": "xiiSas-living-studio/1.0"})
        with urlopen(req, timeout=9) as resp:
            return classify_weather(json.loads(resp.read().decode("utf-8")))
    except Exception as exc:
        print("Weather unavailable, using fallback:", exc)
        return None


def base_scene(mode):
    # Always begin with the exact same room, branding, panels and cat.
    # Only the scenery beyond the right-hand window and the illumination change.
    original = Image.open(ASSETS / "night_source.png").convert("RGB")
    if mode == "night":
        return original.resize((W,H),Image.Resampling.LANCZOS)

    scene=ImageEnhance.Brightness(original).enhance(1.10 if mode=="morning" else 1.07)
    wash=Image.new("RGB",scene.size,(246,214,178) if mode in {"morning","afternoon"} else (228,146,153))
    scene=Image.blend(scene,wash,.075 if mode=="morning" else .055 if mode=="afternoon" else .10)

    day=Image.open(ASSETS/"day_source.png").convert("RGB")
    # Daytime scenery fitted within the physical window of the night scene.
    # This leaves all four panels and the positions of all room objects unchanged.
    scenery=day.crop((1253,75,1656,486)).resize((267,503),Image.Resampling.LANCZOS)
    if mode == "sunset":
        scenery=Image.blend(scenery,Image.new("RGB",scenery.size,(224,101,166)),.30)
        scenery=ImageEnhance.Contrast(scenery).enhance(1.05)
    elif mode == "afternoon":
        scenery=Image.blend(scenery,Image.new("RGB",scenery.size,(255,193,118)),.075)
    # Blend 4px at edges to integrate the sky with the nighttime window frame.
    mask=Image.new("L",scenery.size,255)
    md=ImageDraw.Draw(mask)
    for i,alpha in enumerate([20,75,145,215]):
        md.line([(i,0),(i,502)],fill=alpha,width=1)
        md.line([(266-i,0),(266-i,502)],fill=alpha,width=1)
    scene.paste(scenery,(1403,76),mask)
    return scene.resize((W,H),Image.Resampling.LANCZOS)


def window_area(mode):
    return (int(W*.836), int(H*.085), W-6, int(H*.61))


def weather_frame(im, mode, weather, index):
    canvas=im.convert("RGBA")
    layer=Image.new("RGBA",(W,H),(0,0,0,0))
    draw=ImageDraw.Draw(layer,"RGBA")
    x0,y0,x1,y1=window_area(mode)
    rnd=random.Random(4411 + index*31 + sum(ord(c) for c in weather) * 7)

    if weather in {"rain", "storm"}:
        if weather == "storm" and index == 4:
            draw.rectangle((x0,y0,x1,y1), fill=(214,222,255,37))
        for k in range(125):
            x=rnd.randrange(x0,x1)
            y=rnd.randrange(y0,y1)
            endx=min(x1,x+int(5+3*(k%3)))
            endy=min(y1,y+int(14+8*(k%4)))
            draw.line([(x,y),(endx,endy)],fill=(194,208,255,100+18*(k%3)),width=1)
        # A few animated droplets along the lower window edge.
        for k in range(9):
            x=x0+(k*29+index*7)%(x1-x0)
            y=y1-9-(k%4)*4
            draw.ellipse((x,y,x+2,y+5), fill=(189,198,255,150))
    elif weather == "snow":
        for k in range(90):
            x=x0+((k*71+index*9)%(x1-x0))
            y=y0+((k*43+index*11)%(y1-y0))
            radius=1+(k%3==0)
            draw.ellipse((x-radius,y-radius,x+radius,y+radius),fill=(239,241,255,150))
    elif weather == "cloudy":
        for k in range(4):
            cx=x0+34+k*41 + int(7*math.sin(2*math.pi*(index/FRAMES)+k))
            cy=y0+75+(k%2)*37
            draw.ellipse((cx-38,cy-11,cx+38,cy+10),fill=(184,173,207,37))
    elif mode == "night":
        for k in range(19):
            x=x0+((k*37+11)%(x1-x0))
            y=y0+((k*53+23)%(max(1,y1-y0-100)))
            a=int(70+65*(.5+.5*math.sin(2*math.pi*index/FRAMES+k)))
            draw.ellipse((x,y,x+2,y+2),fill=(239,219,255,a))
    else:
        for k in range(4):
            x=x0+50+k*53
            y=y0+30+(k%3)*47
            alpha=int(20+9*math.sin(2*math.pi*(index/FRAMES)+k))
            draw.ellipse((x-19,y-7,x+19,y+7),fill=(255,255,255,max(0,alpha)))

    # Steam from the cup, subdued so the dashboard remains readable.
    mug=(334,456)
    for b in range(2):
        points=[]
        for p in range(19):
            xx=mug[0]+b*7+int(3*math.sin(.6*p+index*.5+b))
            yy=mug[1]-p*2.7 + int(5*math.cos(.32*p+index*.21))
            points.append((xx,yy))
        draw.line(points,fill=(245,223,236,48),width=2)

    # Delicate moving Zs above the sleeping cat: the mascot is part of the animation.
    cat=(489,437)
    if index in {1,2,3,4,5,6,7}:
        yy=cat[1]-12-index*2
        draw.text((cat[0]+14,yy),"z",font=find_font(13),fill=(235,201,253,118))
    # Blink/typing accent on existing code screen (actual UI changes subtly).
    tx,ty=(167,449)
    if index%2==0:
        draw.rectangle((tx,ty,tx+2,ty+9),fill=(176,238,238,172))

    return Image.alpha_composite(canvas,layer).convert("RGB")


def save_gif(mode,weather,outpath):
    outpath.parent.mkdir(parents=True,exist_ok=True)
    base=base_scene(mode)
    images=[weather_frame(base,mode,weather,i) for i in range(FRAMES)]
    # Shared 112-color palette prevents colorful scene flickering between frames.
    palette=images[0].quantize(colors=112,method=Image.Quantize.MEDIANCUT,dither=Image.Dither.NONE)
    frames=[im.quantize(palette=palette,dither=Image.Dither.NONE) for im in images]
    frames[0].save(outpath,save_all=True,append_images=frames[1:],duration=190,
                   loop=0,optimize=True,disposal=2)
    return images[0]


def write_readme():
    # One seamless visual composition. Two image regions at its base are independently clickable.
    # HTML anchors work in GitHub READMEs; image-map hotspots inside GIFs do not.
    readme = (
        '<div align="center"><img src="assets/studio.gif" '
        'alt="xiiSas — The Living Studio. Artificial Intelligence student at Utrecht University. '
        'Python, C#, HTML, CSS, JavaScript and R. Projects coming soon." '
        'width="100%" />'
        '<a href="mailto:sasalin188@hotmail.com" title="Email Sasa">'
        '<img src="assets/contact_email.png" alt="Email Sasa: sasalin188@hotmail.com" '
        'width="50%" /></a>'
        '<a href="https://www.linkedin.com/in/sasa-lin-a2924b21a/" '
        'title="Sasa on LinkedIn">'
        '<img src="assets/contact_linkedin.png" alt="Sasa LinkedIn profile" '
        'width="50%" /></a></div>\n'
    )
    (ROOT/"README.md").write_text(readme,encoding="utf-8")


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("--mode",choices=["morning","afternoon","sunset","night"])
    parser.add_argument("--weather",choices=["clear","cloudy","rain","snow","storm"])
    parser.add_argument("--force",action="store_true",help="Regenerate even if the state is unchanged")
    parser.add_argument("--previews",action="store_true",help="Write four demonstration previews")
    args=parser.parse_args()

    dt=datetime.now(ZONE)
    mode=args.mode or mode_by_time(dt)
    state_file=ASSETS/"state.json"
    old={}
    if state_file.exists():
        try: old=json.loads(state_file.read_text(encoding="utf-8"))
        except Exception: pass
    weather=args.weather or fetch_weather() or old.get("weather","clear")
    expected={"mode":mode,"weather":weather,"art_version":3}
    out=ASSETS/"studio.gif"
    if args.force or not out.exists() or old != expected:
        save_gif(mode,weather,out)
        state_file.write_text(json.dumps(expected,indent=2)+"\n",encoding="utf-8")
        print("Updated:",expected,"size",out.stat().st_size)
    else:
        print("Unchanged:",expected)
    write_readme()

    if args.previews:
        PREVIEWS.mkdir(parents=True,exist_ok=True)
        choices=[("morning","clear"),("afternoon","cloudy"),
                 ("sunset","clear"),("night","rain")]
        for m,w in choices:
            im=weather_frame(base_scene(m),m,w,4)
            im.save(PREVIEWS/f"{m}_{w}.png",optimize=True)
        thumbs=[Image.open(PREVIEWS/f"{m}_{w}.png").resize((770,433),Image.Resampling.LANCZOS) for m,w in choices]
        sheet=Image.new("RGB",(1540,866),(17,18,42))
        for i,im in enumerate(thumbs): sheet.paste(im,((i%2)*770,(i//2)*433))
        sheet.save(PREVIEWS/"all_four_modes.png",optimize=True)
        print("Wrote preview contact sheet")

if __name__ == "__main__":
    main()

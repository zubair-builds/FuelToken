from PIL import Image, ImageDraw, ImageFont
import math
GREEN=(22,163,74,255); WHITE=(255,255,255,255); CLEAR=(0,0,0,0)
FONT="/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
S=4  # supersample

def drop_polygon(cx, cy, h, w):
    """Fuel drop: point at top, round bottom. h = total height, w = width."""
    r=w/2
    circ_cy=cy+h/2-r           # circle centre near bottom
    top=(cx, cy-h/2)
    pts=[]
    # tangent points from apex to circle
    d=circ_cy-top[1]
    a=math.asin(r/d)
    # angle on circle where tangent touches
    t=math.acos(r/d)  # angle from vertical (downwards)
    # left & right tangent points
    ang_r = -math.pi/2 + (math.pi/2 - a)*0  # unused
    return top, (cx, circ_cy), r, t

def draw_drop(im, cx, cy, h, w, fill, text=None, text_fill=None, font_scale=0.34):
    d=ImageDraw.Draw(im)
    top, c, r, t = drop_polygon(cx,cy,h,w)
    # tangent points: from circle centre, angle t above horizontal toward apex
    # point on circle at angle (pi/2 + ... ) -> compute via geometry
    dist=c[1]-top[1]
    ang=math.acos(r/dist)           # angle between centre->apex and centre->tangent point
    # centre->apex direction is straight up (-y). tangent points rotate by +-ang
    pl=(c[0]-r*math.sin(ang), c[1]-r*math.cos(ang))
    pr=(c[0]+r*math.sin(ang), c[1]-r*math.cos(ang))
    d.polygon([top,pr,pl],fill=fill)
    d.ellipse([c[0]-r,c[1]-r,c[0]+r,c[1]+r],fill=fill)
    if text:
        f=ImageFont.truetype(FONT,int(w*font_scale))
        tx=c[0]; ty=c[1]+r*0.02
        d.text((tx,ty),text,font=f,fill=text_fill,anchor="mm")

def save_down(im,size,path):
    im.resize((size,size),Image.LANCZOS).save(path,optimize=True)

# ICON 1024: opaque green, white drop with green FT
N=1024*S
im=Image.new("RGBA",(N,N),GREEN)
draw_drop(im,N/2,N*0.50,N*0.64,N*0.46,WHITE,"FT",GREEN,0.44)
bg=Image.new("RGB",(N,N),GREEN[:3]); bg.paste(im,mask=im.split()[3])
bg.resize((1024,1024),Image.LANCZOS).save("assets/icon.png",optimize=True)

# ADAPTIVE FOREGROUND: transparent, art inside centre 66% (676px). Drop height 560, width 380
im=Image.new("RGBA",(N,N),CLEAR)
draw_drop(im,N/2,N*0.50,N*0.54,N*0.37,WHITE,"FT",GREEN,0.44)
save_down(im,1024,"assets/adaptive-icon.png")

# SPLASH: transparent white drop logo (bg colour set by plugin), 1024 square
im=Image.new("RGBA",(N,N),CLEAR)
draw_drop(im,N/2,N*0.50,N*0.54,N*0.37,WHITE,"FT",GREEN,0.44)
save_down(im,1024,"assets/splash.png")

# NOTIFICATION ICON 96x96: white on transparent; drop with transparent "FT" cutout
N2=96*8
im=Image.new("RGBA",(N2,N2),CLEAR)
draw_drop(im,N2/2,N2*0.50,N2*0.80,N2*0.56,WHITE)
# cutout text
mask=Image.new("L",(N2,N2),0)
md=ImageDraw.Draw(mask)
f=ImageFont.truetype(FONT,int(N2*0.30))
top,c,r,t=drop_polygon(N2/2,N2*0.50,N2*0.80,N2*0.56)
md.text((c[0],c[1]+r*0.02),"FT",font=f,fill=255,anchor="mm")
a=im.split()[3]
from PIL import ImageChops
a=ImageChops.subtract(a,mask)
im.putalpha(a)
im=im.resize((96,96),Image.LANCZOS)
im.save("assets/notification-icon.png",optimize=True)

import sys, math, datetime, collections
import pygame

pygame.init()

W, H, TH = 1200, 800, 100
screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Paint TSIS2")
clock = pygame.time.Clock()

canvas = pygame.Surface((W, H - TH))
canvas.fill((255,255,255))

font = pygame.font.SysFont(None, 22)
font_txt = pygame.font.SysFont(None, 32)

# --- State ---
tool = "pencil"
color = (0, 0, 0)
size = 5
drawing = False
start = None
prev = None
snap = None

text_active = False
text_pos = (0, 0)
text_buf = ""

# --- Colors & tools ---
COLORS = [(0,0,0),(220,38,38),(22,163,74),(37,99,235),(234,179,8),
          (147,51,234),(234,88,12),(6,182,212),(236,72,153),(255,255,255)]
TOOLS  = ["pencil","line","rect","circle","square","tri_r","tri_e","rhombus","eraser","fill","text"]
SIZES  = [2, 5, 10]

def toolbar():
    pygame.draw.rect(screen, (30,30,40), (0,0,W,TH))
    # Tools
    for i, t in enumerate(TOOLS):
        r = pygame.Rect(4+i*80, 4, 76, 30)
        c = (80,60,200) if t==tool else (50,50,65)
        pygame.draw.rect(screen, c, r, border_radius=4)
        screen.blit(font.render(t, True, (220,220,220)), (r.x+4, r.y+8))
    # Colors
    for i, c in enumerate(COLORS):
        r = pygame.Rect(4+i*36, 42, 32, 32)
        pygame.draw.rect(screen, c, r, border_radius=3)
        if c == color:
            pygame.draw.rect(screen, (255,255,255), r, 2, border_radius=3)
    # Sizes
    for i, s in enumerate(SIZES):
        r = pygame.Rect(376+i*38, 80, 34, 18)
        c = (80,60,200) if s==size else (50,50,65)
        pygame.draw.rect(screen, c, r, border_radius=3)
        screen.blit(font.render(f"{s}px", True, (220,220,220)), (r.x+2, r.y+2))
    # Hint
    screen.blit(font.render("1/2/3=size  Ctrl+S=save", True, (100,100,130)), (530, 84))

def canvas_pos(p):
    return (p[0], p[1] - TH)

def in_canvas(p):
    return p[1] >= TH

def make_rect(a, b):
    return (min(a[0],b[0]), min(a[1],b[1]), abs(b[0]-a[0]), abs(b[1]-a[1]))

def tri_r_pts(a, b):
    return [a, (a[0], b[1]), b]

def tri_e_pts(a, b):
    bw = abs(b[0]-a[0])
    base_y = max(a[1], b[1])
    return [(a[0], base_y), (b[0], base_y), ((a[0]+b[0])//2, base_y - int(bw*math.sqrt(3)/2))]

def rhombus_pts(a, b):
    cx, cy = (a[0]+b[0])//2, (a[1]+b[1])//2
    return [(cx,a[1]),(b[0],cy),(cx,b[1]),(a[0],cy)]

def square_rect(a, b):
    s = min(abs(b[0]-a[0]), abs(b[1]-a[1]))
    x = a[0] if b[0]>=a[0] else a[0]-s
    y = a[1] if b[1]>=a[1] else a[1]-s
    return (x, y, s, s)

def draw_tool(surf, t, a, b, c, s):
    if t=="line":     pygame.draw.line(surf, c, a, b, s)
    elif t=="rect":   pygame.draw.rect(surf, c, make_rect(a,b), s)
    elif t=="circle":
        r = int(math.hypot(b[0]-a[0],b[1]-a[1])//2)
        if r>0: pygame.draw.circle(surf, c, ((a[0]+b[0])//2,(a[1]+b[1])//2), r, s)
    elif t=="square": pygame.draw.rect(surf, c, square_rect(a,b), s)
    elif t=="tri_r":  pygame.draw.polygon(surf, c, tri_r_pts(a,b), s)
    elif t=="tri_e":  pygame.draw.polygon(surf, c, tri_e_pts(a,b), s)
    elif t=="rhombus":pygame.draw.polygon(surf, c, rhombus_pts(a,b), s)

def flood_fill(surf, pos, new_color):
    x, y = pos
    w, h = surf.get_size()
    if not (0<=x<w and 0<=y<h): return
    old = surf.get_at((x,y))[:3]
    if old == new_color[:3]: return
    pix = pygame.PixelArray(surf)
    om = surf.map_rgb(old)
    nm = surf.map_rgb(new_color[:3])
    q = collections.deque([(x,y)])
    visited = {(x,y)}
    while q:
        cx,cy = q.popleft()
        if pix[cx][cy] != om: continue
        pix[cx][cy] = nm
        for nx,ny in ((cx+1,cy),(cx-1,cy),(cx,cy+1),(cx,cy-1)):
            if 0<=nx<w and 0<=ny<h and (nx,ny) not in visited:
                visited.add((nx,ny)); q.append((nx,ny))
    del pix

def save():
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    pygame.image.save(canvas, f"canvas_{ts}.png")
    print(f"Saved canvas_{ts}.png")

running = True
while running:
    clock.tick(60)
    mouse = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        elif event.type == pygame.KEYDOWN:
            if text_active:
                if event.key == pygame.K_RETURN:
                    canvas.blit(font_txt.render(text_buf, True, color), text_pos)
                    text_active = False; text_buf = ""
                elif event.key == pygame.K_ESCAPE:
                    text_active = False; text_buf = ""
                elif event.key == pygame.K_BACKSPACE:
                    text_buf = text_buf[:-1]
                elif event.unicode and event.unicode.isprintable():
                    text_buf += event.unicode
            else:
                if event.key==pygame.K_s and pygame.key.get_mods()&pygame.KMOD_CTRL:
                    save()
                elif event.key==pygame.K_1: size=SIZES[0]
                elif event.key==pygame.K_2: size=SIZES[1]
                elif event.key==pygame.K_3: size=SIZES[2]

        elif event.type == pygame.MOUSEBUTTONDOWN and event.button==1:
            p = event.pos
            # Toolbar clicks
            if not in_canvas(p):
                for i,t in enumerate(TOOLS):
                    if pygame.Rect(4+i*80,4,76,30).collidepoint(p):
                        tool=t; text_active=False; text_buf=""
                for i,c in enumerate(COLORS):
                    if pygame.Rect(4+i*36,42,32,32).collidepoint(p): color=c
                for i,s in enumerate(SIZES):
                    if pygame.Rect(376+i*38,80,34,18).collidepoint(p): size=s
            else:
                cp = canvas_pos(p)
                if tool=="text":
                    text_active=True; text_pos=cp; text_buf=""
                elif tool=="fill":
                    flood_fill(canvas, cp, color)
                elif tool=="eraser":
                    drawing=True; start=cp; prev=cp; snap=canvas.copy()
                else:
                    drawing=True; start=cp; prev=cp; snap=canvas.copy()

        elif event.type == pygame.MOUSEMOTION and drawing:
            cp = canvas_pos(mouse)
            if tool=="pencil":
                pygame.draw.line(canvas, color, prev, cp, size); prev=cp
            elif tool=="eraser":
                pygame.draw.circle(canvas, (255,255,255), cp, size*4); prev=cp

        elif event.type == pygame.MOUSEBUTTONUP and event.button==1 and drawing:
            cp = canvas_pos(mouse)
            if tool not in ("pencil","eraser") and snap:
                canvas.blit(snap,(0,0))
                draw_tool(canvas, tool, start, cp, color, size)
            drawing=False; start=None; prev=None; snap=None

    # --- Draw ---
    screen.fill((0,0,0))

    # Canvas with live preview
    disp = canvas
    if drawing and snap and start and tool not in ("pencil","eraser"):
        disp = snap.copy()
        draw_tool(disp, tool, start, canvas_pos(mouse), color, size)
    if text_active:
        disp = disp.copy()
        disp.blit(font_txt.render(text_buf+"|", True, color), text_pos)
    screen.blit(disp, (0, TH))

    toolbar()
    pygame.display.flip()

pygame.quit()
sys.exit()

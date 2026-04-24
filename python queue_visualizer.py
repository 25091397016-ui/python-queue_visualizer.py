"""
Queue Visualizer — 5 Kasus Nyata
Materi Struktur Data & Algoritma
"""

import pygame
import sys
import math
import random
import time
from collections import deque

pygame.init()

# ── Konstanta ──────────────────────────────────────────────────────────────────
W, H = 1100, 680
FPS  = 60

# Palet warna
BG       = (15,  17,  26)
PANEL    = (25,  29,  45)
ACCENT   = (99, 179, 237)   # biru terang
GREEN    = (72, 199, 142)
RED      = (252, 110, 100)
GOLD     = (246, 193,  80)
PURPLE   = (159, 122, 234)
ORANGE   = (251, 146,  60)
GRAY     = (100, 115, 140)
WHITE    = (230, 235, 245)
DARK     = ( 10,  12,  20)
TEAL     = ( 45, 185, 185)

FONT_BIG  = pygame.font.SysFont("consolas", 30, bold=True)
FONT_MED  = pygame.font.SysFont("consolas", 20, bold=True)
FONT_SM   = pygame.font.SysFont("consolas", 15)
FONT_TINY = pygame.font.SysFont("consolas", 13)

screen = pygame.display.set_mode((W, H))
pygame.display.set_caption("Queue Visualizer — 5 Kasus Nyata")
clock  = pygame.time.Clock()


# ── Helper render ──────────────────────────────────────────────────────────────
def text(surf, msg, x, y, font=FONT_MED, color=WHITE, center=False):
    s = font.render(str(msg), True, color)
    r = s.get_rect()
    if center:
        r.center = (x, y)
    else:
        r.topleft = (x, y)
    surf.blit(s, r)

def rounded_rect(surf, rect, color, radius=10, border=0, border_color=None):
    pygame.draw.rect(surf, color, rect, border_radius=radius)
    if border and border_color:
        pygame.draw.rect(surf, border_color, rect, border, border_radius=radius)

def lerp_color(c1, c2, t):
    return tuple(int(c1[i] + (c2[i]-c1[i]) * t) for i in range(3))

def draw_arrow(surf, x1, y1, x2, y2, color, width=2):
    pygame.draw.line(surf, color, (x1,y1), (x2,y2), width)
    angle = math.atan2(y2-y1, x2-x1)
    size  = 12
    for a in (angle+2.5, angle-2.5):
        px = x2 - size*math.cos(a)
        py = y2 - size*math.sin(a)
        pygame.draw.line(surf, color, (x2,y2), (int(px),int(py)), width)


# ══════════════════════════════════════════════════════════════════════════════
#  KASUS 1: Antrian Printer
# ══════════════════════════════════════════════════════════════════════════════
class Case1Printer:
    DOCS = ["laporan.pdf","tugas.docx","foto.jpg","resume.pdf",
            "surat.docx","tesis.pdf","memo.txt","chart.xlsx"]
    COLORS = [ACCENT, GREEN, GOLD, PURPLE, ORANGE, TEAL, RED, GRAY]

    def __init__(self):
        self.reset()

    def reset(self):
        self.queue        = deque()
        self.printing     = None   # (doc, color, progress)
        self.done         = []
        self.timer        = 0
        self.print_timer  = 0
        self.print_dur    = 180    # ticks per doc
        self.msg          = "Tekan [A] tambah dokumen  |  [P] mulai cetak  |  [R] reset"
        self.particles    = []
        self.auto_time    = 0
        self.doc_idx      = 0

    def add_doc(self):
        if len(self.queue) < 6:
            doc   = self.DOCS[self.doc_idx % len(self.DOCS)]
            color = self.COLORS[self.doc_idx % len(self.COLORS)]
            self.doc_idx += 1
            self.queue.append((doc, color))
            self.msg = f"Ditambahkan: {doc}"

    def start_print(self):
        if self.printing is None and self.queue:
            doc, color = self.queue.popleft()
            self.printing    = [doc, color, 0]
            self.print_timer = 0
            self.msg = f"Mencetak: {doc}"

    def update(self):
        self.timer += 1
        # Auto-add
        if self.timer % 90 == 0 and len(self.queue) < 5:
            self.add_doc()
        # Auto-print
        if self.timer % 60 == 0:
            self.start_print()

        if self.printing:
            self.print_timer += 1
            self.printing[2] = self.print_timer / self.print_dur
            if self.print_timer >= self.print_dur:
                self.done.append((self.printing[0], self.printing[1]))
                if len(self.done) > 4:
                    self.done.pop(0)
                self.printing = None
                self.msg = "Selesai dicetak!"

        # Partikel
        if self.printing and random.random() < 0.3:
            self.particles.append([760, 370, random.uniform(-1,1), random.uniform(-2,0), 40, self.printing[1]])
        self.particles = [[p[0]+p[2], p[1]+p[3], p[2], p[3]*0.95, p[4]-1, p[5]] for p in self.particles if p[4]>0]

    def handle_key(self, key):
        if key == pygame.K_a: self.add_doc()
        if key == pygame.K_p: self.start_print()
        if key == pygame.K_r: self.reset()

    def draw(self, surf):
        # Judul & info
        text(surf, "KASUS 1: Antrian Printer Bersama", 30, 20, FONT_BIG, ACCENT)
        text(surf, self.msg, 30, 62, FONT_SM, GRAY)
        text(surf, "[A] Tambah  [P] Cetak  [R] Reset", W-300, 62, FONT_SM, GRAY)

        # QUEUE panel
        rounded_rect(surf, (30, 100, 500, 260), PANEL, 12)
        text(surf, "ANTRIAN DOKUMEN", 280, 115, FONT_SM, GRAY, center=True)
        for i, (doc, color) in enumerate(self.queue):
            y = 145 + i*42
            rounded_rect(surf, (50, y, 460, 34), color, 8)
            text(surf, doc, 280, y+17, FONT_SM, DARK, center=True)
        if not self.queue:
            text(surf, "Queue kosong", 280, 210, FONT_MED, GRAY, center=True)

        # Arrow
        draw_arrow(surf, 540, 230, 590, 230, ACCENT, 3)
        text(surf, "dequeue", 542, 208, FONT_TINY, GRAY)

        # PRINTER
        px, py = 600, 140
        rounded_rect(surf, (px, py, 270, 230), PANEL, 12)
        text(surf, "PRINTER", px+135, py+15, FONT_SM, GRAY, center=True)
        # Printer body
        rounded_rect(surf, (px+20, py+40, 230, 120), (40,50,70), 8)
        rounded_rect(surf, (px+40, py+60, 190, 80), (30,38,55), 6)
        if self.printing:
            # Progress bar
            prog = self.printing[2]
            rounded_rect(surf, (px+40, py+95, 190, 16), (20,28,45), 4)
            bar_w = int(190 * prog)
            if bar_w > 0:
                rounded_rect(surf, (px+40, py+95, bar_w, 16), self.printing[1], 4)
            text(surf, f"Mencetak: {self.printing[0]}", px+135, py+75, FONT_TINY, WHITE, center=True)
            text(surf, f"{int(prog*100)}%", px+135, py+120, FONT_SM, self.printing[1], center=True)
            # Kertas keluar
            offset = int(prog * 50)
            pygame.draw.rect(surf, WHITE, (px+80, py+155+offset, 110, 4))
        else:
            text(surf, "IDLE", px+135, py+110, FONT_MED, GRAY, center=True)

        # Partikel
        for p in self.particles:
            alpha = int(200 * p[4]/40)
            c = lerp_color(p[5], BG, 1-p[4]/40)
            pygame.draw.circle(surf, c, (int(p[0]), int(p[1])), 3)

        # DONE
        rounded_rect(surf, (30, 390, 850, 120), PANEL, 12)
        text(surf, "SELESAI DICETAK:", 55, 405, FONT_SM, GRAY)
        for i, (doc, color) in enumerate(self.done):
            x = 55 + i * 210
            rounded_rect(surf, (x, 425, 195, 70), (30,38,55), 8, 2, color)
            text(surf, "✓", x+12, 450, FONT_MED, color)
            text(surf, doc, x+35, 450, FONT_SM, color)

        # FIFO label
        text(surf, "FIFO: Pertama masuk = Pertama dicetak", 30, 550, FONT_SM, TEAL)


# ══════════════════════════════════════════════════════════════════════════════
#  KASUS 2: Hot Potato
# ══════════════════════════════════════════════════════════════════════════════
class Case2HotPotato:
    NAMES = ["Alice","Bob","Citra","Dedi","Eka","Farhan","Gita","Hadi"]

    def __init__(self):
        self.reset()

    def reset(self):
        self.players     = list(self.NAMES[:6])
        self.queue       = deque(self.players)
        self.num         = 5     # langkah
        self.step        = 0
        self.eliminated  = []
        self.winner      = None
        self.anim_pass   = 0     # 0=idle, >0 animating
        self.pass_from   = 0
        self.pass_to     = 1
        self.potato_pos  = None
        self.timer       = 0
        self.auto        = True
        self.msg         = "Simulasi Hot Potato — Tekan [S] langkah  [A] auto  [R] reset"

    def player_pos(self, idx, total):
        angle = -math.pi/2 + 2*math.pi*idx/total
        cx, cy = 550, 310
        r = 200
        return (int(cx + r*math.cos(angle)), int(cy + r*math.sin(angle)))

    def do_step(self):
        if self.winner or len(self.queue) <= 1:
            return
        # Oper: dequeue + enqueue
        p = self.queue.popleft()
        self.queue.append(p)
        self.step += 1
        self.msg = f"Oper ke-{self.step}: {p} → ke belakang"
        if self.step % self.num == 0:
            out = self.queue.popleft()
            self.eliminated.append(out)
            self.step = 0
            self.msg = f"💥 {out} tersingkir!"
            if len(self.queue) == 1:
                self.winner = self.queue[0]
                self.msg = f"🏆 Pemenang: {self.winner}!"

    def update(self):
        self.timer += 1
        if self.auto and not self.winner and self.timer % 45 == 0:
            self.do_step()

    def handle_key(self, key):
        if key == pygame.K_s: self.do_step()
        if key == pygame.K_a: self.auto = not self.auto
        if key == pygame.K_r: self.reset()

    def draw(self, surf):
        text(surf, "KASUS 2: Permainan Hot Potato", 30, 20, FONT_BIG, GOLD)
        text(surf, self.msg, 30, 62, FONT_SM, GRAY)
        text(surf, "[S] Langkah  [A] Auto  [R] Reset", W-300, 62, FONT_SM, GRAY)

        players_list = list(self.queue)
        total = len(players_list)
        elim_set = set(self.eliminated)

        # Lingkaran pemain
        for i, name in enumerate(players_list):
            px, py = self.player_pos(i, total)
            is_holder = (i == 0)  # pemegang potato = depan queue
            color = GOLD if is_holder else ACCENT
            r = 32
            pygame.draw.circle(surf, PANEL, (px,py), r+4)
            pygame.draw.circle(surf, color, (px,py), r, 3 if not is_holder else 0)
            if is_holder:
                pygame.draw.circle(surf, color, (px,py), r)
            text(surf, name[:3], px, py, FONT_SM, DARK if is_holder else color, center=True)

            # Garis penghubung ke berikutnya
            if total > 1:
                nx, ny = self.player_pos((i+1)%total, total)
                pygame.draw.line(surf, (40,50,70), (px,py), (nx,ny), 2)

        # Potato animasi
        if players_list:
            hx, hy = self.player_pos(0, total)
            pulse = math.sin(self.timer * 0.15) * 5
            pygame.draw.circle(surf, ORANGE, (hx, hy-40), int(18+pulse))
            text(surf, "🥔", hx, hy-40, FONT_SM, DARK, center=True)

        # Tersingkir
        for i, name in enumerate(self.eliminated):
            x = 30 + i*120
            rounded_rect(surf, (x, 530, 105, 36), (60,20,20), 8)
            text(surf, f"💥 {name}", x+8, 543, FONT_SM, RED)

        # Winner
        if self.winner:
            rounded_rect(surf, (380, 270, 240, 80), GOLD, 14)
            text(surf, "🏆 PEMENANG!", 500, 295, FONT_MED, DARK, center=True)
            text(surf, self.winner, 500, 325, FONT_BIG, DARK, center=True)

        # Queue display
        rounded_rect(surf, (30, 390, 400, 120), PANEL, 10)
        text(surf, "Queue (depan → belakang):", 40, 405, FONT_SM, GRAY)
        for i, name in enumerate(list(self.queue)[:6]):
            rounded_rect(surf, (40+i*62, 428, 56, 68), PANEL, 8, 2, ACCENT)
            text(surf, name[:4], 68+i*62, 462, FONT_TINY, ACCENT, center=True)

        # Counter
        text(surf, f"Langkah: {self.step}/{self.num}  Tersisa: {len(self.queue)}", 30, 550, FONT_SM, TEAL)


# ══════════════════════════════════════════════════════════════════════════════
#  KASUS 3: Antrian Rumah Sakit (Priority Queue)
# ══════════════════════════════════════════════════════════════════════════════
class Case3Hospital:
    PRIORITY_LABEL = ["KRITIS","DARURAT","MENENGAH","RINGAN"]
    PRIORITY_COLOR = [RED, ORANGE, GOLD, GREEN]
    NAMES = ["Budi","Ani","Citra","Dedi","Eka","Fani","Gery","Hani",
             "Irma","Joko","Kiki","Lina"]

    def __init__(self):
        self.reset()

    def reset(self):
        # 4 antrian prioritas
        self.queues   = [deque() for _ in range(4)]
        self.serving  = None    # (name, priority, progress)
        self.served   = []
        self.timer    = 0
        self.name_idx = 0
        self.msg      = "Priority Queue — [A] Tambah Pasien  [N] Layani  [R] Reset"

    def add_patient(self):
        priority = random.choices([0,1,2,3], weights=[1,2,3,4])[0]
        name = self.NAMES[self.name_idx % len(self.NAMES)]
        self.name_idx += 1
        self.queues[priority].append(name)
        self.msg = f"Pasien {name} datang — {self.PRIORITY_LABEL[priority]}"

    def serve_next(self):
        if self.serving:
            return
        for p in range(4):
            if self.queues[p]:
                name = self.queues[p].popleft()
                self.serving = [name, p, 0]
                self.msg = f"Melayani {name} ({self.PRIORITY_LABEL[p]})"
                return

    def update(self):
        self.timer += 1
        if self.timer % 70 == 0:
            self.add_patient()
        if self.timer % 50 == 0:
            self.serve_next()
        if self.serving:
            self.serving[2] += 1/120
            if self.serving[2] >= 1:
                self.served.append((self.serving[0], self.serving[1]))
                if len(self.served) > 5: self.served.pop(0)
                self.serving = None

    def handle_key(self, key):
        if key == pygame.K_a: self.add_patient()
        if key == pygame.K_n: self.serve_next()
        if key == pygame.K_r: self.reset()

    def draw(self, surf):
        text(surf, "KASUS 3: Antrian Rumah Sakit (Priority Queue)", 30, 20, FONT_BIG, RED)
        text(surf, self.msg, 30, 62, FONT_SM, GRAY)
        text(surf, "[A] Pasien  [N] Layani  [R] Reset", W-300, 62, FONT_SM, GRAY)

        # 4 antrian
        for p in range(4):
            y = 100 + p*120
            color = self.PRIORITY_COLOR[p]
            label = self.PRIORITY_LABEL[p]
            rounded_rect(surf, (30, y, 650, 105), PANEL, 10)
            rounded_rect(surf, (30, y, 150, 105), (*color[:3],), 10)
            text(surf, f"P{p}", 105, y+25, FONT_BIG, DARK, center=True)
            text(surf, label, 105, y+60, FONT_TINY, DARK, center=True)

            # Pasien dalam antrian
            for i, name in enumerate(list(self.queues[p])[:8]):
                qx = 195 + i*58
                rounded_rect(surf, (qx, y+20, 50, 65), (30,38,55), 8, 2, color)
                text(surf, name[:4], qx+25, y+52, FONT_TINY, color, center=True)

        # Arrow ke dokter
        draw_arrow(surf, 690, 310, 740, 310, ACCENT, 3)
        text(surf, "dequeue", 690, 290, FONT_TINY, GRAY)

        # Dokter panel
        rounded_rect(surf, (745, 140, 310, 280), PANEL, 12)
        text(surf, "DOKTER", 900, 160, FONT_SM, GRAY, center=True)

        # Ikon dokter sederhana
        pygame.draw.circle(surf, TEAL, (900, 210), 28)
        text(surf, "👨‍⚕️", 900, 210, FONT_MED, WHITE, center=True)

        if self.serving:
            color = self.PRIORITY_COLOR[self.serving[1]]
            text(surf, f"Melayani:", 900, 252, FONT_SM, GRAY, center=True)
            text(surf, self.serving[0], 900, 278, FONT_BIG, color, center=True)
            text(surf, self.PRIORITY_LABEL[self.serving[1]], 900, 308, FONT_SM, color, center=True)
            # Progress
            rounded_rect(surf, (760, 335, 280, 12), (30,38,55), 4)
            bar_w = int(280 * self.serving[2])
            if bar_w > 0:
                rounded_rect(surf, (760, 335, bar_w, 12), color, 4)
        else:
            text(surf, "Menunggu...", 900, 285, FONT_MED, GRAY, center=True)

        # Sudah dilayani
        rounded_rect(surf, (745, 440, 310, 120), PANEL, 10)
        text(surf, "Sudah Dilayani:", 900, 455, FONT_SM, GRAY, center=True)
        for i, (name, p) in enumerate(self.served[-4:]):
            color = self.PRIORITY_COLOR[p]
            text(surf, f"✓ {name}", 760+i*65, 480, FONT_TINY, color)

        text(surf, "Prioritas lebih rendah = dilayani lebih dulu (0=kritis)", 30, 572, FONT_SM, TEAL)


# ══════════════════════════════════════════════════════════════════════════════
#  KASUS 4: BFS Graf
# ══════════════════════════════════════════════════════════════════════════════
class Case4BFS:
    def __init__(self):
        self.reset()

    def reset(self):
        # Graf sederhana (adjacency list)
        self.graph = {
            'A': ['B','C'],
            'B': ['A','D','E'],
            'C': ['A','F'],
            'D': ['B'],
            'E': ['B','G'],
            'F': ['C','G'],
            'G': ['E','F']
        }
        self.pos = {
            'A': (200, 280),
            'B': (360, 180),
            'C': (360, 380),
            'D': (520, 100),
            'E': (520, 260),
            'F': (520, 420),
            'G': (680, 340)
        }
        self.visited = set()
        self.queue   = deque()
        self.order   = []
        self.current = None
        self.timer   = 0
        self.running = False
        self.done    = False
        self.level   = {}   # node -> level
        self.msg     = "BFS dari node A — Tekan [S] mulai / lanjut  [R] reset"

    def start(self):
        if not self.running:
            self.queue.append('A')
            self.visited.add('A')
            self.level['A'] = 0
            self.running = True

    def step_bfs(self):
        if not self.running or self.done:
            return
        if not self.queue:
            self.done = True
            self.msg = "BFS selesai! Semua node dikunjungi."
            return
        node = self.queue.popleft()
        self.current = node
        self.order.append(node)
        for nb in self.graph[node]:
            if nb not in self.visited:
                self.visited.add(nb)
                self.queue.append(nb)
                self.level[nb] = self.level[node] + 1
        self.msg = f"Proses {node} → level {self.level.get(node,0)} | Queue: {list(self.queue)}"

    def handle_key(self, key):
        if key == pygame.K_s:
            if not self.running: self.start()
            else: self.step_bfs()
        if key == pygame.K_r: self.reset()

    def draw(self, surf):
        text(surf, "KASUS 4: BFS — Breadth-First Search", 30, 20, FONT_BIG, PURPLE)
        text(surf, self.msg, 30, 62, FONT_SM, GRAY)
        text(surf, "[S] Mulai/Langkah  [R] Reset", W-280, 62, FONT_SM, GRAY)

        # Level warna
        level_colors = [ACCENT, GREEN, GOLD, ORANGE, PURPLE]

        # Gambar edge
        for node, nbrs in self.graph.items():
            x1, y1 = self.pos[node]
            for nb in nbrs:
                x2, y2 = self.pos[nb]
                both_visited = node in self.visited and nb in self.visited
                color = TEAL if both_visited else (40,50,70)
                pygame.draw.line(surf, color, (x1,y1), (x2,y2), 2 if both_visited else 1)

        # Gambar node
        for node, (nx, ny) in self.pos.items():
            lv    = self.level.get(node, -1)
            color = level_colors[lv] if node in self.visited else GRAY
            in_q  = node in self.queue

            r = 28
            if node == self.current:
                pygame.draw.circle(surf, GOLD, (nx,ny), r+6)
            pygame.draw.circle(surf, PANEL, (nx,ny), r+3)
            pygame.draw.circle(surf, color, (nx,ny), r)
            text(surf, node, nx, ny, FONT_MED, DARK if node in self.visited else GRAY, center=True)

            if in_q:
                pygame.draw.circle(surf, WHITE, (nx,ny), r+5, 2)

        # Legenda
        text(surf, "○ Belum  ● Dikunjungi  [○] Dalam Queue", 30, 550, FONT_SM, GRAY)

        # Queue visual
        rounded_rect(surf, (750, 100, 320, 160), PANEL, 10)
        text(surf, "QUEUE (BFS):", 910, 118, FONT_SM, GRAY, center=True)
        q_list = list(self.queue)
        for i, n in enumerate(q_list[:6]):
            lv = self.level.get(n, 0)
            c  = level_colors[lv]
            rounded_rect(surf, (765+i*50, 140, 42, 60), (30,38,55), 8, 2, c)
            text(surf, n, 786+i*50, 170, FONT_MED, c, center=True)
        if not q_list:
            text(surf, "—", 910, 165, FONT_MED, GRAY, center=True)

        # Urutan kunjungan
        rounded_rect(surf, (750, 280, 320, 200), PANEL, 10)
        text(surf, "URUTAN KUNJUNGAN:", 910, 298, FONT_SM, GRAY, center=True)
        for i, n in enumerate(self.order):
            lv = self.level.get(n, 0)
            c  = level_colors[lv]
            rounded_rect(surf, (760+i%6*48, 325+(i//6)*55, 42, 42), (30,38,55), 8, 2, c)
            text(surf, n, 781+i%6*48, 346+(i//6)*55, FONT_MED, c, center=True)

        text(surf, "Level demi level → jarak terpendek terjamin!", 30, 590, FONT_SM, TEAL)


# ══════════════════════════════════════════════════════════════════════════════
#  KASUS 5: Simulasi Loket Bandara
# ══════════════════════════════════════════════════════════════════════════════
class Case5Airport:
    def __init__(self):
        self.reset()

    def reset(self):
        self.tick          = 0
        self.queue         = deque()
        self.num_agents    = 2
        self.agents        = [None] * 4    # (name, end_tick)
        self.between_time  = 4             # avg ticks antar kedatangan
        self.service_time  = 8             # ticks per layanan
        self.total_wait    = 0
        self.num_served    = 0
        self.pax_id        = 0
        self.history       = []            # wait times
        self.running       = True
        self.speed         = 3
        self.msg           = "Simulasi Loket Bandara  [+/-] agent  [←/→] kecepatan  [R] reset"

    def update(self):
        if not self.running:
            return
        for _ in range(self.speed):
            self.tick += 1
            # Kedatangan acak
            prob = 1 / self.between_time
            if random.random() < prob:
                self.pax_id += 1
                self.queue.append((f"Pax{self.pax_id}", self.tick))

            # Layani
            for i in range(self.num_agents):
                if self.agents[i] is None and self.queue:
                    name, arrive = self.queue.popleft()
                    wait = self.tick - arrive
                    self.total_wait += wait
                    self.num_served += 1
                    self.history.append(wait)
                    if len(self.history) > 80: self.history.pop(0)
                    self.agents[i] = (name, self.tick + self.service_time)
                if self.agents[i] and self.tick >= self.agents[i][1]:
                    self.agents[i] = None

    def handle_key(self, key):
        if key == pygame.K_PLUS  or key == pygame.K_EQUALS:
            self.num_agents = min(4, self.num_agents+1)
            self.agents = [None]*4
        if key == pygame.K_MINUS:
            self.num_agents = max(1, self.num_agents-1)
            self.agents = [None]*4
        if key == pygame.K_LEFT:  self.speed = max(1, self.speed-1)
        if key == pygame.K_RIGHT: self.speed = min(10, self.speed+1)
        if key == pygame.K_r: self.reset()

    def draw(self, surf):
        text(surf, "KASUS 5: Simulasi Loket Tiket Bandara", 30, 20, FONT_BIG, TEAL)
        text(surf, self.msg, 30, 62, FONT_SM, GRAY)

        avg = (self.total_wait / self.num_served) if self.num_served else 0

        # Statistik
        stats = [
            (f"Tick: {self.tick}", GRAY),
            (f"Dalam antrian: {len(self.queue)}", ORANGE),
            (f"Dilayani: {self.num_served}", GREEN),
            (f"Avg tunggu: {avg:.1f} tick", RED if avg>10 else GOLD if avg>5 else GREEN),
        ]
        for i, (s, c) in enumerate(stats):
            rounded_rect(surf, (30+i*255, 90, 240, 50), PANEL, 8)
            text(surf, s, 150+i*255, 115, FONT_SM, c, center=True)

        # Antrian penumpang
        rounded_rect(surf, (30, 160, 400, 300), PANEL, 10)
        text(surf, f"ANTRIAN PENUMPANG ({len(self.queue)})", 230, 175, FONT_SM, GRAY, center=True)
        q_list = list(self.queue)
        cols = 4
        for i, (name, arrive) in enumerate(q_list[:20]):
            col = i % cols
            row = i // cols
            wait_now = self.tick - arrive
            color = RED if wait_now > 15 else GOLD if wait_now > 8 else GREEN
            x = 50 + col * 90
            y = 200 + row * 48
            rounded_rect(surf, (x, y, 80, 36), (30,38,55), 6, 1, color)
            text(surf, name[-3:], x+40, y+18, FONT_TINY, color, center=True)
        if len(self.queue) > 20:
            text(surf, f"+{len(self.queue)-20} lagi", 230, 460, FONT_SM, GRAY, center=True)

        # Arrow
        draw_arrow(surf, 440, 310, 490, 310, ACCENT, 3)

        # Loket/Agen
        rounded_rect(surf, (495, 160, 370, 300), PANEL, 10)
        text(surf, f"LOKET AKTIF: {self.num_agents}/{4}", 680, 175, FONT_SM, GRAY, center=True)
        for i in range(4):
            ax = 510 + (i%2) * 175
            ay = 200 + (i//2) * 130
            active = i < self.num_agents
            busy   = active and self.agents[i] is not None
            color  = TEAL if busy else (GREEN if active else GRAY)
            rounded_rect(surf, (ax, ay, 155, 100), (30,38,55), 8, 2, color)
            text(surf, f"Loket {i+1}", ax+78, ay+18, FONT_SM, color, center=True)
            if not active:
                text(surf, "TUTUP", ax+78, ay+55, FONT_MED, GRAY, center=True)
            elif busy:
                name, end = self.agents[i]
                progress = 1 - (end - self.tick) / self.service_time
                rounded_rect(surf, (ax+10, ay+40, 135, 10), (20,28,45), 4)
                bar_w = max(0, int(135 * progress))
                if bar_w:
                    rounded_rect(surf, (ax+10, ay+40, bar_w, 10), TEAL, 4)
                text(surf, name[-5:], ax+78, ay+62, FONT_TINY, WHITE, center=True)
            else:
                text(surf, "FREE", ax+78, ay+55, FONT_MED, GREEN, center=True)

        # Grafik waktu tunggu
        rounded_rect(surf, (30, 490, 1030, 140), PANEL, 10)
        text(surf, "Grafik Waktu Tunggu:", 50, 505, FONT_SM, GRAY)
        text(surf, f"+/- agen  ←/→ kecepatan (x{self.speed})", W-200, 505, FONT_TINY, GRAY)
        if self.history:
            max_w  = max(self.history) if self.history else 1
            gw, gh = 970, 90
            gx, gy = 50, 525
            for i, w in enumerate(self.history[-gw:]):
                bh = int(w/max(max_w,1) * gh)
                bx = gx + i
                color = RED if w > 15 else GOLD if w > 8 else GREEN
                pygame.draw.line(surf, color, (bx, gy+gh), (bx, gy+gh-bh), 2)
            text(surf, "Tinggi = lama tunggu | Merah = lama sekali", gx, gy+gh+5, FONT_TINY, GRAY)


# ══════════════════════════════════════════════════════════════════════════════
#  NAV & MAIN LOOP
# ══════════════════════════════════════════════════════════════════════════════
CASES = [
    ("Antrian Printer",   Case1Printer,   ACCENT),
    ("Hot Potato",        Case2HotPotato, GOLD),
    ("Antrian RS",        Case3Hospital,  RED),
    ("BFS Graf",          Case4BFS,       PURPLE),
    ("Simulasi Bandara",  Case5Airport,   TEAL),
]

def draw_nav(surf, active):
    NAV_H = 50
    pygame.draw.rect(surf, DARK, (0, H-NAV_H, W, NAV_H))
    w = W // len(CASES)
    for i, (label, _, color) in enumerate(CASES):
        x = i * w
        bg = color if i == active else PANEL
        pygame.draw.rect(surf, bg, (x+2, H-NAV_H+2, w-4, NAV_H-4), border_radius=8)
        fc = DARK if i == active else GRAY
        text(surf, f"[{i+1}] {label}", x + w//2, H-NAV_H//2, FONT_SM, fc, center=True)


def main():
    active   = 0
    cases    = [cls() for _, cls, _ in CASES]
    current  = cases[active]

    running  = True
    while running:
        screen.fill(BG)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    running = False
                elif event.key in (pygame.K_1, pygame.K_2, pygame.K_3,
                                   pygame.K_4, pygame.K_5):
                    active  = event.key - pygame.K_1
                    current = cases[active]
                else:
                    current.handle_key(event.key)

        current.update()
        current.draw(screen)
        draw_nav(screen, active)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
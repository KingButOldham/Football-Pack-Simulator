import base64
import json
import math
import os
import random
import socket
import sys
import threading
import time
import zlib
import pygame

pygame.init()
WIDTH, HEIGHT = 1040, 720
SCREEN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Football Pack Simulator — Division Rivals, Save Codes & Squad")
CLOCK = pygame.time.Clock()

try:
    pygame.scrap.init()
except pygame.error:
    pass

SAVE_FILE_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "club_draft_save.json")
ROOM_PORT = 50555
SAVE_CODE_PREFIX = "CD1:"

FONT_TITLE = pygame.font.SysFont("arial", 36, bold=True)
FONT_SUB = pygame.font.SysFont("arial", 17)
FONT_LG = pygame.font.SysFont("arial", 20, bold=True)
FONT_MD = pygame.font.SysFont("arial", 16, bold=True)
FONT_SM = pygame.font.SysFont("arial", 14, bold=True)
FONT_XS = pygame.font.SysFont("arial", 12)
FONT_SIG = pygame.font.SysFont("georgia", 16, italic=True, bold=True)
FONT_WALKOUT = pygame.font.SysFont("arial", 42, bold=True)
FONT_MYSTERY = pygame.font.SysFont("arial", 68, bold=True)
FONT_CARD_OVR = pygame.font.SysFont("arial", 28, bold=True)

BG_DARK = (12, 16, 26)
PANEL_BG = (22, 28, 44)
PANEL_HOVER = (34, 44, 68)
PANEL_SELECTED = (44, 60, 94)
PITCH_GREEN = (24, 76, 44)
PITCH_STRIPE = (30, 90, 52)
PITCH_LINE = (198, 226, 206)
GOLD = (245, 198, 66)
PURPLE = (186, 118, 255)
PURPLE_BG = (46, 24, 72)
SIG_CRIMSON = (232, 68, 92)
SIG_BG = (42, 18, 28)
CYAN = (64, 214, 255)
SILVER = (195, 206, 224)
GREEN = (56, 201, 108)
RED = (225, 76, 76)
WHITE = (242, 245, 250)
MUTED = (148, 160, 184)
BORDER = (56, 68, 96)

SELL_SHARDS_BY_OVR = {
    114: 150, 115: 150, 116: 150, 117: 150, 118: 150,
    119: 300, 120: 600, 121: 1500, 122: 3500, 123: 5000, 124: 10000,
}

RANK_UP_TOKENS_REQ = {0: 1, 1: 2, 2: 3, 3: 4, 4: 5}
RANK_UP_FC_COST = 250
BANK_TRANSFER_HKD = 30
BANK_TRANSFER_FC = 300

TOP_PLAYSTYLES = {"Trickster"}
MID_TO_WEAK_PLAYSTYLES = {"Relentless", "Power Shot", "Tiki-Taka"}

DIVISION_LADDER = [
    "Pro V", "Pro IV", "Pro III", "Pro II", "Pro I",
    "World Class V", "World Class IV", "World Class III", "World Class II", "World Class I",
    "Legendary V", "Legendary IV", "Legendary III", "Legendary II", "Legendary I",
    "FC Champion",
]
POINTS_PER_DIVISION = 10

FORMATIONS = {
    "4-3-3 1 AM": [
        ("GK", ["GK"], (0.50, 0.90)),
        ("LB", ["LB", "CB"], (0.16, 0.72)),
        ("LCB", ["CB", "LB", "RB"], (0.38, 0.75)),
        ("RCB", ["CB", "LB", "RB"], (0.62, 0.75)),
        ("RB", ["RB", "CB"], (0.84, 0.72)),
        ("LCM", ["CM", "CDM", "CAM"], (0.28, 0.54)),
        ("RCM", ["CM", "CDM", "CAM"], (0.72, 0.54)),
        ("CAM", ["CAM", "CM", "CF"], (0.50, 0.39)),
        ("LW", ["LW", "CF", "ST"], (0.18, 0.25)),
        ("ST", ["ST", "CF", "LW", "RW"], (0.50, 0.19)),
        ("RW", ["RW", "CF", "ST"], (0.82, 0.25)),
    ],
    "4-3-3": [
        ("GK", ["GK"], (0.50, 0.90)),
        ("LB", ["LB", "CB"], (0.16, 0.72)),
        ("LCB", ["CB", "LB", "RB"], (0.38, 0.75)),
        ("RCB", ["CB", "LB", "RB"], (0.62, 0.75)),
        ("RB", ["RB", "CB"], (0.84, 0.72)),
        ("LCM", ["CM", "CDM", "CAM"], (0.25, 0.50)),
        ("CM", ["CM", "CDM", "CAM"], (0.50, 0.52)),
        ("RCM", ["CM", "CDM", "CAM"], (0.75, 0.50)),
        ("LW", ["LW", "CF", "ST"], (0.18, 0.25)),
        ("ST", ["ST", "CF", "LW", "RW"], (0.50, 0.19)),
        ("RW", ["RW", "CF", "ST"], (0.82, 0.25)),
    ],
    "4-3-3 1 DM": [
        ("GK", ["GK"], (0.50, 0.90)),
        ("LB", ["LB", "CB"], (0.16, 0.72)),
        ("LCB", ["CB", "LB", "RB"], (0.38, 0.75)),
        ("RCB", ["CB", "LB", "RB"], (0.62, 0.75)),
        ("RB", ["RB", "CB"], (0.84, 0.72)),
        ("CDM", ["CDM", "CM"], (0.50, 0.58)),
        ("LCM", ["CM", "CAM", "CDM"], (0.28, 0.43)),
        ("RCM", ["CM", "CAM", "CDM"], (0.72, 0.43)),
        ("LW", ["LW", "CF", "ST"], (0.18, 0.25)),
        ("ST", ["ST", "CF", "LW", "RW"], (0.50, 0.19)),
        ("RW", ["RW", "CF", "ST"], (0.82, 0.25)),
    ],
    "4-2-3-1": [
        ("GK", ["GK"], (0.50, 0.90)),
        ("LB", ["LB", "CB"], (0.16, 0.72)),
        ("LCB", ["CB", "LB", "RB"], (0.38, 0.75)),
        ("RCB", ["CB", "LB", "RB"], (0.62, 0.75)),
        ("RB", ["RB", "CB"], (0.84, 0.72)),
        ("LDM", ["CDM", "CM"], (0.36, 0.57)),
        ("RDM", ["CDM", "CM"], (0.64, 0.57)),
        ("LAM", ["CAM", "LW", "CM"], (0.22, 0.38)),
        ("CAM", ["CAM", "CF", "CM"], (0.50, 0.37)),
        ("RAM", ["CAM", "RW", "CM"], (0.78, 0.38)),
        ("ST", ["ST", "CF"], (0.50, 0.19)),
    ],
    "5-4-1": [
        ("GK", ["GK"], (0.50, 0.90)),
        ("LWB", ["LB", "CB"], (0.12, 0.67)),
        ("LCB", ["CB", "LB", "RB"], (0.30, 0.74)),
        ("CB", ["CB", "CDM"], (0.50, 0.76)),
        ("RCB", ["CB", "LB", "RB"], (0.70, 0.74)),
        ("RWB", ["RB", "CB"], (0.88, 0.67)),
        ("LM", ["LW", "LB", "CM"], (0.18, 0.46)),
        ("LCM", ["CM", "CDM", "CAM"], (0.39, 0.48)),
        ("RCM", ["CM", "CDM", "CAM"], (0.61, 0.48)),
        ("RM", ["RW", "RB", "CM"], (0.82, 0.46)),
        ("ST", ["ST", "CF", "LW", "RW"], (0.50, 0.21)),
    ],
}
FORMATION_NAMES = list(FORMATIONS.keys())

SLOT_TO_GROUP = {
    "GK": "GK", "LB": "DEF", "LCB": "DEF", "CB": "DEF", "RCB": "DEF", "RB": "DEF",
    "LWB": "DEF", "RWB": "DEF", "CDM": "MID", "LDM": "MID", "RDM": "MID",
    "LCM": "MID", "CM": "MID", "RCM": "MID", "CAM": "MID",
    "LAM": "ATT", "RAM": "ATT", "LM": "ATT", "RM": "ATT", "LW": "ATT", "RW": "ATT", "ST": "ATT",
}

POS_TO_GROUP = {
    "GK": "GK", "CB": "DEF", "LB": "DEF", "RB": "DEF",
    "CDM": "MID", "CM": "MID", "CAM": "MID",
    "LW": "ATT", "RW": "ATT", "CF": "ATT", "ST": "ATT",
}


def compute_position_tax(player_pos, slot_label):
    p = player_pos.upper()
    s = slot_label.upper()
    if p == s:
        return 0
    if p == "GK" or s == "GK":
        return 60

    close_pairs = {
        ("CB", "RB"), ("CB", "LB"), ("CB", "LCB"), ("CB", "RCB"), ("CB", "LWB"), ("CB", "RWB"),
        ("RB", "CB"), ("RB", "RWB"), ("RB", "LB"),
        ("LB", "CB"), ("LB", "LWB"), ("LB", "RB"),
        ("CDM", "CM"), ("CDM", "LDM"), ("CDM", "RDM"), ("CDM", "LCM"), ("CDM", "RCM"),
        ("CM", "CDM"), ("CM", "CAM"), ("CM", "LCM"), ("CM", "RCM"), ("CM", "LDM"), ("CM", "RDM"),
        ("CAM", "CM"), ("CAM", "LCM"), ("CAM", "RCM"), ("CAM", "LAM"), ("CAM", "RAM"), ("CAM", "CF"),
        ("LW", "LM"), ("LW", "LAM"), ("LW", "RW"), ("LW", "CF"), ("LW", "ST"),
        ("RW", "RM"), ("RW", "RAM"), ("RW", "LW"), ("RW", "CF"), ("RW", "ST"),
        ("CF", "ST"), ("CF", "CAM"), ("CF", "LW"), ("CF", "RW"),
        ("ST", "CF"), ("ST", "LW"), ("ST", "RW"),
    }
    if (p, s) in close_pairs:
        return 1

    p_grp = POS_TO_GROUP.get(p, "MID")
    s_grp = SLOT_TO_GROUP.get(s, "MID")
    if p_grp == s_grp:
        return 3
    if {p_grp, s_grp} == {"MID", "ATT"}:
        return 7
    if {p_grp, s_grp} == {"DEF", "MID"}:
        return 8
    return 24


def post_tax_ovr(card, slot_label):
    tax = compute_position_tax(card["pos"], slot_label)
    return max(1, card["base_ovr"] + card["rank"] - tax), tax


def get_division_progress(rp):
    pts = max(0, int(rp))
    max_idx = len(DIVISION_LADDER) - 1
    div_idx = min(max_idx, pts // POINTS_PER_DIVISION)
    cur_div = DIVISION_LADDER[div_idx]
    if div_idx >= max_idx:
        return cur_div, "MAX DIV", 1.0, POINTS_PER_DIVISION, POINTS_PER_DIVISION, div_idx
    nxt_div = DIVISION_LADDER[div_idx + 1]
    in_div_pts = pts - div_idx * POINTS_PER_DIVISION
    ratio = max(0.0, min(1.0, in_div_pts / float(POINTS_PER_DIVISION)))
    return cur_div, nxt_div, ratio, in_div_pts, POINTS_PER_DIVISION, div_idx


def rank_points_to_division(rp):
    return get_division_progress(rp)[0]


def _ps_level(player_obj, ps_name):
    for item in player_obj.get("playstyles", []):
        if isinstance(item, (list, tuple)) and len(item) >= 2 and item[0] == ps_name:
            return int(item[1])
    return 0


PIXEL_TEMPLATES = {
    "forward": [
        ".....HHHHH.....",
        "....HHHHHHH....",
        "....HSSSSSH....",
        "....HSESESH....",
        "....HSSSSSH....",
        ".....SSSSS.....",
        "...KKKKKKKKK...",
        "..KKKAKKKAKKK..",
        ".KKKKAKKKAKKKK.",
        ".SS.KKKKKKK.SS.",
        ".SS.KKKKKKK.SS.",
        "....BBBBBBB....",
        "....BBB.BBB....",
        "....SSS.SSS....",
        "...HHHH.HHHH...",
    ],
    "midfielder": [
        "....HHHHHHH....",
        "...HHHHHHHHH...",
        "....HSSSSSH....",
        "....HSESESH....",
        ".....SSSSS.....",
        "......KKK......",
        "...KKKKKKKKK...",
        "..KKKKKKKKKKK..",
        ".SS.KKAAAKK.SS.",
        ".SS.KKAAAKK.SS.",
        "....KKKKKKK....",
        "....BBBBBBB....",
        "....BBB.BBB....",
        "....SSS.SSS....",
        "...HHHH.HHHH...",
    ],
    "defender": [
        ".....HHHHH.....",
        "....HHHHHHH....",
        "....HSSSSSH....",
        "....HSESESH....",
        ".....SSSSS.....",
        "..KKKKKKKKKKK..",
        ".KKKKKKKKKKKKK.",
        ".KKKKAAKAAKKKK.",
        ".SS.KKKKKKK.SS.",
        ".SS.KKKKKKK.SS.",
        "....BBBBBBB....",
        "....BBB.BBB....",
        "....SSS.SSS....",
        "...HHHH.HHHH...",
        "...HHHH.HHHH...",
    ],
    "icon": [
        ".....HHHHH.....",
        "....HHHHHHH....",
        "....HSSSSSH....",
        "....HSESESH....",
        ".....SSSSS.....",
        "...AAKKKKKAA...",
        "..AAKKKKKKKAA..",
        ".AAKKKKKKKKKAA.",
        ".SS.KKKKKKK.SS.",
        ".SS.KKKKKKK.SS.",
        "....BBBBBBB....",
        "....BBB.BBB....",
        "....SSS.SSS....",
        "...HHHH.HHHH...",
        "...HHHH.HHHH...",
    ],
}


def make_club(kit, accent, c124, c123, c122, c121_list, c120_list, c119_list):
    return {
        "kit": kit,
        "accent": accent,
        "top_cards": {124: c124, 123: c123, 122: c122},
        "tiered_cards": {121: c121_list, 120: c120_list, 119: c119_list},
    }


CLUB_DATA = {
    "Man City": make_club(
        (108, 171, 221), (255, 255, 255),
        ("Yaya Touré", "Legend", "Ivory Coast", "CM", "midfielder", (25, 25, 28), (115, 72, 48), [("Incisive Through", 2), ("Power Shot", 1)]),
        ("Rodri", "Featured", "Spain", "CDM", "midfielder", (45, 34, 26), (232, 190, 158), [("Tiki-Taka", 2), ("Relentless", 1)]),
        ("Vincent Kompany", "Legend", "Belgium", "CB", "defender", (30, 30, 34), (132, 86, 58), [("Anticipate", 1)]),
        [
            ("Erling Haaland", "Club Star", "Norway", "ST", "forward", (222, 192, 118), (242, 206, 178), [("Power Shot", 1)]),
            ("Josko Gvardiol", "Club Star", "Croatia", "CB", "defender", (35, 28, 24), (234, 192, 160), [("Anticipate", 1)]),
            ("Bernardo Silva", "Club Star", "Portugal", "CM", "midfielder", (62, 46, 34), (234, 192, 160), [("Tiki-Taka", 1)]),
        ],
        [
            ("Phil Foden", "Club Star", "England", "LW", "forward", (65, 48, 34), (240, 200, 172), [("Trickster", 1)]),
            ("Jérémy Doku", "Club Star", "Belgium", "LW", "forward", (22, 22, 25), (108, 68, 45), [("Trickster", 1)]),
            ("Mateo Kovačić", "Club Star", "Croatia", "CM", "midfielder", (38, 30, 24), (228, 186, 154), [("Relentless", 1)]),
        ],
        [
            ("Kevin De Bruyne", "Club Star", "Belgium", "CAM", "midfielder", (215, 175, 95), (242, 205, 178), []),
            ("Rico Lewis", "Club Star", "England", "RB", "defender", (75, 55, 38), (238, 198, 170), []),
            ("Savinho", "Club Star", "Brazil", "RW", "forward", (24, 24, 28), (156, 108, 74), []),
        ],
    ),
    "Arsenal": make_club(
        (218, 41, 28), (255, 255, 255),
        ("Thierry Henry", "Legend", "France", "ST", "forward", (25, 25, 28), (125, 80, 52), [("Finesse Shots", 2), ("Rapid", 1)]),
        ("Bukayo Saka", "Featured", "England", "RW", "forward", (22, 22, 25), (108, 68, 45), [("Finesse Shots", 1), ("Trickster", 1)]),
        ("Dennis Bergkamp", "Legend", "Netherlands", "CF", "icon", (195, 155, 85), (240, 202, 175), [("Trickster", 1)]),
        [
            ("William Saliba", "Club Star", "France", "CB", "defender", (22, 22, 25), (112, 68, 44), [("Anticipate", 1)]),
            ("Declan Rice", "Club Star", "England", "CDM", "midfielder", (70, 50, 35), (238, 198, 170), [("Relentless", 1)]),
            ("Gabriel Magalhães", "Club Star", "Brazil", "CB", "defender", (22, 22, 25), (114, 70, 46), [("Anticipate", 1)]),
        ],
        [
            ("Martin Ødegaard", "Club Star", "Norway", "CAM", "midfielder", (195, 165, 102), (242, 206, 178), [("Tiki-Taka", 1)]),
            ("David Raya", "Club Star", "Spain", "GK", "defender", (45, 34, 26), (232, 190, 158), [("Deflector", 1)]),
            ("Ethan Nwaneri", "Club Star", "England", "CAM", "midfielder", (22, 22, 25), (118, 74, 48), [("Finesse Shots", 1)]),
        ],
        [
            ("Myles Lewis-Skelly", "Club Star", "England", "LB", "defender", (22, 22, 25), (116, 72, 46), []),
            ("Gabriel Martinelli", "Club Star", "Brazil", "LW", "forward", (42, 32, 24), (228, 186, 154), []),
            ("Riccardo Calafiori", "Club Star", "Italy", "LB", "defender", (118, 86, 56), (238, 198, 170), []),
        ],
    ),
    "Chelsea": make_club(
        (3, 70, 148), (255, 255, 255),
        ("Didier Drogba", "Legend", "Ivory Coast", "ST", "forward", (25, 25, 28), (110, 68, 44), [("Power Shot", 2), ("Clinical Finisher", 1)]),
        ("Cole Palmer", "Featured", "England", "CAM", "midfielder", (130, 100, 65), (242, 206, 180), [("Trickster", 2)]),
        ("Frank Lampard", "Legend", "England", "CM", "midfielder", (85, 60, 40), (238, 198, 170), [("Tiki-Taka", 1)]),
        [
            ("Eden Hazard", "Club Star", "Belgium", "LW", "forward", (55, 40, 28), (238, 198, 170), [("Trickster", 1)]),
            ("Moisés Caicedo", "Club Star", "Ecuador", "CDM", "midfielder", (22, 22, 25), (118, 74, 48), [("Relentless", 1)]),
            ("Enzo Fernández", "Club Star", "Argentina", "CM", "midfielder", (145, 112, 72), (238, 198, 170), [("Incisive Through", 1)]),
        ],
        [
            ("Reece James", "Club Star", "England", "RB", "defender", (24, 24, 28), (148, 100, 68), [("Relentless", 1)]),
            ("Pedro Neto", "Club Star", "Portugal", "RW", "forward", (65, 48, 34), (234, 192, 160), [("Rapid", 1)]),
            ("Levi Colwill", "Club Star", "England", "CB", "defender", (24, 24, 28), (144, 96, 66), [("Anticipate", 1)]),
        ],
        [
            ("Malo Gusto", "Club Star", "France", "RB", "defender", (22, 22, 25), (114, 70, 46), []),
            ("Christopher Nkunku", "Club Star", "France", "CAM", "midfielder", (24, 24, 28), (124, 78, 50), []),
            ("Marc Cucurella", "Club Star", "Spain", "LB", "defender", (145, 102, 68), (236, 196, 168), []),
        ],
    ),
    "Tottenham": make_club(
        (240, 244, 250), (19, 34, 87),
        ("Gareth Bale", "Legend", "Wales", "RW", "forward", (95, 68, 45), (238, 198, 170), [("Rapid", 2), ("Power Shot", 1)]),
        ("Son Heung-min", "Featured", "South Korea", "LW", "forward", (24, 24, 28), (225, 185, 148), [("Finesse Shots", 1), ("Rapid", 1)]),
        ("Ledley King", "Legend", "England", "CB", "defender", (25, 25, 28), (118, 74, 48), [("Anticipate", 1)]),
        [
            ("Harry Kane", "Club Star", "England", "ST", "forward", (125, 95, 62), (242, 206, 178), [("Finesse Shots", 1)]),
            ("Cristian Romero", "Club Star", "Argentina", "CB", "defender", (45, 34, 26), (228, 186, 154), [("Anticipate", 1)]),
            ("Dejan Kulusevski", "Club Star", "Sweden", "RW", "forward", (130, 98, 62), (240, 202, 175), [("Finesse Shots", 1)]),
        ],
        [
            ("Micky van de Ven", "Club Star", "Netherlands", "CB", "defender", (165, 132, 78), (242, 206, 178), [("Relentless", 1)]),
            ("James Maddison", "Club Star", "England", "CAM", "midfielder", (92, 66, 44), (240, 200, 172), [("Tiki-Taka", 1)]),
            ("Mikey Moore", "Club Star", "England", "LW", "forward", (82, 58, 38), (238, 198, 170), [("Trickster", 1)]),
        ],
        [
            ("Pedro Porro", "Club Star", "Spain", "RB", "defender", (65, 48, 34), (232, 190, 158), []),
            ("Rodrigo Bentancur", "Club Star", "Uruguay", "CM", "midfielder", (48, 36, 28), (228, 186, 154), []),
            ("Lucas Bergvall", "Club Star", "Sweden", "CM", "midfielder", (198, 168, 105), (242, 206, 178), []),
        ],
    ),
    "Aston Villa": make_club(
        (103, 14, 54), (149, 191, 229),
        ("Peter Schmeichel", "Legend", "Denmark", "GK", "defender", (215, 180, 105), (242, 206, 178), [("Deflector", 2), ("Rush Out", 1)]),
        ("Ollie Watkins", "Featured", "England", "ST", "forward", (25, 25, 28), (150, 102, 70), [("Rapid", 2)]),
        ("Paul McGrath", "Legend", "Ireland", "CB", "defender", (28, 28, 32), (138, 92, 62), [("Anticipate", 1)]),
        [
            ("Emiliano Martínez", "Club Star", "Argentina", "GK", "defender", (45, 35, 28), (224, 182, 148), [("Rush Out", 1)]),
            ("Youri Tielemans", "Club Star", "Belgium", "CM", "midfielder", (82, 58, 38), (238, 198, 170), [("Tiki-Taka", 1)]),
            ("Pau Torres", "Club Star", "Spain", "CB", "defender", (95, 68, 45), (236, 196, 168), [("Anticipate", 1)]),
        ],
        [
            ("Morgan Rogers", "Club Star", "England", "CAM", "midfielder", (24, 24, 28), (156, 108, 74), [("Trickster", 1)]),
            ("Amadou Onana", "Club Star", "Belgium", "CDM", "midfielder", (22, 22, 25), (108, 66, 44), [("Relentless", 1)]),
            ("Jacob Ramsey", "Club Star", "England", "LW", "forward", (65, 48, 34), (236, 196, 168), [("Rapid", 1)]),
        ],
        [
            ("Boubacar Kamara", "Club Star", "France", "CDM", "midfielder", (22, 22, 26), (116, 72, 46), []),
            ("Ezri Konsa", "Club Star", "England", "CB", "defender", (24, 24, 28), (136, 90, 60), []),
            ("Ian Maatsen", "Club Star", "Netherlands", "LB", "defender", (22, 22, 25), (124, 78, 50), []),
        ],
    ),
    "Man United": make_club(
        (218, 41, 28), (25, 25, 28),
        ("Cristiano Ronaldo", "Legend", "Portugal", "LW", "forward", (32, 26, 22), (218, 174, 138), [("Trickster", 2), ("Power Shot", 1)]),
        ("Bruno Fernandes", "Featured", "Portugal", "CAM", "midfielder", (45, 34, 26), (224, 182, 148), [("Incisive Through", 1), ("Tiki-Taka", 1)]),
        ("Wayne Rooney", "Legend", "England", "ST", "forward", (115, 82, 55), (240, 196, 170), [("Power Shot", 1)]),
        [
            ("Rio Ferdinand", "Club Star", "England", "CB", "defender", (25, 25, 28), (144, 96, 66), [("Anticipate", 1)]),
            ("Matthijs de Ligt", "Club Star", "Netherlands", "CB", "defender", (145, 112, 72), (240, 202, 175), [("Anticipate", 1)]),
            ("Amad Diallo", "Club Star", "Ivory Coast", "RW", "forward", (22, 22, 25), (112, 68, 44), [("Trickster", 1)]),
        ],
        [
            ("Kobbie Mainoo", "Club Star", "England", "CM", "midfielder", (22, 22, 25), (118, 74, 48), [("Tiki-Taka", 1)]),
            ("Manuel Ugarte", "Club Star", "Uruguay", "CDM", "midfielder", (38, 30, 24), (226, 184, 150), [("Relentless", 1)]),
            ("Rasmus Højlund", "Club Star", "Denmark", "ST", "forward", (138, 104, 68), (240, 202, 175), [("Power Shot", 1)]),
        ],
        [
            ("Lisandro Martínez", "Club Star", "Argentina", "CB", "defender", (35, 28, 24), (220, 178, 144), []),
            ("Diogo Dalot", "Club Star", "Portugal", "RB", "defender", (52, 38, 28), (232, 190, 158), []),
            ("Shea Lacey", "Club Star", "England", "RW", "forward", (105, 76, 50), (238, 198, 170), []),
        ],
    ),
    "Liverpool": make_club(
        (200, 16, 46), (246, 235, 97),
        ("Steven Gerrard", "Legend", "England", "CM", "midfielder", (75, 52, 35), (238, 198, 170), [("Power Shot", 2), ("Tiki-Taka", 1)]),
        ("Mohamed Salah", "Featured", "Egypt", "RW", "forward", (25, 22, 20), (196, 148, 110), [("Finesse Shots", 2)]),
        ("Kenny Dalglish", "Legend", "Scotland", "ST", "icon", (90, 62, 42), (240, 202, 175), [("Trickster", 1)]),
        [
            ("Virgil van Dijk", "Club Star", "Netherlands", "CB", "defender", (35, 28, 24), (168, 120, 84), [("Anticipate", 1)]),
            ("Dominik Szoboszlai", "Club Star", "Hungary", "CAM", "midfielder", (155, 122, 76), (240, 202, 175), [("Power Shot", 1)]),
            ("Ryan Gravenberch", "Club Star", "Netherlands", "CDM", "midfielder", (22, 22, 25), (116, 72, 46), [("Tiki-Taka", 1)]),
        ],
        [
            ("Alisson Becker", "Club Star", "Brazil", "GK", "defender", (60, 42, 28), (226, 184, 150), [("Cross Claimer", 1)]),
            ("Luis Díaz", "Club Star", "Colombia", "LW", "forward", (24, 24, 28), (178, 130, 94), [("Rapid", 1)]),
            ("Ibrahima Konaté", "Club Star", "France", "CB", "defender", (22, 22, 25), (110, 68, 44), [("Anticipate", 1)]),
        ],
        [
            ("Alexis Mac Allister", "Club Star", "Argentina", "CM", "midfielder", (58, 42, 30), (236, 196, 168), []),
            ("Conor Bradley", "Club Star", "Northern Ireland", "RB", "defender", (85, 60, 40), (238, 198, 170), []),
            ("Trey Nyoni", "Club Star", "England", "CM", "midfielder", (22, 22, 25), (118, 74, 48), []),
        ],
    ),
    "Brighton": make_club(
        (0, 87, 184), (255, 255, 255),
        ("Bobby Zamora", "Legend", "England", "ST", "forward", (28, 26, 25), (172, 124, 88), [("Power Shot", 2), ("Clinical Finisher", 1)]),
        ("Kaoru Mitoma", "Featured", "Japan", "LW", "forward", (22, 22, 26), (228, 188, 152), [("Trickster", 1), ("Rapid", 1)]),
        ("Lewis Dunk", "Legend", "England", "CB", "defender", (110, 82, 56), (240, 202, 175), [("Anticipate", 1)]),
        [
            ("João Pedro", "Club Star", "Brazil", "ST", "forward", (24, 24, 28), (162, 114, 80), [("Finesse Shots", 1)]),
            ("Georginio Rutter", "Club Star", "France", "CAM", "midfielder", (24, 24, 28), (124, 78, 50), [("Trickster", 1)]),
            ("Jan Paul van Hecke", "Club Star", "Netherlands", "CB", "defender", (132, 98, 64), (238, 198, 170), [("Anticipate", 1)]),
        ],
        [
            ("Carlos Baleba", "Club Star", "Cameroon", "CDM", "midfielder", (22, 22, 25), (105, 64, 42), [("Relentless", 1)]),
            ("Charalampos Kostoulas", "Club Star", "Greece", "ST", "forward", (68, 50, 36), (234, 194, 162), [("Power Shot", 1)]),
            ("Yasin Ayari", "Club Star", "Sweden", "CM", "midfielder", (45, 34, 26), (226, 184, 150), [("Tiki-Taka", 1)]),
        ],
        [
            ("Yankuba Minteh", "Club Star", "Gambia", "RW", "forward", (22, 22, 25), (102, 62, 40), []),
            ("Pervis Estupiñán", "Club Star", "Ecuador", "LB", "defender", (22, 22, 25), (118, 74, 48), []),
            ("Mats Wieffer", "Club Star", "Netherlands", "CDM", "midfielder", (145, 112, 72), (240, 202, 175), []),
        ],
    ),
    "Bayern Munich": make_club(
        (220, 5, 45), (255, 255, 255),
        ("Franz Beckenbauer", "Legend", "Germany", "CB", "defender", (85, 60, 40), (238, 198, 170), [("Anticipate", 2), ("Relentless", 1)]),
        ("Jamal Musiala", "Featured", "Germany", "CAM", "midfielder", (25, 25, 28), (158, 110, 76), [("Trickster", 2)]),
        ("Gerd Müller", "Legend", "Germany", "ST", "forward", (55, 40, 28), (236, 196, 168), [("Clinical Finisher", 1)]),
        [
            ("Michael Olise", "Club Star", "France", "RW", "forward", (24, 24, 28), (152, 104, 72), [("Finesse Shots", 1)]),
            ("Harry Kane", "Club Star", "England", "ST", "forward", (125, 95, 62), (242, 206, 178), [("Power Shot", 1)]),
            ("Dayot Upamecano", "Club Star", "France", "CB", "defender", (22, 22, 25), (110, 68, 44), [("Anticipate", 1)]),
        ],
        [
            ("Joshua Kimmich", "Club Star", "Germany", "CDM", "midfielder", (130, 98, 62), (240, 202, 175), [("Relentless", 1)]),
            ("Aleksandar Pavlović", "Club Star", "Germany", "CM", "midfielder", (72, 52, 36), (238, 198, 170), [("Tiki-Taka", 1)]),
            ("Lennart Karl", "Club Star", "Germany", "CAM", "midfielder", (92, 66, 44), (238, 198, 170), [("Trickster", 1)]),
        ],
        [
            ("Alphonso Davies", "Club Star", "Canada", "LB", "defender", (22, 22, 25), (112, 68, 44), []),
            ("Kim Min-jae", "Club Star", "South Korea", "CB", "defender", (24, 24, 28), (225, 185, 148), []),
            ("Serge Gnabry", "Club Star", "Germany", "RW", "forward", (24, 24, 28), (150, 102, 70), []),
        ],
    ),
    "Real Madrid": make_club(
        (245, 247, 252), (212, 175, 55),
        ("Zinedine Zidane", "Legend", "France", "CAM", "midfielder", (220, 182, 152), (220, 182, 152), [("Trickster", 2), ("Tiki-Taka", 1)]),
        ("Jude Bellingham", "Featured", "England", "CAM", "midfielder", (25, 25, 28), (152, 104, 72), [("Trickster", 1), ("Incisive Through", 1)]),
        ("Roberto Carlos", "Legend", "Brazil", "LB", "defender", (148, 100, 68), (148, 100, 68), [("Power Shot", 1)]),
        [
            ("Vinícius Júnior", "Club Star", "Brazil", "LW", "forward", (22, 22, 25), (114, 70, 46), [("Trickster", 1)]),
            ("Kylian Mbappé", "Club Star", "France", "ST", "forward", (22, 22, 25), (114, 70, 46), [("Rapid", 1)]),
            ("Aurélien Tchouaméni", "Club Star", "France", "CDM", "midfielder", (22, 22, 25), (112, 68, 44), [("Anticipate", 1)]),
        ],
        [
            ("Federico Valverde", "Club Star", "Uruguay", "CM", "midfielder", (50, 38, 28), (232, 190, 158), [("Relentless", 1)]),
            ("Eduardo Camavinga", "Club Star", "France", "CM", "midfielder", (22, 22, 25), (110, 68, 44), [("Relentless", 1)]),
            ("Rodrygo", "Club Star", "Brazil", "RW", "forward", (35, 28, 24), (175, 126, 90), [("Finesse Shots", 1)]),
        ],
        [
            ("Antonio Rüdiger", "Club Star", "Germany", "CB", "defender", (22, 22, 26), (112, 70, 46), []),
            ("Arda Güler", "Club Star", "Turkey", "CAM", "midfielder", (42, 32, 24), (232, 190, 158), []),
            ("Franco Mastantuono", "Club Star", "Argentina", "RW", "forward", (178, 146, 88), (238, 198, 170), []),
        ],
    ),
    "Barcelona": make_club(
        (165, 0, 68), (0, 77, 152),
        ("Lionel Messi", "Legend", "Argentina", "RW", "forward", (65, 45, 32), (232, 190, 158), [("Finesse Shots", 2), ("Tiki-Taka", 1)]),
        ("Lamine Yamal", "Featured", "Spain", "RW", "forward", (25, 25, 28), (168, 120, 84), [("Trickster", 2)]),
        ("Ronaldinho", "Legend", "Brazil", "LW", "icon", (25, 22, 20), (145, 96, 64), [("Trickster", 1)]),
        [
            ("Pedri", "Club Star", "Spain", "CM", "midfielder", (45, 34, 26), (228, 186, 154), [("Tiki-Taka", 1)]),
            ("Pau Cubarsí", "Club Star", "Spain", "CB", "defender", (52, 38, 28), (234, 192, 160), [("Anticipate", 1)]),
            ("Gavi", "Club Star", "Spain", "CM", "midfielder", (58, 42, 30), (232, 190, 158), [("Relentless", 1)]),
        ],
        [
            ("Ferran Torres", "Club Star", "Spain", "LW", "forward", (68, 50, 36), (234, 194, 162), [("Rapid", 1)]),
            ("Marc Bernal", "Club Star", "Spain", "CDM", "midfielder", (62, 46, 34), (232, 190, 158), [("Tiki-Taka", 1)]),
            ("Dani Olmo", "Club Star", "Spain", "CAM", "midfielder", (75, 55, 38), (234, 192, 160), [("Incisive Through", 1)]),
        ],
        [
            ("Jules Koundé", "Club Star", "France", "RB", "defender", (22, 22, 25), (118, 74, 48), []),
            ("Alejandro Balde", "Club Star", "Spain", "LB", "defender", (22, 22, 25), (116, 72, 46), []),
            ("Fermín López", "Club Star", "Spain", "CM", "midfielder", (55, 40, 30), (230, 188, 156), []),
        ],
    ),
    "PSG": make_club(
        (0, 65, 112), (218, 41, 28),
        ("Zlatan Ibrahimović", "Legend", "Sweden", "ST", "forward", (62, 44, 32), (230, 188, 156), [("Power Shot", 2), ("Trickster", 1)]),
        ("Ousmane Dembélé", "Featured", "France", "RW", "forward", (24, 24, 28), (112, 70, 46), [("Trickster", 1), ("Rapid", 1)]),
        ("Jay-Jay Okocha", "Legend", "Nigeria", "CAM", "midfielder", (24, 24, 28), (108, 66, 44), [("Trickster", 1)]),
        [
            ("Khvicha Kvaratskhelia", "Club Star", "Georgia", "LW", "forward", (32, 26, 22), (234, 192, 160), [("Trickster", 1)]),
            ("Achraf Hakimi", "Club Star", "Morocco", "RB", "defender", (25, 25, 28), (195, 150, 115), [("Rapid", 1)]),
            ("Warren Zaïre-Emery", "Club Star", "France", "CM", "midfielder", (22, 22, 25), (118, 74, 48), [("Relentless", 1)]),
        ],
        [
            ("Nuno Mendes", "Club Star", "Portugal", "LB", "defender", (24, 24, 28), (146, 98, 66), [("Relentless", 1)]),
            ("João Neves", "Club Star", "Portugal", "CDM", "midfielder", (72, 52, 36), (236, 196, 168), [("Tiki-Taka", 1)]),
            ("Désiré Doué", "Club Star", "France", "RW", "forward", (22, 22, 25), (124, 78, 50), [("Trickster", 1)]),
        ],
        [
            ("Vitinha", "Club Star", "Portugal", "CM", "midfielder", (55, 40, 30), (228, 186, 152), []),
            ("Bradley Barcola", "Club Star", "France", "LW", "forward", (22, 22, 25), (114, 70, 46), []),
            ("Senny Mayulu", "Club Star", "France", "CM", "midfielder", (22, 22, 25), (116, 72, 46), []),
        ],
    ),
}

SIGNATURE_LEGENDS = [
    ("Lev Yashin", "Dynamo Moscow", "Russia", "GK", "icon", (22, 22, 26), (234, 194, 164), (20, 22, 28), (245, 198, 66), [("Deflector", 3), ("Rush Out", 1)]),
    ("Ronaldinho", "Barcelona", "Brazil", "LW", "icon", (25, 22, 20), (145, 96, 64), (165, 0, 68), (0, 77, 152), [("Trickster", 3), ("Finesse Shots", 1)]),
    ("David Ginola", "Tottenham", "France", "LW", "forward", (82, 58, 38), (236, 196, 168), (240, 244, 250), (19, 34, 87), [("Trickster", 2), ("Rapid", 2)]),
    ("Dennis Bergkamp", "Arsenal", "Netherlands", "CF", "icon", (195, 155, 85), (240, 202, 175), (218, 41, 28), (255, 255, 255), [("Tiki-Taka", 2), ("Finesse Shots", 2)]),
    ("Thierry Henry", "Arsenal", "France", "ST", "forward", (25, 25, 28), (125, 80, 52), (218, 41, 28), (255, 255, 255), [("Rapid", 3), ("Finesse Shots", 1)]),
    ("Lionel Messi", "Barcelona", "Argentina", "RW", "forward", (65, 45, 32), (232, 190, 158), (165, 0, 68), (0, 77, 152), [("Finesse Shots", 3), ("Tiki-Taka", 1)]),
    ("Neymar Jr", "PSG", "Brazil", "LW", "forward", (28, 26, 24), (186, 138, 100), (0, 65, 112), (218, 41, 28), [("Trickster", 3), ("Power Shot", 1)]),
    ("Sun Jihai", "Man City", "China", "RB", "defender", (22, 22, 26), (226, 186, 150), (108, 171, 221), (255, 255, 255), [("Relentless", 2), ("Anticipate", 2)]),
]

SIGNATURE_BOX_COSTS = [100, 200, 400, 600, 900, 1200, 1600, 2000]

COMMON_POOL = [
    ("Luka Vušković", "Hamburg", "Croatia", "CB", "defender", (145, 112, 72), (238, 198, 170), (242, 245, 250), (0, 90, 170)),
    ("Gilberto Mora", "Tijuana", "Mexico", "CAM", "midfielder", (24, 24, 28), (168, 120, 84), (218, 41, 28), (20, 22, 28)),
    ("Joel Ordóñez", "Club Brugge", "Ecuador", "CB", "defender", (22, 22, 25), (118, 74, 48), (0, 87, 184), (20, 22, 28)),
    ("Kerim Alajbegovic", "Salzburg", "Bosnia", "LW", "forward", (55, 40, 30), (232, 190, 158), (218, 41, 28), (245, 198, 66)),
    ("Francesco Camarda", "Lecce", "Italy", "ST", "forward", (65, 48, 34), (236, 196, 168), (218, 41, 28), (245, 198, 66)),
    ("Ethan Nwaneri", "Arsenal", "England", "CAM", "midfielder", (22, 22, 25), (118, 74, 48), (218, 41, 28), (255, 255, 255)),
    ("Mikey Moore", "Rangers", "England", "LW", "forward", (82, 58, 38), (238, 198, 170), (0, 77, 152), (255, 255, 255)),
    ("Marc Bernal", "Barcelona", "Spain", "CDM", "midfielder", (62, 46, 34), (232, 190, 158), (165, 0, 68), (0, 77, 152)),
    ("Pau Cubarsí", "Barcelona", "Spain", "CB", "defender", (52, 38, 28), (234, 192, 160), (165, 0, 68), (0, 77, 152)),
    ("Franco Mastantuono", "Real Madrid", "Argentina", "RW", "forward", (178, 146, 88), (238, 198, 170), (245, 247, 252), (212, 175, 55)),
    ("Lennart Karl", "Bayern Munich", "Germany", "CAM", "midfielder", (92, 66, 44), (238, 198, 170), (220, 5, 45), (255, 255, 255)),
    ("Estêvão", "Chelsea", "Brazil", "RW", "forward", (22, 22, 25), (148, 100, 68), (3, 70, 148), (255, 255, 255)),
    ("Jorrel Hato", "Ajax", "Netherlands", "CB", "defender", (22, 22, 25), (118, 74, 48), (255, 255, 255), (210, 18, 46)),
    ("Trey Nyoni", "Liverpool", "England", "CM", "midfielder", (22, 22, 25), (118, 74, 48), (200, 16, 46), (246, 235, 97)),
    ("Chris Rigg", "Sunderland", "England", "CM", "midfielder", (110, 82, 54), (238, 198, 170), (218, 41, 28), (255, 255, 255)),
    ("Konstantinos Karetsas", "Genk", "Greece", "CAM", "midfielder", (45, 34, 26), (232, 190, 158), (0, 87, 184), (255, 255, 255)),
    ("Caleb Yirenkyi", "Nordsjælland", "Ghana", "CM", "midfielder", (22, 22, 25), (108, 66, 44), (220, 5, 45), (245, 198, 66)),
    ("Kendry Páez", "River Plate", "Ecuador", "CAM", "midfielder", (24, 24, 28), (165, 118, 84), (255, 255, 255), (218, 41, 28)),
    ("Evanilson", "Bournemouth", "Brazil", "ST", "forward", (26, 24, 24), (168, 120, 84), (218, 41, 28), (20, 22, 28)),
    ("Hatem Ben Arfa", "Free Agent", "France", "CAM", "midfielder", (24, 24, 28), (162, 114, 80), (60, 68, 84), (245, 198, 66)),
    ("Michu", "Oviedo", "Spain", "CAM", "midfielder", (38, 30, 24), (232, 190, 158), (0, 87, 184), (255, 255, 255)),
    ("Adel Taarabt", "Sharjah", "Morocco", "CAM", "midfielder", (24, 24, 28), (186, 138, 100), (205, 18, 36), (255, 255, 255)),
    ("Papiss Cissé", "Retro XI", "Senegal", "ST", "forward", (22, 22, 25), (106, 64, 42), (242, 245, 250), (20, 22, 28)),
    ("Yannick Bolasie", "Cruzeiro", "DR Congo", "LW", "forward", (22, 22, 25), (108, 66, 44), (0, 87, 184), (255, 255, 255)),
    ("Charlie Adam", "Retro XI", "Scotland", "CM", "midfielder", (175, 142, 86), (240, 202, 175), (203, 53, 36), (255, 255, 255)),
    ("Santi Cazorla", "Oviedo", "Spain", "CM", "midfielder", (68, 50, 36), (234, 192, 160), (0, 87, 184), (255, 255, 255)),
    ("Shinji Kagawa", "Cerezo", "Japan", "CAM", "midfielder", (22, 22, 26), (228, 188, 152), (165, 0, 68), (20, 22, 28)),
    ("Bafétimbi Gomis", "Retro XI", "France", "ST", "forward", (22, 22, 25), (108, 66, 44), (220, 5, 45), (245, 198, 66)),
    ("Gylfi Sigurðsson", "Valur", "Iceland", "CAM", "midfielder", (185, 152, 94), (240, 202, 175), (0, 87, 184), (255, 255, 255)),
    ("Chicharito", "Guadalajara", "Mexico", "ST", "forward", (35, 28, 24), (175, 126, 90), (218, 41, 28), (255, 255, 255)),
    ("Salomon Kalou", "Retro XI", "Ivory Coast", "LW", "forward", (22, 22, 25), (110, 68, 44), (3, 70, 148), (255, 255, 255)),
    ("Mousa Dembélé", "Retro XI", "Belgium", "CM", "midfielder", (22, 22, 25), (112, 68, 44), (240, 244, 250), (19, 34, 87)),
    ("Demba Ba", "Retro XI", "Senegal", "ST", "forward", (22, 22, 25), (108, 66, 44), (242, 245, 250), (20, 22, 28)),
    ("Lukas Podolski", "Górnik", "Poland", "LW", "forward", (165, 132, 78), (240, 202, 175), (220, 5, 45), (255, 255, 255)),
    ("Wout Weghorst", "Ajax", "Netherlands", "ST", "forward", (195, 165, 102), (242, 206, 178), (255, 255, 255), (210, 18, 46)),
    ("Tarik Muharemović", "Sassuolo", "Bosnia", "CB", "defender", (48, 36, 28), (232, 190, 158), (0, 135, 78), (20, 22, 28)),
    ("Veljko Milosavljević", "Bournemouth", "Serbia", "CB", "defender", (75, 55, 38), (236, 196, 168), (218, 41, 28), (20, 22, 28)),
    ("Jair Cunha", "Nottingham Forest", "Brazil", "CB", "defender", (22, 22, 25), (124, 78, 50), (218, 41, 28), (255, 255, 255)),
    ("Brian Madjo", "Retro XI", "France", "ST", "forward", (22, 22, 25), (114, 70, 46), (0, 87, 184), (255, 255, 255)),
    ("Shea Charles", "Southampton", "N. Ireland", "CDM", "midfielder", (65, 48, 34), (236, 196, 168), (218, 41, 28), (255, 255, 255)),
    ("Abdoul Ouattara", "Strasbourg", "Ivory Coast", "RW", "forward", (22, 22, 25), (110, 68, 44), (0, 87, 184), (255, 255, 255)),
    ("Jens Hjertø-Dahl", "Hull City", "Norway", "CM", "midfielder", (155, 122, 76), (240, 202, 175), (245, 198, 66), (20, 22, 28)),
    ("Álex Baena", "Spain NT", "Spain", "CM", "midfielder", (58, 42, 30), (232, 190, 158), (218, 41, 28), (245, 198, 66)),
    ("Ferran Torres", "Barcelona", "Spain", "LW", "forward", (68, 50, 36), (234, 194, 162), (165, 0, 68), (0, 77, 152)),
    ("Rodri", "Man City", "Spain", "CDM", "midfielder", (45, 34, 26), (232, 190, 158), (108, 171, 221), (255, 255, 255)),
    ("Nuno Mendes", "PSG", "Portugal", "LB", "defender", (24, 24, 28), (146, 98, 66), (0, 65, 112), (218, 41, 28)),
    ("Declan Rice", "Arsenal", "England", "CDM", "midfielder", (70, 50, 35), (238, 198, 170), (218, 41, 28), (255, 255, 255)),
    ("Phil Foden", "Man City", "England", "LW", "forward", (65, 48, 34), (240, 200, 172), (108, 171, 221), (255, 255, 255)),
    ("Alisson Becker", "Liverpool", "Brazil", "GK", "defender", (60, 42, 28), (226, 184, 150), (35, 140, 85), (255, 255, 255)),
    ("Antonio Rüdiger", "Real Madrid", "Germany", "CB", "defender", (22, 22, 26), (112, 70, 46), (245, 247, 252), (212, 175, 55)),
    ("Pedri", "Barcelona", "Spain", "CM", "midfielder", (45, 34, 26), (228, 186, 154), (165, 0, 68), (0, 77, 152)),
    ("Achraf Hakimi", "PSG", "Morocco", "RB", "defender", (25, 25, 28), (195, 150, 115), (0, 65, 112), (218, 41, 28)),
    ("Joshua Kimmich", "Bayern Munich", "Germany", "CDM", "midfielder", (130, 98, 62), (240, 202, 175), (220, 5, 45), (255, 255, 255)),
    ("Moisés Caicedo", "Chelsea", "Ecuador", "CDM", "midfielder", (22, 22, 25), (118, 74, 48), (3, 70, 148), (255, 255, 255)),
    ("Micky van de Ven", "Tottenham", "Netherlands", "CB", "defender", (165, 132, 78), (242, 206, 178), (240, 244, 250), (19, 34, 87)),
    ("Emiliano Martínez", "Aston Villa", "Argentina", "GK", "defender", (45, 35, 28), (224, 182, 148), (103, 14, 54), (149, 191, 229)),
    ("Lisandro Martínez", "Man United", "Argentina", "CB", "defender", (35, 28, 24), (220, 178, 144), (218, 41, 28), (25, 25, 28)),
    ("João Pedro", "Brighton", "Brazil", "ST", "forward", (24, 24, 28), (162, 114, 80), (0, 87, 184), (255, 255, 255)),
    ("William Saliba", "Arsenal", "France", "CB", "defender", (22, 22, 25), (112, 68, 44), (218, 41, 28), (255, 255, 255)),
    ("Federico Valverde", "Real Madrid", "Uruguay", "CM", "midfielder", (50, 38, 28), (232, 190, 158), (245, 247, 252), (212, 175, 55)),
    ("Vitinha", "PSG", "Portugal", "CM", "midfielder", (55, 40, 30), (228, 186, 152), (0, 65, 112), (218, 41, 28)),
    ("Lautaro Martínez", "Inter Milan", "Argentina", "ST", "forward", (32, 26, 22), (224, 182, 148), (0, 102, 178), (20, 22, 28)),
    ("Nicolò Barella", "Inter Milan", "Italy", "CM", "midfielder", (55, 40, 30), (234, 192, 160), (0, 102, 178), (20, 22, 28)),
    ("Rafael Leão", "AC Milan", "Portugal", "LW", "forward", (22, 22, 25), (116, 72, 46), (205, 18, 36), (20, 22, 28)),
    ("Theo Hernández", "AC Milan", "France", "LB", "defender", (195, 175, 120), (236, 196, 168), (205, 18, 36), (20, 22, 28)),
    ("Florian Wirtz", "Leverkusen", "Germany", "CAM", "midfielder", (110, 82, 54), (242, 206, 178), (227, 6, 19), (20, 22, 28)),
    ("Jeremie Frimpong", "Leverkusen", "Netherlands", "RB", "defender", (22, 22, 25), (112, 68, 44), (227, 6, 19), (20, 22, 28)),
    ("Julián Álvarez", "Atlético Madrid", "Argentina", "ST", "forward", (55, 40, 30), (232, 190, 158), (203, 53, 36), (255, 255, 255)),
    ("Antoine Griezmann", "Atlético Madrid", "France", "CF", "forward", (185, 150, 92), (242, 206, 178), (203, 53, 36), (255, 255, 255)),
    ("Kenan Yıldız", "Juventus", "Turkey", "LW", "forward", (35, 28, 24), (234, 192, 160), (242, 245, 250), (20, 22, 28)),
    ("Gleison Bremer", "Juventus", "Brazil", "CB", "defender", (24, 24, 28), (138, 92, 62), (242, 245, 250), (20, 22, 28)),
    ("Alexander Isak", "Newcastle", "Sweden", "ST", "forward", (22, 22, 25), (124, 78, 50), (242, 245, 250), (20, 22, 28)),
    ("Bruno Guimarães", "Newcastle", "Brazil", "CM", "midfielder", (45, 34, 26), (222, 180, 146), (242, 245, 250), (20, 22, 28)),
    ("Viktor Gyökeres", "Sporting CP", "Sweden", "ST", "forward", (75, 54, 38), (240, 200, 172), (0, 135, 78), (255, 255, 255)),
    ("Gregor Kobel", "Dortmund", "Switzerland", "GK", "defender", (85, 62, 42), (240, 200, 172), (253, 225, 0), (20, 22, 28)),
    ("Denzel Dumfries", "Inter Milan", "Netherlands", "RB", "defender", (22, 22, 25), (116, 72, 46), (0, 102, 178), (20, 22, 28)),
    ("Piero Hincapié", "Leverkusen", "Ecuador", "LB", "defender", (35, 28, 24), (220, 178, 144), (227, 6, 19), (20, 22, 28)),
    ("Martin Zubimendi", "Real Sociedad", "Spain", "CDM", "midfielder", (52, 38, 28), (232, 190, 158), (0, 103, 177), (255, 255, 255)),
]

WORLD_CUP_2026_POOL = [
    (124, "Kylian Mbappé", "France (WC26)", "France", "ST", "forward", (22, 22, 25), (114, 70, 46), (22, 42, 118), (255, 255, 255), [("Rapid", 2), ("Power Shot", 1)]),
    (124, "Lionel Messi", "Argentina (WC26)", "Argentina", "RW", "forward", (65, 45, 32), (232, 190, 158), (117, 170, 219), (255, 255, 255), [("Finesse Shots", 2), ("Tiki-Taka", 1)]),
    (123, "Rodri", "Spain (WC26)", "Spain", "CDM", "midfielder", (45, 34, 26), (232, 190, 158), (218, 41, 28), (245, 198, 66), [("Tiki-Taka", 2), ("Relentless", 1)]),
    (123, "Lamine Yamal", "Spain (WC26)", "Spain", "RW", "forward", (25, 25, 28), (168, 120, 84), (218, 41, 28), (245, 198, 66), [("Trickster", 1), ("Finesse Shots", 1)]),
    (122, "Vozinha", "Cape Verde (WC26)", "Cape Verde", "GK", "defender", (26, 24, 24), (132, 86, 58), (214, 40, 57), (0, 56, 168), [("Deflector", 1)]),
    (121, "Johan Manzambi", "Switzerland (WC26)", "Switzerland", "CAM", "midfielder", (24, 24, 28), (118, 74, 48), (218, 41, 28), (255, 255, 255), [("Trickster", 1)]),
    (121, "Jordan Bos", "Australia (WC26)", "Australia", "LB", "defender", (145, 112, 72), (238, 198, 170), (255, 205, 0), (0, 132, 61), [("Rapid", 1)]),
    (121, "Julián Quiñones", "Mexico (WC26)", "Mexico", "LW", "forward", (22, 22, 25), (114, 70, 46), (0, 104, 71), (206, 17, 38), [("Power Shot", 1)]),
    (120, "Álex Baena", "Spain (WC26)", "Spain", "CM", "midfielder", (58, 42, 30), (232, 190, 158), (218, 41, 28), (245, 198, 66), [("Incisive Through", 1)]),
    (120, "Keito Nakamura", "Japan (WC26)", "Japan", "LW", "forward", (22, 22, 26), (228, 188, 152), (0, 56, 168), (255, 255, 255), [("Finesse Shots", 1)]),
    (120, "Joel Ordóñez", "Ecuador (WC26)", "Ecuador", "CB", "defender", (22, 22, 25), (118, 74, 48), (245, 198, 66), (0, 87, 184), [("Anticipate", 1)]),
    (119, "Ferran Torres", "Spain (WC26)", "Spain", "LW", "forward", (68, 50, 36), (234, 194, 162), (218, 41, 28), (245, 198, 66), []),
    (119, "Elijah Just", "New Zealand (WC26)", "New Zealand", "RW", "forward", (120, 92, 62), (240, 202, 175), (20, 22, 28), (255, 255, 255), []),
    (119, "Gilberto Mora", "Mexico (WC26)", "Mexico", "CAM", "midfielder", (24, 24, 28), (168, 120, 84), (0, 104, 71), (206, 17, 38), []),
]

COMEBACK_MOMENTS_POOL = [
    (124, "Neymar Jr", "Barcelona (6-1)", "Brazil", "LW", "forward", (28, 26, 24), (186, 138, 100), (165, 0, 68), (0, 77, 152), [("Trickster", 2), ("Finesse Shots", 1)]),
    (123, "Lucas Moura", "Tottenham (3-2)", "Brazil", "RW", "forward", (24, 24, 28), (175, 126, 90), (240, 244, 250), (19, 34, 87), [("Rapid", 2)]),
    (122, "Divock Origi", "Liverpool (4-0)", "Belgium", "ST", "forward", (22, 22, 25), (112, 68, 44), (200, 16, 46), (246, 235, 97), [("Power Shot", 1)]),
    (121, "Sergi Roberto", "Barcelona (6-1)", "Spain", "RB", "defender", (48, 36, 28), (232, 190, 158), (165, 0, 68), (0, 77, 152), [("Relentless", 1)]),
    (121, "Luis Suárez", "Barcelona (6-1)", "Uruguay", "ST", "forward", (68, 50, 36), (232, 190, 158), (165, 0, 68), (0, 77, 152), [("Clinical Finisher", 1)]),
    (121, "Steven Gerrard", "Liverpool (3-3)", "England", "CM", "midfielder", (75, 52, 35), (238, 198, 170), (200, 16, 46), (246, 235, 97), [("Power Shot", 1)]),
    (120, "Joselu", "Real Madrid (2-1)", "Spain", "ST", "forward", (65, 48, 36), (236, 196, 168), (245, 247, 252), (212, 175, 55), [("Power Shot", 1)]),
    (120, "Edinson Cavani", "Barcelona (6-1)", "Uruguay", "ST", "forward", (120, 92, 62), (232, 190, 158), (0, 65, 112), (218, 41, 28), [("Clinical Finisher", 1)]),
    (120, "Georginio Wijnaldum", "Liverpool (4-0)", "Netherlands", "CM", "midfielder", (22, 22, 25), (114, 70, 46), (200, 16, 46), (246, 235, 97), [("Relentless", 1)]),
    (119, "Federico Macheda", "Man United (3-2)", "Italy", "ST", "forward", (35, 28, 24), (232, 190, 158), (218, 41, 28), (25, 25, 28), []),
    (119, "Angel Di María", "Barcelona (6-1)", "Argentina", "RW", "forward", (42, 32, 24), (226, 184, 150), (0, 65, 112), (218, 41, 28), []),
    (119, "Trent Alexander-Arnold", "Liverpool (4-0)", "England", "RB", "defender", (125, 95, 62), (238, 198, 170), (200, 16, 46), (246, 235, 97), []),
]

UCL_2026_POOL = [
    (124, "Khvicha Kvaratskhelia", "PSG (UCL 26)", "Georgia", "LW", "forward", (32, 26, 22), (234, 192, 160), (0, 65, 112), (218, 41, 28), [("Trickster", 2), ("Finesse Shots", 1)]),
    (123, "Kylian Mbappé", "Real Madrid (UCL 26)", "France", "ST", "forward", (22, 22, 25), (114, 70, 46), (245, 247, 252), (212, 175, 55), [("Rapid", 2)]),
    (122, "Vitinha", "PSG (UCL 26)", "Portugal", "CM", "midfielder", (55, 40, 30), (228, 186, 152), (0, 65, 112), (218, 41, 28), [("Tiki-Taka", 1)]),
    (121, "João Neves", "PSG (UCL 26)", "Portugal", "CDM", "midfielder", (72, 52, 36), (236, 196, 168), (0, 65, 112), (218, 41, 28), [("Relentless", 1)]),
    (121, "Bukayo Saka", "Arsenal (UCL 26)", "England", "RW", "forward", (22, 22, 25), (108, 68, 45), (218, 41, 28), (255, 255, 255), [("Finesse Shots", 1)]),
    (121, "Michael Olise", "Bayern (UCL 26)", "France", "RW", "forward", (24, 24, 28), (152, 104, 72), (220, 5, 45), (255, 255, 255), [("Trickster", 1)]),
    (120, "David Raya", "Arsenal (UCL 26)", "Spain", "GK", "defender", (45, 34, 26), (232, 190, 158), (218, 41, 28), (255, 255, 255), [("Deflector", 1)]),
    (120, "Pedri", "Barcelona (UCL 26)", "Spain", "CM", "midfielder", (45, 34, 26), (228, 186, 154), (165, 0, 68), (0, 77, 152), [("Tiki-Taka", 1)]),
    (120, "William Saliba", "Arsenal (UCL 26)", "France", "CB", "defender", (22, 22, 25), (112, 68, 44), (218, 41, 28), (255, 255, 255), [("Anticipate", 1)]),
    (119, "Arda Güler", "Real Madrid (UCL 26)", "Turkey", "CAM", "midfielder", (42, 32, 24), (232, 190, 158), (245, 247, 252), (212, 175, 55), []),
    (119, "Gabriel Magalhães", "Arsenal (UCL 26)", "Brazil", "CB", "defender", (22, 22, 25), (114, 70, 46), (218, 41, 28), (255, 255, 255), []),
    (119, "Désiré Doué", "PSG (UCL 26)", "France", "RW", "forward", (22, 22, 25), (124, 78, 50), (0, 65, 112), (218, 41, 28), []),
]

SHARD_SHOP_CATALOG = [
    (119, "Ferran Torres", "Barcelona", "Spain", "LW", "forward", (68, 50, 36), (234, 194, 162), (165, 0, 68), (0, 77, 152), []),
    (119, "Nuno Mendes", "PSG", "Portugal", "LB", "defender", (24, 24, 28), (146, 98, 66), (0, 65, 112), (218, 41, 28), []),
    (119, "Vitinha", "PSG", "Portugal", "CM", "midfielder", (55, 40, 30), (228, 186, 152), (0, 65, 112), (218, 41, 28), []),
    (119, "Gilberto Mora", "Tijuana", "Mexico", "CAM", "midfielder", (24, 24, 28), (168, 120, 84), (218, 41, 28), (20, 22, 28), []),
    (120, "Álex Baena", "Spain NT", "Spain", "CM", "midfielder", (58, 42, 30), (232, 190, 158), (218, 41, 28), (245, 198, 66), [("Incisive Through", 1)]),
    (120, "Alisson Becker", "Liverpool", "Brazil", "GK", "defender", (60, 42, 28), (226, 184, 150), (35, 140, 85), (255, 255, 255), [("Cross Claimer", 1)]),
    (120, "Phil Foden", "Man City", "England", "LW", "forward", (65, 48, 34), (240, 200, 172), (108, 171, 221), (255, 255, 255), [("Trickster", 1)]),
    (120, "David Raya", "Arsenal", "Spain", "GK", "defender", (45, 34, 26), (232, 190, 158), (218, 41, 28), (255, 255, 255), [("Deflector", 1)]),
    (121, "Emiliano Martínez", "Aston Villa", "Argentina", "GK", "defender", (45, 35, 28), (224, 182, 148), (103, 14, 54), (149, 191, 229), [("Rush Out", 1)]),
    (121, "Erling Haaland", "Man City", "Norway", "ST", "forward", (222, 192, 118), (242, 206, 178), (108, 171, 221), (255, 255, 255), [("Power Shot", 1)]),
    (121, "Vinícius Júnior", "Real Madrid", "Brazil", "LW", "forward", (22, 22, 25), (114, 70, 46), (245, 247, 252), (212, 175, 55), [("Trickster", 1)]),
    (121, "Johan Manzambi", "Switzerland", "Switzerland", "CAM", "midfielder", (24, 24, 28), (118, 74, 48), (218, 41, 28), (255, 255, 255), [("Trickster", 1)]),
    (122, "Ledley King", "Tottenham", "England", "CB", "defender", (25, 25, 28), (118, 74, 48), (240, 244, 250), (19, 34, 87), [("Anticipate", 1)]),
    (122, "Frank Lampard", "Chelsea", "England", "CM", "midfielder", (85, 60, 40), (238, 198, 170), (3, 70, 148), (255, 255, 255), [("Tiki-Taka", 1)]),
    (122, "Dennis Bergkamp", "Arsenal", "Netherlands", "CF", "icon", (195, 155, 85), (240, 202, 175), (218, 41, 28), (255, 255, 255), [("Trickster", 1)]),
    (122, "Julián Quiñones", "Mexico", "Mexico", "LW", "forward", (22, 22, 25), (114, 70, 46), (0, 104, 71), (206, 17, 38), [("Power Shot", 1)]),
    (123, "Rodri", "Man City", "Spain", "CDM", "midfielder", (45, 34, 26), (232, 190, 158), (108, 171, 221), (255, 255, 255), [("Tiki-Taka", 2), ("Relentless", 1)]),
    (123, "Bukayo Saka", "Arsenal", "England", "RW", "forward", (22, 22, 25), (108, 68, 45), (218, 41, 28), (255, 255, 255), [("Finesse Shots", 1), ("Trickster", 1)]),
    (123, "Mohamed Salah", "Liverpool", "Egypt", "RW", "forward", (25, 22, 20), (196, 148, 110), (200, 16, 46), (246, 235, 97), [("Finesse Shots", 2)]),
    (123, "Lamine Yamal", "Barcelona", "Spain", "RW", "forward", (25, 25, 28), (168, 120, 84), (165, 0, 68), (0, 77, 152), [("Trickster", 1), ("Finesse Shots", 1)]),
    (124, "Peter Schmeichel", "Aston Villa", "Denmark", "GK", "defender", (215, 180, 105), (242, 206, 178), (103, 14, 54), (149, 191, 229), [("Deflector", 2), ("Rush Out", 1)]),
    (124, "Gareth Bale", "Tottenham", "Wales", "RW", "forward", (95, 68, 45), (238, 198, 170), (240, 244, 250), (19, 34, 87), [("Rapid", 2), ("Power Shot", 1)]),
    (124, "Franz Beckenbauer", "Bayern Munich", "Germany", "CB", "defender", (85, 60, 40), (238, 198, 170), (220, 5, 45), (255, 255, 255), [("Anticipate", 2), ("Relentless", 1)]),
    (124, "Vozinha", "Cape Verde", "Cape Verde", "GK", "defender", (26, 24, 24), (132, 86, 58), (214, 40, 57), (0, 56, 168), [("Deflector", 2), ("Rush Out", 1)]),
]

OVR_ODDS = [
    (114, 28.0), (115, 21.0), (116, 15.0), (117, 11.0), (118, 8.0),
    (119, 6.8), (120, 5.0), (121, 3.2), (122, 1.10), (123, 0.65), (124, 0.25),
]

POOL_A_PITY_LIMIT = 70
DRAFT_SIGNATURE_CHANCE = 0.0003


class Button:
    def __init__(self, rect, label, bg=PANEL_BG, fg=WHITE, border=BORDER, font=FONT_MD):
        self.rect = pygame.Rect(rect)
        self.label = label
        self.bg = bg
        self.fg = fg
        self.border = border
        self.font = font

    def draw(self, surface, mouse_pos, selected=False, disabled=False):
        if disabled:
            color, bdr, text_col = (20, 24, 34), (42, 48, 66), MUTED
        else:
            color = PANEL_SELECTED if selected else (PANEL_HOVER if self.rect.collidepoint(mouse_pos) else self.bg)
            bdr = GOLD if selected else self.border
            text_col = self.fg

        pygame.draw.rect(surface, color, self.rect, border_radius=8)
        pygame.draw.rect(surface, bdr, self.rect, width=2, border_radius=8)
        txt = self.font.render(self.label, True, text_col)
        surface.blit(txt, txt.get_rect(center=self.rect.center))

    def clicked(self, pos):
        return self.rect.collidepoint(pos)


def effective_ovr(card):
    return card["base_ovr"] + card["rank"]


def sanitize_playstyles(base_ovr, is_sig, playstyles):
    if base_ovr >= 120 or is_sig:
        return [[p, int(l)] for p, l in playstyles]
    return []


def get_card_rarity_colors(card):
    ovr = effective_ovr(card)
    has_lvl3 = any(lvl >= 3 for _, lvl in card["playstyles"])
    if card["is_sig"]:
        return (PURPLE if has_lvl3 else GOLD), SIG_BG
    elif ovr >= 124:
        return GOLD, (38, 30, 16)
    elif ovr in (122, 123):
        return CYAN, (18, 34, 48)
    elif ovr == 121:
        return (168, 130, 255), (28, 22, 44)
    elif ovr in (119, 120):
        return GREEN, (18, 36, 28)
    else:
        return SILVER, (24, 28, 38)


def get_shop_price(ovr, playstyles_with_lvl):
    sell_val = SELL_SHARDS_BY_OVR.get(ovr, 300)
    ps_names = [p[0] for p in playstyles_with_lvl]
    if any(ps in TOP_PLAYSTYLES for ps in ps_names):
        base_mult = 6.0
    elif any(ps in MID_TO_WEAK_PLAYSTYLES for ps in ps_names):
        base_mult = 4.1
    else:
        base_mult = 5.0
    ovr_bonus = max(0.0, (ovr - 119) * 0.10)
    mult = min(6.5, max(4.0, base_mult + ovr_bonus))
    return int(round((sell_val * mult) / 50.0) * 50)


def compute_squad_ovr(formation_name, lineup_map, collection_by_id):
    slots = FORMATIONS[formation_name]
    gk_val = 0
    outfield_vals = []

    for idx, (slot_lbl, _, _) in enumerate(slots):
        cid = lineup_map.get(idx)
        card = collection_by_id.get(cid)
        if not card:
            continue
        val, _ = post_tax_ovr(card, slot_lbl)
        if slot_lbl == "GK" or card["pos"] == "GK":
            if val > gk_val:
                gk_val = val
        else:
            outfield_vals.append(val)

    outfield_sorted = sorted(outfield_vals, reverse=True)[:5]
    top_6 = [gk_val] + outfield_sorted + [0] * max(0, 5 - len(outfield_sorted))
    return round(sum(top_6) / 6.0)


def make_card(uid, base_ovr, club, name, tier, country, pos, tpl, hair, skin, kit_c, acc_c, playstyles, is_pool_a, is_sig, rank=0):
    return {
        "uid": uid, "base_ovr": base_ovr, "club": club, "name": name, "tier": tier,
        "country": country, "pos": pos, "tpl": tpl, "hair": list(hair), "skin": list(skin),
        "kit_c": list(kit_c), "acc_c": list(acc_c),
        "playstyles": sanitize_playstyles(base_ovr, is_sig, playstyles),
        "is_pool_a": is_pool_a, "is_sig": is_sig, "rank": rank,
    }


def build_signature_card(uid, sig_entry):
    name, club, country, pos, tpl, hair, skin, kit_c, acc_c, pre_ps_list = sig_entry
    return make_card(
        uid=uid, base_ovr=124, club=club, name=name, tier="Signature Legend",
        country=country, pos=pos, tpl=tpl, hair=hair, skin=skin,
        kit_c=kit_c, acc_c=acc_c, playstyles=pre_ps_list,
        is_pool_a=True, is_sig=True, rank=0,
    )


def encode_save_code(state_payload):
    raw_bytes = json.dumps(state_payload, separators=(",", ":"), ensure_ascii=False).encode("utf-8")
    compressed = zlib.compress(raw_bytes, level=6)
    b64_str = base64.urlsafe_b64encode(compressed).decode("ascii")
    return f"{SAVE_CODE_PREFIX}{b64_str}"


def decode_save_code(save_code_str):
    cleaned = (save_code_str or "").strip()
    if cleaned.startswith(SAVE_CODE_PREFIX):
        cleaned = cleaned[len(SAVE_CODE_PREFIX):].strip()
    if not cleaned:
        return None, "[!] Paste a save code first."
    try:
        compressed = base64.urlsafe_b64decode(cleaned.encode("ascii"))
        raw_bytes = zlib.decompress(compressed)
        data = json.loads(raw_bytes.decode("utf-8"))
        if isinstance(data, dict) and "collection" in data:
            return data, "Save code decoded!"
        return None, "[!] Save code missing collection data."
    except Exception:
        return None, "[!] Invalid or corrupted save code."


def copy_to_clipboard(text):
    if not pygame.scrap.get_init():
        return False
    try:
        pygame.scrap.put(pygame.SCRAP_TEXT, text.encode("utf-8"))
        return True
    except pygame.error:
        return False


def read_from_clipboard():
    if not pygame.scrap.get_init():
        return ""
    try:
        raw = pygame.scrap.get(pygame.SCRAP_TEXT)
        if raw:
            return raw.replace(b"\x00", b"").decode("utf-8", errors="ignore").strip()
    except pygame.error:
        pass
    return ""


def save_game_state(state_payload, filepath=SAVE_FILE_PATH):
    code = encode_save_code(state_payload)
    copied = copy_to_clipboard(code)
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(state_payload, f, indent=2, ensure_ascii=False)
        clip_note = "Copied code to clipboard!" if copied else "Code ready below."
        return True, f"Saved ({len(state_payload.get('collection', []))} cards). {clip_note}", code
    except OSError as exc:
        return False, f"[!] File write failed: {exc}", code


def load_game_state(filepath=SAVE_FILE_PATH):
    if not os.path.exists(filepath):
        return None
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            data = json.load(f)
        if isinstance(data, dict) and "collection" in data:
            return data
    except (OSError, json.JSONDecodeError):
        pass
    return None


def build_ai_opponent_squad(user_ovr, vs_ai_rp, formation_name="4-3-3 1 AM"):
    _, _, _, _, _, div_idx = get_division_progress(vs_ai_rp)
    base_floor = 114 + min(10, div_idx)
    div_boost = (div_idx - 2) * 0.65
    base = max(114, min(124, int(round(max(base_floor, user_ovr * 0.65 + base_floor * 0.35 + div_boost + random.choice([-1, 0, 1]))))))
    f_name = formation_name if formation_name in FORMATIONS else FORMATION_NAMES[0]
    slots = FORMATIONS[f_name]

    pools_by_group = {
        "GK": [
            ("David Raya", "defender", (45, 34, 26), (232, 190, 158), [("Deflector", 2)]),
            ("Alisson Becker", "defender", (60, 42, 28), (226, 184, 150), [("Cross Claimer", 2)]),
            ("Emiliano Martínez", "defender", (45, 35, 28), (224, 182, 148), [("Rush Out", 2)]),
            ("Gregor Kobel", "defender", (85, 62, 42), (240, 200, 172), [("Deflector", 1)]),
        ],
        "DEF": [
            ("William Saliba", "defender", (22, 22, 25), (112, 68, 44), [("Anticipate", 2)]),
            ("Pau Cubarsí", "defender", (52, 38, 28), (234, 192, 160), [("Anticipate", 1)]),
            ("Nuno Mendes", "defender", (24, 24, 28), (146, 98, 66), [("Relentless", 2)]),
            ("Achraf Hakimi", "defender", (25, 25, 28), (195, 150, 115), [("Rapid", 2)]),
            ("Luka Vušković", "defender", (145, 112, 72), (238, 198, 170), [("Anticipate", 1)]),
            ("Micky van de Ven", "defender", (165, 132, 78), (242, 206, 178), [("Relentless", 1)]),
        ],
        "MID": [
            ("Cole Palmer", "midfielder", (130, 100, 65), (242, 206, 180), [("Trickster", 2)]),
            ("Pedri", "midfielder", (45, 34, 26), (228, 186, 154), [("Tiki-Taka", 2)]),
            ("Rodri", "midfielder", (45, 34, 26), (232, 190, 158), [("Tiki-Taka", 2), ("Relentless", 1)]),
            ("Declan Rice", "midfielder", (70, 50, 35), (238, 198, 170), [("Relentless", 2)]),
            ("Vitinha", "midfielder", (55, 40, 30), (228, 186, 152), [("Tiki-Taka", 1)]),
        ],
        "ATT": [
            ("Erling Haaland", "forward", (222, 192, 118), (242, 206, 178), [("Power Shot", 2)]),
            ("Bukayo Saka", "forward", (22, 22, 25), (108, 68, 45), [("Finesse Shots", 2), ("Trickster", 1)]),
            ("Vinícius Júnior", "forward", (22, 22, 25), (114, 70, 46), [("Trickster", 2)]),
            ("Kylian Mbappé", "forward", (22, 22, 25), (114, 70, 46), [("Rapid", 2), ("Power Shot", 1)]),
            ("Lamine Yamal", "forward", (25, 25, 28), (168, 120, 84), [("Trickster", 2)]),
        ],
    }

    used_names = set()
    players = []
    for idx, (s_lbl, _, (xn, yn)) in enumerate(slots):
        grp = SLOT_TO_GROUP.get(s_lbl, "MID")
        cands = [p for p in pools_by_group[grp] if p[0] not in used_names]
        if not cands:
            cands = [p for g_list in pools_by_group.values() for p in g_list if p[0] not in used_names]
        name, tpl, hair, skin, ps = random.choice(cands)
        used_names.add(name)
        p_ovr = max(114, min(124, base + (1 if grp == "ATT" else (0 if grp == "MID" else -1))))
        players.append({
            "name": name,
            "pos": s_lbl,
            "xn": xn,
            "yn": yn,
            "ovr": p_ovr,
            "playstyles": ps if p_ovr >= 120 else [],
            "tpl": tpl,
            "hair": list(hair),
            "skin": list(skin),
            "kit_c": [218, 41, 28],
            "acc_c": [255, 255, 255],
            "idx": idx,
        })

    div_name = rank_points_to_division(vs_ai_rp)
    return {
        "team_name": f"{div_name} AI",
        "formation": f_name,
        "squad_ovr": base,
        "players": players,
    }


def _pick_best_playstyle_tag(player_obj, action_kind="shot"):
    ps_list = player_obj.get("playstyles", [])
    if action_kind == "pass":
        order = ("Tiki-Taka", "Incisive Through", "Relentless", "Trickster", "Rapid")
    else:
        order = ("Finesse Shots", "Power Shot", "Clinical Finisher", "Trickster", "Rapid")
    for ps_name in order:
        lvl = _ps_level(player_obj, ps_name)
        if lvl > 0:
            return ps_name, lvl, f"{ps_name} LVL {lvl}"
    if ps_list:
        return ps_list[0][0], int(ps_list[0][1]), f"{ps_list[0][0]} LVL {ps_list[0][1]}"
    return "", 0, ""


def sim_playstyle_match(home_team, away_team, seed=None):
    rng = random.Random(seed)
    h_players = home_team["players"]
    a_players = away_team["players"]

    def team_profile(players, squad_ovr):
        return {
            "ovr": squad_ovr,
            "trickster": sum(_ps_level(p, "Trickster") for p in players),
            "rapid": sum(_ps_level(p, "Rapid") for p in players),
            "passing": sum(_ps_level(p, "Tiki-Taka") + _ps_level(p, "Incisive Through") for p in players),
            "finesse": sum(_ps_level(p, "Finesse Shots") for p in players),
            "power": sum(_ps_level(p, "Power Shot") for p in players),
            "finishing": sum(_ps_level(p, "Power Shot") + _ps_level(p, "Finesse Shots") + _ps_level(p, "Clinical Finisher") for p in players),
            "defense": sum(_ps_level(p, "Anticipate") for p in players),
            "stamina": sum(_ps_level(p, "Relentless") for p in players),
            "gk_ps": sum(_ps_level(p, "Deflector") + _ps_level(p, "Rush Out") + _ps_level(p, "Cross Claimer") for p in players),
        }

    hp = team_profile(h_players, home_team["squad_ovr"])
    ap = team_profile(a_players, away_team["squad_ovr"])

    events = []
    used_mins = set()

    for step in range(12):
        minute = min(90, max(2, int((step + 0.5) * 7.5) + rng.randint(-2, 2)))
        while minute in used_mins and minute < 90:
            minute += 1
        used_mins.add(minute)

        late_game = minute >= 70
        ovr_diff = (hp["ovr"] - ap["ovr"]) * 0.035

        h_mid = 1.0 + ovr_diff + hp["passing"] * 0.06 + (hp["stamina"] * 0.05 if late_game else 0.0)
        a_mid = 1.0 - ovr_diff + ap["passing"] * 0.06 + (ap["stamina"] * 0.05 if late_game else 0.0)
        att_side = "home" if rng.random() < (h_mid / max(0.1, h_mid + a_mid)) else "away"

        atk_team = h_players if att_side == "home" else a_players
        ap_prof = hp if att_side == "home" else ap
        dp_prof = ap if att_side == "home" else hp

        passers = [p for p in atk_team if p["pos"] not in ("GK",)] or atk_team
        p_weights = [max(1.0, (p["ovr"] - 110) * 1.2 + 1.8 * (_ps_level(p, "Tiki-Taka") + _ps_level(p, "Incisive Through"))) for p in passers]
        passer = rng.choices(passers, weights=p_weights, k=1)[0]

        attackers = [p for p in atk_team if p["pos"] in ("ST", "CF", "LW", "RW", "CAM", "LAM", "RAM", "LM", "RM", "CM", "LCM", "RCM")]
        pool = attackers if attackers else atk_team
        w_list = []
        for p in pool:
            w = max(1.0, (p["ovr"] - 110) * 1.45)
            if p["pos"] in ("ST", "CF"):
                w *= 2.2
            elif p["pos"] in ("LW", "RW", "CAM", "LAM", "RAM", "LM", "RM"):
                w *= 1.7
            w *= 1.0 + 0.16 * (
                _ps_level(p, "Trickster") + _ps_level(p, "Rapid")
                + _ps_level(p, "Power Shot") + _ps_level(p, "Finesse Shots") + _ps_level(p, "Clinical Finisher")
            )
            w_list.append(w)
        shooter = rng.choices(pool, weights=w_list, k=1)[0]

        pass_ps_name, pass_ps_lvl, pass_ps_label = _pick_best_playstyle_tag(passer, "pass")
        pass_bonus = 0.08 * (_ps_level(passer, "Tiki-Taka") + _ps_level(passer, "Incisive Through")) + 0.02 * ap_prof["passing"]
        trick_bonus = 0.09 * _ps_level(shooter, "Trickster") + 0.03 * ap_prof["trickster"]
        rapid_bonus = 0.07 * _ps_level(shooter, "Rapid") + 0.025 * ap_prof["rapid"]
        anti_penalty = 0.05 * dp_prof["defense"] + (0.04 * dp_prof["stamina"] if late_game else 0.0)
        ovr_edge = (ap_prof["ovr"] - dp_prof["ovr"]) * 0.025

        build_prob = max(0.18, min(0.86, 0.48 + ovr_edge + pass_bonus + trick_bonus + rapid_bonus - anti_penalty))
        if rng.random() >= build_prob:
            continue

        finesse_lvl = _ps_level(shooter, "Finesse Shots")
        power_lvl = _ps_level(shooter, "Power Shot")
        fin_bonus = 0.08 * (
            power_lvl + finesse_lvl + _ps_level(shooter, "Clinical Finisher")
        ) + 0.02 * ap_prof["finishing"]
        gk_save_bonus = 0.045 * dp_prof["gk_ps"]
        goal_prob = max(0.16, min(0.78, 0.38 + ovr_edge * 0.7 + fin_bonus - gk_save_bonus))

        if rng.random() < goal_prob:
            shot_ps_name, shot_ps_lvl, shot_ps_label = _pick_best_playstyle_tag(shooter, "shot")
            if finesse_lvl > 0:
                shot_style = "finesse"
                target_x = 0.62 if rng.random() < 0.5 else 0.38
            elif power_lvl > 0:
                shot_style = "power"
                target_x = rng.uniform(0.43, 0.57)
            else:
                shot_style = "normal"
                target_x = rng.uniform(0.41, 0.59)

            tags = []
            if shot_ps_label:
                tags.append(shot_ps_label)
            if passer["name"] != shooter["name"]:
                passer_last = passer["name"].split()[-1]
                pass_note = f"Pass {passer_last}" + (f" ({pass_ps_label})" if pass_ps_label else "")
                tags.append(pass_note)
            if ap_prof["ovr"] > dp_prof["ovr"]:
                tags.append("OVR Edge")

            scorer_card_dict = make_card(
                uid=0,
                base_ovr=shooter["ovr"],
                club=home_team["team_name"] if att_side == "home" else away_team["team_name"],
                name=shooter["name"],
                tier="Match Scorer",
                country=att_side.upper(),
                pos=shooter["pos"],
                tpl=shooter.get("tpl", "forward"),
                hair=shooter.get("hair", (45, 34, 26)),
                skin=shooter.get("skin", (228, 186, 154)),
                kit_c=shooter.get("kit_c", (108, 171, 221)),
                acc_c=shooter.get("acc_c", (255, 255, 255)),
                playstyles=shooter.get("playstyles", []),
                is_pool_a=shooter["ovr"] >= 122,
                is_sig=False,
                rank=0,
            )

            events.append({
                "minute": minute,
                "side": att_side,
                "passer": passer["name"],
                "scorer": shooter["name"],
                "pos": shooter["pos"],
                "ovr": shooter["ovr"],
                "playstyle_used": shot_ps_label or ("Finesse Finish" if shot_style == "finesse" else "Clinical Finish"),
                "shot_style": shot_style,
                "tag": " • ".join(tags) if tags else "AI Sim",
                "shot_target_x": target_x,
                "scorer_card": scorer_card_dict,
            })

    events.sort(key=lambda x: x["minute"])
    return events


class PublicRoomController:
    def __init__(self):
        self.lock = threading.Lock()
        self.role = "none"
        self.room_code = ""
        self.status = "H2H Room idle. Host a room, enter a code, or press 配對 Match."
        self.peer_connected = False
        self.peer_team = None
        self.incoming_match = None
        self._stop_event = threading.Event()
        self._listener_sock = None
        self._peer_sock = None
        self._public_rooms = {}

    def _gen_code(self):
        chars = "ABCDEFGHJKLMNPQRSTUVWXYZ23456789"
        return "".join(random.choice(chars) for _ in range(6))

    def get_local_ip(self):
        try:
            s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            s.connect(("8.8.8.8", 80))
            ip = s.getsockname()[0]
            s.close()
            return ip
        except OSError:
            return "127.0.0.1"

    def close_room(self):
        self._stop_event.set()
        for sock in (self._peer_sock, self._listener_sock):
            if sock:
                try:
                    sock.close()
                except OSError:
                    pass
        self._peer_sock = None
        self._listener_sock = None
        with self.lock:
            self.role = "none"
            self.room_code = ""
            self.peer_connected = False
            self.peer_team = None
            self.status = "Left H2H Room safely (no rank penalty)."

    def create_public_room(self, local_team):
        self.close_room()
        self._stop_event = threading.Event()
        code = self._gen_code()
        srv = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        srv.settimeout(0.5)
        try:
            srv.bind(("0.0.0.0", ROOM_PORT))
            srv.listen(1)
        except OSError as exc:
            with self.lock:
                self.status = f"[!] Room bind failed: {exc}"
            return

        self._listener_sock = srv
        with self.lock:
            self.role = "host"
            self.room_code = code
            self.status = f"H2H Room [{code}] open on {self.get_local_ip()}. Waiting for player or 配對..."

        threading.Thread(target=self._accept_loop, args=(local_team,), daemon=True).start()
        threading.Thread(target=self._beacon_loop, args=(code, local_team), daemon=True).start()

    def _beacon_loop(self, code, local_team):
        bcast = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        bcast.setsockopt(socket.SOL_SOCKET, socket.SO_BROADCAST, 1)
        bcast.settimeout(0.5)
        msg = json.dumps({
            "type": "pub_room", "code": code, "ip": self.get_local_ip(),
            "team_name": local_team["team_name"], "ovr": local_team["squad_ovr"],
        }).encode("utf-8")
        while not self._stop_event.is_set():
            with self.lock:
                active = (self.role == "host" and not self.peer_connected)
            if active:
                try:
                    bcast.sendto(msg, ("255.255.255.255", ROOM_PORT + 1))
                    bcast.sendto(msg, ("127.0.0.1", ROOM_PORT + 1))
                except OSError:
                    pass
            time.sleep(1.0)
        try:
            bcast.close()
        except OSError:
            pass

    def scan_public_rooms(self):
        found = {}
        listener = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        listener.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        listener.settimeout(0.25)
        try:
            listener.bind(("", ROOM_PORT + 1))
            deadline = time.time() + 0.55
            while time.time() < deadline:
                try:
                    data, _ = listener.recvfrom(2048)
                    pkt = json.loads(data.decode("utf-8"))
                    if pkt.get("type") == "pub_room" and pkt.get("code"):
                        found[pkt["code"]] = pkt
                except socket.timeout:
                    continue
                except (OSError, json.JSONDecodeError):
                    break
        except OSError:
            pass
        finally:
            try:
                listener.close()
            except OSError:
                pass

        with self.lock:
            self._public_rooms = found
        return list(found.values())

    def _accept_loop(self, local_team):
        while not self._stop_event.is_set():
            try:
                conn, addr = self._listener_sock.accept()
                conn.settimeout(1.0)
                with self.lock:
                    expected = self.room_code
                raw = conn.recv(8192).decode("utf-8")
                req = json.loads(raw)
                if req.get("type") == "join_pub" and req.get("code", "").upper() == expected:
                    resp = json.dumps({"type": "joined_pub", "code": expected, "team": local_team}).encode("utf-8") + b"\n"
                    conn.sendall(resp)
                    self._peer_sock = conn
                    with self.lock:
                        self.peer_connected = True
                        self.peer_team = req.get("team")
                        p_name = self.peer_team.get("team_name", "Opponent") if self.peer_team else "Opponent"
                        self.status = f"H2H [{expected}] paired with {p_name} ({addr[0]})!"
                    self._recv_loop(conn)
                    break
                else:
                    conn.close()
            except socket.timeout:
                continue
            except OSError:
                break

    def join_room_by_code(self, code, ip_addr, local_team):
        clean = (code or "").strip().upper()
        host_ip = (ip_addr or "127.0.0.1").strip()
        if len(clean) != 6:
            with self.lock:
                self.status = "[!] Enter a 6-character H2H Room code."
            return False

        self.close_room()
        self._stop_event = threading.Event()
        sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        sock.settimeout(2.2)
        try:
            sock.connect((host_ip, ROOM_PORT))
            sock.sendall(json.dumps({"type": "join_pub", "code": clean, "team": local_team}).encode("utf-8"))
            resp = json.loads(sock.recv(16384).decode("utf-8").splitlines()[0])
            if resp.get("type") != "joined_pub" or resp.get("code") != clean:
                sock.close()
                with self.lock:
                    self.status = "[!] Invalid H2H Room code."
                return False
            sock.settimeout(1.0)
            self._peer_sock = sock
            with self.lock:
                self.role = "client"
                self.room_code = clean
                self.peer_connected = True
                self.peer_team = resp.get("team")
                h_name = self.peer_team.get("team_name", "Host") if self.peer_team else "Host"
                self.status = f"Joined H2H [{clean}] vs {h_name} (leave anytime before start with 0 loss)!"
            threading.Thread(target=self._recv_loop, args=(sock,), daemon=True).start()
            return True
        except OSError:
            try:
                sock.close()
            except OSError:
                pass
            with self.lock:
                self.status = f"[!] Room [{clean}] not reachable at {host_ip}."
            return False

    def send_match_start(self, match_data):
        with self.lock:
            sock = self._peer_sock
        if sock:
            try:
                sock.sendall(json.dumps({"type": "h2h_start", "match": match_data}).encode("utf-8") + b"\n")
            except OSError:
                pass

    def _recv_loop(self, sock):
        buf = b""
        while not self._stop_event.is_set():
            try:
                chunk = sock.recv(16384)
                if not chunk:
                    break
                buf += chunk
                while b"\n" in buf:
                    line, buf = buf.split(b"\n", 1)
                    msg = json.loads(line.decode("utf-8"))
                    if msg.get("type") == "h2h_start" and msg.get("match"):
                        with self.lock:
                            self.incoming_match = msg["match"]
            except socket.timeout:
                continue
            except (OSError, json.JSONDecodeError):
                break
        with self.lock:
            self.peer_connected = False
            self.status = "Opponent left H2H Room (no penalty)."

    def poll_incoming_match(self):
        with self.lock:
            m = self.incoming_match
            self.incoming_match = None
            return m

    def snapshot(self):
        with self.lock:
            return {
                "role": self.role, "room_code": self.room_code, "status": self.status,
                "peer_connected": self.peer_connected, "peer_team": self.peer_team,
            }


def draw_pixel_portrait(surface, top_left, pixel_size, template_key, kit_color, accent_color, hair_color, skin_color):
    grid = PIXEL_TEMPLATES[template_key]
    palette = {
        "H": hair_color, "S": skin_color, "E": (20, 22, 28),
        "K": kit_color, "A": accent_color, "B": (24, 28, 38),
    }
    ox, oy = top_left
    for r, row in enumerate(grid):
        for c, ch in enumerate(row):
            if ch in palette:
                pygame.draw.rect(surface, palette[ch], pygame.Rect(ox + c * pixel_size, oy + r * pixel_size, pixel_size, pixel_size))


def draw_borderless_pitch_player(surface, center_pos, player_obj, is_home, highlighted=False):
    px_size = 3
    art_w = 15 * px_size
    art_x = int(center_pos[0] - art_w // 2)
    art_y = int(center_pos[1] - art_w // 2)

    if highlighted:
        pygame.draw.circle(surface, GOLD if is_home else CYAN, (int(center_pos[0]), int(center_pos[1] + 10)), 18, 2)

    draw_pixel_portrait(
        surface, (art_x, art_y), px_size,
        player_obj.get("tpl", "forward"),
        player_obj.get("kit_c", (108, 171, 221) if is_home else (218, 41, 28)),
        player_obj.get("acc_c", (255, 255, 255)),
        player_obj.get("hair", (45, 34, 26)),
        player_obj.get("skin", (228, 186, 154)),
    )

    last_nm = player_obj["name"].split()[-1][:8]
    has_trick = _ps_level(player_obj, "Trickster") > 0
    tag_col = PURPLE if has_trick else (GOLD if is_home else CYAN)
    lbl = FONT_XS.render(f"{player_obj['pos']} {last_nm}", True, tag_col)
    surface.blit(lbl, lbl.get_rect(center=(int(center_pos[0]), art_y + art_w + 8)))


def draw_pitch_ball(surface, center_pos):
    bx, by = int(center_pos[0]), int(center_pos[1])
    pygame.draw.circle(surface, (15, 38, 22), (bx + 2, by + 3), 7)
    pygame.draw.circle(surface, WHITE, (bx, by), 7)
    pygame.draw.circle(surface, (20, 22, 28), (bx, by), 7, 2)
    pygame.draw.circle(surface, (20, 22, 28), (bx, by), 2)


def draw_mini_card_thumb(surface, top_left, card, pixel_size=3):
    frame_c, bg_c = get_card_rarity_colors(card)
    art_w = 15 * pixel_size
    box = pygame.Rect(top_left[0], top_left[1], art_w + 6, art_w + 6)
    pygame.draw.rect(surface, bg_c, box, border_radius=6)
    pygame.draw.rect(surface, frame_c, box, width=2, border_radius=6)
    draw_pixel_portrait(surface, (box.x + 3, box.y + 3), pixel_size, card["tpl"], card["kit_c"], card["acc_c"], card["hair"], card["skin"])
    return box


def draw_autograph(surface, art_box, player_name):
    seed_val = sum(ord(ch) for ch in player_name)
    pts = []
    start_x = art_box.x + 10
    end_x = art_box.right - 10
    base_y = art_box.bottom - 18
    for i in range(18):
        t = i / 17.0
        px = int(start_x + t * (end_x - start_x))
        py = int(base_y + math.sin(t * 9.5 + seed_val) * 5 - math.cos(t * 4.0) * 2)
        pts.append((px, py))

    sig_strip = pygame.Rect(art_box.x + 4, art_box.bottom - 34, art_box.width - 8, 30)
    strip_surf = pygame.Surface((sig_strip.width, sig_strip.height), pygame.SRCALPHA)
    strip_surf.fill((14, 10, 18, 205))
    surface.blit(strip_surf, sig_strip.topleft)
    pygame.draw.lines(surface, GOLD, False, pts, 2)
    sig_txt = FONT_SIG.render(f"~ {player_name.split()[-1]} ~", True, GOLD)
    surface.blit(sig_txt, sig_txt.get_rect(center=(art_box.centerx, art_box.bottom - 18)))


def draw_mystery_signature_card(surface, center_pos, pixel_size=10):
    card_rect = pygame.Rect(0, 0, 292, 410)
    card_rect.center = center_pos
    pygame.draw.rect(surface, SIG_BG, card_rect, border_radius=18)
    pygame.draw.rect(surface, GOLD, card_rect, width=4, border_radius=18)
    pygame.draw.rect(surface, SIG_CRIMSON, card_rect.inflate(-10, -10), width=2, border_radius=14)
    surface.blit(FONT_CARD_OVR.render("???", True, GOLD), (card_rect.x + 22, card_rect.y + 16))
    tag = FONT_SM.render("★ SIGNATURE ?", True, GOLD)
    surface.blit(tag, (card_rect.right - tag.get_width() - 20, card_rect.y + 22))

    art_w = 15 * pixel_size
    art_box = pygame.Rect(0, 0, art_w + 12, art_w + 12)
    art_box.center = (card_rect.centerx, card_rect.y + 165)
    pygame.draw.rect(surface, (18, 10, 20), art_box, border_radius=10)
    pygame.draw.rect(surface, GOLD, art_box, width=2, border_radius=10)
    q_mark = FONT_MYSTERY.render("?", True, GOLD)
    surface.blit(q_mark, q_mark.get_rect(center=art_box.center))

    lbl = FONT_LG.render("MYSTERY SIGNATURE", True, WHITE)
    sub = FONT_XS.render("Win from box to reveal identity & PlayStyles", True, MUTED)
    surface.blit(lbl, lbl.get_rect(center=(card_rect.centerx, card_rect.y + 288)))
    surface.blit(sub, sub.get_rect(center=(card_rect.centerx, card_rect.y + 322)))


def draw_playstyle_pill(surface, center_pos, width, height, ps_name, ps_lvl):
    b_rect = pygame.Rect(0, 0, width, height)
    b_rect.center = center_pos
    if ps_lvl >= 3:
        pygame.draw.rect(surface, PURPLE_BG, b_rect, border_radius=7)
        pygame.draw.rect(surface, PURPLE, b_rect, width=2, border_radius=7)
        ps_txt = FONT_XS.render(f"✦ {ps_name.upper()} • LEVEL 3", True, PURPLE)
    elif ps_lvl == 2:
        pygame.draw.rect(surface, (52, 40, 14), b_rect, border_radius=7)
        pygame.draw.rect(surface, GOLD, b_rect, width=2, border_radius=7)
        ps_txt = FONT_XS.render(f"★ {ps_name.upper()} • LEVEL 2", True, GOLD)
    else:
        pygame.draw.rect(surface, (30, 38, 54), b_rect, border_radius=7)
        pygame.draw.rect(surface, SILVER, b_rect, width=1, border_radius=7)
        ps_txt = FONT_XS.render(f"◆ {ps_name.upper()} • LVL 1", True, WHITE)
    surface.blit(ps_txt, ps_txt.get_rect(center=b_rect.center))


def draw_player_card(surface, center_pos, card, pixel_size=10, compact=False):
    ovr = effective_ovr(card)
    club, name, tier, country, pos = card["club"], card["name"], card["tier"], card["country"], card["pos"]
    tpl, hair, skin, kit_c, acc_c = card["tpl"], card["hair"], card["skin"], card["kit_c"], card["acc_c"]
    playstyles = sanitize_playstyles(card["base_ovr"], card["is_sig"], card["playstyles"])
    is_signature, rank = card["is_sig"], card["rank"]

    has_lvl3 = any(lvl >= 3 for _, lvl in playstyles)
    frame_color, card_bg = get_card_rarity_colors(card)
    card_w, card_h = (296, 435) if not compact else (284, 388)
    card_rect = pygame.Rect(0, 0, card_w, card_h)
    card_rect.center = center_pos

    pygame.draw.rect(surface, card_bg, card_rect, border_radius=16)
    pygame.draw.rect(surface, frame_color, card_rect, width=3, border_radius=16)
    if is_signature:
        pygame.draw.rect(surface, SIG_CRIMSON, card_rect.inflate(-8, -8), width=2, border_radius=13)

    ovr_txt = FONT_CARD_OVR.render(str(ovr), True, frame_color)
    pos_txt = FONT_SM.render(pos, True, WHITE)
    rank_str = f"  RK {rank}/5" if rank > 0 else ""
    tier_label = f"★ SIG{rank_str}" if is_signature else f"{tier.upper()}{rank_str}"
    tier_txt = FONT_XS.render(tier_label, True, PURPLE if has_lvl3 else (GOLD if (is_signature or rank > 0) else frame_color))
    surface.blit(ovr_txt, (card_rect.x + 18, card_rect.y + 12))
    surface.blit(pos_txt, (card_rect.x + 20, card_rect.y + 42))
    surface.blit(tier_txt, (card_rect.right - tier_txt.get_width() - 16, card_rect.y + 18))

    art_w = 15 * pixel_size
    art_box = pygame.Rect(0, 0, art_w + 10, art_w + 10)
    art_box.center = (card_rect.centerx, card_rect.y + (150 if not compact else 136))
    pygame.draw.rect(surface, (14, 18, 26), art_box, border_radius=8)
    pygame.draw.rect(surface, frame_color, art_box, width=2, border_radius=8)
    draw_pixel_portrait(surface, (art_box.x + 5, art_box.y + 5), pixel_size, tpl, kit_c, acc_c, hair, skin)
    if is_signature:
        draw_autograph(surface, art_box, name)

    name_y = card_rect.y + (248 if not compact else 226)
    club_y = name_y + 23
    name_txt = FONT_LG.render(name.upper(), True, WHITE)
    club_txt = FONT_XS.render(f"{club}  •  {country}", True, frame_color)
    surface.blit(name_txt, name_txt.get_rect(center=(card_rect.centerx, name_y)))
    surface.blit(club_txt, club_txt.get_rect(center=(card_rect.centerx, club_y)))

    if playstyles:
        if len(playstyles) >= 2:
            for idx, (ps_name, ps_lvl) in enumerate(playstyles[:2]):
                draw_playstyle_pill(surface, (card_rect.centerx, club_y + 26 + idx * 32), card_w - 36, 27, ps_name, ps_lvl)
        else:
            ps_name, ps_lvl = playstyles[0]
            draw_playstyle_pill(surface, (card_rect.centerx, club_y + 36), card_w - 42, 32, ps_name, ps_lvl)

    return card_rect


def draw_division_progress_bar(surface, rect, mode_title, rp, accent_color):
    cur_div, nxt_div, ratio, in_div_pts, span_pts, _ = get_division_progress(rp)
    box = pygame.Rect(rect)
    pygame.draw.rect(surface, (18, 24, 38), box, border_radius=8)
    pygame.draw.rect(surface, BORDER, box, width=1, border_radius=8)

    lbl_l = FONT_XS.render(f"{mode_title}: {cur_div} ({rp} PTS)", True, WHITE)
    lbl_r = FONT_XS.render(f"Next: {nxt_div} ({in_div_pts}/{span_pts} pts)", True, accent_color)
    surface.blit(lbl_l, (box.x + 8, box.y + 4))
    surface.blit(lbl_r, (box.right - lbl_r.get_width() - 8, box.y + 4))

    bar_bg = pygame.Rect(box.x + 8, box.y + 20, box.width - 16, 10)
    pygame.draw.rect(surface, (12, 16, 24), bar_bg, border_radius=5)
    fill_w = max(4 if ratio > 0 else 0, int(bar_bg.width * ratio))
    if fill_w > 0:
        pygame.draw.rect(surface, accent_color, pygame.Rect(bar_bg.x, bar_bg.y, fill_w, bar_bg.height), border_radius=5)
    pygame.draw.rect(surface, BORDER, bar_bg, width=1, border_radius=5)


def roll_ovr_with_pity(pity_counter):
    next_pity = pity_counter + 1
    if next_pity >= POOL_A_PITY_LIMIT:
        ovr = random.choices([122, 123, 124], weights=[1.10, 0.65, 0.25], k=1)[0]
        return ovr, 0
    ovr = random.choices([x[0] for x in OVR_ODDS], weights=[x[1] for x in OVR_ODDS], k=1)[0]
    return ovr, (0 if ovr >= 122 else next_pity)


def roll_single_pack(next_uid_fn, draft_mode, selected_club, pity_counter):
    if random.random() < DRAFT_SIGNATURE_CHANCE:
        return build_signature_card(next_uid_fn(), random.choice(SIGNATURE_LEGENDS)), 0

    ovr, next_pity = roll_ovr_with_pity(pity_counter)

    if draft_mode == "club":
        cdata = CLUB_DATA[selected_club]
        kit_c, acc_c = cdata["kit"], cdata["accent"]
        if ovr in cdata["top_cards"]:
            name, tier, country, pos, tpl, hair, skin, pre_ps_list = cdata["top_cards"][ovr]
            return make_card(next_uid_fn(), ovr, selected_club, name, tier, country, pos, tpl, hair, skin, kit_c, acc_c, pre_ps_list, ovr >= 122, False, 0), next_pity
        if ovr in cdata["tiered_cards"]:
            name, tier, country, pos, tpl, hair, skin, pre_ps_list = random.choice(cdata["tiered_cards"][ovr])
            return make_card(next_uid_fn(), ovr, selected_club, name, tier, country, pos, tpl, hair, skin, kit_c, acc_c, pre_ps_list if ovr >= 120 else [], False, False, 0), next_pity

    special_pools = {
        "world_cup": (WORLD_CUP_2026_POOL, "WC 2026 Star"),
        "comeback": (COMEBACK_MOMENTS_POOL, "Comeback Hero"),
        "ucl_2026": (UCL_2026_POOL, "UCL 2026 Star"),
    }
    if draft_mode in special_pools and ovr >= 119:
        pool, tier_lbl = special_pools[draft_mode]
        candidates = [p for p in pool if p[0] == ovr]
        if candidates:
            _, name, club, country, pos, tpl, hair, skin, kit_c, acc_c, ps_list = random.choice(candidates)
            return make_card(next_uid_fn(), ovr, club, name, tier_lbl, country, pos, tpl, hair, skin, kit_c, acc_c, ps_list if ovr >= 120 else [], ovr >= 122, False, 0), next_pity

    name, club, country, pos, tpl, hair, skin, kit_c, acc_c = random.choice(COMMON_POOL)
    return make_card(next_uid_fn(), ovr, club, name, "Base", country, pos, tpl, hair, skin, kit_c, acc_c, [], False, False, 0), next_pity


def create_box_state():
    slots = [
        {"type": "signature", "label": "SIGNATURE ?", "claimed": False, "weight": 2.0},
        {"type": "rank_token", "amount": 2, "label": "+2 Rank Tokens", "claimed": False, "weight": 18.0},
        {"type": "drafts", "amount": 1, "label": "+1 Draft", "claimed": False, "weight": 22.0},
        {"type": "drafts", "amount": 2, "label": "+2 Drafts", "claimed": False, "weight": 20.0},
        {"type": "drafts", "amount": 3, "label": "+3 Drafts", "claimed": False, "weight": 15.0},
        {"type": "drafts", "amount": 5, "label": "+5 Drafts", "claimed": False, "weight": 12.0},
        {"type": "drafts", "amount": 8, "label": "+8 Drafts", "claimed": False, "weight": 7.0},
        {"type": "drafts", "amount": 10, "label": "+10 Drafts", "claimed": False, "weight": 6.0},
    ]
    return {"draws_done": 0, "won_signature": False, "slots": slots}


def main():
    saved = load_game_state()
    drafts = int(saved.get("drafts", 60)) if saved else 60
    fc_points = int(saved.get("fc_points", 500)) if saved else 500
    shards = int(saved.get("shards", 0)) if saved else 0
    rank_tokens = int(saved.get("rank_tokens", 2)) if saved else 2
    pity_counter = int(saved.get("pity_counter", 0)) if saved else 0

    legacy_rp = int(saved.get("rank_points", 0)) if saved else 0
    vs_ai_rp = int(saved.get("vs_ai_rp", legacy_rp)) if saved else 0
    h2h_rp = int(saved.get("h2h_rp", legacy_rp)) if saved else 0

    collection = saved.get("collection", []) if saved else []
    for c in collection:
        c["playstyles"] = sanitize_playstyles(c.get("base_ovr", 114), c.get("is_sig", False), c.get("playstyles", []))

    max_uid = max([c.get("uid", 0) for c in collection] + [0])
    uid_counter = max_uid + 1

    def next_uid():
        nonlocal uid_counter
        val = uid_counter
        uid_counter += 1
        return val

    draft_mode = saved.get("draft_mode", "club") if saved else "club"
    clubs = list(CLUB_DATA.keys())
    selected_club = saved.get("selected_club", clubs[0]) if saved else clubs[0]
    if selected_club not in CLUB_DATA:
        selected_club = clubs[0]

    recent_feed = [
        f"Loaded save ({len(collection)} cards, {fc_points} FC, {shards} Shards)!" if saved else "Football Pack Simulator ready. Use Bank Transfer (HK$30 = 300 FC) when needed."
    ]
    view_mode = "start"

    col_session = "pool_a"
    col_page = 0
    shop_page = 0

    selected_formation = saved.get("selected_formation", FORMATION_NAMES[0]) if saved else FORMATION_NAMES[0]
    if selected_formation not in FORMATIONS:
        selected_formation = FORMATION_NAMES[0]
    selected_slot_idx = 0
    raw_lineup = saved.get("lineup_map", {}) if saved else {}
    lineup_map = {int(k): int(v) for k, v in raw_lineup.items()}
    squad_list_page = 0
    squad_msg = "Position Tax active: CB->RB is -1; GK->ST is -60. Need 11 players for ranked match."

    selected_sig_idx = 0
    if saved and isinstance(saved.get("sig_boxes"), dict):
        sig_boxes = {int(k): v for k, v in saved["sig_boxes"].items()}
        for idx in range(len(SIGNATURE_LEGENDS)):
            if idx not in sig_boxes:
                sig_boxes[idx] = create_box_state()
    else:
        sig_boxes = {idx: create_box_state() for idx in range(len(SIGNATURE_LEGENDS))}
    sig_status_msg = "Signature stays '?' until won. Includes Signature Lev Yashin (GK) with Purple Lvl 3!"

    save_status_msg = "Auto-loaded save." if saved else "Click Save / Code to get a save code & save file."
    show_save_modal = False
    save_code_input = ""
    save_code_active = False

    def collect_save_dict():
        return {
            "drafts": drafts, "fc_points": fc_points, "shards": shards,
            "rank_tokens": rank_tokens, "pity_counter": pity_counter,
            "rank_points": vs_ai_rp, "vs_ai_rp": vs_ai_rp, "h2h_rp": h2h_rp,
            "draft_mode": draft_mode, "selected_club": selected_club,
            "selected_formation": selected_formation,
            "lineup_map": {str(k): v for k, v in lineup_map.items()},
            "collection": collection,
            "sig_boxes": {str(k): v for k, v in sig_boxes.items()},
        }

    def apply_loaded_state(data, source_label):
        nonlocal drafts, fc_points, shards, rank_tokens, pity_counter
        nonlocal vs_ai_rp, h2h_rp, collection, uid_counter
        nonlocal draft_mode, selected_club, selected_formation, lineup_map, sig_boxes
        nonlocal save_status_msg, recent_feed

        drafts = int(data.get("drafts", 60))
        fc_points = int(data.get("fc_points", 500))
        shards = int(data.get("shards", 0))
        rank_tokens = int(data.get("rank_tokens", 2))
        pity_counter = int(data.get("pity_counter", 0))

        leg_rp = int(data.get("rank_points", 0))
        vs_ai_rp = int(data.get("vs_ai_rp", leg_rp))
        h2h_rp = int(data.get("h2h_rp", leg_rp))

        loaded_col = data.get("collection", [])
        for c in loaded_col:
            c["playstyles"] = sanitize_playstyles(c.get("base_ovr", 114), c.get("is_sig", False), c.get("playstyles", []))
        collection = loaded_col
        uid_counter = max([c.get("uid", 0) for c in collection] + [0]) + 1

        d_mode = data.get("draft_mode", "club")
        draft_mode = d_mode if d_mode in ("club", "world_cup", "comeback", "ucl_2026") else "club"
        s_club = data.get("selected_club", clubs[0])
        selected_club = s_club if s_club in CLUB_DATA else clubs[0]

        s_form = data.get("selected_formation", FORMATION_NAMES[0])
        selected_formation = s_form if s_form in FORMATIONS else FORMATION_NAMES[0]
        raw_l = data.get("lineup_map", {})
        lineup_map = {int(k): int(v) for k, v in raw_l.items() if int(k) < len(FORMATIONS[selected_formation])}

        if isinstance(data.get("sig_boxes"), dict):
            sb = {int(k): v for k, v in data["sig_boxes"].items()}
            for idx in range(len(SIGNATURE_LEGENDS)):
                if idx not in sb:
                    sb[idx] = create_box_state()
            sig_boxes = sb
        else:
            sig_boxes = {idx: create_box_state() for idx in range(len(SIGNATURE_LEGENDS))}

        save_status_msg = f"Restored from {source_label} ({len(collection)} cards, {fc_points} FC, {shards} Shards)."
        recent_feed.insert(0, f"[LOAD] {save_status_msg}")

    latest_save_code = encode_save_code(collect_save_dict())

    room_ctrl = PublicRoomController()
    ranked_screen_mode = "slide"
    ranked_mode = "vs_ai"
    slide_pos_x = 0.0
    room_code_input = ""
    room_ip_input = "127.0.0.1"
    room_edit_field = None
    public_room_list = []
    room_status_msg = "Slide to VS AI or Head to Head, then click inside to start."

    match_phase = "idle"
    match_mode_active = "vs_ai"
    match_elapsed = 0.0
    ht_elapsed = 0.0
    match_home = None
    match_away = None
    match_events = []
    announced_goals = []
    active_shot = None
    scorer_popup = None
    home_score = 0
    away_score = 0
    rank_delta_applied = False
    last_rank_delta = 0

    def get_local_xi_count():
        col_by_id = {c["uid"]: c for c in collection}
        return sum(1 for s_idx in range(len(FORMATIONS[selected_formation])) if lineup_map.get(s_idx) in col_by_id)

    def build_local_team(cur_ovr):
        col_by_id = {c["uid"]: c for c in collection}
        slots = FORMATIONS[selected_formation]
        players = []
        for s_idx, (s_lbl, _, (xn, yn)) in enumerate(slots):
            c_obj = col_by_id.get(lineup_map.get(s_idx))
            if not c_obj:
                return None
            adj, _ = post_tax_ovr(c_obj, s_lbl)
            players.append({
                "name": c_obj["name"], "pos": s_lbl, "xn": xn, "yn": yn, "ovr": adj,
                "playstyles": c_obj["playstyles"], "tpl": c_obj["tpl"],
                "hair": c_obj["hair"], "skin": c_obj["skin"],
                "kit_c": c_obj["kit_c"], "acc_c": c_obj["acc_c"],
            })
        if len(players) != 11:
            return None
        return {
            "team_name": "Your XI", "formation": selected_formation,
            "squad_ovr": cur_ovr, "players": players,
        }

    def begin_match(h_t, a_t, seed_val, mode_kind):
        nonlocal match_phase, match_mode_active, match_elapsed, ht_elapsed, match_home, match_away
        nonlocal match_events, announced_goals, active_shot, scorer_popup, home_score, away_score
        nonlocal rank_delta_applied, last_rank_delta
        match_home = h_t
        match_away = a_t
        match_mode_active = mode_kind
        match_events = sim_playstyle_match(h_t, a_t, seed=seed_val)
        announced_goals = []
        active_shot = None
        scorer_popup = None
        home_score = 0
        away_score = 0
        match_elapsed = 0.0
        ht_elapsed = 0.0
        rank_delta_applied = False
        last_rank_delta = 0
        match_phase = "h1"

    reveal_queue = []
    active_reveal = None
    reveal_start_ms = 0

    btn_start_sim = Button((340, 408, 360, 58), "Enter Football Pack Simulator", bg=(30, 86, 56), border=GREEN, font=FONT_LG)
    btn_start_draft = Button((220, 484, 190, 44), "Open Drafts", bg=PANEL_BG, border=CYAN, font=FONT_SM)
    btn_start_squad = Button((425, 484, 190, 44), "Build 11-Man Squad", bg=PANEL_BG, border=GOLD, font=FONT_SM)
    btn_start_rank = Button((630, 484, 190, 44), "Division Rivals", bg=PANEL_BG, border=PURPLE, font=FONT_SM)

    btn_tab_draft = Button((20, 18, 92, 38), "Draft", font=FONT_SM)
    btn_tab_sig = Button((118, 18, 114, 38), "Signature ★", bg=(56, 22, 34), border=SIG_CRIMSON, font=FONT_SM)
    btn_tab_col = Button((238, 18, 106, 38), "Collection", font=FONT_SM)
    btn_tab_shop = Button((350, 18, 108, 38), "Shard Shop", bg=(24, 52, 74), border=CYAN, font=FONT_SM)
    btn_tab_squad = Button((464, 18, 86, 38), "Squad", bg=(26, 62, 42), border=GREEN, font=FONT_SM)
    btn_tab_rank = Button((556, 18, 126, 38), "Ranked Room", bg=(54, 34, 76), border=PURPLE, font=FONT_SM)
    btn_save = Button((688, 18, 82, 38), "Save / Code", bg=(28, 68, 52), border=GREEN, font=FONT_XS)

    modal_rect = pygame.Rect(150, 150, 740, 420)
    btn_modal_copy = Button((180, 325, 165, 38), "Copy Save Code", bg=(28, 68, 52), border=GREEN, font=FONT_XS)
    btn_modal_paste = Button((355, 325, 165, 38), "Paste Clipboard", bg=(26, 58, 86), border=CYAN, font=FONT_XS)
    btn_modal_load_code = Button((530, 325, 165, 38), "Load Save Code", bg=(72, 42, 18), border=GOLD, font=FONT_XS)
    btn_modal_close = Button((705, 325, 155, 38), "Close", bg=(60, 26, 30), border=RED, font=FONT_XS)
    rect_modal_input = pygame.Rect(180, 262, 680, 44)

    btn_mode_club = Button((40, 74, 155, 34), "Club Draft", font=FONT_XS)
    btn_mode_wc = Button((203, 74, 215, 34), "World Cup 2026", bg=(22, 52, 76), border=CYAN, font=FONT_XS)
    btn_mode_cb = Button((426, 74, 215, 34), "Comeback Moments", bg=(64, 34, 24), border=GOLD, font=FONT_XS)
    btn_mode_ucl = Button((649, 74, 215, 34), "Champions League 26", bg=(34, 28, 72), border=PURPLE, font=FONT_XS)

    club_buttons = [(club, Button((40 + (idx % 4) * 242, 152 + (idx // 4) * 62, 226, 52), club)) for idx, club in enumerate(clubs)]

    btn_open_1 = Button((40, 350, 175, 52), "Open 1 Draft", bg=(30, 82, 54), border=GREEN, font=FONT_SM)
    btn_open_10 = Button((225, 350, 185, 52), "Open 10 Drafts", bg=(30, 82, 54), border=GREEN, font=FONT_SM)
    btn_bank_transfer = Button((420, 350, 195, 52), "Bank: HK$30 -> +300 FC", bg=(24, 54, 84), border=GOLD, font=FONT_XS)
    btn_buy_drafts = Button((625, 350, 180, 52), "300 FC -> +10 Drafts", bg=(26, 58, 86), border=CYAN, font=FONT_SM)
    btn_buy_token = Button((815, 350, 185, 52), f"{RANK_UP_FC_COST} FC -> +1 RankTok", bg=(64, 36, 78), border=PURPLE, font=FONT_XS)
    btn_skip_all = Button((820, 650, 180, 40), "Skip Queue", bg=(60, 26, 30), border=RED)

    sig_select_buttons = [(idx, Button((32 + idx * 123, 82, 117, 42), sig[0].split()[-1], font=FONT_XS)) for idx, sig in enumerate(SIGNATURE_LEGENDS)]
    btn_sig_draw = Button((400, 565, 290, 54), "Draw Box (100 FC)", bg=(72, 24, 38), border=GOLD)
    btn_sig_reset = Button((710, 565, 145, 54), "Reset Box", bg=PANEL_BG, border=BORDER)
    btn_sig_bank = Button((865, 565, 135, 54), "HK$30->300FC", bg=(24, 54, 84), border=GOLD, font=FONT_XS)

    btn_col_pool_a = Button((36, 76, 165, 38), "1: Pool A", font=FONT_XS)
    btn_col_119 = Button((209, 76, 165, 38), "2: 119+ OVR", font=FONT_XS)
    btn_col_low = Button((382, 76, 175, 38), "3: 114-118 Base", font=FONT_XS)
    btn_col_buy_tok = Button((566, 76, 185, 38), f"Buy RankTok ({RANK_UP_FC_COST} FC)", bg=(64, 36, 78), border=PURPLE, font=FONT_XS)
    btn_col_prev = Button((715, 658, 130, 36), "<- Prev", font=FONT_SM)
    btn_col_next = Button((860, 658, 130, 36), "Next ->", font=FONT_SM)

    btn_shop_prev = Button((715, 658, 130, 36), "<- Prev", font=FONT_SM)
    btn_shop_next = Button((860, 658, 130, 36), "Next ->", font=FONT_SM)

    formation_buttons = [(fname, Button((40 + idx * 134, 76, 126, 36), fname, font=FONT_XS)) for idx, fname in enumerate(FORMATION_NAMES)]
    btn_squad_prev = Button((605, 610, 88, 30), "<- Prev", font=FONT_XS)
    btn_squad_next = Button((700, 610, 88, 30), "Next ->", font=FONT_XS)
    btn_squad_clear_slot = Button((735, 658, 125, 36), "Clear Slot", bg=(60, 26, 30), border=RED, font=FONT_XS)
    btn_squad_auto = Button((870, 658, 125, 36), "Auto-Fill 11", bg=(28, 66, 46), border=GREEN, font=FONT_XS)

    slide_card_ai = pygame.Rect(60, 152, 440, 440)
    slide_card_h2h = pygame.Rect(540, 152, 440, 440)
    btn_slide_left = Button((60, 612, 140, 36), "<- Slide VS AI", bg=PANEL_BG, border=CYAN, font=FONT_XS)
    btn_slide_right = Button((840, 612, 140, 36), "Slide H2H ->", bg=PANEL_BG, border=PURPLE, font=FONT_XS)
    btn_enter_vs_ai = Button((150, 524, 260, 46), "Enter VS AI", bg=(24, 62, 86), border=CYAN, font=FONT_MD)
    btn_enter_h2h = Button((630, 524, 260, 46), "Enter Head to Head", bg=(62, 34, 84), border=PURPLE, font=FONT_MD)

    btn_rank_back_hub = Button((40, 72, 130, 32), "<- Modes", bg=PANEL_BG, border=GOLD, font=FONT_XS)
    btn_start_a_match = Button((178, 72, 165, 32), "Start a Match", bg=(30, 82, 54), border=GREEN, font=FONT_XS)
    btn_create_pub = Button((351, 72, 142, 32), "Host H2H Room", bg=(24, 58, 86), border=CYAN, font=FONT_XS)
    btn_leave_pub = Button((501, 72, 112, 32), "Leave Room", bg=(60, 26, 30), border=RED, font=FONT_XS)
    btn_pair_match = Button((621, 72, 138, 32), "配對 Match", bg=(72, 42, 18), border=GOLD, font=FONT_XS)
    btn_clear_match = Button((767, 72, 112, 32), "Clear Pitch", bg=PANEL_BG, border=BORDER, font=FONT_XS)
    btn_kickoff = Button((887, 72, 113, 32), "Play 18s", bg=(30, 82, 54), border=GREEN, font=FONT_XS)

    rect_pub_code = pygame.Rect(40, 110, 155, 30)
    rect_pub_ip = pygame.Rect(202, 110, 175, 30)
    btn_join_code = Button((384, 110, 145, 30), "Join Code", bg=(26, 58, 86), border=CYAN, font=FONT_XS)

    running = True
    while running:
        now = pygame.time.get_ticks()
        dt = CLOCK.get_time() / 1000.0
        mouse_pos = pygame.mouse.get_pos()
        events = pygame.event.get()

        target_slide = 0.0 if ranked_mode == "vs_ai" else -120.0
        slide_pos_x += (target_slide - slide_pos_x) * min(1.0, dt * 10.0)

        inc_m = room_ctrl.poll_incoming_match()
        if inc_m and isinstance(inc_m, dict) and inc_m.get("home") and inc_m.get("away"):
            if len(inc_m["home"].get("players", [])) == 11 and len(inc_m["away"].get("players", [])) == 11:
                ranked_screen_mode = "mode_view"
                ranked_mode = "h2h"
                begin_match(inc_m["home"], inc_m["away"], int(inc_m.get("seed", 1)), "h2h")

        if scorer_popup is not None:
            scorer_popup["timer"] += dt
            if scorer_popup["timer"] >= 1.5:
                scorer_popup = None
        else:
            if match_phase == "h1":
                match_elapsed = min(9.0, match_elapsed + dt)
                g_min = max(1, min(45, int(match_elapsed * 5.0)))
                for ev in match_events:
                    if ev not in announced_goals and ev["minute"] <= g_min and active_shot is None:
                        announced_goals.append(ev)
                        active_shot = {
                            "ev": ev,
                            "start_x": 0.50,
                            "start_y": 0.50,
                            "target_x": ev.get("shot_target_x", 0.50),
                            "target_y": 0.04 if ev["side"] == "home" else 0.96,
                            "progress": 0.0,
                        }
                        break
                if match_elapsed >= 9.0 and active_shot is None:
                    match_phase = "ht"
                    ht_elapsed = 0.0
            elif match_phase == "ht":
                ht_elapsed += dt
                if ht_elapsed >= 3.0:
                    match_phase = "h2"
            elif match_phase == "h2":
                match_elapsed = min(18.0, match_elapsed + dt)
                g_min = max(46, min(90, int(match_elapsed * 5.0)))
                for ev in match_events:
                    if ev not in announced_goals and ev["minute"] <= g_min and active_shot is None:
                        announced_goals.append(ev)
                        active_shot = {
                            "ev": ev,
                            "start_x": 0.50,
                            "start_y": 0.50,
                            "target_x": ev.get("shot_target_x", 0.50),
                            "target_y": 0.04 if ev["side"] == "home" else 0.96,
                            "progress": 0.0,
                        }
                        break
                if match_elapsed >= 18.0 and active_shot is None:
                    match_phase = "ft"
                    if not rank_delta_applied:
                        rank_delta_applied = True
                        if home_score > away_score:
                            last_rank_delta = +3
                        elif home_score == away_score:
                            last_rank_delta = +1
                        else:
                            last_rank_delta = -2
                        if match_mode_active == "vs_ai":
                            vs_ai_rp = max(0, vs_ai_rp + last_rank_delta)
                        else:
                            h2h_rp = max(0, h2h_rp + last_rank_delta)

        if active_shot is not None and scorer_popup is None:
            active_shot["progress"] = min(1.0, active_shot["progress"] + dt * 1.55)
            if active_shot["progress"] >= 1.0:
                scored_ev = active_shot["ev"]
                if scored_ev["side"] == "home":
                    home_score += 1
                else:
                    away_score += 1
                scorer_popup = {"ev": scored_ev, "timer": 0.0}
                active_shot = None

        if active_reveal is None and reveal_queue:
            active_reveal = reveal_queue.pop(0)
            reveal_start_ms = now

        collection_by_id = {c["uid"]: c for c in collection}
        seen_names = set()
        for s_k in sorted(list(lineup_map.keys())):
            c_uid = lineup_map[s_k]
            c_obj = collection_by_id.get(c_uid)
            if not c_obj or c_obj["name"] in seen_names:
                del lineup_map[s_k]
            else:
                seen_names.add(c_obj["name"])

        squad_ovr = compute_squad_ovr(selected_formation, lineup_map, collection_by_id)
        local_xi_count = get_local_xi_count()
        vs_ai_div = rank_points_to_division(vs_ai_rp)
        h2h_div = rank_points_to_division(h2h_rp)
        active_div = vs_ai_div if ranked_mode == "vs_ai" else h2h_div
        active_rp = vs_ai_rp if ranked_mode == "vs_ai" else h2h_rp

        if col_session == "pool_a":
            filtered_col = [c for c in collection if c["is_sig"] or c["base_ovr"] >= 122]
        elif col_session == "119_plus":
            filtered_col = [c for c in collection if c["base_ovr"] >= 119]
        else:
            filtered_col = [c for c in collection if c["base_ovr"] < 119]
        filtered_col = sorted(filtered_col, key=lambda x: (x["is_sig"], effective_ovr(x)), reverse=True)
        col_total_pages = max(1, (len(filtered_col) + 2) // 3)
        col_page = min(col_page, col_total_pages - 1)
        visible_col_cards = filtered_col[col_page * 3 : col_page * 3 + 3]

        col_action_buttons = []
        for i, card_item in enumerate(visible_col_cards):
            s_val = SELL_SHARDS_BY_OVR.get(card_item["base_ovr"], 150)
            bx = 62 + i * 320
            cur_rk = card_item["rank"]
            req_tok = RANK_UP_TOKENS_REQ.get(cur_rk, 999)
            rk_label = f"Rank {cur_rk + 1} ({req_tok} Tok)" if cur_rk < 5 else "MAX RANK 5"
            col_action_buttons.append((
                card_item, cur_rk, req_tok, s_val,
                Button((bx, 586, 132, 34), rk_label, bg=(56, 34, 76), border=PURPLE, font=FONT_XS),
                Button((bx + 140, 586, 132, 34), f"Sell (+{s_val})", bg=(52, 34, 16), border=GOLD, font=FONT_XS),
            ))

        shop_total_pages = max(1, (len(SHARD_SHOP_CATALOG) + 2) // 3)
        shop_page = min(shop_page, shop_total_pages - 1)
        visible_shop_items = SHARD_SHOP_CATALOG[shop_page * 3 : shop_page * 3 + 3]
        shop_buy_buttons = []
        for i, item in enumerate(visible_shop_items):
            ovr_s = item[0]
            eff_ps_s = sanitize_playstyles(ovr_s, False, item[10])
            price_s = get_shop_price(ovr_s, eff_ps_s)
            shop_buy_buttons.append((item, price_s, Button((95 + i * 320, 596, 210, 36), f"Buy ({price_s} Shards)", bg=(22, 56, 78), border=CYAN, font=FONT_SM)))

        pitch_rect = pygame.Rect(40, 124, 540, 520)
        slot_rects = []
        for s_idx, (s_lbl, s_pos_list, (xn, yn)) in enumerate(FORMATIONS[selected_formation]):
            r = pygame.Rect(0, 0, 108, 62)
            r.center = (int(pitch_rect.x + xn * pitch_rect.width), int(pitch_rect.y + yn * pitch_rect.height))
            slot_rects.append((s_idx, s_lbl, s_pos_list, r))

        used_uids = set(lineup_map.values())
        used_player_names = {collection_by_id[u]["name"] for u in used_uids if u in collection_by_id}
        all_squad_cards = sorted(collection, key=lambda x: (x["is_sig"], effective_ovr(x)), reverse=True)
        squad_total_pages = max(1, (len(all_squad_cards) + 4) // 5)
        squad_list_page = min(squad_list_page, squad_total_pages - 1)
        visible_squad_cards = all_squad_cards[squad_list_page * 5 : squad_list_page * 5 + 5]

        def trigger_start_match():
            nonlocal room_status_msg
            h_t = build_local_team(squad_ovr)
            if not h_t:
                room_status_msg = f"[!] Need all 11 players in Squad ({local_xi_count}/11) to start match."
                return
            snap = room_ctrl.snapshot()
            if ranked_mode == "h2h":
                if snap["peer_connected"] and snap["peer_team"] and len(snap["peer_team"].get("players", [])) == 11:
                    a_t = snap["peer_team"]
                    s_v = random.randint(1, 999999)
                    begin_match(h_t, a_t, s_v, "h2h")
                    room_ctrl.send_match_start({"home": h_t, "away": a_t, "seed": s_v})
                    room_status_msg = "Started 11v11 Head to Head match."
                else:
                    room_status_msg = "[!] Pair with an opponent in Head to Head first (Host/Join/配對)."
            else:
                a_t = build_ai_opponent_squad(squad_ovr, vs_ai_rp, formation_name=selected_formation)
                begin_match(h_t, a_t, random.randint(1, 999999), "vs_ai")
                room_status_msg = f"Started VS AI ({vs_ai_div}) vs {a_t['squad_ovr']} OVR."

        for event in events:
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN and show_save_modal and active_reveal is None:
                if event.key == pygame.K_ESCAPE:
                    show_save_modal = False
                    save_code_active = False
                elif event.key == pygame.K_RETURN and save_code_active:
                    dec_data, dec_msg = decode_save_code(save_code_input)
                    if dec_data:
                        apply_loaded_state(dec_data, "Save Code")
                        show_save_modal = False
                        save_code_active = False
                    else:
                        save_status_msg = dec_msg
                elif event.key == pygame.K_BACKSPACE and save_code_active:
                    save_code_input = save_code_input[:-1]
                elif save_code_active and event.unicode and event.unicode.isprintable():
                    save_code_input += event.unicode

            elif event.type == pygame.KEYDOWN and view_mode == "ranked_room" and ranked_screen_mode == "mode_view" and active_reveal is None and room_edit_field is not None:
                if event.key in (pygame.K_RETURN, pygame.K_ESCAPE):
                    room_edit_field = None
                elif event.key == pygame.K_BACKSPACE:
                    if room_edit_field == "code":
                        room_code_input = room_code_input[:-1]
                    elif room_edit_field == "ip":
                        room_ip_input = room_ip_input[:-1]
                else:
                    ch = event.unicode
                    if ch and ch.isprintable():
                        if room_edit_field == "code" and len(room_code_input) < 6 and ch.isalnum():
                            room_code_input += ch.upper()
                        elif room_edit_field == "ip" and len(room_ip_input) < 22:
                            room_ip_input += ch

            elif event.type == pygame.KEYDOWN and active_reveal is not None:
                min_wait = 0 if active_reveal["base_ovr"] < 119 else 3900
                if now - reveal_start_ms >= min_wait and event.key in (pygame.K_SPACE, pygame.K_RETURN, pygame.K_ESCAPE):
                    active_reveal = None

            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                pos = event.pos

                if active_reveal is not None:
                    min_wait = 0 if active_reveal["base_ovr"] < 119 else 3900
                    if reveal_queue and btn_skip_all.clicked(pos):
                        reveal_queue.clear()
                        active_reveal = None
                    elif now - reveal_start_ms >= min_wait:
                        active_reveal = None
                    continue

                if show_save_modal:
                    if btn_modal_close.clicked(pos) or not modal_rect.collidepoint(pos):
                        show_save_modal = False
                        save_code_active = False
                    elif rect_modal_input.collidepoint(pos):
                        save_code_active = True
                    elif btn_modal_copy.clicked(pos):
                        latest_save_code = encode_save_code(collect_save_dict())
                        save_code_input = latest_save_code
                        copied_ok = copy_to_clipboard(latest_save_code)
                        save_status_msg = "Save code copied to clipboard!" if copied_ok else "Save code generated in box."
                    elif btn_modal_paste.clicked(pos):
                        pasted = read_from_clipboard()
                        if pasted:
                            save_code_input = pasted
                            save_status_msg = "Pasted text from clipboard into save code box."
                        else:
                            save_status_msg = "[!] Clipboard empty; click the box and type/paste code."
                    elif btn_modal_load_code.clicked(pos):
                        dec_data, dec_msg = decode_save_code(save_code_input)
                        if dec_data:
                            apply_loaded_state(dec_data, "Save Code")
                            show_save_modal = False
                            save_code_active = False
                        else:
                            save_status_msg = dec_msg
                    continue

                room_edit_field = None

                if view_mode == "start":
                    if btn_start_sim.clicked(pos) or btn_start_draft.clicked(pos):
                        view_mode = "draft"
                    elif btn_start_squad.clicked(pos):
                        view_mode = "squad"
                    elif btn_start_rank.clicked(pos):
                        view_mode = "ranked_room"
                        ranked_screen_mode = "slide"
                        public_room_list = room_ctrl.scan_public_rooms()
                    continue

                if btn_save.clicked(pos):
                    _, save_status_msg, latest_save_code = save_game_state(collect_save_dict())
                    save_code_input = latest_save_code
                    show_save_modal = True
                    save_code_active = True
                    recent_feed.insert(0, f"[SAVE] {save_status_msg}")
                    continue

                if btn_tab_draft.clicked(pos):
                    view_mode = "draft"
                    continue
                elif btn_tab_sig.clicked(pos):
                    view_mode = "signature"
                    continue
                elif btn_tab_col.clicked(pos):
                    view_mode = "collection"
                    col_page = 0
                    continue
                elif btn_tab_shop.clicked(pos):
                    view_mode = "shop"
                    shop_page = 0
                    continue
                elif btn_tab_squad.clicked(pos):
                    view_mode = "squad"
                    selected_slot_idx = 0
                    squad_list_page = 0
                    continue
                elif btn_tab_rank.clicked(pos):
                    view_mode = "ranked_room"
                    ranked_screen_mode = "slide"
                    public_room_list = room_ctrl.scan_public_rooms()
                    continue

                if view_mode == "draft":
                    if btn_mode_club.clicked(pos):
                        draft_mode = "club"
                    elif btn_mode_wc.clicked(pos):
                        draft_mode = "world_cup"
                    elif btn_mode_cb.clicked(pos):
                        draft_mode = "comeback"
                    elif btn_mode_ucl.clicked(pos):
                        draft_mode = "ucl_2026"

                    if draft_mode == "club":
                        for club_name, btn in club_buttons:
                            if btn.clicked(pos):
                                selected_club = club_name

                    if btn_bank_transfer.clicked(pos):
                        fc_points += BANK_TRANSFER_FC
                        recent_feed.insert(0, f"[BANK] Transferred HK${BANK_TRANSFER_HKD} (Bank: ∞ HKD) -> +{BANK_TRANSFER_FC} FC Points!")
                    elif btn_buy_drafts.clicked(pos):
                        if fc_points >= 300:
                            fc_points -= 300
                            drafts += 10
                            recent_feed.insert(0, "[+] Exchanged 300 FC Points for +10 Drafts!")
                        else:
                            recent_feed.insert(0, "[!] Need 300 FC Points. Click Bank Transfer (HK$30 -> +300 FC).")
                    elif btn_buy_token.clicked(pos):
                        if fc_points >= RANK_UP_FC_COST:
                            fc_points -= RANK_UP_FC_COST
                            rank_tokens += 1
                            recent_feed.insert(0, f"[+] Bought +1 Rank-Up Token for {RANK_UP_FC_COST} FC!")
                        else:
                            recent_feed.insert(0, f"[!] Need {RANK_UP_FC_COST} FC for 1 Rank-Up Token.")
                    elif btn_open_1.clicked(pos) or btn_open_10.clicked(pos):
                        count = 1 if btn_open_1.clicked(pos) else 10
                        if drafts < count:
                            recent_feed.insert(0, f"[!] Not enough drafts (need {count}). Exchange FC Points or open Shard Shop!")
                        else:
                            drafts -= count
                            for _ in range(count):
                                card_obj, pity_counter = roll_single_pack(next_uid, draft_mode, selected_club, pity_counter)
                                ovr = card_obj["base_ovr"]
                                ps_tag = ", ".join(f"{p} L{l}" for p, l in card_obj["playstyles"]) if card_obj["playstyles"] else "No PlayStyle"
                                prefix = "✍ 0.03% SIGNATURE HIT!" if card_obj["is_sig"] else ("★ POOL A!" if card_obj["is_pool_a"] else ("⚡ WALKOUT!" if ovr >= 119 else "•"))
                                recent_feed.insert(0, f"{prefix} [{ovr} {card_obj['pos']}] {card_obj['name']} ({card_obj['club']}) [{ps_tag}]")
                                collection.append(card_obj)
                                reveal_queue.append(card_obj)

                elif view_mode == "signature":
                    for idx, btn in sig_select_buttons:
                        if btn.clicked(pos):
                            selected_sig_idx = idx
                    if btn_sig_bank.clicked(pos):
                        fc_points += BANK_TRANSFER_FC
                        sig_status_msg = f"[BANK] Transferred HK${BANK_TRANSFER_HKD} -> +{BANK_TRANSFER_FC} FC Points!"
                    elif btn_sig_reset.clicked(pos):
                        sig_boxes[selected_sig_idx] = create_box_state()
                        sig_status_msg = "Reset Signature Box! Identity hidden ('?') until won."
                    elif btn_sig_draw.clicked(pos):
                        box = sig_boxes[selected_sig_idx]
                        unclaimed = [s for s in box["slots"] if not s["claimed"]]
                        if not unclaimed:
                            sig_status_msg = "[!] Box empty! Click 'Reset Box' to draw again."
                        else:
                            cost = SIGNATURE_BOX_COSTS[min(box["draws_done"], len(SIGNATURE_BOX_COSTS) - 1)]
                            if fc_points < cost:
                                sig_status_msg = f"[!] Need {cost} FC Points (you have {fc_points}). Use HK$30->300FC bank transfer."
                            else:
                                fc_points -= cost
                                box["draws_done"] += 1
                                won_slot = random.choices(unclaimed, weights=[s["weight"] for s in unclaimed], k=1)[0]
                                won_slot["claimed"] = True
                                if won_slot["type"] == "signature":
                                    box["won_signature"] = True
                                    sig_card = build_signature_card(next_uid(), SIGNATURE_LEGENDS[selected_sig_idx])
                                    collection.append(sig_card)
                                    reveal_queue.append(sig_card)
                                    sig_status_msg = f"✍ REVEALED! Won {sig_card['name']}!"
                                elif won_slot["type"] == "rank_token":
                                    rank_tokens += won_slot["amount"]
                                    sig_status_msg = f"[+] Box Reward: +{won_slot['amount']} Rank-Up Tokens!"
                                else:
                                    drafts += won_slot["amount"]
                                    sig_status_msg = f"[+] Box Reward: +{won_slot['amount']} Draft(s) added!"

                elif view_mode == "collection":
                    if btn_col_pool_a.clicked(pos):
                        col_session, col_page = "pool_a", 0
                    elif btn_col_119.clicked(pos):
                        col_session, col_page = "119_plus", 0
                    elif btn_col_low.clicked(pos):
                        col_session, col_page = "low_base", 0
                    elif btn_col_buy_tok.clicked(pos) and fc_points >= RANK_UP_FC_COST:
                        fc_points -= RANK_UP_FC_COST
                        rank_tokens += 1
                    elif btn_col_prev.clicked(pos) and col_page > 0:
                        col_page -= 1
                    elif btn_col_next.clicked(pos) and col_page < col_total_pages - 1:
                        col_page += 1
                    else:
                        for card_item, cur_rk, req_tok, s_val, btn_rk, btn_sl in col_action_buttons:
                            if btn_rk.clicked(pos) and cur_rk < 5 and rank_tokens >= req_tok:
                                rank_tokens -= req_tok
                                card_item["rank"] += 1
                                break
                            elif btn_sl.clicked(pos) and card_item in collection:
                                collection.remove(card_item)
                                shards += s_val
                                break

                elif view_mode == "shop":
                    if btn_shop_prev.clicked(pos) and shop_page > 0:
                        shop_page -= 1
                    elif btn_shop_next.clicked(pos) and shop_page < shop_total_pages - 1:
                        shop_page += 1
                    else:
                        for item, price_s, buy_btn in shop_buy_buttons:
                            if buy_btn.clicked(pos) and shards >= price_s:
                                shards -= price_s
                                ovr_s, name_s, club_s, ctry_s, pos_s, tpl_s, hr_s, sk_s, kit_s, acc_s, ps_s = item
                                bought = make_card(next_uid(), ovr_s, club_s, name_s, "Shop 119+", ctry_s, pos_s, tpl_s, hr_s, sk_s, kit_s, acc_s, ps_s, ovr_s >= 122, False, 0)
                                collection.append(bought)
                                reveal_queue.append(bought)
                                break

                elif view_mode == "squad":
                    for fname, fbtn in formation_buttons:
                        if fbtn.clicked(pos):
                            selected_formation = fname
                            selected_slot_idx = 0
                            lineup_map = {k: v for k, v in lineup_map.items() if k < len(FORMATIONS[fname])}
                            squad_msg = f"Switched to {fname}. Need 11 players ({get_local_xi_count()}/11 filled)."
                            break
                    for s_idx, _, _, s_rect in slot_rects:
                        if s_rect.collidepoint(pos):
                            selected_slot_idx = s_idx
                            break
                    if btn_squad_prev.clicked(pos) and squad_list_page > 0:
                        squad_list_page -= 1
                    elif btn_squad_next.clicked(pos) and squad_list_page < squad_total_pages - 1:
                        squad_list_page += 1
                    elif btn_squad_clear_slot.clicked(pos):
                        lineup_map.pop(selected_slot_idx, None)
                        squad_msg = f"Cleared slot ({get_local_xi_count()}/11 filled)."
                    elif btn_squad_auto.clicked(pos):
                        assigned_uids, assigned_names, new_map = set(), set(), {}
                        for idx, (s_lbl, _, _) in enumerate(FORMATIONS[selected_formation]):
                            cands = [c for c in all_squad_cards if c["uid"] not in assigned_uids and c["name"] not in assigned_names]
                            if cands:
                                cands.sort(key=lambda c: post_tax_ovr(c, s_lbl)[0], reverse=True)
                                pick = cands[0]
                                new_map[idx] = pick["uid"]
                                assigned_uids.add(pick["uid"])
                                assigned_names.add(pick["name"])
                        lineup_map = new_map
                        squad_msg = f"Filled {len(lineup_map)}/11 unique slots with best post-tax players."

                    for r_idx, c_cand in enumerate(visible_squad_cards):
                        row_rect = pygame.Rect(605, 165 + r_idx * 86, 395, 76)
                        if row_rect.collidepoint(pos):
                            cur_uid = lineup_map.get(selected_slot_idx)
                            cur_nm = collection_by_id[cur_uid]["name"] if cur_uid in collection_by_id else None
                            if c_cand["name"] in used_player_names and c_cand["name"] != cur_nm:
                                squad_msg = f"[!] {c_cand['name']} is already in your squad (no duplicates allowed)."
                            else:
                                for k_old, u_old in list(lineup_map.items()):
                                    if u_old == c_cand["uid"]:
                                        del lineup_map[k_old]
                                lineup_map[selected_slot_idx] = c_cand["uid"]
                                s_name = FORMATIONS[selected_formation][selected_slot_idx][0]
                                adj_r, tax_v = post_tax_ovr(c_cand, s_name)
                                squad_msg = f"Assigned {c_cand['name']} to {s_name} ({adj_r} OVR, -{tax_v} Tax) [{get_local_xi_count()}/11]."
                            break

                elif view_mode == "ranked_room":
                    if ranked_screen_mode == "slide":
                        if btn_slide_left.clicked(pos):
                            ranked_mode = "vs_ai"
                        elif btn_slide_right.clicked(pos):
                            ranked_mode = "h2h"
                            public_room_list = room_ctrl.scan_public_rooms()
                        elif btn_enter_vs_ai.clicked(pos) or slide_card_ai.collidepoint(pos):
                            ranked_mode = "vs_ai"
                            ranked_screen_mode = "mode_view"
                            room_status_msg = f"VS AI ({vs_ai_div}) ready. Click Start a Match or Play 18s."
                        elif btn_enter_h2h.clicked(pos) or slide_card_h2h.collidepoint(pos):
                            ranked_mode = "h2h"
                            ranked_screen_mode = "mode_view"
                            public_room_list = room_ctrl.scan_public_rooms()
                            room_status_msg = f"Head to Head ({h2h_div}) ready. Host, enter code, or 配對 Match."
                    else:
                        if rect_pub_code.collidepoint(pos):
                            room_edit_field = "code"
                        elif rect_pub_ip.collidepoint(pos):
                            room_edit_field = "ip"
                        elif btn_rank_back_hub.clicked(pos):
                            ranked_screen_mode = "slide"
                            match_phase = "idle"
                            active_shot = None
                            scorer_popup = None
                            room_status_msg = "Returned to VS AI / Head to Head slider (no loss penalty)."
                        elif btn_start_a_match.clicked(pos) or btn_kickoff.clicked(pos):
                            trigger_start_match()
                        elif btn_create_pub.clicked(pos):
                            h_t = build_local_team(squad_ovr)
                            if not h_t:
                                room_status_msg = f"[!] Need all 11 players in Squad ({local_xi_count}/11) to host."
                            else:
                                ranked_mode = "h2h"
                                room_ctrl.create_public_room(h_t)
                                room_status_msg = "H2H Room created (leaving before match start costs 0 pts)."
                        elif btn_leave_pub.clicked(pos):
                            room_ctrl.close_room()
                            if match_phase == "idle":
                                match_home = None
                                match_away = None
                                room_status_msg = "Left H2H Room safely (0 loss penalty)."
                            else:
                                room_status_msg = "Left H2H Room."
                        elif btn_join_code.clicked(pos):
                            h_t = build_local_team(squad_ovr)
                            if not h_t:
                                room_status_msg = f"[!] Need all 11 players in Squad ({local_xi_count}/11) to join."
                            else:
                                ranked_mode = "h2h"
                                room_ctrl.join_room_by_code(room_code_input, room_ip_input, h_t)
                        elif btn_pair_match.clicked(pos):
                            h_t = build_local_team(squad_ovr)
                            if not h_t:
                                room_status_msg = f"[!] Need all 11 players in Squad ({local_xi_count}/11) to match."
                            elif ranked_mode == "vs_ai":
                                a_t = build_ai_opponent_squad(squad_ovr, vs_ai_rp, formation_name=selected_formation)
                                begin_match(h_t, a_t, random.randint(1, 999999), "vs_ai")
                                room_status_msg = f"Paired VS AI ({vs_ai_div}) vs {a_t['squad_ovr']} OVR."
                            else:
                                rooms = room_ctrl.scan_public_rooms()
                                public_room_list = rooms
                                snap = room_ctrl.snapshot()
                                if snap["peer_connected"] and snap["peer_team"] and len(snap["peer_team"].get("players", [])) == 11:
                                    a_t = snap["peer_team"]
                                    s_v = random.randint(1, 999999)
                                    begin_match(h_t, a_t, s_v, "h2h")
                                    room_ctrl.send_match_start({"home": h_t, "away": a_t, "seed": s_v})
                                    room_status_msg = "Paired & started 11v11 Head to Head match."
                                elif rooms:
                                    r_pick = rooms[0]
                                    room_code_input = r_pick.get("code", "")
                                    room_ip_input = r_pick.get("ip", "127.0.0.1")
                                    room_ctrl.join_room_by_code(room_code_input, room_ip_input, h_t)
                                else:
                                    room_ctrl.create_public_room(h_t)
                                    room_status_msg = "No H2H room found; opened room waiting for opponent."
                        elif btn_clear_match.clicked(pos):
                            match_phase = "idle"
                            match_elapsed = 0.0
                            ht_elapsed = 0.0
                            match_home = None
                            match_away = None
                            active_shot = None
                            scorer_popup = None
                            home_score = 0
                            away_score = 0
                            announced_goals = []
                            room_status_msg = "Cleared match preview/pitch (no loss penalty)."

                        for idx_r, r_info in enumerate(public_room_list[:2]):
                            rc_rect = pygame.Rect(540, 110 + idx_r * 15, 460, 15)
                            if rc_rect.collidepoint(pos):
                                room_code_input = r_info.get("code", "")
                                room_ip_input = r_info.get("ip", "127.0.0.1")

        SCREEN.fill(BG_DARK)

        if view_mode == "start":
            hero_box = pygame.Rect(90, 74, 860, 560)
            pygame.draw.rect(SCREEN, PANEL_BG, hero_box, border_radius=20)
            pygame.draw.rect(SCREEN, GOLD, hero_box, width=3, border_radius=20)

            badge = FONT_SM.render("SEASON 2026 • CLUBS • WORLD CUP 26 • COMEBACKS • UCL 26", True, CYAN)
            SCREEN.blit(badge, badge.get_rect(center=(WIDTH // 2, 128)))

            t_surf = FONT_TITLE.render("FOOTBALL PACK SIMULATOR", True, WHITE)
            SCREEN.blit(t_surf, t_surf.get_rect(center=(WIDTH // 2, 174)))

            sub_surf = FONT_SUB.render("Open drafts, transfer HK$30 -> 300 FC from your ∞ HKD bank, build an 11-man XI & sim matches", True, MUTED)
            SCREEN.blit(sub_surf, sub_surf.get_rect(center=(WIDTH // 2, 212)))

            stats_cards = [
                ("COLLECTION", f"{len(collection)} Cards", GOLD),
                ("BANK & FC", f"∞ HKD • {fc_points} FC", CYAN),
                ("SHARDS & DRAFTS", f"{shards} Sh • {drafts} Dr", GREEN),
                ("RIVALS DIVS", f"AI:{vs_ai_div} | H2H:{h2h_div}", PURPLE),
            ]
            for idx_s, (s_lbl, s_val, s_col) in enumerate(stats_cards):
                c_box = pygame.Rect(130 + idx_s * 195, 256, 178, 108)
                pygame.draw.rect(SCREEN, (16, 22, 36), c_box, border_radius=12)
                pygame.draw.rect(SCREEN, s_col, c_box, width=2, border_radius=12)
                l_s = FONT_XS.render(s_lbl, True, MUTED)
                v_s = FONT_MD.render(s_val, True, s_col)
                SCREEN.blit(l_s, l_s.get_rect(center=(c_box.centerx, c_box.y + 34)))
                SCREEN.blit(v_s, v_s.get_rect(center=(c_box.centerx, c_box.y + 70)))

            btn_start_sim.draw(SCREEN, mouse_pos)
            btn_start_draft.draw(SCREEN, mouse_pos)
            btn_start_squad.draw(SCREEN, mouse_pos)
            btn_start_rank.draw(SCREEN, mouse_pos)

            foot_note = FONT_XS.render(save_status_msg, True, GREEN)
            SCREEN.blit(foot_note, foot_note.get_rect(center=(WIDTH // 2, 586)))

        else:
            btn_tab_draft.draw(SCREEN, mouse_pos, selected=(view_mode == "draft"))
            btn_tab_sig.draw(SCREEN, mouse_pos, selected=(view_mode == "signature"))
            btn_tab_col.draw(SCREEN, mouse_pos, selected=(view_mode == "collection"))
            btn_tab_shop.draw(SCREEN, mouse_pos, selected=(view_mode == "shop"))
            btn_tab_squad.draw(SCREEN, mouse_pos, selected=(view_mode == "squad"))
            btn_tab_rank.draw(SCREEN, mouse_pos, selected=(view_mode == "ranked_room"))
            btn_save.draw(SCREEN, mouse_pos)

            SCREEN.blit(
                FONT_XS.render(f"{active_div} ({active_rp}pts) | XI:{local_xi_count}/11 | OVR:{squad_ovr} | Drafts:{drafts} | FC:{fc_points} | Shards:{shards}", True, GOLD),
                (776, 30),
            )

            if view_mode == "draft":
                btn_mode_club.draw(SCREEN, mouse_pos, selected=(draft_mode == "club"))
                btn_mode_wc.draw(SCREEN, mouse_pos, selected=(draft_mode == "world_cup"))
                btn_mode_cb.draw(SCREEN, mouse_pos, selected=(draft_mode == "comeback"))
                btn_mode_ucl.draw(SCREEN, mouse_pos, selected=(draft_mode == "ucl_2026"))

                if draft_mode == "club":
                    SCREEN.blit(FONT_MD.render(f"Club Draft: {selected_club} (3x 119/120/121 each)  |  Pity: {pity_counter}/{POOL_A_PITY_LIMIT}", True, CYAN), (40, 118))
                    for club_name, btn in club_buttons:
                        btn.draw(SCREEN, mouse_pos, selected=(club_name == selected_club))
                        pygame.draw.circle(SCREEN, CLUB_DATA[club_name]["kit"], (btn.rect.x + 20, btn.rect.centery), 8)
                        pygame.draw.circle(SCREEN, WHITE, (btn.rect.x + 20, btn.rect.centery), 8, 1)
                else:
                    mode_banner_map = {
                        "world_cup": ("WORLD CUP 2026 DRAFT: 3x 119, 3x 120, 3x 121 + Mbappé, Messi, Rodri, Yamal & Vozinha", CYAN, (18, 34, 52)),
                        "comeback": ("COMEBACK MOMENTS DRAFT: 3x 119, 3x 120, 3x 121 + Neymar 6-1, Lucas Moura & Origi", GOLD, (46, 32, 18)),
                        "ucl_2026": ("CHAMPIONS LEAGUE 2026 DRAFT: 3x 119, 3x 120, 3x 121 + Kvaratskhelia, Mbappé & Vitinha", PURPLE, (32, 24, 56)),
                    }
                    b_txt, b_col, b_bg = mode_banner_map[draft_mode]
                    info_panel = pygame.Rect(40, 122, 960, 198)
                    pygame.draw.rect(SCREEN, b_bg, info_panel, border_radius=12)
                    pygame.draw.rect(SCREEN, b_col, info_panel, width=2, border_radius=12)
                    SCREEN.blit(FONT_MD.render(b_txt, True, b_col), (60, 140))
                    SCREEN.blit(FONT_SM.render(f"Pool A Pity: {pity_counter}/{POOL_A_PITY_LIMIT}  •  114-118 Base has wonderkids & forgotten stars (incl. Evanilson).", True, WHITE), (60, 174))
                    pool_preview = WORLD_CUP_2026_POOL if draft_mode == "world_cup" else (COMEBACK_MOMENTS_POOL if draft_mode == "comeback" else UCL_2026_POOL)
                    SCREEN.blit(FONT_XS.render("Pool Stars: " + ", ".join(f"{p[1]} ({p[0]})" for p in pool_preview[:8]), True, MUTED), (60, 212))

                btn_open_1.draw(SCREEN, mouse_pos)
                btn_open_10.draw(SCREEN, mouse_pos)
                btn_bank_transfer.draw(SCREEN, mouse_pos)
                btn_buy_drafts.draw(SCREEN, mouse_pos)
                btn_buy_token.draw(SCREEN, mouse_pos, disabled=(fc_points < RANK_UP_FC_COST))

                feed_box = pygame.Rect(40, 422, 960, 260)
                pygame.draw.rect(SCREEN, PANEL_BG, feed_box, border_radius=12)
                pygame.draw.rect(SCREEN, BORDER, feed_box, width=2, border_radius=12)
                SCREEN.blit(FONT_MD.render(f"PACK LOG & BANK (BALANCE: ∞ HKD | RATE: HK${BANK_TRANSFER_HKD} = +{BANK_TRANSFER_FC} FC)", True, MUTED), (60, 434))
                for idx, line in enumerate(recent_feed[:8]):
                    color = SIG_CRIMSON if line.startswith("✍") else (GOLD if line.startswith(("★", "[BANK]")) else (CYAN if line.startswith("⚡") else (GREEN if line.startswith(("[SAVE]", "[LOAD]", "[+]")) else (RED if line.startswith("[!]") else WHITE))))
                    SCREEN.blit(FONT_XS.render(line, True, color), (60, 466 + idx * 25))

            elif view_mode == "signature":
                for idx, btn in sig_select_buttons:
                    btn.draw(SCREEN, mouse_pos, selected=(idx == selected_sig_idx))
                sig_entry = SIGNATURE_LEGENDS[selected_sig_idx]
                box = sig_boxes[selected_sig_idx]
                if box["won_signature"]:
                    draw_player_card(SCREEN, (200, 365), build_signature_card(0, sig_entry), pixel_size=10, compact=True)
                else:
                    draw_mystery_signature_card(SCREEN, (200, 365), pixel_size=10)

                box_panel = pygame.Rect(380, 145, 620, 395)
                pygame.draw.rect(SCREEN, PANEL_BG, box_panel, border_radius=14)
                pygame.draw.rect(SCREEN, SIG_CRIMSON, box_panel, width=2, border_radius=14)
                SCREEN.blit(FONT_LG.render("SIGNATURE BOX (CARD HIDDEN UNTIL WON)", True, GOLD), (400, 160))
                SCREEN.blit(FONT_XS.render("No repeat slots. Includes Yashin (GK), Ronaldinho, Henry, Messi & Neymar with Purple Lvl 3!", True, MUTED), (400, 188))

                for s_idx, slot in enumerate(box["slots"]):
                    srect = pygame.Rect(400 + (s_idx % 4) * 147, 222 + (s_idx // 4) * 142, 135, 124)
                    is_grand = slot["type"] == "signature"
                    s_bg = (18, 20, 28) if slot["claimed"] else ((58, 22, 34) if is_grand else (30, 38, 58))
                    s_bdr = (48, 54, 70) if slot["claimed"] else (GOLD if is_grand else CYAN)
                    pygame.draw.rect(SCREEN, s_bg, srect, border_radius=10)
                    pygame.draw.rect(SCREEN, s_bdr, srect, width=2, border_radius=10)
                    if is_grand:
                        l1 = FONT_SM.render("★ SIGNATURE ?", True, MUTED if slot["claimed"] else GOLD)
                        l2 = FONT_XS.render("HIDDEN CARD", True, MUTED if slot["claimed"] else GOLD)
                        SCREEN.blit(l1, l1.get_rect(center=(srect.centerx, srect.y + 42)))
                        SCREEN.blit(l2, l2.get_rect(center=(srect.centerx, srect.y + 66)))
                    else:
                        l1 = FONT_SM.render(slot["label"], True, MUTED if slot["claimed"] else WHITE)
                        SCREEN.blit(l1, l1.get_rect(center=(srect.centerx, srect.y + 52)))
                    st_surf = FONT_XS.render("CLAIMED" if slot["claimed"] else "AVAILABLE", True, RED if slot["claimed"] else GREEN)
                    SCREEN.blit(st_surf, st_surf.get_rect(center=(srect.centerx, srect.bottom - 20)))

                unclaimed_count = sum(1 for s in box["slots"] if not s["claimed"])
                if unclaimed_count > 0:
                    next_cost = SIGNATURE_BOX_COSTS[min(box["draws_done"], len(SIGNATURE_BOX_COSTS) - 1)]
                    btn_sig_draw.label = f"Draw Box ({next_cost} FC)"
                    btn_sig_draw.draw(SCREEN, mouse_pos, disabled=False)
                else:
                    btn_sig_draw.label = "Box Completed"
                    btn_sig_draw.draw(SCREEN, mouse_pos, disabled=True)

                btn_sig_reset.draw(SCREEN, mouse_pos)
                btn_sig_bank.draw(SCREEN, mouse_pos)
                st_color = GOLD if "REVEALED" in sig_status_msg else (RED if sig_status_msg.startswith("[!]") else GREEN)
                SCREEN.blit(FONT_MD.render(sig_status_msg, True, st_color), (40, 648))

            elif view_mode == "collection":
                btn_col_pool_a.draw(SCREEN, mouse_pos, selected=(col_session == "pool_a"))
                btn_col_119.draw(SCREEN, mouse_pos, selected=(col_session == "119_plus"))
                btn_col_low.draw(SCREEN, mouse_pos, selected=(col_session == "low_base"))
                btn_col_buy_tok.draw(SCREEN, mouse_pos, disabled=(fc_points < RANK_UP_FC_COST))
                session_names = {"pool_a": "Pool A (122-124+Sig)", "119_plus": "119+ OVR", "low_base": "114-118 Base (150 Shards)"}
                SCREEN.blit(FONT_XS.render(f"{session_names[col_session]} | P{col_page + 1}/{col_total_pages} | Tok:{rank_tokens}", True, GOLD), (760, 88))

                if not visible_col_cards:
                    SCREEN.blit(FONT_LG.render("No cards in this collection session yet.", True, MUTED), (40, 160))
                else:
                    for i, card_item in enumerate(visible_col_cards):
                        draw_player_card(SCREEN, (200 + i * 320, 355), card_item, pixel_size=10, compact=True)
                    for card_item, cur_rk, req_tok, s_val, btn_rk, btn_sl in col_action_buttons:
                        btn_rk.draw(SCREEN, mouse_pos, disabled=(cur_rk >= 5 or rank_tokens < req_tok))
                        btn_sl.draw(SCREEN, mouse_pos)

                btn_col_prev.draw(SCREEN, mouse_pos, disabled=(col_page == 0))
                btn_col_next.draw(SCREEN, mouse_pos, disabled=(col_page >= col_total_pages - 1))

            elif view_mode == "shop":
                SCREEN.blit(FONT_SM.render(f"SHARD SHOP (120-124 PlayStyles Only • 119 Plain • No Signature Cards)  |  Page {shop_page + 1}/{shop_total_pages}", True, CYAN), (40, 82))
                for i, item in enumerate(visible_shop_items):
                    ovr_s, name_s, club_s, ctry_s, pos_s, tpl_s, hr_s, sk_s, kit_s, acc_s, ps_s = item
                    shop_c = make_card(-1, ovr_s, club_s, name_s, "Shop 119+", ctry_s, pos_s, tpl_s, hr_s, sk_s, kit_s, acc_s, ps_s, ovr_s >= 122, False, 0)
                    draw_player_card(SCREEN, (200 + i * 320, 350), shop_c, pixel_size=10, compact=True)
                for _, price_s, buy_btn in shop_buy_buttons:
                    buy_btn.draw(SCREEN, mouse_pos, disabled=(shards < price_s))
                btn_shop_prev.draw(SCREEN, mouse_pos, disabled=(shop_page == 0))
                btn_shop_next.draw(SCREEN, mouse_pos, disabled=(shop_page >= shop_total_pages - 1))

            elif view_mode == "squad":
                for fname, fbtn in formation_buttons:
                    fbtn.draw(SCREEN, mouse_pos, selected=(fname == selected_formation))
                SCREEN.blit(FONT_SM.render(f"Formation: {selected_formation}  |  XI: {local_xi_count}/11  |  OVR: {squad_ovr}", True, GOLD), (710, 84))

                pygame.draw.rect(SCREEN, PITCH_GREEN, pitch_rect, border_radius=12)
                for st_i in range(6):
                    sy = pitch_rect.y + st_i * (pitch_rect.height // 6)
                    pygame.draw.rect(SCREEN, PITCH_STRIPE, (pitch_rect.x + 4, sy, pitch_rect.width - 8, pitch_rect.height // 12))
                pygame.draw.rect(SCREEN, PITCH_LINE, pitch_rect, width=2, border_radius=12)
                pygame.draw.line(SCREEN, PITCH_LINE, (pitch_rect.x, pitch_rect.centery), (pitch_rect.right, pitch_rect.centery), 2)
                pygame.draw.circle(SCREEN, PITCH_LINE, pitch_rect.center, 52, 2)

                for s_idx, s_lbl, _, s_rect in slot_rects:
                    is_sel = s_idx == selected_slot_idx
                    assigned_card = collection_by_id.get(lineup_map.get(s_idx))
                    if assigned_card:
                        adj_ovr, tax_amt = post_tax_ovr(assigned_card, s_lbl)
                        frame_c, bg_c = get_card_rarity_colors(assigned_card)
                        fill_c = PANEL_SELECTED if is_sel else bg_c
                        bdr_c = RED if tax_amt >= 20 else (GOLD if is_sel else frame_c)
                    else:
                        adj_ovr, tax_amt = 0, 0
                        fill_c = PANEL_SELECTED if is_sel else (20, 34, 28)
                        bdr_c = GOLD if is_sel else PITCH_LINE
                    pygame.draw.rect(SCREEN, fill_c, s_rect, border_radius=8)
                    pygame.draw.rect(SCREEN, bdr_c, s_rect, width=2, border_radius=8)
                    if assigned_card:
                        draw_mini_card_thumb(SCREEN, (s_rect.x + 5, s_rect.y + 10), assigned_card, pixel_size=2)
                        SCREEN.blit(FONT_XS.render(f"{adj_ovr} {s_lbl}", True, GOLD if is_sel else WHITE), (s_rect.x + 45, s_rect.y + 12))
                        nm_short = assigned_card["name"].split()[-1][:8]
                        tax_str = f"-{tax_amt}" if tax_amt > 0 else "0T"
                        SCREEN.blit(FONT_XS.render(f"{nm_short} {tax_str}", True, RED if tax_amt >= 20 else (GOLD if tax_amt > 0 else CYAN)), (s_rect.x + 45, s_rect.y + 32))
                    else:
                        empty_lbl = FONT_SM.render(f"+ {s_lbl}", True, WHITE)
                        SCREEN.blit(empty_lbl, empty_lbl.get_rect(center=s_rect.center))

                bench_panel = pygame.Rect(595, 124, 415, 520)
                pygame.draw.rect(SCREEN, PANEL_BG, bench_panel, border_radius=12)
                pygame.draw.rect(SCREEN, BORDER, bench_panel, width=2, border_radius=12)
                slot_title = FORMATIONS[selected_formation][selected_slot_idx][0]
                SCREEN.blit(FONT_SM.render(f"PLAYERS ({len(all_squad_cards)}) -> SLOT: {slot_title}", True, GOLD), (610, 136))

                if not visible_squad_cards:
                    SCREEN.blit(FONT_SM.render("Your collection is empty. Open drafts first!", True, MUTED), (610, 180))
                else:
                    for r_idx, c_cand in enumerate(visible_squad_cards):
                        row_rect = pygame.Rect(605, 165 + r_idx * 86, 395, 76)
                        in_slot = lineup_map.get(selected_slot_idx) == c_cand["uid"]
                        dup_blocked = (not in_slot) and (c_cand["name"] in used_player_names)
                        adj_cand_ovr, cand_tax = post_tax_ovr(c_cand, slot_title)
                        frame_c, _ = get_card_rarity_colors(c_cand)
                        r_bg = PANEL_SELECTED if in_slot else ((28, 22, 28) if dup_blocked else (PANEL_HOVER if row_rect.collidepoint(mouse_pos) else (30, 38, 56)))
                        r_bdr = GOLD if in_slot else (RED if dup_blocked else frame_c)
                        pygame.draw.rect(SCREEN, r_bg, row_rect, border_radius=8)
                        pygame.draw.rect(SCREEN, r_bdr, row_rect, width=2, border_radius=8)
                        draw_mini_card_thumb(SCREEN, (row_rect.x + 10, row_rect.y + 12), c_cand, pixel_size=3)
                        ps_txt = ", ".join(f"{p} L{l}" for p, l in c_cand["playstyles"]) if c_cand["playstyles"] else "No PlayStyle"
                        tax_badge = f" -> {adj_cand_ovr} (-{cand_tax} Tax)" if cand_tax > 0 else f" -> {adj_cand_ovr} (No Tax)"
                        SCREEN.blit(FONT_SM.render(f"[{effective_ovr(c_cand)} {c_cand['pos']}]{tax_badge} {c_cand['name']}", True, MUTED if dup_blocked else WHITE), (row_rect.x + 70, row_rect.y + 13))
                        st_tag = " [ACTIVE]" if in_slot else (" [DUP]" if dup_blocked else "")
                        SCREEN.blit(FONT_XS.render(f"{c_cand['club']} • {ps_txt}{st_tag}", True, GOLD if in_slot else (RED if dup_blocked else frame_c)), (row_rect.x + 70, row_rect.y + 42))

                    SCREEN.blit(FONT_XS.render(f"Page {squad_list_page + 1}/{squad_total_pages}", True, MUTED), (800, 617))
                    btn_squad_prev.draw(SCREEN, mouse_pos, disabled=(squad_list_page == 0))
                    btn_squad_next.draw(SCREEN, mouse_pos, disabled=(squad_list_page >= squad_total_pages - 1))

                btn_squad_clear_slot.draw(SCREEN, mouse_pos)
                btn_squad_auto.draw(SCREEN, mouse_pos)
                SCREEN.blit(FONT_XS.render(squad_msg, True, RED if squad_msg.startswith("[!]") else CYAN), (40, 656))

            elif view_mode == "ranked_room":
                if ranked_screen_mode == "slide":
                    hdr = FONT_LG.render("DIVISION RIVALS — SLIDE & SELECT MODE (10 PTS / DIV • W +3 / D +1 / L -2)", True, GOLD)
                    SCREEN.blit(hdr, (40, 74))
                    sub_h = FONT_XS.render("Path: Pro V -> Pro I -> World Class V -> World Class I -> Legendary V -> Legendary I -> FC Champion", True, MUTED)
                    SCREEN.blit(sub_h, (40, 102))

                    draw_division_progress_bar(SCREEN, (40, 114, 476, 32), "VS AI LADDER", vs_ai_rp, CYAN)
                    draw_division_progress_bar(SCREEN, (524, 114, 486, 32), "H2H LADDER", h2h_rp, PURPLE)

                    off = int(slide_pos_x)
                    ai_box = slide_card_ai.move(off, 0)
                    h2h_box = slide_card_h2h.move(off, 0)

                    pygame.draw.rect(SCREEN, PANEL_SELECTED if ranked_mode == "vs_ai" else PANEL_BG, ai_box, border_radius=16)
                    pygame.draw.rect(SCREEN, CYAN if ranked_mode == "vs_ai" else BORDER, ai_box, width=3, border_radius=16)
                    SCREEN.blit(FONT_LG.render("VS AI", True, CYAN), (ai_box.x + 24, ai_box.y + 22))
                    SCREEN.blit(FONT_MD.render(f"{vs_ai_div} ({vs_ai_rp} pts)", True, GOLD), (ai_box.x + 24, ai_box.y + 56))
                    ai_bullets = [
                        "• Higher division = stronger AI squads & PlayStyles",
                        "• Strikers push high; last touch on ball is scorer",
                        "• Finesse/Power/Trickster/Tiki-Taka shape play",
                        "• Goal pauses match 1.5s with scorer card pop-out",
                    ]
                    for idx_b, b_line in enumerate(ai_bullets):
                        SCREEN.blit(FONT_XS.render(b_line, True, WHITE), (ai_box.x + 24, ai_box.y + 108 + idx_b * 34))

                    pygame.draw.rect(SCREEN, PANEL_SELECTED if ranked_mode == "h2h" else PANEL_BG, h2h_box, border_radius=16)
                    pygame.draw.rect(SCREEN, PURPLE if ranked_mode == "h2h" else BORDER, h2h_box, width=3, border_radius=16)
                    SCREEN.blit(FONT_LG.render("HEAD TO HEAD", True, PURPLE), (h2h_box.x + 24, h2h_box.y + 22))
                    SCREEN.blit(FONT_MD.render(f"{h2h_div} ({h2h_rp} pts)", True, GOLD), (h2h_box.x + 24, h2h_box.y + 56))
                    h2h_bullets = [
                        "• Host room, join with 6-char code, or 配對 Match",
                        "• Leave before match start with 0 loss penalty",
                        "• Ball into net only • last toucher gets goal",
                        "• Scorer card pops out for 1.5s on every goal",
                    ]
                    for idx_b, b_line in enumerate(h2h_bullets):
                        SCREEN.blit(FONT_XS.render(b_line, True, WHITE), (h2h_box.x + 24, h2h_box.y + 108 + idx_b * 34))

                    btn_slide_left.draw(SCREEN, mouse_pos, selected=(ranked_mode == "vs_ai"))
                    btn_slide_right.draw(SCREEN, mouse_pos, selected=(ranked_mode == "h2h"))
                    btn_enter_vs_ai.draw(SCREEN, mouse_pos)
                    btn_enter_h2h.draw(SCREEN, mouse_pos)
                    SCREEN.blit(FONT_XS.render(room_status_msg, True, GREEN), (215, 622))

                else:
                    r_snap = room_ctrl.snapshot()
                    btn_rank_back_hub.draw(SCREEN, mouse_pos)
                    btn_start_a_match.draw(SCREEN, mouse_pos)
                    btn_create_pub.draw(SCREEN, mouse_pos, disabled=(ranked_mode != "h2h"))
                    btn_leave_pub.draw(SCREEN, mouse_pos, disabled=(r_snap["role"] == "none"))
                    btn_pair_match.draw(SCREEN, mouse_pos)
                    btn_clear_match.draw(SCREEN, mouse_pos)
                    btn_kickoff.draw(SCREEN, mouse_pos)

                    for box_r, field_k, val_s, ph_s in (
                        (rect_pub_code, "code", room_code_input, "Room Code"),
                        (rect_pub_ip, "ip", room_ip_input, "Host IP (127.0.0.1)"),
                    ):
                        act = room_edit_field == field_k
                        pygame.draw.rect(SCREEN, PANEL_SELECTED if act else PANEL_BG, box_r, border_radius=6)
                        pygame.draw.rect(SCREEN, GOLD if act else BORDER, box_r, width=2, border_radius=6)
                        SCREEN.blit(FONT_XS.render(val_s if val_s else ph_s, True, WHITE if val_s else MUTED), (box_r.x + 8, box_r.y + 8))

                    btn_join_code.draw(SCREEN, mouse_pos, disabled=(ranked_mode != "h2h"))
                    for idx_r, r_info in enumerate(public_room_list[:2]):
                        SCREEN.blit(FONT_XS.render(f"[{r_info.get('code')}] {r_info.get('team_name')} ({r_info.get('ovr')})", True, GOLD), (540, 111 + idx_r * 15))

                    draw_division_progress_bar(SCREEN, (40, 146, 476, 34), "VS AI LADDER", vs_ai_rp, CYAN)
                    draw_division_progress_bar(SCREEN, (524, 146, 486, 34), "H2H LADDER", h2h_rp, PURPLE)

                    sim_pitch = pygame.Rect(40, 186, 560, 472)
                    pygame.draw.rect(SCREEN, PITCH_GREEN, sim_pitch, border_radius=12)
                    for st_i in range(6):
                        sy = sim_pitch.y + st_i * (sim_pitch.height // 6)
                        pygame.draw.rect(SCREEN, PITCH_STRIPE, (sim_pitch.x + 4, sy, sim_pitch.width - 8, sim_pitch.height // 12))
                    pygame.draw.rect(SCREEN, PITCH_LINE, sim_pitch, width=2, border_radius=12)
                    pygame.draw.line(SCREEN, PITCH_LINE, (sim_pitch.x, sim_pitch.centery), (sim_pitch.right, sim_pitch.centery), 2)
                    pygame.draw.circle(SCREEN, PITCH_LINE, sim_pitch.center, 50, 2)

                    top_goal = pygame.Rect(sim_pitch.centerx - 48, sim_pitch.y + 4, 96, 14)
                    bot_goal = pygame.Rect(sim_pitch.centerx - 48, sim_pitch.bottom - 18, 96, 14)
                    pygame.draw.rect(SCREEN, (240, 248, 255), top_goal, width=2, border_radius=3)
                    pygame.draw.rect(SCREEN, (240, 248, 255), bot_goal, width=2, border_radius=3)

                    if match_phase == "idle" or not match_home or not match_away:
                        sb_banner = FONT_SM.render(
                            f"{'VS AI' if ranked_mode == 'vs_ai' else 'HEAD TO HEAD'}  |  {active_div} ({active_rp} pts)  |  XI: {local_xi_count}/11",
                            True, WHITE,
                        )
                        SCREEN.blit(sb_banner, sb_banner.get_rect(center=(sim_pitch.centerx, sim_pitch.y + 26)))
                        draw_pitch_ball(SCREEN, sim_pitch.center)
                        empty_lbl = FONT_XS.render("Click Start a Match to kick off — leaving before start costs 0 pts", True, MUTED)
                        SCREEN.blit(empty_lbl, empty_lbl.get_rect(center=(sim_pitch.centerx, sim_pitch.bottom - 28)))
                    else:
                        if match_phase == "h1":
                            clk_txt = f"{max(1, min(45, int(match_elapsed * 5.0)))}'  1ST HALF"
                        elif match_phase == "ht":
                            clk_txt = f"HT  {max(0.0, 3.0 - ht_elapsed):.1f}s"
                        elif match_phase == "h2":
                            clk_txt = f"{max(46, min(90, int(match_elapsed * 5.0)))}'  2ND HALF"
                        else:
                            delta_str = f" ({last_rank_delta:+d} pts)" if last_rank_delta else ""
                            clk_txt = f"FT 90'{delta_str}"

                        sb_banner = FONT_SM.render(
                            f"{match_home['team_name']} ({match_home['squad_ovr']})  {home_score} - {away_score}  ({match_away['squad_ovr']}) {match_away['team_name']}  |  {clk_txt}",
                            True, WHITE,
                        )
                        SCREEN.blit(sb_banner, sb_banner.get_rect(center=(sim_pitch.centerx, sim_pitch.y + 26)))

                        pass_cycle = match_elapsed * 1.25
                        ball_xn = 0.50 + math.sin(pass_cycle * 1.4) * 0.28
                        ball_yn = 0.50 + math.cos(pass_cycle * 1.1) * 0.24
                        move_amp = 0.0 if (match_phase in ("ht", "ft") or scorer_popup is not None) else 1.0

                        active_scorer_name = active_shot["ev"]["scorer"] if active_shot else ""

                        for p_obj in match_home["players"][:11]:
                            p_pos = p_obj.get("pos", "CM")
                            hx_base = p_obj.get("xn", 0.5)
                            hy_base = 0.52 + p_obj.get("yn", 0.5) * 0.38
                            if p_pos in ("ST", "CF", "LW", "RW"):
                                hy_base -= 0.14
                            elif p_pos in ("CAM", "LAM", "RAM"):
                                hy_base -= 0.07
                            elif p_pos in ("CB", "LCB", "RCB", "LB", "RB", "LWB", "RWB"):
                                hy_base += 0.05

                            lane_pull_x = (ball_xn - hx_base) * 0.18 * move_amp
                            attack_shift_y = ((0.45 - ball_yn) * 0.16) * move_amp
                            if p_pos == "GK":
                                lane_pull_x *= 0.20
                                attack_shift_y *= 0.10
                            sx = sim_pitch.x + max(0.09, min(0.91, hx_base + lane_pull_x)) * sim_pitch.width
                            sy = sim_pitch.y + max(0.20, min(0.92, hy_base - attack_shift_y)) * sim_pitch.height
                            draw_borderless_pitch_player(SCREEN, (sx, sy), p_obj, True, highlighted=(p_obj["name"] == active_scorer_name))

                        for p_obj in match_away["players"][:11]:
                            p_pos = p_obj.get("pos", "CM")
                            ax_base = 1.0 - p_obj.get("xn", 0.5)
                            ay_base = 0.48 - p_obj.get("yn", 0.5) * 0.38
                            if p_pos in ("ST", "CF", "LW", "RW"):
                                ay_base += 0.14
                            elif p_pos in ("CAM", "LAM", "RAM"):
                                ay_base += 0.07
                            elif p_pos in ("CB", "LCB", "RCB", "LB", "RB", "LWB", "RWB"):
                                ay_base -= 0.05

                            lane_pull_x = (ball_xn - ax_base) * 0.18 * move_amp
                            press_shift_y = ((ball_yn - 0.55) * 0.16) * move_amp
                            if p_pos == "GK":
                                lane_pull_x *= 0.20
                                press_shift_y *= 0.10
                            sx = sim_pitch.x + max(0.09, min(0.91, ax_base + lane_pull_x)) * sim_pitch.width
                            sy = sim_pitch.y + max(0.12, min(0.80, ay_base + press_shift_y)) * sim_pitch.height
                            draw_borderless_pitch_player(SCREEN, (sx, sy), p_obj, False, highlighted=(p_obj["name"] == active_scorer_name))

                        if active_shot is not None:
                            t_s = active_shot["progress"]
                            gx = sim_pitch.x + active_shot["target_x"] * sim_pitch.width
                            gy = top_goal.centery if active_shot["ev"]["side"] == "home" else bot_goal.centery
                            sx_b = sim_pitch.x + active_shot["start_x"] * sim_pitch.width
                            sy_b = sim_pitch.y + active_shot["start_y"] * sim_pitch.height
                            curve_offset = 0.0
                            if active_shot["ev"].get("shot_style") == "finesse":
                                curve_offset = math.sin(t_s * math.pi) * 24.0
                            ball_pos = (sx_b + (gx - sx_b) * t_s + curve_offset, sy_b + (gy - sy_b) * t_s)
                        elif scorer_popup is not None:
                            pop_ev = scorer_popup["ev"]
                            ball_pos = (
                                sim_pitch.x + pop_ev.get("shot_target_x", 0.5) * sim_pitch.width,
                                top_goal.centery if pop_ev["side"] == "home" else bot_goal.centery,
                            )
                        else:
                            ball_pos = (
                                sim_pitch.x + max(0.12, min(0.88, ball_xn)) * sim_pitch.width,
                                sim_pitch.y + max(0.18, min(0.84, ball_yn)) * sim_pitch.height,
                            )
                        draw_pitch_ball(SCREEN, ball_pos)

                    log_box = pygame.Rect(616, 186, 394, 472)
                    pygame.draw.rect(SCREEN, PANEL_BG, log_box, border_radius=12)
                    pygame.draw.rect(SCREEN, BORDER, log_box, width=2, border_radius=12)
                    SCREEN.blit(FONT_MD.render("LAST TOUCH & PLAYSTYLE GOALS", True, GOLD), (632, 200))
                    SCREEN.blit(FONT_XS.render("Pass -> final toucher scores • 1.5s card pop-out", True, MUTED), (632, 224))

                    if not announced_goals:
                        SCREEN.blit(FONT_SM.render("No goals yet — start a match!", True, MUTED), (632, 258))
                    else:
                        for idx_g, g_ev in enumerate(announced_goals[:12]):
                            t_lbl = match_home["team_name"] if (match_home and g_ev["side"] == "home") else (match_away["team_name"] if match_away else "Away")
                            g_col = GREEN if g_ev["side"] == "home" else CYAN
                            line_g = f"⚽ {g_ev['minute']}' {g_ev['scorer']} ({g_ev['ovr']}) [{g_ev['tag']}] — {t_lbl}"
                            SCREEN.blit(FONT_XS.render(line_g[:56], True, g_col), (632, 256 + idx_g * 30))

                    SCREEN.blit(FONT_XS.render(room_status_msg, True, RED if room_status_msg.startswith("[!]") else GREEN), (40, 670))

                    if scorer_popup is not None:
                        p_ev = scorer_popup["ev"]
                        rem_s = max(0.0, 1.5 - scorer_popup["timer"])
                        pop_dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                        pop_dim.fill((6, 9, 16, 175))
                        SCREEN.blit(pop_dim, (0, 0))

                        draw_player_card(SCREEN, (WIDTH // 2 - 170, HEIGHT // 2), p_ev["scorer_card"], pixel_size=10, compact=True)

                        info_card = pygame.Rect(WIDTH // 2 + 12, HEIGHT // 2 - 135, 340, 270)
                        pygame.draw.rect(SCREEN, PANEL_BG, info_card, border_radius=14)
                        pygame.draw.rect(SCREEN, GOLD, info_card, width=3, border_radius=14)
                        SCREEN.blit(FONT_LG.render(f"⚽ GOAL! {p_ev['minute']}'", True, GOLD), (info_card.x + 20, info_card.y + 18))
                        SCREEN.blit(FONT_MD.render(f"Scorer (Last Touch): {p_ev['scorer']}", True, WHITE), (info_card.x + 20, info_card.y + 56))
                        ps_badge = p_ev.get("playstyle_used") or "Clinical Finish"
                        SCREEN.blit(FONT_SM.render(f"PlayStyle: {ps_badge}", True, PURPLE if "LVL 3" in ps_badge else CYAN), (info_card.x + 20, info_card.y + 92))
                        SCREEN.blit(FONT_XS.render("Ball entered opponent's net — goal credited!", True, GREEN), (info_card.x + 20, info_card.y + 132))
                        SCREEN.blit(FONT_SM.render(f"Match Paused: {rem_s:.1f}s", True, GOLD), (info_card.x + 20, info_card.y + 178))

        if show_save_modal:
            dim = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            dim.fill((6, 9, 16, 185))
            SCREEN.blit(dim, (0, 0))

            pygame.draw.rect(SCREEN, PANEL_BG, modal_rect, border_radius=16)
            pygame.draw.rect(SCREEN, GOLD, modal_rect, width=3, border_radius=16)

            m_title = FONT_LG.render("SAVE CODE & RESTORE", True, GOLD)
            SCREEN.blit(m_title, (modal_rect.x + 30, modal_rect.y + 22))
            SCREEN.blit(
                FONT_XS.render("Saved to disk + generated CD1 save code. Paste any CD1 code below to restore everything.", True, MUTED),
                (modal_rect.x + 30, modal_rect.y + 54),
            )

            summary_line = FONT_SM.render(
                f"Current: {len(collection)} Cards | {fc_points} FC | {shards} Shards | {drafts} Drafts | AI:{vs_ai_div} | H2H:{h2h_div}",
                True, CYAN,
            )
            SCREEN.blit(summary_line, (modal_rect.x + 30, modal_rect.y + 84))

            SCREEN.blit(FONT_XS.render("Save Code (click box & type/paste, or use buttons):", True, WHITE), (rect_modal_input.x, rect_modal_input.y - 22))
            pygame.draw.rect(SCREEN, PANEL_SELECTED if save_code_active else (16, 22, 36), rect_modal_input, border_radius=8)
            pygame.draw.rect(SCREEN, GOLD if save_code_active else BORDER, rect_modal_input, width=2, border_radius=8)

            shown_code = save_code_input if save_code_input else latest_save_code
            clipped_code = shown_code[-88:] if len(shown_code) > 88 else shown_code
            SCREEN.blit(FONT_XS.render(clipped_code, True, WHITE), (rect_modal_input.x + 10, rect_modal_input.y + 14))

            btn_modal_copy.draw(SCREEN, mouse_pos)
            btn_modal_paste.draw(SCREEN, mouse_pos)
            btn_modal_load_code.draw(SCREEN, mouse_pos)
            btn_modal_close.draw(SCREEN, mouse_pos)

            st_c = RED if save_status_msg.startswith("[!]") else GREEN
            SCREEN.blit(FONT_SM.render(save_status_msg, True, st_c), (modal_rect.x + 30, modal_rect.y + 235))
            SCREEN.blit(FONT_XS.render("Press ENTER to load typed/pasted code, or ESC to close.", True, MUTED), (modal_rect.x + 30, modal_rect.y + 265))

        if active_reveal is not None:
            elapsed = (now - reveal_start_ms) / 1000.0
            is_high_walkout = active_reveal["base_ovr"] >= 119 or active_reveal["is_sig"]
            if not is_high_walkout:
                overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                overlay.fill((8, 12, 20, 215))
                SCREEN.blit(overlay, (0, 0))
                draw_player_card(SCREEN, (WIDTH // 2, 335), active_reveal, pixel_size=11)
                prompt = FONT_SM.render("Click anywhere or press SPACE to continue", True, SILVER)
                SCREEN.blit(prompt, prompt.get_rect(center=(WIDTH // 2, 588)))
            else:
                if elapsed < 2.2:
                    SCREEN.fill((12, 10, 22) if active_reveal["is_sig"] else (10, 18, 34))
                    pulse = int(abs(math.sin(elapsed * 7.0)) * 26)
                    for ring_i in range(4):
                        rad = 45 + ring_i * 42 + pulse
                        pygame.draw.circle(SCREEN, GOLD if active_reveal["is_sig"] else CYAN, (WIDTH // 2, 320), rad, 2)
                    stage_txt = FONT_WALKOUT.render("★ SIGNATURE WALKOUT! ★" if active_reveal["is_sig"] else f"⚡ {active_reveal['base_ovr']} OVR WALKOUT! ⚡", True, GOLD)
                    sub_txt = FONT_LG.render(f"{active_reveal['club'].upper()}  •  {active_reveal['pos']}", True, WHITE)
                    SCREEN.blit(stage_txt, stage_txt.get_rect(center=(WIDTH // 2, 240)))
                    SCREEN.blit(sub_txt, sub_txt.get_rect(center=(WIDTH // 2, 395)))
                elif elapsed < 3.9:
                    SCREEN.fill((14, 12, 24) if active_reveal["is_sig"] else (12, 20, 36))
                    art_w = 15 * 14
                    art_box = pygame.Rect(0, 0, art_w + 14, art_w + 14)
                    art_box.center = (WIDTH // 2, 295)
                    pygame.draw.rect(SCREEN, (18, 22, 32), art_box, border_radius=12)
                    pygame.draw.rect(SCREEN, GOLD, art_box, width=3, border_radius=12)
                    draw_pixel_portrait(SCREEN, (art_box.x + 7, art_box.y + 7), 14, active_reveal["tpl"], active_reveal["kit_c"], active_reveal["acc_c"], active_reveal["hair"], active_reveal["skin"])
                    if active_reveal["is_sig"]:
                        draw_autograph(SCREEN, art_box, active_reveal["name"])
                    rev_txt = FONT_WALKOUT.render(active_reveal["name"].upper(), True, GOLD)
                    SCREEN.blit(rev_txt, rev_txt.get_rect(center=(WIDTH // 2, 545)))
                else:
                    overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
                    overlay.fill((8, 12, 20, 220))
                    SCREEN.blit(overlay, (0, 0))
                    draw_player_card(SCREEN, (WIDTH // 2, 335), active_reveal, pixel_size=11)
                    prompt = FONT_SM.render("Click anywhere or press SPACE to continue", True, GREEN)
                    SCREEN.blit(prompt, prompt.get_rect(center=(WIDTH // 2, 588)))

            if reveal_queue:
                q_lbl = FONT_SM.render(f"Remaining in queue: {len(reveal_queue)}", True, GOLD)
                SCREEN.blit(q_lbl, (40, 662))
                btn_skip_all.draw(SCREEN, mouse_pos)

        pygame.display.flip()
        CLOCK.tick(60)

    room_ctrl.close_room()
    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()
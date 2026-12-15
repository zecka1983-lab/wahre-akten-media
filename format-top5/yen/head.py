import os, sys, math, glob, subprocess, numpy as np, cv2, re
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SP = "/tmp/claude-0/s/159616377518/scratchpad"; M = SP + "/yen"
W, H, FPS = 1080, 1920, 30
TEND = float(os.environ.get("TEND", "116.33")); TOTAL = round(TEND * FPS)
OUT = os.environ.get("OUT", M + "/yen_full.mp4")
WO = M + "/видео/Michael Woods/In the line of duty 4 ( Donnie Yen vs Michael Woods )_EDIT.mp4"
MI = M + "/видео/General Miura/1_EDIT.mp4"
W7 = M + "/видео/Wu Jing/11_EDIT.mp4"
WB = M + "/видео/Wang Bao/Kung Fu Killer - Final Scene (Donnie Yen vs Wang Bao Qiang).mp4"
AD = M + "/видео/Scott Adkins/The_Final_Battle__Donnie_Yen_vs_Scott_Adkins_in_IP_MAN_4__The_Finale.mp4"
SH = M + "/видео/Даррен Шалави/1_EDIT.mp4"
SA = M + "/видео/Sammo hung/Donnie Yen vs Sammo Hung HQ.mp4"
HK = M + "/Hook/Hook1.mp4"
BLK = [3.72, 18.16, 34.36, 51.48, 66.72, 84.00, 100.92]
TAGS = [("MICHAEL WOODS", "PLATZ 7"), ("HIROYUKI IKEUCHI", "PLATZ 6 · GENERAL MIURA"), ("WU JING", "PLATZ 5"), ("WANG BAO QIANG", "PLATZ 4"),
        ("SCOTT ADKINS", "PLATZ 3"), ("DARREN SHAHLAVI", "PLATZ 2 · BOXER TWISTER"), ("SAMMO HUNG", "PLATZ 1")]
# (end, mode, src, start)  cov = tracked full-screen crop, fit = tracked crop zoomed on blurred backdrop
SHOTS = [
 (3.72, "cov", HK, 0.0),
 (7.12, "fit", WO, 19.6), (11.12, "fit", WO, 53.4), (14.52, "fit", WO, 107.0), (18.16, "fit", WO, 134.6),
 (21.46, "fit", MI, 66.3), (24.76, "fit", MI, 90.6), (27.76, "fit", MI, 131.1), (31.06, "fit", MI, 136.3), (34.36, "fit", MI, 145.1),
 (38.64, "fit", W7, 99.3), (42.92, "fit", W7, 106.0), (47.20, "fit", W7, 115.6), (51.48, "fit", W7, 49.4),
 (56.08, "fit", WB, 15.6), (59.98, "fit", WB, 233.2), (63.28, "fit", WB, 125.7), (66.72, "fit", WB, 85.5),
 (70.32, "fit", AD, 6.5), (74.32, "fit", AD, 10.6), (78.52, "fit", AD, 27.2), (84.0, "fit", AD, 140.6),
 (88.2, "fit", SH, 198.6), (92.6, "fit", SH, 219.7), (96.8, "fit", SH, 227.6), (100.92, "fit", SH, 489.0),
 (105.42, "fit", SA, 19.6), (108.92, "fit", SA, 57.3), (TEND, "fit", SA, 137.6),
]
STAMPS = [(7.6, "AKROBATIK", 1130, 0, -4), (10.2, "SCHNELLE TRITTE", 1130, 20, 3), (14.8, "DURCHSCHAUT", 1130, -30, -4),
          (20.0, "STÄRKE", 1130, 0, -4), (25.8, "KEINE CHANCE", 1130, 30, 4), (29.6, "KONTER", 1130, -30, -4), (32.4, "SIEG", 1100, 0, 4),
          (36.6, "MESSER VS STOCK", 1130, 0, -4), (40.0, "NAHKAMPF", 1130, 40, 4), (45.2, "DISTANZ", 1130, 0, -5), (49.4, "SPANNEND", 1130, -30, 4),
          (53.5, "TEMPO", 1130, 0, -4), (58.0, "ÜBERALL", 1130, 30, 4), (62.6, "KEINE LUFT", 1130, -30, -4), (65.4, "SIEG", 1100, 0, 4),
          (69.0, "MILITÄR", 1130, 0, -4), (74.6, "HARTE SCHLÄGE", 1130, 30, 4), (78.0, "AUSWEICHEN", 1130, -30, -4), (82.5, "SIEG FÜR YEN", 1130, 0, 4),
          (86.4, "BOXER TWISTER", 1130, 0, -4), (91.8, "ABSTAND", 1130, 30, 4), (95.4, "VERKÜRZT", 1130, -30, -4), (99.5, "GESCHLAGEN", 1100, 0, 5),
          (103.3, "RUNDER TISCH", 1130, 0, -4), (108.6, "BALANCE", 1130, 30, 4), (112.4, "BEIDE", 1130, -20, -4), (114.6, "UNENTSCHIEDEN", 1100, 0, 4)]

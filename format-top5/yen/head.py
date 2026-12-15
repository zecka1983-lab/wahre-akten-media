import os, sys, math, glob, subprocess, numpy as np, cv2, re
from PIL import Image, ImageFilter, ImageDraw, ImageFont, ImageChops
SP = "/tmp/claude-0/s/159616377518/scratchpad"; M = SP + "/yen"
W, H, FPS = 1080, 1920, 30
TEND = float(os.environ.get("TEND", "118.15")); TOTAL = round(TEND * FPS)
OUT = os.environ.get("OUT", M + "/yen_full.mp4")
WO = M + "/видео/Michael Woods/In the line of duty 4 ( Donnie Yen vs Michael Woods )_EDIT.mp4"
MI = M + "/видео/General Miura/1_EDIT.mp4"
W7 = M + "/видео/Wu Jing/11_EDIT.mp4"
WB = M + "/видео/Wang Bao/Kung Fu Killer - Final Scene (Donnie Yen vs Wang Bao Qiang).mp4"
AD = M + "/видео/Scott Adkins/The_Final_Battle__Donnie_Yen_vs_Scott_Adkins_in_IP_MAN_4__The_Finale.mp4"
SH = M + "/видео/Даррен Шалави/1_EDIT.mp4"
SA = M + "/видео/Sammo hung/Donnie Yen vs Sammo Hung HQ.mp4"
HK = M + "/Hook/Hook1.mp4"
BLK = [3.72, 18.36, 34.88, 52.36, 67.84, 85.36, 102.56]
TAGS = [("MICHAEL WOODS", "PLATZ 7"), ("HIROYUKI IKEUCHI", "PLATZ 6 · GENERAL MIURA"), ("WU JING", "PLATZ 5"), ("WANG BAO QIANG", "PLATZ 4"),
        ("SCOTT ADKINS", "PLATZ 3"), ("DARREN SHAHLAVI", "PLATZ 2 · BOXER TWISTER"), ("SAMMO HUNG", "PLATZ 1")]
# (end, mode, src, start)  mode: cov = tracked full-screen crop, fit = tracked wide crop on blurred backdrop
SHOTS = [
 (3.72, "cov", HK, 0.0),
 (7.4, "cov", WO, 12.0), (11.0, "fit", WO, 20.0), (14.5, "fit", WO, 52.0), (18.36, "fit", WO, 76.0),
 (22.0, "fit", MI, 44.0), (25.7, "fit", MI, 84.0), (29.3, "fit", MI, 68.0), (32.5, "fit", MI, 120.0), (34.88, "fit", MI, 100.5),
 (38.5, "fit", W7, 28.0), (42.0, "fit", W7, 48.0), (45.5, "fit", W7, 60.0), (49.0, "fit", W7, 116.0), (52.36, "fit", W7, 76.0),
 (56.0, "fit", WB, 28.0), (59.5, "fit", WB, 40.0), (63.0, "fit", WB, 76.0), (65.5, "fit", WB, 112.0), (67.84, "fit", WB, 128.0),
 (71.4, "fit", AD, 8.0), (75.0, "fit", AD, 20.0), (78.5, "fit", AD, 72.0), (82.0, "fit", AD, 84.0), (85.36, "fit", AD, 136.0),
 (89.0, "fit", SH, 116.0), (92.5, "fit", SH, 128.0), (96.0, "fit", SH, 228.0), (99.5, "fit", SH, 488.0), (102.56, "fit", SH, 392.0),
 (106.2, "fit", SA, 8.0), (109.8, "fit", SA, 84.0), (113.4, "fit", SA, 56.0), (115.0, "fit", SA, 100.0), (TEND, "fit", SA, 136.0),
]
STAMPS = [(7.9, "AKROBATIK", 1130, 0, -4), (10.6, "SCHNELLE TRITTE", 1130, 20, 3), (15.0, "DURCHSCHAUT", 1130, -30, -4),
          (21.0, "STÄRKE", 1130, 0, -4), (26.4, "KEINE CHANCE", 1130, 30, 4), (30.6, "KONTER", 1130, -30, -4), (33.4, "SIEG", 1100, 0, 4),
          (36.9, "MESSER VS STOCK", 1130, 0, -4), (41.0, "NAHKAMPF", 1130, 40, 4), (46.3, "DISTANZ", 1130, 0, -5), (50.4, "SPANNEND", 1130, -30, 4),
          (54.8, "TEMPO", 1130, 0, -4), (59.2, "ÜBERALL", 1130, 30, 4), (63.8, "KEINE LUFT", 1130, -30, -4), (66.3, "SIEG", 1100, 0, 4),
          (69.9, "MILITÄR", 1130, 0, -4), (75.6, "HARTE SCHLÄGE", 1130, 30, 4), (79.0, "AUSWEICHEN", 1130, -30, -4), (83.8, "SIEG FÜR YEN", 1130, 0, 4),
          (87.7, "BOXER TWISTER", 1130, 0, -4), (93.2, "ABSTAND", 1130, 30, 4), (97.0, "VERKÜRZT", 1130, -30, -4), (100.9, "GESCHLAGEN", 1100, 0, 5),
          (106.7, "RUNDER TISCH", 1130, 0, -4), (110.6, "BALANCE", 1130, 30, 4), (114.0, "BEIDE", 1130, -20, -4), (116.2, "UNENTSCHIEDEN", 1100, 0, 4)]

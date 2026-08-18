import pygame as pg
from screeninfo import get_monitors

monitor = get_monitors()[0]

WIDTH = monitor.width
HEIGHT = monitor.height

#WIDTH = 1280
#HEIGHT = 768
TILESIZE = 96
GRIDWIDTH = 10
GRIDHEIGHT = (WIDTH/GRIDWIDTH) // TILESIZE

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
DARKGREY = (40, 40, 40)
LIGHTGREY = (100, 100, 100)
LIGHTERGREY = (200,200,200)
GREY = (170, 170, 170)
RED = (255, 0, 0)
GREEN = (0, 255, 0)

classes = ["Warrior", "Mage", "Shooter", "Tank", "Surgeon", "Hacker", "Inventor"]
sides = ["left", "right"]

max_players = 12

MAX_SP = 50

def get_font(size):
    return pg.font.SysFont('Calibri.ttf', size)
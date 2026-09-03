import pygame as pg
import random
import constants as c
import numpy as np

class Team:
    def __init__(self, side):
        self.members = []
        self.side = side

    def add_member(self, member):
        self.members.append(member)

    def get_members(self):
        return self.members
    
    def set_fire(self):
        firecount = 0
        for member in self.members:
            if member.get_fire_turns() > 0:
                firecount += 1
        if firecount > 0:
            fireno = random.randint(1, (len(self.members)*2) // firecount)
            if fireno == 1:
                randmember = random.choice(self.members)
                if not "fire" in randmember.debuffs and not "fire" in randmember.get_immunities():
                    randmember.fire(None)

    def team_dead(self):
        deadcount = 0
        for member in self.members:
            if member.get_hp() <= 0:
                deadcount += 1
        if deadcount == len(self.members):
            return True
        else:
            return False

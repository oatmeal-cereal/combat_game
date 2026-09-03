import pygame as pg
import random
import constants as c
import numpy as np

class Debuff:
    def __init__(self, target, inflictor, turns):
        self.target = target
        self.inflictor = inflictor
        self.turns = turns

    def get_turns(self):
        return self.turns

    def dec_turns(self):
        self.turns -= 1
        if self.turns == 0:
            return False
        else:
            return True #the debuff is still active
        
class DebuffPoison(Debuff):
    def __init__(self, target, inflictor, turns):
        super().__init__(target, inflictor, turns)
        self.type = "poison"

    def take_damage(self):
        self.target.take_damage(max(3 // max(1, self.target.get_muscle() - 1), 1)) #can muscle out the poison
        if self.inflictor:
            self.inflictor.add_credits(max(3 // max(1, self.target.get_muscle() - 1), 1))

class DebuffFire(Debuff):
    def __init__(self, target, inflictor, turns):
        super().__init__(target, inflictor, turns)
        self.type = "fire"
        self.damage = 3

    def take_damage(self):
        self.target.take_damage(self.damage)
        if self.inflictor:
            self.inflictor.add_credits(self.damage)

class DebuffBleed(Debuff):
    def __init__(self, target, inflictor, turns):
        super().__init__(target, inflictor, turns)
        self.type = "bleed"
        self.damage = 0

    def take_damage(self):
        self.target.take_damage(self.damage)

class DebuffConfusion(Debuff):
    def __init__(self, target, inflictor, turns):
        super().__init__(target, inflictor, turns)
        self.type = "confusion"
        self.damage = 0

    def take_damage(self):
        self.target.take_damage(self.damage)

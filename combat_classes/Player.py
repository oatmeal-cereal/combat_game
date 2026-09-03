import pygame as pg
import random
import constants as c
import numpy as np

from .PlayerClasses.Move import *
from .PlayerClasses.Debuff import *
from .PlayerClasses.Team import *

class Player:
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        self.name = name
        self.__muscle = muscle
        self.__armor = armor
        self.__ap = ap
        self.__hp = hp
        self.__maxhp = hp
        self.side = side
        self.__team = None
        self.movesclass = movesclass
        self.moveset = []
        self.debuffs = {}
        self.__immunity = set()
        self.width = 120
        self.height = 120
        self.x = 0
        self.y = 0
        self.image = pg.Surface((self.width, self.height))
        self.hovering = False
        self.selected = False
        self.__missedturns = 0
        self.__credits = 0
        self.__opacity = 1

    def __str__(self):
        return self.name
    
    def __repr__(self):
        return self.__str__()

    def assign_team(self, team):
        self.__team = team

    def get_team(self):
        return self.__team

    def newturninit(self): #at the start of everyones turn
        pass

    def playerturninit(self): #at the start of only this players turn
        if self.__missedturns > 0:
            self.__missedturns -= 1
            return False
        self.__credits += 5
        inactive = []
        for debuff in self.debuffs.values():
            debuff.take_damage()
            active = debuff.dec_turns()
            if not active:
                inactive.append(debuff.type)
        for db in inactive:
            del self.debuffs[db]
        for move in self.moveset:
            move.cooldown = max(0, move.cooldown - 1)
        if not "bleeding" in self.debuffs:
            self.set_ap(self.get_ap() + 1)
        return True
    
    def playerturnend(self):
        pass
    
    def get_credits(self):
        return self.__credits
    
    def add_credits(self, cred):
        self.__credits += cred

    def get_muscle(self):
        return self.__muscle
    
    def set_muscle(self, muscle):
        self.__muscle = muscle

    def get_armor(self):
        return self.__armor
    
    def set_armor(self, armor):
        self.__armor = armor
    
    def get_ap(self):
        return self.__ap
    
    def set_ap(self, ap):
        self.__ap = ap
    
    def get_hp(self):
        return self.__hp
    
    def set_hp(self, hp):
        self.__hp = hp
    
    def get_maxhp(self):
        return self.__maxhp
    
    def set_maxhp(self, maxhp):
        self.__maxhp = maxhp

    def take_damage(self, damage):
        self.__hp = min(self.__maxhp, self.__hp - damage)
    
    def make_opaque(self):
        self.__opacity *= 0.9

    def get_opacity(self):
        return self.__opacity
    
    def get_immunities(self):
        return list(self.__immunity)

    def poison(self, inflictor):
        if not "poison" in self.debuffs and not "poison" in self.__immunity:
            self.debuffs["poison"] = DebuffPoison(self, inflictor, 5)

    def cure_poison(self):
        if "poison" in self.debuffs:
            del self.debuffs["poison"]

    def get_poisoned_turns(self):
        if "poison" in self.debuffs:
            return self.debuffs["poison"].get_turns()
        else:
            return 0
        
    def immune_poison(self):
        if not "poison" in self.__immunity:
            self.__immunity.add("poison")
        self.cure_poison()

    def fire(self, inflictor):
        if not "fire" in self.debuffs and not "fire" in self.__immunity:
            self.debuffs["fire"] = DebuffFire(self, inflictor, 3)

    def get_fire_turns(self):
        if "fire" in self.debuffs:
            return self.debuffs["fire"].get_turns()
        else:
            return 0
        
    def cure_fire(self):
        if "fire" in self.debuffs:
            del self.debuffs["fire"]

    def immune_fire(self):
        if not "fire" in self.__immunity:
            self.__immunity.add("fire")
        self.cure_fire()

    def bleed(self, inflictor, turns):
        if not "bleed" in self.debuffs and not "bleed" in self.__immunity:
            self.debuffs["bleed"] = DebuffBleed(self, inflictor, turns)

    def get_bleeding_turns(self):
        if "bleed" in self.debuffs:
            return self.debuffs["bleed"].get_turns()
        else:
            return 0
    
    def cure_bleed(self):
        if "bleed" in self.debuffs:
            del self.debuffs["bleed"]

    def immune_bleed(self):
        if not "bleed" in self.__immunity:
            self.__immunity.add("bleed")
        self.cure_bleed()

    def confuse(self, inflictor):
        turns = random.randint(3, 5)
        self.debuffs["confusion"] = DebuffConfusion(self, inflictor, turns)

    def cure_confusion(self):
        if "confusion" in self.debuffs:
            del self.debuffs["confusion"]

    def immune_confusion(self):
        if not "confusion" in self.__immunity:
            self.__immunity.add("confusion")
        self.cure_confusion()

    def miss_turn(self):
        self.__missedturns += 1

    def get_missed_turns(self):
        return self.__missedturns

    def draw(self, surface, col, row):
        font = c.get_font(28)
        font20 = c.get_font(20)
        
        self.x = col
        self.y = row
        if self.side == 0:
            player_color = c.RED
        else:
            player_color = c.GREEN
        self.image.fill((int(player_color[0]*self.__opacity),int(player_color[1]*self.__opacity),int(player_color[2]*self.__opacity)))
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
        surface.blit(self.image, self.rect)

        if self.__hp <= 0:
            deadrect = pg.Rect(self.x, self.y, self.width, self.height)
            deadsurf = pg.Surface(pg.Rect(deadrect).size, pg.SRCALPHA)
            pg.draw.rect(deadsurf, (0, 0, 0, 128), deadsurf.get_rect())
            surface.blit(deadsurf, deadrect)

        pg.draw.rect(surface, c.RED, pg.Rect(self.x, self.y+self.width+12, self.width * (self.__hp/self.__maxhp), 24)) #health bar

        healthtext = font.render("{}/{}".format(self.__hp, self.__maxhp), True, c.WHITE)
        surface.blit(healthtext, healthtext.get_rect(topleft=(self.x, self.y + 136)))
        
        nametext = font.render(self.name, True, c.WHITE)
        surface.blit(nametext, nametext.get_rect(topleft=(self.x, self.y-20)))

        if "poison" in self.debuffs:
            pg.draw.polygon(surface, (50, 170, 0), [[self.x+self.width+5, self.y+15], [self.x+self.width+25, self.y+15], [self.x+self.width+15, self.y]])
            poisontext = font20.render(str(self.debuffs["poison"].get_turns()), True, c.BLACK)
            surface.blit(poisontext, poisontext.get_rect(topleft=(self.x+self.width+12, self.y+5)))
        if "fire" in self.debuffs:
            pg.draw.polygon(surface, (255, 170, 0), [[self.x+self.width+5, self.y+25], [self.x+self.width+25, self.y+25], [self.x+self.width+15, self.y+40]])
            firetext = font20.render(str(self.debuffs["fire"].get_turns()), True, c.BLACK)
            surface.blit(firetext, firetext.get_rect(topleft=(self.x+self.width+12, self.y+25)))
        if "bleed" in self.debuffs:
            pg.draw.polygon(surface, (220, 0, 0), [[self.x+self.width+5, self.y+65], [self.x+self.width+25, self.y+65], [self.x+self.width+15, self.y+50]])
            bleedtext = font20.render(str(self.debuffs["bleed"].get_turns()), True, c.BLACK)
            surface.blit(bleedtext, bleedtext.get_rect(topleft=(self.x+self.width+12, self.y+55)))
        if "confusion" in self.debuffs:
            pg.draw.polygon(surface, (170, 0, 170), [[self.x+self.width+15, self.y+75], [self.x+self.width+25, self.y+83], [self.x+self.width+19, self.y+95], 
                                                     [self.x+self.width+11, self.y+95], [self.x+self.width+5, self.y+83]])
            confusetext = font20.render(str(self.debuffs["confusion"].get_turns()), True, c.BLACK)
            surface.blit(confusetext, confusetext.get_rect(topleft=(self.x+self.width+12, self.y+80)))
        if self.__missedturns > 0:
            pg.draw.polygon(surface, (100, 100, 100), [[self.x+self.width+6, self.y+112], [self.x+self.width+6, self.y+106], [self.x+self.width+12, self.y+100], [self.x+self.width+18, self.y+100],
                                                       [self.x+self.width+24, self.y+106], [self.x+self.width+24, self.y+112], [self.x+self.width+18, self.y+118], [self.x+self.width+12, self.y+118]])
            misstext = font20.render(str(self.__missedturns), True, c.BLACK)
            surface.blit(misstext, misstext.get_rect(topleft=(self.x+self.width+12, self.y+104)))

        if self.selected:
            pg.draw.rect(surface, c.WHITE, pg.Rect(self.x, self.y, self.width, self.height), 3)

    def check_hovering(self, mouse):
        if self.rect.collidepoint(mouse[0], mouse[1]):
            self.hovering = True
            return True
        else:
            self.hovering = False
            return False

class PlayerWarrior(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveSword(self), MoveMomentum(self), MoveRandomSlap(self), MovePushups(self), MoveSitups(self), MoveWarriorScream(self)]

class PlayerMage(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveHeal(self), MovePoison(self), MoveCure(self), MoveRevive(self), MovePsychic(self), MoveDoubleHeal(self), MoveReviveTeam(self)]

class PlayerShooter(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveGunshot(self), MoveRandomFire(self), MoveSnipe(self)]

class PlayerTank(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveArmor(self), MoveFlamethrower(self), MoveIntimidate(self)]

class PlayerSurgeon(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveBloodTransfusion(self), MoveRevive(self), MovePoisonImmunity(self)]

class PlayerHacker(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveOpacity(self), MoveGiveAP(self), MoveMissTurn(self), MoveSwapStats(self)]

class PlayerInventor(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveFireArmor(self)]
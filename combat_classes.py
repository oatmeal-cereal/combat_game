#the players muscle determines how much damage your attacks do, and how much damage you take when you get hit
#armor reduces the damage you take from attacks
#action points determine how many actions you can take on your turn, and each move has a certain cost of AP
#throughout the game, players can accumulate points which they can use to buy more weapons/spells/etc.
#there are 4 classes: warrior, mage, shooter, tank
#warrior: use sword, momentum - everyone is damaged by their muscle, fire - set someone on fire, there is a chance of the fire spreading to other team members
#mage: heal someone, inflict poison, revive someone, cure - remove poison/fire
#shooter: random fire - shoot 10 bullets in the air and hit some random enemies, snipe - instakill someone, flamethrower - set someone on fire
#tank: increase armor, explode - deals a great amount of damage to enemies and you also die, countdown - send a tiny bullet flying into an enemy, and after a random
#no. turns that person will die, no one knows when, sleep - put someone to sleep, they cannot move that turn
#there is also a bleeding defect which will prevent the person from recovering AP at the start of their turn
#what if there were classes called 'hacker' and 'inventor' and 'surgeon'
#or instead of inventor we have a metallurgist, or if the inventor doubles as the metallurgist and invents heatproof armor, giving fire immunity
#design choice: will i allow debuff stacking like in shadows over loathing?
#design choice: will players be allowed to change class throughout the game?

import pygame as pg
import random
import constants as c
import numpy as np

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
        self.__opacity *= 0.8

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
            self.image.fill(c.RED)
        else:
            self.image.fill(c.GREEN)
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
        surface.blit(self.image, self.rect)
        oprect = pg.Rect(self.x, self.y, self.width, self.height)
        opsurf = pg.Surface(pg.Rect(oprect).size, pg.SRCALPHA)
        pg.draw.rect(opsurf, (0, 0, 0, 1-self.__opacity), opsurf.get_rect())
        surface.blit(opsurf, oprect)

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
        
class PlayerWarrior(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveSword(self), MoveMomentum(self), MoveRandomSlap(self), MovePushups(self)]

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
        self.moveset = [MoveGiveAP(self), MoveMissTurn(self), MoveSwapStats(self)]

class PlayerInventor(Player):
    def __init__(self, name, muscle, armor, ap, hp, side, movesclass):
        super().__init__(name, muscle, armor, ap, hp, side, movesclass)
        self.moveset = [MoveFireArmor(self)]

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
    
class Move:
    def __init__(self):
        self.width = 150
        self.height = 100
        self.x = 0
        self.y = 0
        self.image = pg.Surface((self.width, self.height))
        self.hovering = False
        self.selected = False
        self.credit_cost = 0
        self.cooldown = 0

    def use_move(self, target):
        pass

    def calculate_ap_cost(self, target):
        pass

    def get_no_turns(self):
        pass

    def draw_move(self, surface, col, row, moveselected):
        self.x = col
        self.y = row
        font = c.get_font(28)
        if self.cooldown > 0:
            gradient = pg.image.load('dark grey gradient.png')
            self.image.blit(gradient, (100, 150))
        else:
            if self.hovering or self.selected:
                self.image.fill(c.LIGHTERGREY)
            else:
                self.image.fill(c.WHITE)
        if self.selected or (not moveselected and self.hovering):
            if len(self.description) <= 120:
                desctext = font.render(self.description, True, c.BLACK)
                surface.blit(desctext, desctext.get_rect(topleft=(240, 300)))
            else:
                descwords = self.description.split(' ')
                desctext1 = font.render(' '.join(descwords[:10]), True, c.BLACK)
                surface.blit(desctext1, desctext1.get_rect(topleft=(240, 300)))
                desctext2 = font.render(' '.join(descwords[10:]), True, c.BLACK)
                surface.blit(desctext2, desctext2.get_rect(topleft=(240, 330)))
        self.rect = self.image.get_rect(topleft=(col, row))
        surface.blit(self.image, self.rect)

        pg.draw.rect(surface, c.BLACK, pg.Rect(col, row, self.width, self.height), 2)

        movewords = self.name.split(' ')
        if len(movewords) == 1:
            nametext = font.render(self.name, True, c.BLACK)
            surface.blit(nametext, nametext.get_rect(center=(col + (self.width / 2), row + (self.width / 2) - 30)))
        else:
            if len(movewords[0]) + len(movewords[1]) <= 10:
                nametext = font.render(self.name, True, c.BLACK)
                surface.blit(nametext, nametext.get_rect(center=(col + (self.width / 2), row + (self.width / 2) - 30)))
            else:
                nametext1 = font.render(movewords[0], True, c.BLACK)
                surface.blit(nametext1, nametext1.get_rect(center=(col + (self.width / 2), row + (self.width / 2) - 30)))
                nametext2 = font.render(movewords[1], True, c.BLACK)
                surface.blit(nametext2, nametext2.get_rect(center=(col + (self.width / 2), row + (self.width / 2))))

    def check_hovering(self, mouse):
        if self.rect.collidepoint(mouse[0], mouse[1]):
            self.hovering = True
            return self
        else:
            self.hovering = False
            return None
        
class MoveSword(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Sword"
        self.description = "Attack an opponent with your sword, damage dealt depends on differences in muscle and target armor, has a chance to cause bleeding"
        self.basedmg = 3
        self.ap_cost = 0
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified" #for this move, a specific player needs to be selected
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        if "confusion" in self.user.debuffs:
            confusechance = random.randint(0, 2)
            if confusechance == 1:
                self.user.take_damage(self.user.muscle)
                return
        opacity = target[0].get_opacity()
        hit = random.random()
        if hit < opacity:
            muscle_diff = target[0].get_muscle() - self.user.get_muscle()
            damage = max(self.basedmg - muscle_diff - target[0].get_armor(), 0)
            target[0].take_damage(damage)
            self.user.add_credits(damage)
            bleedchance = random.randint(0, 3)
            if bleedchance == 1:
                target[0].bleed(self.user, 2)
    
class MoveMomentum(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Momentum"
        self.description = "All opposing players are dealt their muscle in damage"
        self.ap_cost = 2
        self.targetside = [(self.user.side + 1) % 2]
        self.nospecifiedplayers = 0
        self.targettype = "unspecified" #since this move affects all opposing players, no players have to be specified

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, targets):
        if "confusion" in self.user.debuffs:
            confusechance = random.randint(0, 2)
            if confusechance == 1:
                for mate in self.user.get_team().get_members():
                    mate.take_damage(mate.get_muscle())
                return
        for target in targets:
            opacity = target.get_opacity()
            hit = random.random()
            if hit < opacity:
                target.take_damage(target.get_muscle())
                self.user.add_credits(target.get_muscle())

class MoveRandomSlap(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Random Slap"
        self.description = "Slap the target between 1 and 5 times, each dealing 2 damage, has a chance to cause confusion"
        self.ap_cost = 1
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        turns = 5
        rand = random.uniform(0, 1)
        if rand < 0.9:
            turns = 4
        if rand < 0.7:
            turns = 3
        if rand < 0.5:
            turns = 2
        if rand < 0.2:
            turns = 1
        return turns
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        if "confusion" in self.user.debuffs:
            hitself = random.randint(0, 2)
            if hitself == 1:
                self.user.take_damage(2)
                return
        opacity = target[0].get_opacity()
        hit = random.random()
        if hit < opacity:
            target[0].take_damage(2)
            self.user.add_credits(2)
            confusechance = random.randint(0, 6)
            if confusechance == 1:
                if not "confusion" in target[0].debuffs and not "confusion" in target[0].get_immunities():
                    target[0].confuse(self.user)

class MovePushups(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Pushups"
        self.description = "Do a number of pushups, increasing your muscle by 2"
        self.ap_cost = 1
        self.targetside = [self.user.side]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        if "confusion" in self.user.debuffs:
            confusechance = random.randint(0, 2)
            if confusechance == 1:
                return #if the user is confused they may not do any pushups womp womp
        self.user.set_muscle(self.user.get_muscle() + 2)
    
class MoveHeal(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Heal"
        self.description = "Heal a teammate by 5 HP"
        self.ap_cost = 0
        self.targetside = [self.user.side]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        if "confusion" in self.user.debuffs:
            confusechance = random.randint(0, 2)
            if confusechance == 1:
                return #if the user is confused they may not heal their target
        if target[0].get_hp() > 0:
            target[0].take_damage(-5)
            self.user.add_credits(5)
    
class MovePoison(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Poison"
        self.description = "Poison an opponent for 5 turns"
        self.basedmg = 0
        self.ap_cost = 1
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        if "confusion" in self.user.debuffs:
            confusechance = random.randint(0, 2)
            if confusechance == 1:
                self.user.poison(None) #if the user is confused theres a chance of poisoning themself
                return
        opacity = target[0].get_opacity()
        hit = random.random()
        if hit < opacity:    
            target[0].poison(self.user)

class MoveRevive(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Revive"
        self.description = "Revive a dead teammate to 1 HP"
        self.basedmg = 0
        self.ap_cost = 0
        self.targetside = [self.user.side]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return (target[0].get_hp() // 10) * -1

    def use_move(self, target):
        if target[0].get_hp() <= 0:
            target[0].set_hp(1)
        self.user.add_credits(5)

class MovePsychic(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Psychic"
        self.description = "Make yourself immune to confusion"
        self.basedmg = 0
        self.ap_cost = 2
        self.targetside = [self.user.side]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0
        self.credit_cost = 20

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        self.user.immune_confusion()

class MoveReviveTeam(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Revive Team"
        self.description = "Revive all dead teammates to 1 HP"
        self.basedmg = 0
        self.ap_cost = 0
        self.targetside = [self.user.side]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 1
        self.credit_cost = 50

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        dead_count = 0
        for t in target:
            if t.get_hp() <= 0:
                dead_count += 1
        return dead_count
    
    def use_move(self, target):
        for t in target:
            if t.get_hp() <= 0:
                t.set_hp(1)
        self.user.add_credits(10)

class MoveCure(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Cure"
        self.description = "Cures a teammate of all their debuffs"
        self.ap_cost = 3
        self.targetside = [self.user.side]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        if target:
            self.ap_cost = len(target[0].debuffs)
            return len(target[0].debuffs)
        else:
            return 3
    
    def use_move(self, target):
        target[0].cure_poison()
        target[0].cure_fire()
        target[0].cure_bleed()
        target[0].cure_confusion()
        self.user.add_credits(self.ap_cost)

class MoveDoubleHeal(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Double Heal"
        self.description = "Heal a teammate by 10 HP"
        self.ap_cost = 3
        self.targetside = [self.user.side]
        self.targettype = "specified"
        self.nospecifiedplayers = 1
        self.credit_cost = 35

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].take_damage(-10)
        self.user.add_credits(10)

class MoveGunshot(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Gunshot"
        self.description = "Shoot an opponent, their armor may block some of the damage"
        self.ap_cost = 0
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        target[0].take_damage(int(5 / (target[0].get_armor() * 1.2)))
        self.user.add_credits(int(5 / (target[0].get_armor() * 1.2)))

class MoveRandomFire(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Random Fire"
        self.description = "Shoot 6 bullets into the air, they may or may not hit an opponent"
        self.ap_cost = 2
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0

    def get_no_turns(self):
        return 6
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, targets):
        hitplayer = random.randint(0, 8)
        if hitplayer < len(targets):
            random_no = random.randint(0, len(targets) - 1)
            armor = targets[random_no].get_armor()
            targets[random_no].take_damage(max(5 // armor, 1))
            self.user.add_credits(max(5 // armor, 1))

class MoveSnipe(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Snipe"
        self.description = "Instakill, cannot use it twice in a row though"
        self.ap_cost = 5
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified"
        self.nospecifiedplayers = 1
        self.credit_cost = 15
        self.cooldown = 0

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        if "confusion" in self.user.debuffs:
            confusechance = random.randint(0, 2)
            if confusechance == 1:
                target[0].take_damage(min(3, target[0].get_hp()))
                self.user.add_credits(min(3, target[0].get_hp()))
                return
        target[0].take_damage(target[0].get_hp())
        self.user.add_credits(target[0].get_hp())
        self.cooldown += 2

class MoveArmor(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Armor"
        self.description = "Increase your armor by 2"
        self.ap_cost = 1
        self.targetside = [self.user.side]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        self.user.set_armor(self.user.get_armor() + 2)

class MoveFlamethrower(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Flamethrower"
        self.description = "Set an opponent on fire for 3 turns"
        self.ap_cost = 2
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].fire(self.user)

class MoveIntimidate(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Intimidate"
        self.description = "Decrease the muscle of an opponent by 1"
        self.ap_cost = 1
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].set_muscle(max(0, target[0].get_muscle() - 1))

class MoveBloodTransfusion(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Blood Transfusion"
        self.description = "Increase the maximum HP of a teammate by 3"
        self.ap_cost = 2
        self.targetside = [self.user.side]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].set_maxhp(target[0].get_maxhp() + 3)
        target[0].bleed(self.user, 1)

class MovePoisonImmunity(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Poison Immunity"
        self.description = "Make a teammate immune to poison"
        self.ap_cost = 3
        self.targetside = [self.user.side]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].immune_poison()
    
class MoveOpacity(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Poison Immunity"
        self.description = "Increase your opacity, making you harder to hit"
        self.ap_cost = 2
        self.targetside = [self.user.side]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        self.user.make_opaque()

class MoveMissTurn(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Miss Turn"
        self.description = "Cause an opponent to miss their turn"
        self.ap_cost = 2
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].miss_turn()

class MoveGiveAP(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Give AP"
        self.description = "Gives the player 1 AP"
        self.ap_cost = 0
        self.targetside = [self.user.side]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        self.user.set_ap(self.user.get_ap() + 1)

class MoveSwapStats(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Swap Stats"
        self.description = "Swap the stats - muscle, armour, HP, max HP, AP - of any 2 players"
        self.ap_cost = 2
        self.targetside = [0, 1]
        self.targettype = "specified"
        self.nospecifiedplayers = 2

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, targets):
        tempmusc = targets[0].get_muscle()
        temparm = targets[0].get_armor()
        temphp = targets[0].get_hp()
        tempmaxhp = targets[0].get_maxhp()
        tempap = targets[0].get_ap()

        targets[0].set_muscle(targets[1].get_muscle())
        targets[0].set_armor(targets[1].get_armor())
        targets[0].set_maxhp(targets[1].get_maxhp())
        targets[0].set_hp(targets[1].get_hp())
        targets[0].set_ap(targets[1].get_ap())

        targets[1].set_muscle(tempmusc)
        targets[1].set_armor(temparm)
        targets[1].set_maxhp(tempmaxhp)
        targets[1].set_hp(temphp)
        targets[1].set_ap(tempap)

class MoveFireArmor(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Fire Armor"
        self.description = "Give a teammate fire immunity"
        self.ap_cost = 3
        self.targetside = [0, 1]
        self.targettype = "specified"
        self.nospecifiedplayers = 1

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].immune_fire()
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

class Move:
    def __init__(self):
        self.width = 150
        self.height = 100
        self.x = 0
        self.y = 0
        self.image = pg.Surface((self.width, self.height))
        self.description = ""
        self.name = ""
        self.hovering = False
        self.selected = False
        self.credit_cost = 0
        self.cooldown = 0
        self.targettype = "specified"
        self.nospecifiedplayers = 1
        self.apcostdependentontarget = False

    def use_move(self, target):
        pass

    def calculate_ap_cost(self, target):
        return int(1)

    def get_no_turns(self):
        return int(1)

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

# region Warrior moves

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
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    #targets*
    def use_move(self, target):
        if "confusion" in self.user.debuffs:
            confusechance = random.randint(0, 2)
            if confusechance == 1:
                for mate in self.user.get_team().get_members():
                    mate.take_damage(mate.get_muscle())
                return
        for tar in target:
            opacity = tar.get_opacity()
            tar.take_damage(int(tar.get_muscle()*opacity))
            self.user.add_credits(int(tar.get_muscle()*opacity))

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
        self.apcostdependentontarget = False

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
            self.user.add_credits(1)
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
        self.apcostdependentontarget = False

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

class MoveSitups(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = 'Situps'
        self.description = 'Do a number of situps, improving your chances of ducking certain attacks. Increases opacity.'
        self.ap_cost = 3
        self.targetside = [self.user.side]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0
        self.credit_cost = 15
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1

    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        self.user.make_opaque()

class MoveWarriorScream(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Warrior Scream"
        self.description = "Let out your loudest scream. A random player on the opposing team will be too busy blocking their ears to make their move, thus missing it."
        self.ap_cost = 3
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0
        self.credit_cost = 20
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1

    def calculate_ap_cost(self, target):
        return self.ap_cost

    #targets*
    def use_move(self, target):
        random_target = random.choice(target)
        random_target.miss_turn()

# endregion

# region Mage moves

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
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = True

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        if target[0].get_hp() <= 0:
            return (target[0].get_hp() // 6) * -1
        else:
            return 0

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
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = True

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
        self.apcostdependentontarget = True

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
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].take_damage(-10)
        self.user.add_credits(10)

# endregion

# region Shooter moves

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
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        target[0].take_damage(int(8 / (target[0].get_armor() * 1.2)))
        self.user.add_credits(int(8 / (target[0].get_armor() * 1.2)))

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
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 6
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    #targets*
    def use_move(self, target):
        hitplayer = random.randint(0, 8)
        if hitplayer < len(target):
            random_no = random.randint(0, len(target) - 1)
            armor = target[random_no].get_armor()
            target[random_no].take_damage(max(5 // armor, 1))
            self.user.add_credits(max(5 // armor, 1))

class MoveSnipe(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Snipe"
        self.description = "Instakill. There is a 1/4 chance of missing, but either way you cannot use it twice in a row."
        self.ap_cost = 5
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "specified"
        self.nospecifiedplayers = 1
        self.credit_cost = 15
        self.cooldown = 0
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    def use_move(self, target):
        self.cooldown += 2
        if "confusion" in self.user.debuffs:
            confusechance = random.randint(0, 2)
            if confusechance == 1:
                target[0].take_damage(min(3, target[0].get_hp()))
                self.user.add_credits(min(3, target[0].get_hp()))
                return
        else:
            misschance = random.randint(0, 3)
            if misschance != 1:
                target[0].take_damage(target[0].get_hp())
                self.user.add_credits(target[0].get_hp())

class MoveGrenade(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Grenade"
        self.description = "Throw a grenade at the other team. However, you take half of the damage of whoever took the most damage on the opposing team."
        self.ap_cost = 3
        self.targetside = [(self.user.side + 1) % 2]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0
        self.credit_cost = 20
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1

    def calculate_ap_cost(self, target):
        return self.ap_cost

    #targets*
    def use_move(self, target):
        most_damage = 0
        for tar in target:
            tar_opacity = tar.get_opacity()
            tar_dmg = int((15 - tar.get_armor()) * tar_opacity)
            if tar_dmg > most_damage:
                most_damage = tar_dmg
            tar.take_damage(tar_dmg)
            self.user.add_credits(tar_dmg)
        self.user.take_damage(most_damage // 2)

# endregion

# region Tank moves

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
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].set_muscle(max(0, target[0].get_muscle() - 1))

# endregion

# region Surgeon moves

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
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].immune_poison()

# endregion

# region Hacker moves
    
class MoveOpacity(Move):
    def __init__(self, user):
        super().__init__()
        self.user = user
        self.name = "Opacity"
        self.description = "Increase your opacity, making you harder to hit"
        self.ap_cost = 2
        self.targetside = [self.user.side]
        self.targettype = "unspecified"
        self.nospecifiedplayers = 0
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = False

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
        self.apcostdependentontarget = False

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
        self.ap_cost = 3
        self.targetside = [0, 1]
        self.targettype = "specified"
        self.nospecifiedplayers = 2
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost

    #target*
    def use_move(self, target):
        tempmusc = target[0].get_muscle()
        temparm = target[0].get_armor()
        temphp = target[0].get_hp()
        tempmaxhp = target[0].get_maxhp()
        tempap = target[0].get_ap()

        target[0].set_muscle(target[1].get_muscle())
        target[0].set_armor(target[1].get_armor())
        target[0].set_maxhp(target[1].get_maxhp())
        target[0].set_hp(target[1].get_hp())
        target[0].set_ap(target[1].get_ap())

        target[1].set_muscle(tempmusc)
        target[1].set_armor(temparm)
        target[1].set_maxhp(tempmaxhp)
        target[1].set_hp(temphp)
        target[1].set_ap(tempap)

# endregion

# region Inventor moves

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
        self.apcostdependentontarget = False

    def get_no_turns(self):
        return 1
    
    def calculate_ap_cost(self, target):
        return self.ap_cost
    
    def use_move(self, target):
        target[0].immune_fire()

# endregion
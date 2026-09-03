import pygame as pg
import sys
import random

from combat_classes.Player import *

import constants as c

SCREEN = pg.display.set_mode((c.WIDTH, c.HEIGHT), pg.FULLSCREEN)

def display_opacity(opacity):
    opacity = str(opacity)
    endings = [".000000001", ".00000001", ".0000001", ".000001", ".00001", ".0001", ".001"]
    for end in endings:
        if opacity.endswith(end):
            opacity.replace(end, "")
            return opacity
    return opacity

class Game:
    def __init__(self):
        pg.init()
        self.screen = SCREEN
        self.clock = pg.time.Clock()
        self.load_data()
        self.left_team = Team(0)
        self.right_team = Team(1)
        self.player_queue = []
        self.turn_player = None
        self.hoveringplayer = None
        self.hoveringmove = None
        self.selectedmove = None
        self.selectedplayers = []
        self.makemove_hovered = False

    def load_data(self):
        pass

    def new(self):
        for player in playerviews:
            newplayer = None
            if player.movesclass == 0:
                newplayer = PlayerWarrior(player.name, player.char_number_variables['muscle'], player.char_number_variables['armor'], 
                                              player.char_number_variables['ap'], player.char_number_variables['hp'], player.side, player.movesclass)
            elif player.movesclass == 1:
                newplayer = PlayerMage(player.name, player.char_number_variables['muscle'], player.char_number_variables['armor'], 
                                              player.char_number_variables['ap'], player.char_number_variables['hp'], player.side, player.movesclass)
            elif player.movesclass == 2:
                newplayer = PlayerShooter(player.name, player.char_number_variables['muscle'], player.char_number_variables['armor'], 
                                              player.char_number_variables['ap'], player.char_number_variables['hp'], player.side, player.movesclass)
            elif player.movesclass == 3:
                newplayer = PlayerTank(player.name, player.char_number_variables['muscle'], player.char_number_variables['armor'], 
                                              player.char_number_variables['ap'], player.char_number_variables['hp'], player.side, player.movesclass)
            elif player.movesclass == 4:
                newplayer = PlayerSurgeon(player.name, player.char_number_variables['muscle'], player.char_number_variables['armor'], 
                                              player.char_number_variables['ap'], player.char_number_variables['hp'], player.side, player.movesclass)
            elif player.movesclass == 5:
                newplayer = PlayerHacker(player.name, player.char_number_variables['muscle'], player.char_number_variables['armor'], 
                                              player.char_number_variables['ap'], player.char_number_variables['hp'], player.side, player.movesclass)
            elif player.movesclass == 6:
                newplayer = PlayerInventor(player.name, player.char_number_variables['muscle'], player.char_number_variables['armor'], 
                                              player.char_number_variables['ap'], player.char_number_variables['hp'], player.side, player.movesclass)
            self.player_queue.append(newplayer)
            if newplayer.side == 0:
                self.left_team.add_member(newplayer)
                newplayer.assign_team(self.left_team)
            elif newplayer.side == 1:
                self.right_team.add_member(newplayer)
                newplayer.assign_team(self.right_team)
            else:
                print("fuck off...")
        random.shuffle(self.player_queue)

    def run(self):
        self.playing = True
        losing_side = None
        while self.playing:
            for player in self.player_queue:
                player.selected = False
                player.newturninit()
            self.selectedplayers = []
            self.selectedmove = None
            self.turn_player = self.player_queue.pop(0)
            self.player_queue.append(self.turn_player)
            self.turn_player.get_team().set_fire()
            if not self.turn_player.playerturninit():
                continue
            if self.turn_player.get_team().team_dead():
                losing_side = self.turn_player.get_team()
                self.playing = False
            if self.turn_player.get_hp() <= 0 or self.turn_player.get_missed_turns() > 0:
                continue
            turn = True
            while turn:
                self.clock.tick(60) / 1000
                if not self.events():
                    turn = False
                self.draw()
            self.make_move()
            for moves in self.turn_player.moveset:
                moves.selected = False
            self.turn_player.playerturnend()
        return losing_side

    def quit(self):
        pg.quit()
        sys.exit()

    def draw_grid(self):
        for x in range(0, c.WIDTH, c.TILESIZE):
            pg.draw.line(self.screen, c.LIGHTGREY, (x, 0), (x, c.HEIGHT))
        for y in range(0, c.HEIGHT, c.TILESIZE):
            pg.draw.line(self.screen, c.LIGHTGREY, (0, y), (c.WIDTH, y))

    def draw_players(self):
        mouse_pos = pg.mouse.get_pos()
        col = 60 #the number of the player drawn, for positioning purposes
        row = 60
        self.hoveringplayer = None
        for player in self.left_team.get_members():
            player.draw(self.screen, col, row)
            col += 180
            if col > c.WIDTH//2 - 120:
                col = 60
                row += 180
            if player.check_hovering(mouse_pos):
                self.hoveringplayer = player
            if player in self.selectedplayers:
                player.selected = True
            else:
                player.selected = False
            
        col = c.WIDTH//2 + 40
        row = 60
        for player in self.right_team.get_members():
            player.draw(self.screen, col, row)
            col += 180
            if col > c.WIDTH - 120:
                col = c.WIDTH//2 + 40
                row += 180
            if player.check_hovering(mouse_pos):
                self.hoveringplayer = player
            if player in self.selectedplayers:
                player.selected = True
            else:
                player.selected = False

    def make_move(self):
        turns = self.selectedmove.get_no_turns()
        for i in range(turns):
            if self.selectedmove.targettype == "specified":
                self.selectedmove.use_move(self.selectedplayers)
            else:
                if 0 in self.selectedmove.targetside:
                    self.selectedmove.use_move(self.left_team.get_members())
                elif 1 in self.selectedmove.targetside:
                    self.selectedmove.use_move(self.right_team.get_members())
            self.clock.tick(4)
            self.draw()
        self.turn_player.set_ap(self.turn_player.get_ap() - self.selectedmove.ap_cost) #remove ap from player

    def draw_info_screen(self):
        mouse_pos = pg.mouse.get_pos()
        info_screen_container = pg.Surface((c.WIDTH, 400))
        info_screen_container.fill(c.WHITE)
        info_screen_container_rect = info_screen_container.get_rect(bottomleft=(0, c.HEIGHT))

        hovering_player_info = pg.Surface((320, 400))
        hovering_player_info.fill(c.GREY)

        font32 = c.get_font(32)
        font40 = c.get_font(40)

        playerqtext = font32.render("Queue: " + str(self.player_queue), True, c.LIGHTGREY)
        self.screen.blit(playerqtext, playerqtext.get_rect(bottomleft=(0,c.HEIGHT-430)))
        
        pg.draw.rect(hovering_player_info, c.BLACK, pg.Rect(0, 0, 320, 400), 2)

        turntext = font32.render("It's " + self.turn_player.name + " 's turn", True, c.BLACK)
        sidetext = font32.render("Side:" + c.sides[self.turn_player.side], True, c.BLACK)
        info_screen_container.blit(turntext, turntext.get_rect())
        info_screen_container.blit(sidetext, sidetext.get_rect(topleft=(0,30)))

        aptext = font32.render("AP: " + str(self.turn_player.get_ap()), True, c.BLACK)
        info_screen_container.blit(aptext, aptext.get_rect(topleft=(400, 0)))

        credittext = font32.render("Credits: " + str(self.turn_player.get_credits()), True, c.BLACK)
        info_screen_container.blit(credittext, credittext.get_rect(topleft=(520, 0)))
        
        name = font32.render("Name:", True, c.BLACK)
        hovering_player_info.blit(name, name.get_rect(topleft=(4,0)))
        muscle = font32.render("Muscle:", True, c.BLACK)
        hovering_player_info.blit(muscle, muscle.get_rect(topleft=(4,30)))
        armor = font32.render("Armor:", True, c.BLACK)
        hovering_player_info.blit(armor, armor.get_rect(topleft=(4,60)))
        hp = font32.render("Health Points:", True, c.BLACK)
        hovering_player_info.blit(hp, hp.get_rect(topleft=(4,90)))
        cls = font32.render("Class:", True, c.BLACK)
        hovering_player_info.blit(cls, cls.get_rect(topleft=(4,120)))
        opacity = font32.render("Opacity:", True, c.BLACK)
        hovering_player_info.blit(opacity, opacity.get_rect(topleft=(4,150)))
        immunity = font32.render("Immune to:", True, c.BLACK)
        hovering_player_info.blit(immunity, immunity.get_rect(topleft=(4, 180)))

        move_button = Button(30, 280, 200, 80, font40, "MAKE MOVE", True, info_screen_container, info_screen_container_rect)

        if move_button.hovering((mouse_pos[0], mouse_pos[1])):
            self.makemove_hovered = True
        else:
            self.makemove_hovered = False
        move_button.draw()

        if (self.selectedplayers and self.selectedmove.targettype == "specified") or (self.selectedmove and self.selectedmove.targettype == "unspecified"):
            cost = self.selectedmove.calculate_ap_cost(self.selectedplayers)
            costtext = font32.render("AP cost: " + str(cost), True, c.BLACK)
            info_screen_container.blit(costtext, costtext.get_rect(topleft=(160, 170)))
        if self.selectedmove and not self.selectedplayers:
            #if a move is selected but the AP cost depends on target
            if self.selectedmove.apcostdependentontarget:
                costtext = font32.render("Select a target to calculate AP cost", True, c.BLACK)
                info_screen_container.blit(costtext, costtext.get_rect(topleft=(160, 170)))
            #otherwise just display the AP cost
            else:
                cost = self.selectedmove.calculate_ap_cost(self.selectedplayers)
                costtext = font32.render("AP cost: " + str(cost), True, c.BLACK)
                info_screen_container.blit(costtext, costtext.get_rect(topleft=(160, 170)))
        #if just hovering over a move without having selected any yet...
        if self.hoveringmove and not self.selectedmove:
            #if no players are selected but the AP cost depends on target
            if not self.selectedplayers and self.hoveringmove.apcostdependentontarget:
                costtext = font32.render("Select a target to calculate AP cost", True, c.BLACK)
                info_screen_container.blit(costtext, costtext.get_rect(topleft=(160, 170)))
            #but if it doesn't, just display the AP cost
            if not self.hoveringmove.apcostdependentontarget:
                cost = self.hoveringmove.calculate_ap_cost(self.selectedplayers)
                costtext = font32.render("AP cost: " + str(cost), True, c.BLACK)
                info_screen_container.blit(costtext, costtext.get_rect(topleft=(160, 170)))

        if self.hoveringplayer:
            spname = font32.render(str(self.hoveringplayer.name), True, c.BLACK) #hovering player name
            hovering_player_info.blit(spname, spname.get_rect(topleft=(80, 0)))
            spmuscle = font32.render(str(self.hoveringplayer.get_muscle()), True, c.BLACK)
            hovering_player_info.blit(spmuscle, spmuscle.get_rect(topleft=(90, 30)))
            sparmor = font32.render(str(self.hoveringplayer.get_armor()), True, c.BLACK)
            hovering_player_info.blit(sparmor, sparmor.get_rect(topleft=(90, 60)))
            sphp = font32.render(str(self.hoveringplayer.get_hp()), True, c.BLACK)
            hovering_player_info.blit(sphp, sphp.get_rect(topleft=(160, 90)))
            spclass = font32.render(c.classes[self.hoveringplayer.movesclass], True, c.BLACK)
            hovering_player_info.blit(spclass, spclass.get_rect(topleft=(90, 120)))
            opacity = font32.render(str(round(self.hoveringplayer.get_opacity(), 3)), True, c.BLACK)
            hovering_player_info.blit(opacity, opacity.get_rect(topleft=(100, 150)))
            spimmunities = sorted(self.hoveringplayer.get_immunities(), key=len)
            if len(spimmunities) == 1:
                spimmune = font32.render(spimmunities[0], True, c.BLACK)
                hovering_player_info.blit(spimmune, spimmune.get_rect(topleft=(130, 180)))
            elif len(spimmunities) == 2:
                spimmune = font32.render(", ".join(spimmunities), True, c.BLACK)
                hovering_player_info.blit(spimmune, spimmune.get_rect(topleft=(130, 210)))
            elif len(spimmunities) > 2:
                spimmune1 = font32.render(", ".join(spimmunities[:2]), True, c.BLACK)
                hovering_player_info.blit(spimmune1, spimmune1.get_rect(topleft=(130, 180)))
                spimmune1 = font32.render(", ".join(spimmunities[2:]), True, c.BLACK)
                hovering_player_info.blit(spimmune1, spimmune1.get_rect(topleft=(4, 210)))

        info_screen_container.blit(hovering_player_info, hovering_player_info.get_rect(topright=(c.WIDTH,0)))

        col = 30
        row = 60

        self.hoveringmove = False

        for move in self.turn_player.moveset:
            if move.credit_cost > self.turn_player.get_credits():
                continue
            if move.targettype == "unspecified":
                cost = move.calculate_ap_cost(self.selectedplayers)
            move.draw_move(info_screen_container, col, row, self.selectedmove)
            if move == self.selectedmove:
                move.selected = True
            else:
                move.selected = False
            if not self.hoveringmove:
                self.hoveringmove = move.check_hovering((mouse_pos[0], mouse_pos[1] - c.HEIGHT + 400))
            col += 180
            if col > c.WIDTH - 480:
                col = 30
                row += 150

        self.screen.blit(info_screen_container, info_screen_container_rect)

    def draw(self):
        self.screen.fill(c.BLACK)
        #self.draw_grid()
        self.draw_players()
        self.draw_info_screen()
        pg.display.update()

    def events(self):
        for event in pg.event.get():
            if event.type == pg.MOUSEBUTTONUP:
                if self.hoveringplayer:
                    if self.selectedmove and self.selectedmove.targettype == "specified":
                        if not self.hoveringplayer.selected:
                            if self.hoveringplayer.side in self.selectedmove.targetside:
                                self.selectedplayers.append(self.hoveringplayer)
                                if self.selectedmove.nospecifiedplayers < len(self.selectedplayers):
                                    self.selectedplayers.pop(0)
                        else:
                            self.selectedplayers.remove(self.hoveringplayer)
                            self.hoveringplayer.selected = False
                if self.hoveringmove and self.turn_player.get_ap() >= self.hoveringmove.ap_cost and self.hoveringmove.cooldown == 0:
                    if self.hoveringmove != self.selectedmove:
                        self.selectedplayers = []
                    self.selectedmove = self.hoveringmove
                if self.makemove_hovered:
                    if self.selectedmove:
                        if len(self.selectedplayers) == self.selectedmove.nospecifiedplayers or self.selectedmove.targettype == "unspecified":
                            return False
            if event.type == pg.QUIT:
                self.quit()
        return True

class Button:
    def __init__(self, x, y, w, h, font, text_input, outline, surface, surfacerect):
        self.x = x
        self.y = y
        self.w = w
        self.h = h
        self.surface = surface
        self.surfrect = surfacerect
        self.text_input = text_input
        self.outline = outline
        self.image = pg.Surface((w, h))
        self.image.fill(c.WHITE)
        self.font = font
        self.text = self.font.render(self.text_input, True, c.BLACK)
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
        self.text_rect = self.text.get_rect(center=(self.x + (self.w/2), self.y + (self.h/2)))

    def draw(self):
        self.surface.blit(self.image, self.rect)
        self.surface.blit(self.text, self.text_rect)
        if self.outline:
            pg.draw.rect(self.surface, c.BLACK, pg.Rect(self.x, self.y, self.w, self.h), 2)

    def set_color(self, color):
        self.image.fill(color)

    def hovering(self, mousepos):
        surfacetopleft = self.surfrect.topleft
        if self.rect.collidepoint(mousepos[0] - surfacetopleft[0], mousepos[1] - surfacetopleft[1]):
            self.set_color(c.GREY)
            return True
        else:
            self.set_color(c.WHITE)
            return False
        
class PlayerStatsView:
    def __init__(self):
        self.name = ""
        self.char_number_variables = {}
        self.char_number_variables['muscle'] = 3
        self.char_number_variables['armor'] = 3
        self.char_number_variables['ap'] = 3
        self.char_number_variables['hp'] = 20
        self.side = 0
        self.movesclass = 0
        self.sp = c.MAX_SP - (self.char_number_variables['muscle'] + self.char_number_variables['armor'] + self.char_number_variables['ap'] + self.char_number_variables['hp'])
        self.x = 0
        self.y = 0
        self.width = 240
        self.height = 240
        self.image = pg.Surface((self.width, self.height))
        self.image.fill(c.LIGHTERGREY)
        self.hovering = False
        self.selected = False
        self.upstatbuttons = [UpdateStatButton(self, 1, 'muscle', 160, 30, 0), UpdateStatButton(self, 1, 'armor', 160, 60, 0), UpdateStatButton(self, 1, 'ap', 160, 90, 0), UpdateStatButton(self, 1, 'hp', 160, 120, 10)]
        self.downstatbuttons = [UpdateStatButton(self, -1, 'muscle', 200, 30, 0), UpdateStatButton(self, -1, 'armor', 200, 60, 0), UpdateStatButton(self, -1, 'ap', 200, 90, 0), UpdateStatButton(self, -1, 'hp', 200, 120, 10)]
        self.deleted = False

    def set_xy(self, x, y):
        self.x = x
        self.y = y
    
    def get_name(self):
        return self.name

    def draw(self, surface, yscroll):
        self.rect = self.image.get_rect(topleft=(self.x, self.y))
        surface.blit(self.image, self.rect)
        pg.draw.rect(self.image, c.LIGHTERGREY, pg.Rect(0, 0, self.width, self.height))
        if self.selected:
            pg.draw.rect(self.image, c.LIGHTGREY, pg.Rect(0, 0, self.width, 30))
        else:
            pg.draw.rect(self.image, c.GREY, pg.Rect(0, 0, self.width, 30))
        pg.draw.rect(self.image, c.LIGHTGREY, pg.Rect(75, 150, 80, 24)) #player side rect
        pg.draw.rect(self.image, c.LIGHTGREY, pg.Rect(110, 180, 80, 24)) #player class rect
        pg.draw.rect(self.image, c.LIGHTGREY, pg.Rect(75, 180, 24, 24))
        pg.draw.rect(self.image, c.LIGHTGREY, pg.Rect(200, 180, 24, 24))
        pg.draw.rect(self.image, (255, 72, 59), pg.Rect(210, 210, 30, 30))
        font = c.get_font(28)
        leftclasstext = font.render("<", True, c.BLACK)
        rightclasstext = font.render(">", True, c.BLACK)
        nametext = font.render(self.name, True, c.BLACK)
        muscletext = font.render("Muscle:", False, c.BLACK)
        armortext = font.render("Armor:", False, c.BLACK)
        aptext = font.render("Action Points:", False, c.BLACK)
        hptext = font.render("Health Points:", False, c.BLACK)
        sidetext = font.render("Side:", False, c.BLACK)
        classtext = font.render("Class:", False, c.BLACK)
        sptext = font.render("Stat points left:", False, c.BLACK)
        x = font.render("X", False, c.BLACK)
        muscle = font.render(str(self.char_number_variables['muscle']), False, c.BLACK)
        armor = font.render(str(self.char_number_variables['armor']), False, c.BLACK)
        ap = font.render(str(self.char_number_variables['ap']), False, c.BLACK)
        hp = font.render(str(self.char_number_variables['hp']), False, c.BLACK)
        side = font.render(c.sides[self.side], False, c.BLACK)
        movesclass = font.render(c.classes[self.movesclass], False, c.BLACK)
        spleft = font.render(str(self.sp), False, c.BLACK)
        self.image.blit(leftclasstext, leftclasstext.get_rect(topleft=(80, 180)))
        self.image.blit(rightclasstext, rightclasstext.get_rect(topleft=(205, 180)))
        self.image.blit(muscle, muscle.get_rect(topleft=(135, 30)))
        self.image.blit(armor, armor.get_rect(topleft=(135, 60)))
        self.image.blit(ap, ap.get_rect(topleft=(135, 90)))
        self.image.blit(hp, hp.get_rect(topleft=(135, 120)))
        self.image.blit(side, side.get_rect(center=(115, 160)))
        self.image.blit(movesclass, movesclass.get_rect(center=(150, 190)))
        self.image.blit(spleft, spleft.get_rect(topleft=(160, 210)))
        self.image.blit(nametext, nametext.get_rect())
        self.image.blit(muscletext, muscletext.get_rect(topleft=(0, 30)))
        self.image.blit(armortext, armortext.get_rect(topleft=(0, 60)))
        self.image.blit(aptext, aptext.get_rect(topleft=(0, 90)))
        self.image.blit(hptext, hptext.get_rect(topleft=(0, 120)))
        self.image.blit(sidetext, sidetext.get_rect(topleft=(0, 150)))
        self.image.blit(classtext, classtext.get_rect(topleft=(0, 180)))
        self.image.blit(sptext, muscletext.get_rect(topleft=(0, 210)))
        self.image.blit(x, x.get_rect(center=(225, 225)))
        for i in range(4):
            self.upstatbuttons[i].draw()
            self.downstatbuttons[i].draw()
        if self.hovering:
            pg.draw.rect(self.image, c.BLACK, pg.Rect(0, 0, self.width, self.height), 2)
        surface.blit(self.image, self.rect)

    def check_hovering(self, mousepos):
        if self.rect.collidepoint(mousepos[0] - 40, mousepos[1] - 160):
            self.hovering = True
        else:
            self.hovering = False

    def get_hovering(self):
        return self.hovering
        
    def select(self):
        self.selected = True

    def deselect(self):
        self.selected = False

    def get_selected(self):
        return self.selected

    def add_to_name(self, char):
        i = 0
        if self.selected:
            while len(self.name) < 20 and i < len(char):
                self.name += char[i]
                i += 1

    def remove_from_name(self):
        if self.selected:
            if self.name != "":
                self.name = self.name[0:len(self.name)-1]

    def click_updatestatbtn(self, mousepos):
        x = mousepos[0] - 40
        y = mousepos[1] - 160
        for btn in self.upstatbuttons:
            if btn.clicked(x, y):
                btn.update_value()
        for btn in self.downstatbuttons:
            if btn.clicked(x, y):
                btn.update_value()
        if x >= self.x + 75 and x <= self.x + 155 and y >= self.y + 150 and y <= self.y + 174:
            self.side = (self.side + 1) % 2
        if x >= self.x + 75 and x <= self.x + 99 and y >= self.y + 180 and y <= self.y + 204: #if the left movesclass button < is pressed
            self.movesclass = (self.movesclass - 1) % len(c.classes)
        if x >= self.x + 200 and x <= self.x + 224 and y >= self.y + 180 and y <= self.y + 204:
            self.movesclass = (self.movesclass + 1) % len(c.classes)
        if x >= self.x + 210 and y >= self.y + 210:
            self.delete()

    def delete(self):
        self.deleted = True

class UpdateStatButton:
    def __init__(self, player, value, type, x, y, min):
        self.player = player
        self.value = value
        self.x = x
        self.y = y
        self.min = min
        self.image = pg.Surface((28, 28))
        self.image.fill(c.LIGHTGREY)
        self.rect = self.image.get_rect()
        self.type = type

    def draw(self):
        self.player.image.blit(self.image, self.image.get_rect(topleft=(self.x, self.y)))
        font = c.get_font(28)
        arrowtext = None
        if self.value == 1:
            arrowtext = font.render("^", False, c.BLACK)
        elif self.value == -1:
            arrowtext = font.render("v", False, c.BLACK)
        else:
            arrowtext = font.render("what the #$@* is going on here???", False, c.BLACK)
        self.player.image.blit(arrowtext, arrowtext.get_rect(topleft=(self.x+10, self.y+5)))

    def clicked(self, mousex, mousey):
        cx, cy = self.player.x, self.player.y
        if self.rect.collidepoint(mousex-cx-self.x, mousey-cy-self.y):
            self.update_value()

    def update_value(self):
        if self.player.char_number_variables[self.type] + max(self.value, 0) > self.min and self.player.sp <= c.MAX_SP and self.player.sp - min(self.value, 0) > 0:
            self.player.char_number_variables[self.type] += self.value
            self.player.sp -= self.value

def main_menu():
    running = True
    while running:
        SCREEN.fill(c.BLACK)

        start_font = c.get_font(32)
        start_button = Button((c.WIDTH/2)-200, (c.HEIGHT/2)-50, 400, 100, start_font, "Start", False, SCREEN, SCREEN.get_rect())

        mouse_pos = pg.mouse.get_pos()
        start_hovering = False

        if mouse_pos != None:
            if start_button.hovering(mouse_pos):
                start_button.set_color(c.LIGHTGREY)
                start_hovering = True
            else:
                start_button.set_color(c.WHITE)
                start_hovering = False

        start_button.draw()

        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
                pg.quit()
            if event.type == pg.MOUSEBUTTONUP:
                if start_hovering:
                    running = False
                    player_creation()

        pg.display.update()

playerviews = []

def player_creation():
    char_cont_scroll = 0

    titlefont = c.get_font(42)
    font = c.get_font(32)

    create_button = Button(40, 60, 300, 80, font, "Create player", False, SCREEN, SCREEN.get_rect())
    start_game_button = Button(360, 60, 300, 80, font, "Start game", False, SCREEN, SCREEN.get_rect())

    exitbox = pg.Surface((50, 50))
    exitbox.fill((255, 72, 59))
    x = font.render("X", False, c.BLACK)

    buttons = [create_button, start_game_button]

    players_container = pg.Surface((c.WIDTH-80, c.HEIGHT-200))
    players_container.fill(c.WHITE)
    players_container_rect = players_container.get_rect(topleft=(40, 160))

    charhovering = None
    charselected = None

    running = True

    button_hovering = None

    errormsg = None

    while running:
        SCREEN.fill((100, 200, 255))
        players_container.fill(c.WHITE)

        SCREEN.blit(exitbox, exitbox.get_rect(topright=(c.WIDTH, 0)))
        SCREEN.blit(x, x.get_rect(topright=(c.WIDTH-20, 10)))

        mouse_pos = pg.mouse.get_pos()
        
        titletext = titlefont.render("Player creation", True, c.BLACK)
        titlerect = titletext.get_rect(topleft=(40,20), size=(300, 100))
        SCREEN.blit(titletext, titlerect)

        if errormsg != None:
            errorwords = errormsg.split(' ')
            if len(errorwords) > 12:
                errortext1 = ' '.join(errorwords[0:12])
                errortext2 = ' '.join(errorwords[12:])
                errorfont1 = font.render(errortext1, False, c.BLACK)
                errorfont2 = font.render(errortext2, False, c.BLACK)
                SCREEN.blit(errorfont1, errorfont1.get_rect(topleft=(720, 80)))
                SCREEN.blit(errorfont2, errorfont2.get_rect(topleft=(720, 110)))
            else:
                errorfont = font.render(errormsg, False, c.BLACK)
                SCREEN.blit(errorfont, errorfont.get_rect(topleft=(720, 80)))

        button_hovering = None
        charhovering = None

        for button in buttons:
            button.draw()
            if button.hovering(mouse_pos):
                button_hovering = button

        mouse_pos = pg.mouse.get_pos()

        col = 20
        row = 20

        for char in playerviews:
            if char.deleted:
                playerviews.remove(char)
                del char
                continue
            if char != charselected:
                char.deselect()
            char.set_xy(col, row)
            char.draw(players_container, char_cont_scroll)
            col += 280
            if col > c.WIDTH - 240:
                col = 20
                row += 280
            char.check_hovering(mouse_pos)
            if char.get_hovering():
                charhovering = char

        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
                pg.quit()
            if event.type == pg.MOUSEBUTTONUP:
                if button_hovering == create_button: #if the create player button is clicked on
                    if len(playerviews) < c.max_players:
                        playerviews.append(PlayerStatsView())
                elif button_hovering == start_game_button:
                    errormsg = check_players()
                    if errormsg == None:
                        running = False
                else:
                    if charhovering != None:
                        charselected = charhovering
                        charhovering.select()
                    if charselected == charhovering and charselected != None: #if we are clicking somewhere on the player which is selected
                        charselected.click_updatestatbtn(mouse_pos)
                if mouse_pos[0] >= c.WIDTH-50 and mouse_pos[1] <= 50:
                    running = False
                    pg.quit()
            if event.type == pg.MOUSEWHEEL:
                #char_cont_scroll += event.y * 10
                #char_cont_scroll = min(0, char_cont_scroll)
                pass
            if event.type == pg.KEYDOWN:
                if charselected != None:
                    if event.key == pg.K_BACKSPACE:
                        charselected.remove_from_name()
                    elif event.key == pg.K_SPACE:
                        charselected.add_to_name(' ')
                    else:
                        charselected.add_to_name(pg.key.name(event.key))

        SCREEN.blit(players_container, players_container_rect)

        pg.display.flip()
    game_loop()

def check_players():
    if len(playerviews) == 0:
        return "You forgot to add players bud"
    elif len(playerviews) == 1:
        return "How do you expect to have a game with just one player?"
    playernames = []
    playerteams = []
    for player in playerviews:
        playernames.append(player.name)
        playerteams.append(player.side)
    if len(set(playerteams)) == 1:
        if playerteams[0] == 0:
            return "There must be at least 1 player on the right team"
        elif playerteams[0] == 1:
            return "There must be at least 1 player on the left team"
        else:
            return "um"
    return None

def victory_screen(losing_side):
    running = True
    font = c.get_font(40)
    while running:
        SCREEN.fill(c.BLACK)
        endtext = font.render("The " + c.sides[(losing_side.side + 1) % 2] + " side won!", True, c.WHITE)
        SCREEN.blit(endtext, endtext.get_rect(center=(c.WIDTH/2, c.HEIGHT/2)))
        pg.display.update()

        for event in pg.event.get():
            if event.type == pg.QUIT:
                running = False
                pg.quit()
            if event.type == pg.MOUSEBUTTONUP:
                main_menu()

def game_loop():
    g = Game()
    g.new()
    losing_side = g.run()
    victory_screen(losing_side)

pg.init()
main_menu()
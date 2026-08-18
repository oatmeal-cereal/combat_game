from flask import Flask, request, render_template, session
from flask_socketio import SocketIO, send, emit
import json
import os
import random
import socket as soc
from comb_classes import Player, Weapon, Move

HOST = '0.0.0.0'
PORT = 9999

html_path = os.getcwd() + "/html/"

web_fn = "comb_web.html"

app=Flask(__name__, template_folder=html_path, static_folder=html_path)
app.config['SECRET_KEY'] = 'sisrisoss'
socket = SocketIO(app, manage_session=False)

katana = Weapon(5, 1)
poison_pliers = Weapon(2, 1)
pistol = Weapon(2, 1)
machine_gun = Weapon(1, 3)

@app.route('/')
def front_page():
    session['playerinfo'] = []
    session['playerqueue'] = []
    session['leftplayers'] = []
    session['rightplayers'] = []
    session['selectedplayer'] = None
    session.modified = True
    return render_template(web_fn)

@app.route('/addplayer', methods=['GET', 'POST'])
def createplayer():
    players_list = session['playerinfo']
    newplayer = Player("", 0, 0, 0, 10, "left", 30)
    players_list.append(newplayer)
    session['playerinfo'] = players_list
    session.modified = True
    return "success or sum shit"

@app.route('/updateplayerstats', methods=['GET', 'POST'])
def updateplayer():
    data = request.get_data()
    data = json.loads(data)
    playerindex = int(data['playerindex'])
    statindex = int(data['statindex'])
    sign = data['sign']

    player = session['playerinfo'][playerindex]

    if sign == 'plus':
        if player[7] > 0:
            player[statindex] += 1
            player[7] -= 1
            if statindex == 4:
                player[5] += 1
    elif sign == 'minus':
        if player[statindex] > 0:
            player[statindex] -= 1
            player[7] += 1
            if statindex == 4:
                player[5] -= 1

    session['playerinfo'][playerindex] = player
    session.modified = True

    return json.dumps({'new_stat_value': player[statindex], 'new_stat_pts_value': player[7]})

@app.route('/updateplayername', methods=['GET', 'POST'])
def updateplayername():
    data = request.get_data()
    data = json.loads(data)
    playerindex = int(data['playerindex'])
    name = data['name']

    player = session['playerinfo'][playerindex]
    player[0] = name
    session['playerinfo'][playerindex] = player
    session.modified = True

    return ""

@app.route('/updateplayerside', methods=['GET', 'POST'])
def updateplayerside():
    data = request.get_data()
    playerindex = json.loads(data)

    player = session['playerinfo'][playerindex]
    if player[6] == "left":
        player[6] = "right"
    elif player[6] == "right":
        player[6] = "left"

    session['playerinfo'][playerindex] = player
    session.modified = True

    return json.dumps(player[6])

@app.route('/checkplayerconditions', methods=['GET', 'POST'])
def checkplayerconditions():
    players = session['playerinfo']

    leftcount = 0
    rightcount = 0

    names = []

    for p in players:
        names.append(p[0])
        if p[6] == "left":
            leftcount += 1
        else:
            rightcount += 1

    if len(players) == 0:
        return "You forgot to add players bud..."
    if len(players) == 1:
        return "How do you expect to have a game with just one player?"
    if leftcount == 0:
        return "There must be at least one player on the left team"
    if rightcount == 0:
        return "There must be at least one player on the right team"
    
    nameset = set(names)
    if len(names) != len(nameset):
        return "Every player must have a unique name"
    
    return ""


@app.route('/getplayers', methods=['GET', 'POST'])
def getplayers():
    players = session['playerinfo']
    return json.dumps(players)

@app.route('/getplayerinfo', methods=['GET', 'POST'])
def getplayerinfo():
    data = request.get_data()
    name = json.loads(data)

    players = session['playerinfo']

    for p in players:
        if p[0] == name:
            return json.dumps([p[1], p[2], p[4], p[5]])

'''    
@app.route('/sendselectedplayer', methods=['GET', 'POST'])
def sendselectedplayer():
    data = "fart"
    session['selectedplayer'] = None
    session.modified = True
    if request.method == 'POST':
        data = request.get_data()
        data = json.loads(data)
        session['selectedplayer'] = data
        session.modified = True
        return str(data)
    return str(data)
'''

@app.route('/createplayers', methods=['GET', 'POST'])
def playgame():
    session['rightplayers'] = []
    session['leftplayers'] = []

    player_queue = []

    players = session['playerinfo']

    for p in players:
        newplayer = p[0]
        player_queue.append(newplayer)
        if p[6] == "left":
            session['leftplayers'].append(newplayer)
        else:
            session['rightplayers'].append(newplayer)

    random.shuffle(player_queue)

    session['playerqueue'] = player_queue
    session.modified = True
    app.logger.info(session['playerqueue'])

    return "success"

@app.route('/getplayerturn', methods=['GET', 'POST'])
def getplayerturn():
    player_queue = session['playerqueue']
    app.logger.info(player_queue)
    left_players = session['leftplayers']
    right_players = session['rightplayers']
    player = player_queue[0]
    if player in left_players:
        return json.dumps({'player': player, 'side': 'left'})
    else:
        return json.dumps({'player': player, 'side': 'right'})

@app.route('/playermakesmove', methods=['GET', 'POST'])
def playermakesmove():
    player_queue = session['playerqueue']
    left_players = session['leftplayers']
    right_players = session['rightplayers']
    playerinfo = session['playerinfo']

    players = []

    for p in player_queue:
        for i in playerinfo:
            if p == i[0]:
                newplayer = Player(p[0], p[1], p[2], p[3], p[4], p[5])
                players.append(newplayer)

    player = players[0]

    socket.emit('updateturn', {'name': player.name, 'side': player.side})
    enemies = None
    if player.side == "left":
        enemies = right_players
    else:
        enemies = left_players
    choice = -1
    
    choice = int(choice)
    app.logger.info(choice)
    enemies[choice].take_wpn_damage(player.get_weapon().get_base_dmg(), player.get_weapon().count, player.get_muscle())
    for p in players:
        if p[0] == enemies[choice].name:
            p[4] = enemies[choice].get_hp()
    if enemies[choice].get_hp() <= 0:
        for p in player_queue:
            if p.name == enemies[choice].name:
                player_queue.remove(p)
        enemies.remove(enemies[choice])

if __name__ == '__main__':
    app.run(debug = True)
            
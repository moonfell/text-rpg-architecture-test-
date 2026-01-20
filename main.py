import time

BLACK   = "\033[30m"
RED     = "\033[31m"
GREEN   = "\033[32m"
YELLOW  = "\033[33m"
BLUE    = "\033[34m"
MAGENTA = "\033[35m"
CYAN    = "\033[36m"
WHITE   = "\033[37m"
RESET   = "\033[0m"

pl1 = None
Stack = ['main menu']

def add_to_stack(state):
    if state != current_state():
        Stack.append(state)

def back():
    if len(Stack) > 1:
        Stack.pop()

def current_state():
    if len(Stack) == 0:
        return None
    return Stack[-1]

IDlist = [None] * 100

TechList = {
    'base attack': {'dmg_mp': 1, 'mana': 0},
    'strong attack': {'dmg_mp': 2, 'mana': 5},
}

ClassList = {
    'warrior':{'max_hp':20, 'max_mana':10, 'atk':5, 'arm':2, 'spd':5, 'tech':['base attack', 'strong attack']}
}

EnemyList = {
    'rat':{'max_hp':10, 'max_mana':5, 'atk':3, 'arm':0, 'spd':4, 'tech':['base attack']},
}

EntityList = ClassList | EnemyList

class War:
    def __init__(self):
        self.TurnID = 0
        self.initiate = []
        self.action_count = 0
        self.EnemySlots = {
    '1': None,
    '2': None,
    "3": None
        }

class Character:
    def __init__(self, name, id):
        self.name = name
        self.id = id
        self.effect = []
        self.max_hp = EntityList[self.name]['max_hp']
        self.cur_hp = self.max_hp
        self.max_mana = EntityList[self.name]['max_mana']
        self.cur_mana = self.max_mana
        self.atk = EntityList[self.name]['atk']
        self.arm = EntityList[self.name]['arm']
        self.tech = EntityList[self.name]['tech']
        self.spd = min(EntityList[self.name]['spd'], 10)
        self.action = max(10 - self.spd, 0)
        self.target = None

    def TakeDamage(self, damage):
        self.cur_hp -= max(damage - self.arm, 1)
        if self.cur_hp <= 0:
            self.death()

    def alive(self):
        if self.cur_hp > 0:
            return True
        else: return False

    def death(self):
        if self.name in ClassList:
            print('lose')
            Stack.append('game menu')
        elif self in [battle.EnemySlots[i] for i in battle.EnemySlots]:
            for i in battle.EnemySlots:
                if battle.EnemySlots[i] == self:
                    battle.EnemySlots[i] = None

    def cast(self, spell):
        if self.cur_mana >= TechList[spell]['mana'] and spell in self.tech:
            IDlist[self.target].TakeDamage(TechList[spell]['dmg_mp']*self.atk)
            self.cur_mana -= TechList[spell]['mana']

        elif self.cur_mana < TechList[spell]['mana'] and spell in self.tech:
            if self.name in ClassList: print('not enough mana')
        else:
            if self.name in ClassList: print('no spell')

    def attack(self):
        if self.name in ClassList:
            return PlayerTurnStart()
        elif self.name in EnemyList:
            return EnemyTurn(self)
        return None

def add_enemy(name):
    for i in battle.EnemySlots:
        if battle.EnemySlots[i] is None:
            battle.EnemySlots[i] = CharCreate(name)
            break

def CharCreate(name:str):
    if name in EntityList:
            id1 = int(IDlist.index(None))
            char = Character(name, id1)
            IDlist[id1] = char
            return char
    return None

def show_enemies(enemies):
    for slot, enemy in enemies.items():
        name = enemy.name if enemy else "empty"
        print(f"{slot}> {name}")

def EnemyTurn(enemy):
    if enemy != None:
        enemy.target = pl1.id
        enemy.cast('base attack')
    Info()

def PlayerTurnStart():
    Info()
    add_to_stack('enemy choose')

def ChooseEnemy(enemies):
    show_enemies(enemies)
    while True:
        enemy = input('choose enemy >')
        if enemy in enemies and enemies[enemy] is not None:
            pl1.target = enemies[enemy].id
            return add_to_stack('spell choose')
        elif enemy in CommandList:
            if enemy == 'back':
                return CommandList[enemy]()
            else:
                CommandList[enemy]()
        else:
            print('unknown enemy or command')

def ChooseSpell():
    while True:
        chosen_spell = input('choose spell ' + str(pl1.tech) + ' > ')
        if chosen_spell in pl1.tech:
            pl1.cast(chosen_spell)
            return add_to_stack('battle prog')
        elif chosen_spell in CommandList:
            if chosen_spell == 'back':
                return CommandList[chosen_spell]()
            else:
                CommandList[chosen_spell]()
        elif chosen_spell.isdigit():
            if int(chosen_spell) <= len(pl1.tech):
                pl1.cast(pl1.tech[int(chosen_spell) - 1])
                return add_to_stack('battle prog')
        else:
            print('unknown spell or command')

def chooseClass():
    global pl1
    while True:
        pl_class = input('выберите класс ' + str(ClassList)).strip().lower()
        if pl_class in ClassList:
            pl1 = CharCreate(pl_class)
            return add_to_stack('game menu')
        elif pl_class in CommandList:
            if pl_class == 'back':
                return CommandList[pl_class]()
            else:
                CommandList[pl_class]()
        else:
            print('unknown class or command')

def BattleSpeed(battle):
    AttackTurn = []
    pl1.action -= 1
    if pl1.action == 0:
        AttackTurn.append(pl1.id)
        pl1.action = 10 - pl1.spd
    for j in battle.EnemySlots:
        if battle.EnemySlots[j] != None:
            battle.EnemySlots[j].action -= 1
            if battle.EnemySlots[j].action == 0:
                AttackTurn.append(battle.EnemySlots[j].id)
                battle.EnemySlots[j].action = 10 - battle.EnemySlots[j].spd
    return AttackTurn

def BattleSpeedShow(AttackTurn):
    AttackTurnShow = [[] for i in range(10)]
    for i in range(10):
        if len(AttackTurn[i]) > 0:
            for j in range(len(AttackTurn[i])):
                AttackTurnShow[i].append(IDlist[AttackTurn[i][j]].name)
    return print(AttackTurnShow)

def ShowStack():
    for i in Stack:
        print(i)

def start():
    while True:
        com = GetCommand()
        if com == 'start':
            return add_to_stack('class menu')
        else:
            print('no')

def helpComm():
    for i in CommandList:
        print(i)

def Info():
    print((GREEN + pl1.name + RESET), 'hp:', str(pl1.cur_hp) + '/' + str(pl1.max_hp), ', atk:', pl1.atk, ', def:',
          pl1.arm, ', mana:',
          str(pl1.cur_mana) + '/' + str(pl1.max_mana), ' spd:', pl1.spd)
    for i in battle.EnemySlots:
        if battle.EnemySlots[i] != None:
            print((RED + battle.EnemySlots[i].name + RESET), 'hp:',
                  str(battle.EnemySlots[i].cur_hp) + '/' + str(battle.EnemySlots[i].max_hp), ', atk:', battle.EnemySlots[i].atk
                  , ', def:', battle.EnemySlots[i].arm, ', mana:',
                  str(battle.EnemySlots[i].cur_mana) + '/' + str(battle.EnemySlots[i].max_mana), ' ,spd:', battle.EnemySlots[i].spd)

def BattleStart(battle):
    add_enemy('rat')
    battle.TurnID = 1
    battle.action_count = 0
    battle.initiate = []
    add_to_stack('battle prog')

def Battle(battle):
    if pl1.alive() and any(battle.EnemySlots[i].alive() for i in battle.EnemySlots if battle.EnemySlots[i] is not None):
        if battle.action_count == 0:
            print('Turn ' + str(battle.TurnID))

        while len(battle.initiate) < 10:
            battle.initiate.append(BattleSpeed(battle))
        BattleSpeedShow(battle.initiate)
        time.sleep(0.5)

        for i in battle.initiate.pop(0):
            IDlist[i].attack()
        battle.action_count += 1

        if battle.action_count == 10:
            if pl1.cur_mana < pl1.max_mana:
                pl1.cur_mana = min(pl1.cur_mana + 1, pl1.max_mana)
            for i in battle.EnemySlots:
                if battle.EnemySlots[i] != None:
                    if battle.EnemySlots[i].cur_mana < battle.EnemySlots[i].max_mana:
                        battle.EnemySlots[i].cur_mana = min(battle.EnemySlots[i].cur_mana + 1, battle.EnemySlots[i].max_mana)
            print('Turn end')
            battle.action_count = 0
            battle.TurnID += 1
    else:
        print('victory')
        print('end of a battle')
        return add_to_stack('game menu')

CommandList = {
    'start': start,
    'exit': exit,
    'back': back,
    'show stack': ShowStack,
    'help': helpComm,
    'info': Info,
}

def GameMenu():
    while Stack[-1] == 'game menu':
        wwid = input('battle/explore(no)/craft(no)')
        if wwid in ['battle', 'explore', 'craft']:
            return add_to_stack(wwid)
        elif wwid in CommandList:
            return CommandList[wwid]()
        else:
            continue

def GetCommand():
    while True:
        cmd = input('> ').strip().lower()
        if cmd in CommandList:
            break
        else:
            print('unknown command')
    return cmd

StateList = {
    'main menu': lambda: start(),
    'class menu': lambda: chooseClass(),
    'game menu': lambda: GameMenu(),
    'battle': lambda: BattleStart(battle),
    'battle prog': lambda: Battle(battle),
    'enemy choose': lambda: ChooseEnemy(battle.EnemySlots),
    'spell choose': lambda: ChooseSpell(),
}

if __name__ == '__main__':
    battle = War()
    while True:
        StateList[Stack[-1]]()
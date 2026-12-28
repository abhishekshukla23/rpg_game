class Weapon:
    def __init__(self,name,bonus_attack):
        self.name=name
        self.bonus_attack=bonus_attack
        
    def __str__(self):
        return" {} (+{} ATK)".format(self.name,self.bonus_attack)
    
    
class Armor:
    def __init__(self,name,bonus_defense):
        self.name=name
        self.bonus_defense=bonus_defense
        
    def __str__(self):
        return "{} (+{} DEF)".format(self.name, self.bonus_defense)
        
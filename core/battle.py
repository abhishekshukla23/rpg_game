import random
from core.items import Inventory
class BattleEngine:
    def __init__(self,heroes,enemies,inventory=None):
        self.heroes=heroes
        self.enemies=enemies
        self.inventory=inventory if inventory is not None else Inventory()
        
    def get_alive_heroes(self):
        return [hero for hero in self.heroes if hero.is_alive()]
    
    
    def get_alive_enemies(self):
        return [enemy for enemy in self.enemies if enemy.is_alive()]
        
    
    def is_battle_over(self):
        return not self.get_alive_heroes() or not self.get_alive_enemies()
        
        
        
    def get_winner(self):
         if not self.get_alive_enemies():
             return "heroes"
         if not self.get_alive_heroes():
             return "enemies"
         
         return None
    
    def perform_basic_attack(self,attacker,target):
        if not attacker.is_alive() or not target.is_alive():
            return ""
        dmg=attacker.basic_attack(target)
        return f"{attacker.name} attacks {target.name} for {dmg} damage!"
        
        
    def perform_skill(self,attacker,skill,target):
        if not attacker.is_alive():
            return ""
        
        return attacker.use_skill(skill,target)
        
    def perform_enemy_turn(self,enemy):
        if not enemy.is_alive():
            return ""
        if enemy.ai:
            return enemy.ai.act(enemy,self)
        
        alive_heroes=self.get_alive_heroes()
        if not alive_heroes:
            return ""
        
        target=random.choice(alive_heroes)
        return self.perform_basic_attack(enemy,target)
    
    def perform_item(self,item,target):
        return self.inventory.use_item(item,target)
    
    def start_turn(self,character):
        stunned=character.is_stunned()
        messages=character.process_effects()
        return stunned,messages
            
             
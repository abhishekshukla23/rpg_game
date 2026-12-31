import random
from abc import ABC,abstractmethod

class AIStrategy(ABC):
    @abstractmethod
    def act(self,enemy,engine):
        pass
    
            
class RandomAI(AIStrategy):
    def act(self, enemy, engine):
        alive_heroes=engine.get_alive_heroes()
        if(len(alive_heroes)==0):
            return ""
        hero=random.choice(alive_heroes)
        return engine.perform_basic_attack(enemy,hero)
            

class AggressiveAI(AIStrategy):
    def act(self, enemy, engine):
        alive_heroes=engine.get_alive_heroes()
        if(len(alive_heroes)==0):
                    return ""
        hero=min(alive_heroes,key=lambda h:h.hp)
        return engine.perform_basic_attack(enemy,hero)
                    
class DefensiveAI(AIStrategy):
    def act(self, enemy, engine):
        
     if enemy.hp<enemy.max_hp*0.4:
         enemy.heal(15)
         return f"{enemy.name} healed upto {enemy.hp}"
     else:
        return RandomAI().act(enemy,engine)
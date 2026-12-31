from abc import ABC,abstractmethod

class StatusEffect(ABC):
    def __init__(self,name,duration):
        self.name=name
        self.duration=duration
        super().__init__()
    
    def isExpired(self):
        return self.duration<=0
    
    @abstractmethod
    
    def apply_turn(self,target):
       self.duration-=1
       return f"{self.name} is occuring  "
       
    
class Poison(StatusEffect):
    def __init__(self, name="Poison", duration=3,damage_per_turn=8):
        self.damage_per_turn=damage_per_turn
        super().__init__(name, duration)
        
    def apply_turn(self, target):
        target.hp=max(0,target.hp-self.damage_per_turn)
        super().apply_turn(target)
        return f"{self.name} attacked {target.name}"
    
class Stun(StatusEffect):
    def __init__(self, name="Stun", duration=1):
        
        super().__init__(name, duration)
        
    def apply_turn(self, target):
        super().apply_turn(target)
        return f"{target.name} is stunned and skips their turn!"


class Shield(StatusEffect):
    def __init__(self, name="Shield", duration=2,bonus_defense=5):
        self.bonus_defense=bonus_defense
        super().__init__(name, duration)
        
    def apply_turn(self, target):
        super().apply_turn(target)
        return f"{target.name}'s shield is active (+{self.bonus_defense} DEF, {self.duration} turns left)."


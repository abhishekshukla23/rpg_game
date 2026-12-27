from abc import ABC,abstractmethod
class Skill(ABC):
    
    def __init__(self,name,mp_cost):
        self.name=name
        self.mp_cost=mp_cost
    
    @abstractmethod
    def use(self,user,target):
        pass
        
    def can_use(self,user):
        return user.mp>=self.mp_cost
    
    
class AttackSkill(Skill):
    
    def __init__(self, name, mp_cost,multiplier):
        self.multiplier=multiplier
        super().__init__(name, mp_cost)
        
    def use(self, user, target):
        damage=int(user.get_total_attack()*self.multiplier)
        target.take_damage(damage)
        return f"{user.name} uses {self.name} on {target.name}!"
        
        
        
        
        
        
class HealSkill(Skill):
    def __init__(self, name, mp_cost,heal_amount):
        self.heal_amount=heal_amount
        super().__init__(name, mp_cost)
        
        
    def use(self, user, target):
        target.heal(self.heal_amount)
        return f"{user.name} uses {self.name} on {target.name} and restores {self.heal_amount} HP!"
        
        


class DrainSkill(Skill):
    
    def __init__(self, name, mp_cost,multiplier):
        self.multiplier=multiplier
        super().__init__(name, mp_cost)
        
    def use(self, user, target):
        damage=int(user.get_total_attack()*self.multiplier)
        target.take_damage(damage)
        user.heal(damage//2)
        
        return f"{damage} damage done by {user.name} and healed {damage//2}"
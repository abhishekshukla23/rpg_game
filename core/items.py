from abc import ABC,abstractmethod


class Item(ABC):
    def __init__(self,name):
        self.name=name
        super().__init__()
    @abstractmethod
    
    def use(self,target):
        pass
    
    
class HealthPotion(Item):
    def __init__(self, name="Health Potion",heal_amt=40):
        self.heal_amt=heal_amt
        super().__init__(name)
    def use(self, target):
        target.heal(self.heal_amt)
        return f"{target.name} uses {self.name} and recovers {self.heal_amt} HP!"
    
class ManaPotion(Item):
    def __init__(self, name="Mana Potion",mp_amt=25):
        self.mp_amt=mp_amt
        super().__init__(name)
        
    def use(self, target):
        target.restore_mp(self.mp_amt)
        return  f"{target.name} uses {self.name} and restores {self.mp_amt} MP!"
    
class Inventory():
    def __init__(self,items=None):
        self.items=items if items is not None else []
        
    def add_item(self,item):
        self.items.append(item)
        
    def is_empty(self):
        return len(self.items)==0
    
    def use_item(self,item,target):
        if item not in self.items:
            return f"Item not found in inventory!"
        msg=item.use(target)
        self.items.remove(item)
        return msg
        
import random
from core.equipment import Weapon, Armor

class Character:
    
    def __init__(self,name,hp,attack,mp=0):
        self.effects=[]
        self.hp=hp
        self.attack=attack
        self.name=name
        self.weapon=None
        self.armor=None
        self.max_mp=mp
        self.mp=mp
        self.skills=[]
        self.max_hp=hp
        
        
    def take_damage(self,amount):
        reduced=max(0,amount-self.get_total_defense())
        self.hp=max(0,self.hp-reduced)
        
    def is_alive(self):
        return self.hp>0
    
    def basic_attack(self,target):
        target.take_damage(self.get_total_attack())
        return self.get_total_attack()
    
    def get_total_attack(self):
        if self.weapon:
            return self.attack+self.weapon.bonus_attack
        else:
            return self.attack
    def equip_weapon(self,weapon):
        self.weapon=weapon
    
    def equip_armor(self,armor):
        self.armor=armor
        
    def get_total_defense(self):
       armor_def = self.armor.bonus_defense if self.armor else 0
       effect_def = sum(getattr(e, "bonus_defense", 0) for e in self.effects)
       return armor_def + effect_def

    def heal(self,amount):
        self.hp=min(self.max_hp,self.hp+amount)
        
    def add_skill(self,skill):
        self.skills.append(skill)
        
    def use_skill(self,skill,target):
        if not skill.can_use(self):
            return f"{self.name} doesn't have enough MP for {skill.name}!"
        
        self.mp=max(0,self.mp-skill.mp_cost)
        
        return skill.use(self,target)
    def restore_mp(self,amount):
        self.mp=min(self.max_mp,self.mp+amount)
        
    def add_effect(self,effect):
        self.effects.append(effect)
        
    def is_stunned(self):
        return any(e.name=="Stun" for e in self.effects)
    
    def process_effects(self):
        messages=[]
        for effect in self.effects[:]:
            messages.append(effect.apply_turn(self))
            if effect.isExpired():
                self.effects.remove(effect)
            
               
        return messages
            
        
class Warrior(Character):
    
    def __init__(self,name,hp=120,attack=18,defense=5,mp=20):
        super().__init__(name,hp,attack,mp)
        self.defense=defense
        
        
    def get_total_defense(self):
        return self.defense+super().get_total_defense()
        
class Mage(Character):
    def __init__(self,name, hp=80, attack=10,mp=50):
        super().__init__(name,hp,attack,mp)
        
    def cast_fireball(self,target):
        cost=15
        if self.mp<cost:
            return 0
        self.mp-=cost
        damage=self.get_total_attack()*3
        target.take_damage(damage)
        return damage
    
    
    
class Archer(Character):
    
    def __init__(self, name, hp=90, attack=15,crit_chance=0.25,mp=20):
        self.crit_chance=crit_chance
        super().__init__(name, hp, attack,mp)
    
    
    def basic_attack(self, target):
        if(random.random()<self.crit_chance):
            damage=2*self.get_total_attack()
            target.take_damage(damage)
            return damage
        
        return super().basic_attack(target)
    
    
    
class Enemy(Character):
    def __init__(self, name,hp=60, attack=10,xp_reward=25,ai=None):
        super().__init__(name, hp, attack)
        self.xp_reward=xp_reward
        self.ai=ai
        
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
    
if __name__ == "__main__":
    hero = Warrior("Aria")
    sword = Weapon("Iron Sword", 10)
    shield = Armor("Wooden Shield", 3)
    goblin = Enemy("Goblin")

    hero.equip_weapon(sword)
    hero.equip_armor(shield)

    print("ATK:", hero.get_total_attack())    # Expect 28 (18 + 10)
    print("DEF:", hero.get_total_defense())   # Expect 8  (5 + 3)

    dmg = hero.basic_attack(goblin)
    print(f"Aria hits for {dmg}! Goblin HP: {goblin.hp}/{goblin.max_hp}")  # Expect 28 -> 32/60

    hero.take_damage(5)
    print(f"Weak hit (5 vs 8 DEF) Aria HP: {hero.hp}/{hero.max_hp}")       # Expect 120/120 (no healing!)

    hero.take_damage(20)
    print(f"Normal hit (20 vs 8 DEF) Aria HP: {hero.hp}/{hero.max_hp}")    # Expect 108/120 (12 dmg, not 15 or 7!)
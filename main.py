import sys

from core.ai import AggressiveAI, DefensiveAI
from core.battle import BattleEngine
from core.characters import Archer, Enemy, Mage, Warrior
from core.effects import Poison, Shield
from core.equipment import Armor, Weapon
from core.items import HealthPotion, Inventory, ManaPotion
from core.skills import AttackSkill, DrainSkill, HealSkill
from ui.pygame_ui import run_battle_pygame
from ui.ui import run_battle


def build_engine():
    # Create heroes
    aria = Warrior("Aria")
    lyra = Mage("Lyra")
    robin = Archer("Robin")

    # Equip weapons and armor
    aria.equip_weapon(Weapon("Iron Sword", bonus_attack=10))
    aria.equip_armor(Armor("Wooden Shield", bonus_defense=3))
    lyra.equip_weapon(Weapon("Oak Staff", bonus_attack=5))
    robin.equip_weapon(Weapon("Longbow", bonus_attack=8))

    # Add skills
    aria.add_skill(AttackSkill("Power Strike", mp_cost=10, multiplier=1.8))
    lyra.add_skill(AttackSkill("Fireball", mp_cost=15, multiplier=3.0))
    lyra.add_skill(HealSkill("Heal", mp_cost=12, heal_amount=35))
    robin.add_skill(DrainSkill("Life Drain", mp_cost=10, multiplier=1.5))

    # Create enemies
    goblin = Enemy("Goblin", hp=60, attack=12, xp_reward=25, ai=DefensiveAI())
    orc = Enemy("Orc", hp=90, attack=16, xp_reward=45, ai=AggressiveAI())

    # Starter status effects
    aria.add_effect(Shield())
    orc.add_effect(Poison())

    # Shared party inventory
    inventory = Inventory([HealthPotion(), HealthPotion(), ManaPotion()])

    return BattleEngine([aria, lyra, robin], [goblin, orc], inventory=inventory)


def main():
    if "--cli" in sys.argv:
        run_battle(build_engine())
    else:
        run_battle_pygame(build_engine(), rebuild_engine=build_engine)


if __name__ == "__main__":
    main()

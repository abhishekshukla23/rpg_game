from core.battle import BattleEngine
from core.characters import Archer, Enemy, Mage, Warrior
from core.equipment import Armor, Weapon
from core.skills import AttackSkill, DrainSkill, HealSkill
from ui.ui import run_battle


def main():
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
    enemies = [
        Enemy("Goblin", hp=60, attack=12, xp_reward=25),
        Enemy("Orc", hp=90, attack=16, xp_reward=45),
    ]

    # Start battle
    engine = BattleEngine([aria, lyra, robin], enemies)
    run_battle(engine)


if __name__ == "__main__":
    main()

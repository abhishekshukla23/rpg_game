from core.skills import HealSkill


def _format_effects(character):
    if not character.effects:
        return ""
    names = ", ".join(e.name for e in character.effects)
    return f" [{names}]"


def show_status(engine):
    print("---Heroes---")
    for hero in engine.heroes:
        if hero.is_alive():
            print(f"{hero.name}, HP: {hero.hp}/{hero.max_hp}, MP: {hero.mp}/{hero.max_mp}{_format_effects(hero)}")
        else:
            print(f"{hero.name} - DEFEATED")
    print("---Enemies---")
    for enemy in engine.enemies:
        if enemy.is_alive():
            print(f"{enemy.name}, HP: {enemy.hp}/{enemy.max_hp}{_format_effects(enemy)}")
        else:
            print(f"{enemy.name} - DEFEATED")
            
            
            
def choose_from_list(items, label):
    print(label)
    for i, item in enumerate(items, start=1):
        print(f"{i}. {item.name}")

    while True:
        try:
            choice = int(input("Enter choice: "))
            if 1 <= choice <= len(items):
                return items[choice - 1]
            else:
                print("Invalid choice! Try again.")
        except ValueError:
            print("Please enter a valid number.")
    
    
def hero_turn(engine, hero):
    print(f"\n--- {hero.name}'s turn (HP: {hero.hp}/{hero.max_hp} | MP: {hero.mp}/{hero.max_mp}){_format_effects(hero)} ---")
    print("1. Attack")
    if hero.skills:
        print("2. Use Skill")
    if not engine.inventory.is_empty():
        print("3. Use Item")

    while True:
        choice = input("Choose action: ").strip()
        if choice == "1":
            target = choose_from_list(engine.get_alive_enemies(), "Choose an enemy:")
            msg = engine.perform_basic_attack(hero, target)
            print(msg)
            return
        elif choice == "2" and hero.skills:
            skill = choose_from_list(hero.skills, "Choose a skill:")
            if isinstance(skill, HealSkill):
                target = choose_from_list(engine.get_alive_heroes(), "Choose a hero to heal:")
            else:
                target = choose_from_list(engine.get_alive_enemies(), "Choose an enemy:")
            msg = engine.perform_skill(hero, skill, target)
            print(msg)
            return
        elif choice == "3" and not engine.inventory.is_empty():
            item = choose_from_list(engine.inventory.items, "Choose an item:")
            target = choose_from_list(engine.get_alive_heroes(), "Choose a hero:")
            msg = engine.perform_item(item, target)
            print(msg)
            return
        else:
            print("Invalid choice! Try again.")


def run_battle(engine):
    turn = 1
    while not engine.is_battle_over():
        print(f"\n=== Turn {turn} ===")
        show_status(engine)

        for hero in engine.get_alive_heroes():
            if engine.is_battle_over():
                break
            stunned, msgs = engine.start_turn(hero)
            for msg in msgs:
                print(msg)
            if not hero.is_alive() or stunned:
                continue
            hero_turn(engine, hero)

        for enemy in engine.get_alive_enemies():
            if engine.is_battle_over():
                break
            stunned, msgs = engine.start_turn(enemy)
            for msg in msgs:
                print(msg)
            if not enemy.is_alive() or stunned:
                continue
            msg = engine.perform_enemy_turn(enemy)
            if msg:
                print(msg)

        turn += 1

    print("\n=== Battle Over ===")
    show_status(engine)
    winner = engine.get_winner()
    if winner == "heroes":
        print("\nVictory! The heroes win!")
    else:
        print("\nDefeat! The enemies win!")
        
    
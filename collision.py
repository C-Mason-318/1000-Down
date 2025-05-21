# collision.py

import math

def check_demonmini_attack_arc(player, demonmini, radius=7.0, angle_range=math.pi):
    if not demonmini.is_attacking or demonmini.attack_hit_applied:
        return
    
    if demonmini.attack_mode != "melee":  # ✅ Only check arcs during melee
        return

    # optional: trigger damage a few frames into animation
    if int(demonmini.frame) < 7:  # you can tweak which frame is damage
        return

    dx = player.x - demonmini.x
    dz = player.z - demonmini.z
    dist = math.sqrt(dx**2 + dz**2)

    if dist > radius:
        return  # out of range

    angle_to_player = math.atan2(dz, dx)
    facing_angle = math.pi if demonmini.facing_left else 0
    delta_angle = abs(math.atan2(math.sin(angle_to_player - facing_angle),
                                 math.cos(angle_to_player - facing_angle)))

    if delta_angle <= angle_range / 2 and player.invulnerable_timer <= 0:
        player.take_damage(50, source_pos=(demonmini.x, demonmini.y, demonmini.z))  # 💥 higher damage
        demonmini.attack_hit_applied = True

def check_player_enemy_collision(player, enemy):
    dx = enemy.x - player.x
    dz = enemy.z - player.z
    dist = math.sqrt(dx**2 + dz**2)

    if dist < 1.5 and player.invulnerable_timer <= 0:
        player.take_damage(10, source_pos=(enemy.x, enemy.y, enemy.z))


def check_goblin_attack_arc(player, goblin, radius=6.0, angle_range=math.pi / 2):
    if not goblin.is_attacking or goblin.attack_hit_applied:
        return
    
    if int(goblin.frame) < 7: #damage point
        return
    dx = player.x - goblin.x
    dz = player.z - goblin.z
    dist = math.sqrt(dx**2 + dz**2)
    if dist > radius:
        return

    angle_to_player = math.atan2(dz, dx)
    facing_angle = math.pi if goblin.facing_left else 0
    delta_angle = abs(math.atan2(math.sin(angle_to_player - facing_angle),
                                 math.cos(angle_to_player - facing_angle)))

    if delta_angle <= angle_range / 2 and player.invulnerable_timer <= 0:
        player.take_damage(30, source_pos=(goblin.x, goblin.y, goblin.z))
        goblin.attack_hit_applied = True
        goblin.attack_timer = 0.0
        
def check_bat_projectiles(player, bat):
    for proj in bat.projectiles:
        if not proj.active:
            continue
        dx = proj.x - player.x
        dz = proj.z - player.z
        dist = math.sqrt(dx ** 2 + dz ** 2)
        if dist < 1.0 and player.invulnerable_timer <= 0:
            player.take_damage(15, source_pos=(bat.x, bat.y, bat.z))
            proj.active = False
            
def check_demonmini_projectile_hits(player, demonmini):
    for proj in demonmini.projectiles:
        dx = player.x - proj["x"]
        dz = player.z - proj["z"]
        dist = math.sqrt(dx**2 + dz**2)

        if dist < 1.5 and player.invulnerable_timer <= 0:
            print("🎯 DemonMini projectile hit!")
            player.take_damage(35, source_pos=(proj["x"], 0.5, proj["z"]))  # or use demonmini.y
            demonmini.projectiles.remove(proj)
            break  # Avoid multiple hits per frame
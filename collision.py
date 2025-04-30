# collision.py

import math

def check_player_enemy_collision(player, enemy):
    dx = enemy.x - player.x
    dz = enemy.z - player.z
    dist = math.sqrt(dx**2 + dz**2)

    if dist < 1.5 and player.invulnerable_timer <= 0:
        player.take_damage(1, source_pos=(enemy.x, enemy.y, enemy.z))


def check_goblin_attack_arc(player, goblin, radius=6.0, angle_range=math.pi / 2):
    if not goblin.is_attacking or goblin.attack_hit_applied:
        return
    
    if goblin.attack_timer < 0.6: #damage point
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
        player.take_damage(3, source_pos=(goblin.x, goblin.y, goblin.z))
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
            player.take_damage(1, source_pos=(bat.x, bat.y, bat.z))
            proj.active = False
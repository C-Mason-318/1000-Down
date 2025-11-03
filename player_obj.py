from OpenGL.GL import *
from PIL import Image
import os
import math
from enemies import enemies_teir1
from enemies.base_enemy import BaseEnemy
from room_types.trap_room import BLOCKED_DOORS

from input_NULLs import NULL_JS
from input_devices import get_player_joystick

import time
from utils import load_texture_from_image
from utils import swap_color
from utils import print_unique_colors
from weapons.weapon_factory import apply_buff, remove_buff
from attack_effects import (
    SwordSlashEffect,
    AxeSlashEffect,
    DaggersSlashEffect,
    BowShotEffect,
    StaffBlastEffect
)

class Player:
    def __init__(self, joystick, name, color=(1.0, 0.0, 0.0), start_pos=(0, 1, 0), texture_path=None):
        self.joystick = joystick or NULL_JS  # Controller index
        self.name = name
        self.name_input = ""  # building string
        self.color = color
        self.x, self.y, self.z = start_pos
        self.facing_left = False
        self.last_regen_time = time.time()
        self.invulnerable_timer = 0  # prevents instant repeat hits
        self.request_pause = False
        self.slashes = []  # List to hold slash effects
        self.attack_cooldown = 1.8  # seconds
        self.last_attack_time = 0
        self.locked_facing_left = None
        self.wallet = 5
        self.exp = 0
        self.inventory = [None] * 20  # or however many slots you want
        self.selected_slot = 0
        self.dead = False
        self.knockback_timer = 0
        self.knockback_duration = 0.3  # seconds
        self.knockback_velocity = [0.0, 0.0]  # [vx, vz]
        self.knockback_decay = 0.90  # friction factor per frame
        self.knockback_speed = 15.0  # constant knockback speed
        self.roll_frame = 0
        self.roll_frame_count = 10
        self.roll_anim_timer = 0
        self.roll_anim_speed = 0.04  # seconds per frame
        
        # buff specific aspects
        self.range_bonus = 0 # Range of attack
        self.attack = 0 # Attack damage buff
        self.speed = 12 # Movement speed
        self.armor = 0 # Armor value
        self.crit_chance = 5 # Critical hit chance in integer percentage
        self.crit_damage = 2 # Critical damage multiplier
        self.attack_speed_bonus = 0.0 # Attack speed bonus
        self.regen_rate = 0 # Health per 10 seconds
        self.vampirism = 0.0 # 0.02 = 2% chance per hit to heal
        self._vamp_pool = 0.0 # accumulator/pity meter
        self._vamp_last_heal = 0.0 # last heal timestamp
        self._vamp_icd = 0.01 # internal cooldown (seconds) between heals
        self.health = 100 # paired with max_hp
        self.max_hp = 100 # Maximum health
        
        # skill tree related
        self.purchased_nodes = set()  # Set of purchased skill nodes
        
        # textures for headwear
        self.headwear_idle_texture = {}
        self.headwear_attack_texture = {}
        self.headwear_roll_texture = {}
        self.headwear_walking_texture = {}
        
        #textures for chestwear
        self.chestwear_idle_texture = {}
        self.chestwear_attack_texture = {}
        self.chestwear_roll_texture = {}
        self.chestwear_walking_texture = {}
        
        
        self.current_weapon_item = None
        
        
        # Map current weapon to attack type
        self.weapon_effect_classes = {
        "sword": SwordSlashEffect,
        "axe": AxeSlashEffect,
        "daggers": DaggersSlashEffect,
        "bow": BowShotEffect,
        "staff": StaffBlastEffect
        }
        
        # Map animation times to weapon type
        self.weapon_attack_durations = {
        "sword": 0.4,
        "axe": 0.5,
        "daggers": 0.25,
        "bow": 0.5,
        "staff": 0.45
        }
        
        # Base cooldowns per weapon type (in seconds)
        self.weapon_base_cooldowns = {
            "sword": 2.0,
            "axe": 2.6,
            "daggers": 1.6,
            "bow": 1.4,
            "staff": 3.0
        }
        
        ## Rolling attributes
        self.is_rolling = False
        self.roll_speed = 30    # units per second
        self.roll_duration = 0.4  # seconds
        self.roll_timer = 0
        self.roll_cooldown = 1.0
        self.last_roll_time = -999
        self.roll_direction = [0, 0]

        
        # Animation initialization
        self.frame = 0
        self.frame_count = 6
        self.frame_width = 64
        self.frame_height = 64
        self.anim_timer = 0
        self.anim_speed = 0.05  # seconds per frame
        self.is_walking = False
        self.sprite_offset_y = -1  # pushes sprite down slightly
        
        #clothing compositstion
        self.equipped_headwear_texture = None
        self.equipped_chest_texture = None
        
        default_sword_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\sword_attack.png"
        swapped_sword =  swap_color(default_sword_image, original_color=(210, 117, 218), new_color=color)
        self.sword_attack_texture = self.load_texture(swapped_sword)
        
        default_axe_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\axe_attack.png"
        swapped_axe = swap_color(default_axe_image, original_color=(210, 117, 218), new_color=color)
        self.axe_attack_texture = self.load_texture(swapped_axe)
        
        default_daggers_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\Daggers_attack.png"
        swapped_daggers = swap_color(default_daggers_image, original_color=(210, 117, 218), new_color=color)
        self.daggers_attack_texture = self.load_texture(swapped_daggers)
        
        default_bow_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\bow_attack.png"
        swapped_bow = swap_color(default_bow_image, original_color=(210, 117, 218), new_color=color)
        self.bow_attack_texture = self.load_texture(swapped_bow)
        
        default_staff_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\staff_attack.png"
        swapped_staff = swap_color(default_staff_image, original_color=(210, 117, 218), new_color=color)
        self.staff_attack_texture = self.load_texture(swapped_staff)
        
        default_roll_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\Monkey_roll.png"
        swapped_roll = swap_color(default_roll_image, original_color=(210, 117, 218), new_color=color)
        self.roll_texture = self.load_texture(swapped_roll)

        
        # Animation for attack
        self.weapon_attack_animations = {
            "sword": self.sword_attack_texture,
            "axe": self.axe_attack_texture,
            "daggers": self.daggers_attack_texture,
            "bow": self.bow_attack_texture,
            "staff": self.staff_attack_texture
        }
        
        self.is_attacking = False
        self.attack_frame = 0
        self.attack_frame_count = 10  # or however many frames
        self.attack_timer = 0
        self.attack_speed = 0.03
        self.exploding = False
        self.explode_frame = 0
        self.explode_frame_count = 10
        default_explode_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\Monkey_burn.png"
        swapped_explode = swap_color(default_explode_image, original_color=(210, 117, 218), new_color=self.color)
        self.explode_texture = self.load_texture(swapped_explode)
        
        default_ghost_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\Monkey_ghost.png"
        swapped_ghost = swap_color(default_ghost_image, original_color=(210, 117, 218), new_color=self.color)
        self.ghost_texture = self.load_texture(swapped_ghost)
        self.ghost_frame = 0
        self.ghost_frame_count = 10 
        
        default_idle_image = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\Monkey_walk.png"
        swapped_idle = swap_color(default_idle_image, original_color=(210, 117, 218), new_color=color)
        self.idle_texture = self.load_texture(swapped_idle)

        # ✅ Default texture path if none provided
        if texture_path is None:
            texture_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\player_sprites\Monkey_run.png"
        swapped_default_texture = swap_color(texture_path, original_color=(210, 117, 218), new_color=color)
        self.texture = self.load_texture(swapped_default_texture)
    
    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dy = self.y - cam_y
        dz = self.z - cam_z
        return math.sqrt(dx*dx + dy*dy + dz*dz)
    
    def is_blocked_by_door(self, x, z):
        for door in BLOCKED_DOORS:
            # Assuming each door is stored as (min_x, min_z, max_x, max_z)
            min_x, min_z, max_x, max_z = door
            if min_x <= x <= max_x and min_z <= z <= max_z:
                return True
        return False
    
        # Load the default headwear texture
    def equip_headwear(player, item_dict):
        print(f"Equipping headwear: {item_dict['name']}")
        textures = item_dict["textures"]
        player.headwear_idle_texture = textures["idle"]
        player.headwear_roll_texture = textures["roll"]
        player.headwear_walking_texture = textures["walk"]
        player.headwear_attack_texture = textures["attack"]
        
        ## Load the default chestwear texture
    def equip_chestwear(self, item_dict):
        print(f"Equipping chestwear: {item_dict['name']}")
        textures = item_dict["textures"]
        self.chestwear_idle_texture = textures["idle"]
        self.chestwear_roll_texture = textures["roll"]
        self.chestwear_walking_texture = textures["walk"]
        self.chestwear_attack_texture = textures["attack"]
        
    def clear_equipment_textures(self):
        # Remove any equipped visual overlays (like helmets and armor)
        self.headwear_idle_texture = {}
        self.headwear_roll_texture = {}
        self.headwear_walking_texture = {}
        self.headwear_attack_texture = {}

        self.chestwear_idle_texture = {}
        self.chestwear_roll_texture = {}
        self.chestwear_walking_texture = {}
        self.chestwear_attack_texture = {}

        # Also clear record of equipped textures
        self.equipped_headwear_texture = {}
        self.equipped_chest_texture = {}
            
    def load_texture(self, path):

        texture_surface = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM)
        img_data = texture_surface.convert("RGBA").tobytes()
        width, height = texture_surface.size

        texture_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, texture_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return texture_id
    
    def handle_health_regeneration(self):
        if self.dead:
            return
        current_time = time.time()
        if self.regen_rate > 0 and current_time - self.last_regen_time >= 10:
            healed = int(self.regen_rate)
            self.health = min(self.health + healed, self.max_hp)
            self.last_regen_time = current_time

    def update(self, dt, game_map, enemies):
        
        # --- hot-plug joystick refresh (step 2) ---
        js = get_player_joystick(self)
        if js is not None:
            # A real controller is available → bind it
            self.joystick = js
        else:
            # None available → keep using the NULL stub
            if self.joystick is None or not hasattr(self.joystick, "get_axis"):
                self.joystick = NULL_JS

        # Always read through a local alias
        j = self.joystick

        
        if self.exploding:
        # update explosion animation timer
            self.explode_frame += dt * 10
            if self.explode_frame >= 10:
                self.exploding = False
                self.dead = True
                self.explode_frame = 0
            return  # ✅ ONLY skip logic *while explosion playing*
        
        if self.knockback_timer > 0:
            self.knockback_timer -= dt

            # Apply knockback movement
            new_x = self.x + self.knockback_velocity[0] * dt
            new_z = self.z + self.knockback_velocity[1] * dt

            # Collision check
            blocked_by_wall = game_map.is_blocked_by_wall(new_x, new_z)
            blocked_by_door = self.is_blocked_by_door(new_x, new_z)

            if not blocked_by_wall and not blocked_by_door:
                self.x = new_x
                self.z = new_z
            else:
                self.knockback_velocity = [0.0, 0.0]
                self.knockback_timer = 0

            # Apply decay
            self.knockback_velocity[0] *= self.knockback_decay
            self.knockback_velocity[1] *= self.knockback_decay

            return  # skip player control during knockback
        
        # start dying animations
        if self.health <= 0 and not self.exploding and not self.dead:
            self.health = 0
            self.exploding = True
            self.explode_frame = 0
            
            # ✅ UNEQUIP EVERYTHING ON DEATH
            for item in self.inventory:
                if item and item.get("equipped"):
                    buff = item.get("buff")
                    if buff:
                        stat = buff.get("stat")
                        value = buff.get("value")
                        remove_buff(self, stat, value)  # ❗ reverse the buff
                    item["equipped"] = False  # mark as unequipped
        
        current_time = time.time()
        self.handle_health_regeneration()
        move_x = j.get_axis(0)
        if not self.is_attacking:
            if move_x < -0.1:
                self.facing_left = True
            elif move_x > 0.1:
                self.facing_left = False
        move_z = j.get_axis(1)
        
        
        roll_button_pressed = j.get_button(0) or j.get_button(4)
        if roll_button_pressed and not self.dead:
            if not self.is_rolling and current_time - self.last_roll_time >= self.roll_cooldown:
                if abs(move_x) > 0.1 or abs(move_z) > 0.1:
                    self.is_rolling = True
                    self.roll_timer = 0
                    self.last_roll_time = current_time
                    self.roll_direction = [move_x, move_z]
        
        
        self.is_walking = abs(move_x) > 0.1 or abs(move_z) > 0.1
        
        #fallback values
        dx, dz = 0, 0
        ## Handle rolling state
        if self.is_rolling:
            self.roll_timer += dt
            progress = self.roll_timer / self.roll_duration
            self.roll_frame = min(int(progress * self.roll_frame_count), self.roll_frame_count - 1)

            dx = self.roll_direction[0] * self.roll_speed * dt
            dz = self.roll_direction[1] * self.roll_speed * dt
            new_x = self.x + dx
            new_z = self.z + dz

            if self.roll_timer >= self.roll_duration:
                self.is_rolling = False
                self.roll_timer = 0
                self.roll_frame = 0
            
        #handle the running state
        else:   
            dx = move_x * self.speed * dt
            dz = move_z * self.speed * dt
            new_x = self.x + dx
            new_z = self.z + dz
        
        if j.get_button(7):  # Start button
            self.request_pause = True
        
        current_time = time.time()


###################### Handle attack input #######################
        # Check multiple attack buttons
        attack_pressed = (
            j.get_button(2) or  # X button
            j.get_button(5)     # R1 button
        )
        
        if attack_pressed and not self.dead:
            if current_time - self.last_attack_time >= self.attack_cooldown:
                # 🆕 Update cooldown based on equipped weapon and attack speed bonus
                equipped = next(
                    (item for item in self.inventory
                    if item and item.get("equipped") and item.get("type") in self.weapon_base_cooldowns),
                    None
                )
                if equipped:
                    weapon_type = equipped.get("type")
                    base_cd = self.weapon_base_cooldowns.get(weapon_type, 0.2)
                    self.attack_cooldown = base_cd * max(0.1, (1.0 - self.attack_speed_bonus))  # bonus of 0.2 → 80% cooldown
                    self.attack_anim_duration = self.weapon_attack_durations.get(weapon_type, 0.3)
                    #self.attack_speed = self.attack_anim_duration / self.attack_frame_count
                self.is_attacking = True
                self.attack_frame = 0
                self.attack_timer = 0
                self.last_attack_time = current_time
                
                self.locked_facing_left = self.facing_left  # ⛓️ Lock facing direction
                
                 # ⬇️ Choose texture based on equipped weapon
                equipped = next(
                        (item for item in self.inventory
                        if item and item.get("equipped") and item.get("type") in {"sword", "axe", "daggers", "bow", "staff"}),
                            None
                )
                weapon_type = equipped.get("type") if equipped else "sword"
                if equipped:
                    weapon_type = equipped.get("type")
                    self.attack_texture = self.weapon_attack_animations.get(weapon_type, self.sword_attack_texture)
                    
                else:
                    self.attack_texture = self.sword_attack_texture  # fallback
                    
                # Use right joystick for attack direction
                axis_x = j.get_axis(2)  # right stick horizontal
                axis_y = j.get_axis(3)  # right stick vertical

                stick_x = axis_x
                stick_z = axis_y

                magnitude = math.sqrt(stick_x**2 + stick_z**2)
                if magnitude > 0.2:
                    angle = math.atan2(stick_z, stick_x)
                else:
                    # Fallback to left stick if right stick neutral
                    move_x = j.get_axis(0)
                    move_y = j.get_axis(1)
                    move_mag = math.sqrt(move_x**2 + move_y**2)
                    if move_mag > 0.2:
                        move_stick_x = move_x
                        move_stick_z = move_y
                        angle = math.atan2(move_stick_z, move_stick_x)
                    else:
                        # Final fallback to facing direction
                        dir_x = -1 if self.facing_left else 1
                        dir_z = 0
                        angle = math.atan2(dir_z, dir_x)

                effect_class = self.weapon_effect_classes.get(weapon_type, SwordSlashEffect)
                self.slashes.append(effect_class(self.x, self.z, angle, self, radius_bonus=self.range_bonus))

            
        self.slashes = [s for s in self.slashes if s.update(dt, enemies)]
        for slash in self.slashes:
            slash.update(dt, enemies)

        # Handle attack animation progress
        if self.is_attacking:
            self.attack_timer += dt
            if self.attack_timer >= self.attack_speed:
                self.attack_timer = 0
                self.attack_frame += 1
                if self.attack_frame >= self.attack_frame_count:
                    self.is_attacking = False  # Done attacking
                    self.locked_facing_left = None
                    


        if not game_map.is_blocked_by_wall(new_x, new_z) and not self.is_blocked_by_door(new_x, new_z):
            self.x = new_x
            self.z = new_z
        else:
            # Try sliding along individual axes
            if not game_map.is_blocked_by_wall(self.x + dx, self.z) and not self.is_blocked_by_door(self.x + dx, self.z):
                self.x += dx
            elif not game_map.is_blocked_by_wall(self.x, self.z + dz) and not self.is_blocked_by_door(self.x, self.z + dz):
                self.z += dz
            else:
                # Optional soft bounce back (feels like "bump")
                self.x -= dx * 0.2
                self.z -= dz * 0.2
                
        self.invulnerable_timer = max(0, self.invulnerable_timer - dt)
                
        if self.invulnerable_timer > 0:
            self.invulnerable_timer -= dt
        
        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            self.frame = (self.frame + 1) % self.frame_count
            
    def take_damage(self, damage, source_pos=None):
        if self.is_rolling:
            return
        if self.dead:
            return
        if self.invulnerable_timer > 0:
            return
        effective_damage = max(0, damage - self.armor)
        self.health -= effective_damage
        self.invulnerable_timer = 0.2
        if self.health <= 0:
            self.health = 0
            self.exploding = True  # ✅ start explosion animation
            self.explode_frame = 0
            
        if source_pos:
            dx = self.x - source_pos[0]
            dz = self.z - source_pos[2]
            dist = math.sqrt(dx**2 + dz**2)

            if dist > 0:
                dx /= dist
                dz /= dist
            else:
                dx, dz = 0, 0  # fallback if overlapped

            self.knockback_velocity = [dx * self.knockback_speed, dz * self.knockback_speed]
            self.knockback_timer = self.knockback_duration

    def add_money(self, amount):
        self.wallet += amount

    def draw_circle(self, radius=1.5, segments=32):
        glPushMatrix()
        glTranslatef(self.x, 0.01, self.z)  # Slightly above floor to avoid z-fighting
        glBegin(GL_LINE_LOOP)
        glColor3f(*self.color)  # Use player color
        for i in range(segments):
            angle = 2 * math.pi * i / segments
            glVertex3f(math.cos(angle) * radius, 0, math.sin(angle) * radius)
        glEnd()
        glPopMatrix()
        
    def draw(self):
        if not hasattr(self, "texture") or self.texture == 0:
            return
        if self.dead:
            glPushMatrix()
            glTranslatef(self.x, self.y + self.sprite_offset_y, self.z)
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.ghost_texture)

            u_per_frame = 1.0 / self.ghost_frame_count
            frame_index = int(self.ghost_frame) % self.ghost_frame_count
            u0 = frame_index * u_per_frame
            u1 = u0 + u_per_frame

            size = 1.5
            glColor3f(1, 1, 1)

            glBegin(GL_QUADS)
            facing = self.locked_facing_left if self.locked_facing_left is not None else self.facing_left
            if facing:
                glTexCoord2f(u1, 0); glVertex3f(-size, 0, 0)
                glTexCoord2f(u0, 0); glVertex3f( size, 0, 0)
                glTexCoord2f(u0, 1); glVertex3f( size, size * 2, 0)
                glTexCoord2f(u1, 1); glVertex3f(-size, size * 2, 0)
            else:
                glTexCoord2f(u0, 0); glVertex3f(-size, 0, 0)
                glTexCoord2f(u1, 0); glVertex3f( size, 0, 0)
                glTexCoord2f(u1, 1); glVertex3f( size, size * 2, 0)
                glTexCoord2f(u0, 1); glVertex3f(-size, size * 2, 0)
            glEnd()

            self.ghost_frame += 0.1  # controls animation speed
            if self.ghost_frame >= self.ghost_frame_count:
                self.ghost_frame = 0

            glPopMatrix()
            return
        
        if self.exploding:
            glPushMatrix()
            glTranslatef(self.x, self.y + self.sprite_offset_y, self.z)  # ⬅️ Add this
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, self.explode_texture)

            u_per_frame = 1.0 / self.explode_frame_count
            frame_index = int(self.explode_frame)
            u0 = frame_index * u_per_frame
            u1 = u0 + u_per_frame

            size = 1.5
            glColor3f(1, 1, 1)

            glBegin(GL_QUADS)
            glTexCoord2f(u0, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u1, 0); glVertex3f( size, 0, 0)
            glTexCoord2f(u1, 1); glVertex3f( size, size * 2, 0)
            glTexCoord2f(u0, 1); glVertex3f(-size, size * 2, 0)
            glEnd()

            glPopMatrix()  # ⬅️ Return to previous matrix state

            self.explode_frame += 0.1
            if self.explode_frame >= self.explode_frame_count:
                self.exploding = False
                self.dead = True
                self.explode_frame = 0
            return

        self.draw_circle()
        
        glDepthMask(GL_FALSE)  # Optional for transparency layering
        for slash in self.slashes:
            slash.draw()
        glDepthMask(GL_TRUE)

        glPushMatrix()
        glTranslatef(self.x, self.y + self.sprite_offset_y, self.z)
        glEnable(GL_TEXTURE_2D)
        equipped = self.current_weapon_item
        weapon_type = equipped.get("type") if equipped else "sword" 
        # Determine which texture and frame to use
        if self.is_rolling:
            glBindTexture(GL_TEXTURE_2D, self.roll_texture)
            u_per_frame = 1.0 / self.roll_frame_count
            frame_index = self.roll_frame
            u0 = frame_index * u_per_frame
            u1 = u0 + u_per_frame
            
            headwear_texture = self.headwear_roll_texture
            headwear_u0 = u0
            headwear_u1 = u1
            
            chestwear_texture = self.chestwear_roll_texture
            chestwear_u0 = u0
            chestwear_u1 = u1
            
            
           
        elif self.is_attacking:
            # 🔥 FIRST: figure out equipped weapon
            equipped = next((item for item in self.inventory if item and item.get("equipped") and item.get("type") in {"sword", "axe", "daggers", "bow", "staff"}), None)
            weapon_type = equipped.get("type") if equipped else "sword"

            # ✅ Now safe to lookup attack texture
            attack_tex = self.weapon_attack_animations.get(weapon_type, self.sword_attack_texture)
            glBindTexture(GL_TEXTURE_2D, attack_tex)

            u_per_frame = 1.0 / self.attack_frame_count
            frame_index = self.attack_frame
            u0 = frame_index * u_per_frame
            u1 = u0 + u_per_frame

            # ✅ Now safe to lookup headwear
            headwear_texture = self.headwear_attack_texture.get(weapon_type, None)
            headwear_u0 = u0
            headwear_u1 = u1
            
            chestwear_texture = self.chestwear_attack_texture.get(weapon_type, None)
            chestwear_u0 = u0
            chestwear_u1 = u1

            
        elif self.is_walking:
            glBindTexture(GL_TEXTURE_2D, self.texture)
            u_per_frame = 1.0 / self.frame_count
            frame_index = self.frame
            u0 = frame_index * u_per_frame
            u1 = u0 + u_per_frame
            
            headwear_texture = self.headwear_walking_texture  # <== THIS is how you pick correct overlay texture
            headwear_u0 = u0
            headwear_u1 = u1
            
            chestwear_texture = self.chestwear_walking_texture  # <== THIS is how you pick correct overlay texture
            chestwear_u0 = u0
            chestwear_u1 = u1
            
        else:
            glBindTexture(GL_TEXTURE_2D, self.idle_texture)
            u0, u1 = 0.0, 1.0  # full image for idle
            
            headwear_texture = self.headwear_idle_texture  # <== THIS is how you pick correct overlay texture
            headwear_u0 = u0
            headwear_u1 = u1
            
            chestwear_texture = self.chestwear_idle_texture  # <== THIS is how you pick correct overlay texture
            chestwear_u0 = u0
            chestwear_u1 = u1
            
        glColor3f(1, 1, 1)
        size = 1.5

        glBegin(GL_QUADS)
        facing = self.locked_facing_left if self.locked_facing_left is not None else self.facing_left
        if facing:
            glTexCoord2f(u1, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u0, 0); glVertex3f( size, 0, 0)
            glTexCoord2f(u0, 1); glVertex3f( size, size * 2, 0)
            glTexCoord2f(u1, 1); glVertex3f(-size, size * 2, 0)
        else:
            glTexCoord2f(u0, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u1, 0); glVertex3f( size, 0, 0)
            glTexCoord2f(u1, 1); glVertex3f( size, size * 2, 0)
            glTexCoord2f(u0, 1); glVertex3f(-size, size * 2, 0)
        glEnd()
        
        
        
        # ✅ --- DRAW CHESTWEAR OVERLAY ---
        if chestwear_texture:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, chestwear_texture)
            

            glColor3f(1, 1, 1)
            size = 1.5
            glBegin(GL_QUADS)
            if facing:
                glTexCoord2f(chestwear_u1, 1); glVertex3f(-size, 0, 0.02)
                glTexCoord2f(chestwear_u0, 1); glVertex3f( size, 0, 0.02)
                glTexCoord2f(chestwear_u0, 0); glVertex3f( size, size * 2, 0.02)
                glTexCoord2f(chestwear_u1, 0); glVertex3f(-size, size * 2, 0.02)
            else:
                glTexCoord2f(chestwear_u0, 1); glVertex3f(-size, 0, 0.02)
                glTexCoord2f(chestwear_u1, 1); glVertex3f( size, 0, 0.02)
                glTexCoord2f(chestwear_u1, 0); glVertex3f( size, size * 2, 0.02)
                glTexCoord2f(chestwear_u0, 0); glVertex3f(-size, size * 2, 0.02)
            glEnd()
            
        
        # ✅ --- DRAW HEADWEAR OVERLAY ---
        if headwear_texture:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, headwear_texture)

            glColor3f(1, 1, 1)
            size = 1.5
            
            
            glBegin(GL_QUADS)
            if facing:
                glTexCoord2f(headwear_u1, 1); glVertex3f(-size, 0, 0.03)
                glTexCoord2f(headwear_u0, 1); glVertex3f( size, 0, 0.03)
                glTexCoord2f(headwear_u0, 0); glVertex3f( size, size * 2, 0.03)
                glTexCoord2f(headwear_u1, 0); glVertex3f(-size, size * 2, 0.03)
            else:
                glTexCoord2f(headwear_u0, 1); glVertex3f(-size, 0, 0.03)
                glTexCoord2f(headwear_u1, 1); glVertex3f( size, 0, 0.03)
                glTexCoord2f(headwear_u1, 0); glVertex3f( size, size * 2, 0.03)
                glTexCoord2f(headwear_u0, 0); glVertex3f(-size, size * 2, 0.03)
            glEnd()
            
        glDisable(GL_TEXTURE_2D)
        glPopMatrix()

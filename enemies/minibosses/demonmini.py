# enemies/demonmini.py
from enemies.base_enemy import BaseEnemy
from OpenGL.GL import *
from PIL import Image
import os
import time
import math
import random
import math
from coin_drop import CoinDrop
from health_orbs import HealthOrb
from exp_orbs import ExpOrb
from sound_manager import play_sound, sound_bank, play_sound_obj
from enemy_projectiles.mini_demon_projectile import MiniDemonProjectile
from enemy_projectiles import enemy_globals



class DemonMini(BaseEnemy):
    def __init__(self, pos):
        super().__init__(pos, color=(1.0, 0.3, 0.3), speed=8, health=250)  # Red-tinted, slower but tankier
        self.size = 4.0  # Bigger size than goblin
        self.name = "Demon Mini"
        self.anim_timer = 0
        self.anim_speed = 0.08  # slightly faster animation
        self.frame = 0
        self.facing_left = False
        self.attack_timer = 0
        self.attack_hit_applied = False
        self.pending_coin = None # Coin drop on death
        self.pending_health_orb = None # Health orb drop on death
        self.pending_exp_orbs = [] # EXP orb drop on death
        self.max_hp = 250

        # Animation state
        self.is_moving = False
        self.is_attacking = False

        # Frame counts (adjust based on your sprites)
        self.idle_frames = 1
        self.run_frames = 3
        self.attack_frames = 10
        
        # Sound properties
        self.smash_sound = False
        self.hit_sounds = [
            sound_bank[f"Mini Demon Growl-{i}"] for i in range(2, 6)
        ]
        
        ## Attack properties
        self.attack_angle = 0.0
        self.attack_cooldown_timer = 0
        self.attack_choice = None  # "melee" or "ranged"
        self.ranged_windup_timer = 0
        self.projectiles = []  # List to hold active projectiles
        self.attack_mode = "melee"  # Default attack mode
        
        ## Aggro properties
        self.aggro = False
        self.aggro_start_range = random.randint(10, 15)
        self.aggro_end_range   = random.randint(30, 40)
        self.temporary_aggro_timer = 0.0

        # ✅ Load your demon miniboss sprite textures here:
        self.idle_texture = self.load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\demonmini\Demonmini.png")  # Replace path
        self.run_texture = self.load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\demonmini\Demonmini_running.png")    # Replace path
        self.attack_texture = self.load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\demonmini\Demonmini_smash.png")  # Replace path
        self.attack2_texture = self.load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\demonmini\Demonmini_throwing.png")  # Replace path
        
        self.last_update_time = time.time()

    def load_texture(self, path):
        if not os.path.exists(path):
            
            return 0

        image = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA")
        img_data = image.tobytes()
        width, height = image.size

        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, width, height, 0, GL_RGBA, GL_UNSIGNED_BYTE, img_data)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)

        return tex_id
    
    def drop_loot(self):
        if self.pending_coin:
            return  # Already assigned

        total_value = random.randint(10, 20)  # 💰 Adjust this as needed

        self.pending_coin = []  # List of CoinDrop objects

        for _ in range(total_value):
            angle = random.uniform(0, 2 * math.pi)
            radius = random.uniform(1.0, 4.0)  # 🔄 Adjust spread radius here
            drop_x = self.x + math.cos(angle) * radius
            drop_z = self.z + math.sin(angle) * radius

            coin = CoinDrop(drop_x, drop_z, value=1)
            self.pending_coin.append(coin)
            
        # 💧 Health orb scatter
        if not hasattr(self, 'pending_health_orbs'):
            self.pending_health_orbs = []

            num_orbs = random.randint(3, 5)  # adjust how many orbs
            for _ in range(num_orbs):
                angle = random.uniform(0, 2 * math.pi)
                radius = random.uniform(0.5, 3.0)
                drop_x = self.x + math.cos(angle) * radius
                drop_z = self.z + math.sin(angle) * radius
                self.pending_health_orbs.append(HealthOrb(drop_x, drop_z))
                
        # ✨ EXP orb scatter
        if not self.pending_exp_orbs:
            
            self.pending_exp_orbs = []
            num_exp = random.randint(5, 8)  # More orbs than standard enemies
            for _ in range(num_exp):
                angle = random.uniform(0, 2 * math.pi)
                radius = random.uniform(1.0, 3.0)  # Wider scatter for miniboss
                drop_x = self.x + math.cos(angle) * radius
                drop_z = self.z + math.sin(angle) * radius
                orb = ExpOrb(drop_x, drop_z, exp_amount=1)
                self.pending_exp_orbs.append(orb)

    def update_animation(self, dt):
        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            if self.is_attacking:
                self.frame += 1
                if self.frame >= self.attack_frames:
                    self.is_attacking = False
                    self.smash_sound = False
                    self.frame = 0
            elif self.is_moving:
                self.frame = (self.frame + 1) % self.run_frames
            else:
                self.frame = 0  # idle

    def draw_attack_arc(self, radius=7.0, angle_range=math.pi):
        if not self.is_attacking or self.attack_mode != "melee":
            return
        
        

        glPushAttrib(GL_ALL_ATTRIB_BITS)  # Push current OpenGL state

        glDisable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glDisable(GL_DEPTH_TEST)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)

        color = (1.0, 0.8, 0.1, 0.5) if self.attack_timer < 0.7 else (1.0, 0.2, 0.2, 0.8)
        glColor4f(*color)
        
        if self.attack_timer > 0.7 and self.smash_sound == False:
            play_sound("Mini Demon Smash")
            self.smash_sound = True

        glPushMatrix()
        glTranslatef(self.x, self.y + 1.2, self.z)  # Ensure it's above floor plane

        facing_angle = self.attack_angle
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)
        for i in range(31):
            angle = facing_angle - angle_range / 2 + angle_range * i / 30
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            glVertex3f(x, 0, z)
        glEnd()

        glPopMatrix()
        glPopAttrib()  # Restore all OpenGL state
        
    def take_damage(self, amount, knockback_dir=(0, 0), knockback_strength = 5, knockback_duration=0.2, coin_drops=None):
        self.health -= amount
        
        s = random.choice(self.hit_sounds)
        # If your list holds keys: ["enemy_hit1", "enemy_hit2", ...]
        if isinstance(s, str):
            play_sound(s, one_shot_vol=1.0)
        else:
            # If your list holds Sound objects
            play_sound_obj(s, one_shot_vol=1.0)
        
        self.temporary_aggro_timer = 5.0
        
        if self.health <= 0:
            self.dead = True
            self.drop_loot()

        # Set knockback state (but don't handle movement here)
        dx, dz = knockback_dir
        self.knockback_velocity = [dx * knockback_strength, dz * knockback_strength]
        self.knockback_timer = knockback_duration

    def update(self, dt, target_pos, game_map):
        
        if self.dead:
            return
        
        for proj in self.projectiles[:]:
            proj["x"] += math.cos(proj["angle"]) * proj["speed"] * dt
            proj["z"] += math.sin(proj["angle"]) * proj["speed"] * dt
            proj["lifetime"] -= dt
            if proj["lifetime"] <= 0:
                self.projectiles.remove(proj)

        if self.attack_cooldown_timer > 0:
            self.attack_cooldown_timer -= dt

        if self.knockback_timer > 0:
            self.knockback_timer -= dt

            vx, vz = self.knockback_velocity

            # Predict X movement
            new_x = self.x + vx * dt
            if not game_map.is_blocked_by_wall(new_x, self.z):
                self.x = new_x
            else:
                vx = 0  # Cancel X knockback

            # Predict Z movement
            new_z = self.z + vz * dt
            if not game_map.is_blocked_by_wall(self.x, new_z):
                self.z = new_z
            else:
                vz = 0  # Cancel Z knockback

            # Decay the knockback velocity
            vx *= 0.85  # Slightly slower decay for tanky feel
            vz *= 0.85
            self.knockback_velocity = [vx, vz]

            # Stop if nearly stationary
            if abs(vx) < 0.01 and abs(vz) < 0.01:
                self.knockback_timer = 0

            self.is_moving = False
            self.update_animation(dt)
            return


        tx, _, tz = target_pos
        dx = tx - self.x
        dz = tz - self.z
        dist = math.sqrt(dx ** 2 + dz ** 2)
        
        # --- sticky timer tick ---
        if self.temporary_aggro_timer > 0:
            self.temporary_aggro_timer -= dt
        
        
        if self.is_attacking:
            self.attack_timer += dt
            self.vx = 0
            self.vz = 0
            self.is_moving = False
            self.update_animation(dt)

            # ✅ Launch projectile during ranged attack on final frame
            if self.attack_mode == "ranged" and self.frame == self.attack_frames - 1 and not self.attack_hit_applied:
                dx = target_pos[0] - self.x
                dz = target_pos[2] - self.z
                angle = math.atan2(dz, dx)
                self.projectiles.append({
                    "x": self.x,
                    "z": self.z,
                    "angle": angle,
                    "speed": 16.0,
                    "lifetime": 3.0
                })
                play_sound("-boulder-impact-smash-multiple-(1)")
                self.attack_hit_applied = True  # ✅ Prevents multiple spawns

            if self.attack_timer >= 1.2 and self.frame >= self.attack_frames:
                self.is_attacking = False
                self.attack_timer = 0
                self.attack_hit_applied = False
            return

        # ✅ RANGE WINDUP TIMER: finish windup → launch projectile
        if self.ranged_windup_timer > 0:
            
            self.ranged_windup_timer -= dt
            new_x = self.x + self.ranged_dx * self.speed * 0.5 * dt
            new_z = self.z + self.ranged_dz * self.speed * 0.5 * dt
            
            if not game_map.is_blocked_by_wall(new_x, new_z):
                self.x = new_x
                self.z = new_z
            else:
                self.ranged_windup_timer = 0  # stop early if hit wall

            self.is_moving = True
            self.update_animation(dt)

            if self.ranged_windup_timer <= 0:
                self.attack_mode = "ranged"
                self.is_attacking = True
                self.frame = 0
                self.anim_timer = 0
                self.attack_choice = None  # ✅ reset attack choice
                self.attack_hit_applied = False
            return

        # --- simple aggro: sticky overrides hysteresis ---
        if self.temporary_aggro_timer > 0:
            self.aggro = True
        else:
            if (not self.aggro) and (dist <= self.aggro_start_range):
                self.aggro = True
            elif self.aggro and (dist >= self.aggro_end_range):
                self.aggro = False

        if dx < -0.1:
            self.facing_left = True
        elif dx > 0.1:
            self.facing_left = False

        # ✅ DECIDE attack type ONLY once per cooldown
        if self.aggro and self.attack_cooldown_timer <= 0 and not self.attack_choice:
            self.attack_choice = "melee" if random.random() < 0.5 else "ranged"
            self.attack_cooldown_timer = 3.0 # CHECK FOR COOLDOWNS!!!!!!!!!!!!!!!!!!!!!!!!
            if self.attack_choice == "ranged":
                self.attack_mode = "ranged"
                self.ranged_windup_timer = 0.5  # windup time
                rand_angle = random.uniform(0, 2 * math.pi)
                self.ranged_dx = math.cos(rand_angle)
                self.ranged_dz = math.sin(rand_angle)

        # ✅ MELEE: start attacking once in range
        if self.attack_choice == "melee" and dist < 6.0 and not self.is_attacking:
            
            self.attack_mode = "melee"
            self.is_attacking = True
            self.attack_hit_applied = False
            self.frame = 0
            self.anim_timer = 0
            self.attack_timer = 0
            self.attack_angle = math.atan2(dz, dx)
            self.attack_choice = None  # ✅ reset attack choice after swing

        # ✅ MOVE ONLY IF:
        # - aggro
        # - not winding up ranged
        # - not melee already attacking
        if dist > 1.5 and self.aggro and (self.attack_choice == "melee" or self.attack_choice is None):
            self.navigate_toward_player_through_doors(target_pos, dt, game_map)
            dx /= dist
            dz /= dist
            self.x += dx * self.speed * dt
            self.z += dz * self.speed * dt
            self.is_moving = True
        else:
            self.is_moving = False

        self.update_animation(dt)

    def draw(self):
        
        self.draw_shadow_circle()
        
        # draw projectiles
        texture = enemy_globals.MINIDEMON_PROJECTILE_TEXTURE
        if texture:
            glEnable(GL_TEXTURE_2D)
            glBindTexture(GL_TEXTURE_2D, texture)
            glColor4f(1.0, 1.0, 1.0, 1.0)
            
            for proj in self.projectiles:
                glPushMatrix()
                glTranslatef(proj["x"], 1.3, proj["z"])
                size = 3.0  # adjust to match projectile sprite scale
                
                glBegin(GL_QUADS)
                glTexCoord2f(0.0, 0.0); glVertex3f(-size/2, -size/2, 0)  # bottom left
                glTexCoord2f(1.0, 0.0); glVertex3f(size/2, -size/2, 0)   # bottom right
                glTexCoord2f(1.0, 1.0); glVertex3f(size/2, size/2, 0)    # top right
                glTexCoord2f(0.0, 1.0); glVertex3f(-size/2, size/2, 0)   # top left
                glEnd()
                glPopMatrix()

            glBindTexture(GL_TEXTURE_2D, 0)
            glDisable(GL_TEXTURE_2D)
            
        glColor4f(1.0, 1.0, 1.0, 1.0)

        glEnable(GL_TEXTURE_2D)
        current_time = time.time()
        dt = current_time - self.last_update_time
        self.last_update_time = current_time
    
        if self.is_attacking:
            if self.attack_mode == "ranged":
                texture = self.attack2_texture
            else:
                texture = self.attack_texture
                glDisable(GL_DEPTH_TEST)
                self.draw_attack_arc()
                glEnable(GL_DEPTH_TEST)
            frame_count = self.attack_frames
            
        elif self.is_moving:
            texture = self.run_texture
            frame_count = self.run_frames
        else:
            texture = self.idle_texture
            frame_count = self.idle_frames

        u_per_frame = 1.0 / frame_count
        u0 = self.frame * u_per_frame
        u1 = u0 + u_per_frame

        glPushMatrix()
        glTranslatef(self.x, self.y - 1.5, self.z)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, texture)
        glColor3f(1.0, 1.0, 1.0)

        glBegin(GL_QUADS)
        if self.facing_left:
            glTexCoord2f(u1, 0); glVertex3f(-self.size, 0, 0)
            glTexCoord2f(u0, 0); glVertex3f(self.size, 0, 0)
            glTexCoord2f(u0, 1); glVertex3f(self.size, self.size * 2, 0)
            glTexCoord2f(u1, 1); glVertex3f(-self.size, self.size * 2, 0)
        else:
            glTexCoord2f(u0, 0); glVertex3f(-self.size, 0, 0)
            glTexCoord2f(u1, 0); glVertex3f(self.size, 0, 0)
            glTexCoord2f(u1, 1); glVertex3f(self.size, self.size * 2, 0)
            glTexCoord2f(u0, 1); glVertex3f(-self.size, self.size * 2, 0)
        glEnd()
        glPopMatrix()
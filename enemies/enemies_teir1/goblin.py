from enemies.base_enemy import BaseEnemy
from OpenGL.GL import *
from PIL import Image
import os
import time
import math
from sound_manager import play_sound, sound_bank
import random

class Goblin(BaseEnemy):
    def __init__(self, pos):
        super().__init__(pos, color=(0.2, 0.8, 1.0),speed = 10, health = 100)  # Light blue square
        self.size = 3.0
        self.anim_timer = 0
        self.anim_speed = 0.1  # seconds per frame
        self.frame = 0
        self.facing_left = False
        self.speed = 10.0
        self.attack_timer = 0  # Duration since attack started
        self.attack_hit_applied = False
        self.attack_cooldown = 0.0  # Time until the goblin can attack again
        
        # Sound initializers
        self.chop_sound = False

        # Animation state
        self.is_moving = False
        self.is_attacking = False
        self._last_x = self.x
        self._last_z = self.z

        # Frame counts
        self.idle_frames = 1
        self.run_frames = 6
        self.attack_frames = 9

        # Load textures
        self.idle_texture = self.load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\goblin_sprites\Goblinchill.png")     # 128x128, 1 frame
        self.run_texture = self.load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\goblin_sprites\Goblin.png")       # 6 frames, 1 row
        self.attack_texture = self.load_texture(r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\goblin_sprites\Goblin_swing.png") # 9 frames, 1 row

        #aggro characteristics
        self.aggro = False
        self.aggro_start_range = random.randint(10,15)
        self.aggro_end_range = random.randint(30,40)
        self.temporary_aggro_timer = 0.0
        
        self.last_update_time = time.time()

    def load_texture(self, path):
        if not os.path.exists(path):
            print(f"⚠️ Goblin sprite missing: {path}")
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

    def update_animation(self, dt):
        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0
            if self.is_attacking:
                self.frame += 1
                # Keep the frame in range for attack animation
                if self.frame >= self.attack_frames:
                    #self.is_attacking = False             ########################################
                    self.frame = 0
            elif self.is_moving:
                self.frame = (self.frame + 1) % self.run_frames  # Loop through run frames
            else:
                self.frame = 0  # Only 1 idle frame
                
    def draw_attack_arc(self, radius=6.0, angle_range=math.pi / 2):
        #if not self.is_attacking:
        #    return
        
        if self.attack_timer > 0.7 and self.chop_sound == False:
            play_sound("Axe Swing")
            self.chop_sound = True
        
        if self.attack_timer < 0.7:  # Damage point
            glColor4f(1.0, 1.0, 0.2, 0.4)  # ✅ Yellow, 40% opacity
        else:
            glColor4f(1.0, 0.2, 0.2, 0.4)  # ✅ Red, 40% opacity
        glPushMatrix()
        glTranslatef(self.x, self.y + 0.1, self.z)

        facing_angle = self.attack_angle
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)  # center

        steps = 20
        for i in range(steps + 1):
            angle = facing_angle - angle_range / 2 + (angle_range * i / steps)
            x = math.cos(angle) * radius
            z = math.sin(angle) * radius
            glVertex3f(x, 0, z)
        glEnd()

        glPopMatrix()
                
    def update(self, dt, target_pos, game_map):
        
        if self.dead:
            return
        # Tick down cooldown whether attacking or not
        if self.attack_cooldown > 0:
            self.attack_cooldown -= dt
            
# 🧱 1. If in knockback, move and return
        if self.knockback_timer > 0:
            self.knockback_timer -= dt

            # --- Per-axis knockback movement with wall collision ---
            vx, vz = self.knockback_velocity

            new_x = self.x + vx * dt
            if not game_map.is_blocked_by_wall(new_x, self.z):
                self.x = new_x
            else:
                vx = 0  # stop X knockback

            new_z = self.z + vz * dt
            if not game_map.is_blocked_by_wall(self.x, new_z):
                self.z = new_z
            else:
                vz = 0  # stop Z knockback

            # Apply friction/decay
            vx *= 0.9
            vz *= 0.9

            # Update velocity and check if we should end knockback
            self.knockback_velocity = [vx, vz]
            if abs(vx) < 0.01 and abs(vz) < 0.01:
                self.knockback_timer = 0

            self.is_moving = False
            if self.is_attacking:
                self.attack_timer += dt
                
            self.update_animation(dt)
            return  # ✅ Skip normal behavior during knockback

    # 💢 2. If attacking, animate but don't move
        if self.is_attacking:
            self.attack_timer += dt
            self.vx = 0
            self.vz = 0
            self.is_moving = False
            self.update_animation(dt)
            if self.attack_timer >= 1.0:
                self.is_attacking = False
                self.attack_timer = 0
                self.attack_hit_applied = False
                self.chop_sound = False
            return

        # 🧠 3. Normal behavior (movement, chasing)
        tx, _, tz = target_pos
        dx = tx - self.x
        dz = tz - self.z
        dist = math.sqrt(dx ** 2 + dz ** 2)
        
        if self.temporary_aggro_timer > 0:
            self.temporary_aggro_timer -= dt
        
        if not hasattr(self, "aggro"):
            self.aggro = False
            self.aggro_start_range = random.randint(10, 15)
            self.aggro_end_range   = random.randint(30, 40)
            self.temporary_aggro_timer = 0.0

        # sticky timer forces aggro while active
        if self.temporary_aggro_timer > 0:
            self.aggro = True
        else:
            # plain hysteresis
            if (not self.aggro) and (dist <= self.aggro_start_range):
                self.aggro = True
            elif self.aggro and (dist >= self.aggro_end_range):
                self.aggro = False

        if dx < -0.1:
            self.facing_left = True
        elif dx > 0.1:
            self.facing_left = False

        # 🗡️ 4. Start attack if close
        if self.aggro and dist < 5.0 and self.attack_cooldown <= 0:
            play_sound("Dagger Swing")
            self.is_attacking = True
            self.attack_hit_applied = False
            self.frame = 0
            self.anim_timer = 0
            self.update_animation(dt)
            self.attack_cooldown = 3.0  # ❗wait some seconds before next attack
            dx = target_pos[0] - self.x
            dz = target_pos[2] - self.z
            self.attack_angle = math.atan2(dz, dx)
            return
        
        # 🏃 5. Otherwise chase the player
        speed = self.speed
        if dist > 1.0 and self.aggro:
            self.navigate_toward_player_through_doors(target_pos, dt, game_map)
            self.is_moving = True
        else:
            self.is_moving = False

        self.update_animation(dt)

    # Track movement for animation delta
        self._last_x = self.x
        self._last_z = self.z

    def draw(self):
        self.draw_shadow_circle()
        current_time = time.time()
        dt = current_time - self.last_update_time
        self.last_update_time = current_time

        # Decide which texture and frame count to use
        if self.is_attacking:
            texture = self.attack_texture
            frame_count = self.attack_frames
            self.draw_attack_arc()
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
        glColor3f(1, 1, 1)
        
        glEnable(GL_POLYGON_OFFSET_FILL)
        glPolygonOffset(-self.z * 0.001, -self.z * 0.001)

        size = self.size
        #glEnable(GL_BLEND)
        #glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        #glDisable(GL_DEPTH_TEST)
        glBegin(GL_QUADS)
        if self.facing_left:
            glTexCoord2f(u1, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u0, 0); glVertex3f(size, 0, 0)
            glTexCoord2f(u0, 1); glVertex3f(size, size * 2, 0)
            glTexCoord2f(u1, 1); glVertex3f(-size, size * 2, 0)
        else:
            glTexCoord2f(u0, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u1, 0); glVertex3f(size, 0, 0)
            glTexCoord2f(u1, 1); glVertex3f(size, size * 2, 0)
            glTexCoord2f(u0, 1); glVertex3f(-size, size * 2, 0)
            
        glEnd()
        #glEnable(GL_DEPTH_TEST)
        #glDisable(GL_BLEND)
        glDisable(GL_POLYGON_OFFSET_FILL)
        glPopMatrix()

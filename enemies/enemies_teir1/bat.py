from enemies.base_enemy import BaseEnemy
from OpenGL.GL import *
from PIL import Image
import os
import time
import math
import random
from enemy_projectiles.bat_projectile import BatProjectile

class Bat(BaseEnemy):
    def __init__(self, pos):
        super().__init__(pos, color=(1.0, 0.1, 0.1))  # Red tint if needed
        
        # attack attributes
        self.attack_cooldown = 1.5  # seconds
        self.last_attack_time = 0.0
        self.attack_distance = 6.0  # fixed travel before firing
        self.attack_speed = 10.0
        self.traveling = False
        self.travel_dir = [0, 0]  # (dx, dz)
        self.travel_remaining = 0.0
        self.projectiles = []  # List to hold projectiles
        
        ## Bat-specific attributes
        self.size = 2.5
        self.frame = 0
        self.anim_timer = 0
        self.anim_speed = 0.1  # Adjust to control wing flap speed
        self.frame_count = 5
        self.facing_left = False
        
        self.aggro = False
        self.aggro_start_range = random.randint(10, 15)
        self.aggro_end_range   = random.randint(30, 40)
        self.temporary_aggro_timer = 0.0

        self.last_update_time = time.time()

        # 👇 Replace this with your actual path to the 5-frame PNG
        self.fly_texture = self.load_texture(
            r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\bat.png"
        )

    def load_texture(self, path):
        if not os.path.exists(path):
            print(f"⚠️ Bat sprite missing: {path}")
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
            self.frame = (self.frame + 1) % self.frame_count

    def update(self, dt, target_pos, game_map):
        
        if self.dead:
            return
        
        # projectiles from attack
        for proj in self.projectiles:
            proj.update(dt)

        # Remove inactive projectiles
        self.projectiles = [p for p in self.projectiles if p.active]

        # Handle flapping animation
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer -= self.frame_duration
            self.current_frame = (self.current_frame + 1) % self.frame_count

        # Handle knockback
        if self.knockback_timer > 0:
            self.knockback_timer -= dt

            vx, vz = self.knockback_velocity

            # Attempt X movement
            new_x = self.x + vx * dt
            if not game_map.is_blocked_by_wall(new_x, self.z):
                self.x = new_x
            else:
                vx = 0  # stop X knockback

            # Attempt Z movement
            new_z = self.z + vz * dt
            if not game_map.is_blocked_by_wall(self.x, new_z):
                self.z = new_z
            else:
                vz = 0  # stop Z knockback

            # Apply decay/friction
            vx *= 0.9
            vz *= 0.9

            self.knockback_velocity = [vx, vz]

            # Stop knockback if velocity is almost gone
            if abs(vx) < 0.01 and abs(vz) < 0.01:
                self.knockback_timer = 0

            return  # Skip rest of update during knockback


        # Hover motion
        self.y = 1.5 + math.sin(time.time() * 5) * 0.2

        # Aggro logic
        tx, _, tz = target_pos
        dx = tx - self.x
        dz = tz - self.z
        dist = math.sqrt(dx**2 + dz**2)
        self.facing_left = dx < 0

        # tick down sticky timer
        if self.temporary_aggro_timer > 0:
            self.temporary_aggro_timer -= dt

        # sticky overrides hysteresis while active
        if self.temporary_aggro_timer > 0:
            self.aggro = True
        else:
            if (not self.aggro) and (dist <= self.aggro_start_range):
                self.aggro = True
            elif self.aggro and (dist >= self.aggro_end_range):
                self.aggro = False


        current_time = time.time()
        # 🚶 If not traveling, move toward player or start attack
        if self.aggro and not self.traveling:
            if current_time - self.last_attack_time >= self.attack_cooldown:
                if dist > 6.0:
                    # Walk toward the player
                    speed = 10.0  # units per second
                    dir_x = dx / dist
                    dir_z = dz / dist
                    self.x += dir_x * speed * dt
                    self.z += dir_z * speed * dt
                else:
                    # Within attack range → begin attack
                    angle = random.uniform(0, 2 * math.pi)
                    self.travel_dir = [math.cos(angle), math.sin(angle)]
                    self.travel_remaining = self.attack_distance
                    self.traveling = True
                    self.last_attack_time = time.time()

        # 🛩️ Traveling phase
        if self.traveling:
            move_dist = self.attack_speed * dt
            if move_dist >= self.travel_remaining:
                move_dist = self.travel_remaining
                self.traveling = False
                self.fire_projectile_at(target_pos)

            self.x += self.travel_dir[0] * move_dist
            self.z += self.travel_dir[1] * move_dist
            self.travel_remaining -= move_dist

        # Finish animation update
        self.update_animation(dt)
        
    # Fire a projectile toward the player
    def fire_projectile_at(self, target_pos):
        projectile = BatProjectile(self.x, self.y, self.z, target_pos)
        self.projectiles.append(projectile)

    def draw(self):
        
        # Draw projectiles
        for proj in self.projectiles:
            proj.draw()
        
        # Draw the cirlces
        self.draw_shadow_circle()

        current_time = time.time()
        dt = current_time - self.last_update_time
        self.last_update_time = current_time
        self.update_animation(dt)

        u_per_frame = 1.0 / self.frame_count
        u0 = self.frame * u_per_frame
        u1 = u0 + u_per_frame

        glPushMatrix()
        glTranslatef(self.x, self.y - 1, self.z)
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.fly_texture)
        glColor3f(1, 1, 1)
        size = self.size
        glBegin(GL_QUADS)
        if self.facing_left:
            glTexCoord2f(u0, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u1, 0); glVertex3f(size, 0, 0)
            glTexCoord2f(u1, 1); glVertex3f(size, size * 2, 0)
            glTexCoord2f(u0, 1); glVertex3f(-size, size * 2, 0)
        else:
            glTexCoord2f(u1, 0); glVertex3f(-size, 0, 0)
            glTexCoord2f(u0, 0); glVertex3f(size, 0, 0)
            glTexCoord2f(u0, 1); glVertex3f(size, size * 2, 0)
            glTexCoord2f(u1, 1); glVertex3f(-size, size * 2, 0)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glPopMatrix()
from OpenGL.GL import *
import math
from enemies.enemyutils import load_sprite_sheet
from coin_drop import CoinDrop
import random
from health_orbs import HealthOrb
from exp_orbs import ExpOrb
from sound_manager import play_sound, sound_bank
from sound_manager import play_sound, play_sound_obj


class BaseEnemy:
    def __init__(self, pos=(0, 1, 0), color=(1.0, 0.2, 0.2), speed=9, health=30, texture_path=None, frame_count=6, frame_duration=0.2, size=1.5):
        self.x, self.y, self.z = pos
        self.vx = 0
        self.vz = 0
        self.color = color
        self.speed = speed
        self.health = health
        self.knockback_timer = 0
        self.knockback_velocity = [0.0, 0.0]
        self.knockback_decay = 0.9
        self.dead = False
        self.aggro = False
        aggro_start_range = 10
        aggro_end_range = 30
        self.pending_coin = None
        self.pending_health_orb = None
        self.pending_exp_orbs = []

        self.size = size
        self.frame_count = frame_count
        self.frame_duration = frame_duration
        self.current_frame = 0
        self.frame_timer = 0.0
        
        self.aggro_start_range = random.randint(10,15)
        self.aggro_end_range = random.randint(30,40)
        
        self.temporary_aggro_timer = 0.0
        
        self.hit_sounds = [
            sound_bank[f"Gobblin Alt ouch {i}"] for i in range(1, 8)
        ]
        
        if texture_path:
            self.sprite_texture, self.sheet_width, self.sheet_height = load_sprite_sheet(texture_path)
        else:
            self.sprite_texture = 0
    
    def distance_from_camera(self, cam_x, cam_y, cam_z):
        dx = self.x - cam_x
        dy = self.y - cam_y
        dz = self.z - cam_z
        return math.sqrt(dx*dx + dy*dy + dz*dz)
           
    def navigate_toward_player_through_doors(self, player_pos, dt, game_map):
        # 1. If currently following a door, move toward it
        if getattr(self, "following_door_timer", 0) > 0:
            self.following_door_timer -= dt
            dx = self.target_door['x'] - self.x
            dz = self.target_door['z'] - self.z
            dist = math.hypot(dx, dz)
            if dist > 0.1:
                dx /= dist
                dz /= dist
                self.x += dx * self.speed * dt
                self.z += dz * self.speed * dt
            else:
                self.following_door_timer = 0  # reached door
            return

        # 2. Check if blocked and initiate door pathfinding
        tx, _, tz = player_pos
        dx = tx - self.x
        dz = tz - self.z
        dist = math.hypot(dx, dz)

        if dist > 0:
            dx /= dist
            dz /= dist
            next_x = self.x + dx * self.speed * dt
            next_z = self.z + dz * self.speed * dt

            if game_map.is_blocked_by_wall(next_x, next_z):
                current_room = next((room for room in game_map.rooms if room.contains(self.x, self.z)), None)
                if not current_room or not current_room.doors:
                    return  # 🚫 No way to pathfind

                closest_door = min(current_room.doors, key=lambda d: math.hypot(tx - d['x'], tz - d['z']))
                self.target_door = closest_door
                self.following_door_timer = 0.4  # 🧭 begin door-following
                return

        # 3. ✅ Fallback — just move directly toward the player
        self.x += dx * self.speed * dt
        self.z += dz * self.speed * dt

    def update(self, dt, target_pos, game_map):
        # --- timers ---
        if self.temporary_aggro_timer > 0:
            self.temporary_aggro_timer -= dt

        # --- animation ---
        self.frame_timer += dt
        if self.frame_timer >= self.frame_duration:
            self.frame_timer -= self.frame_duration
            self.current_frame = (self.current_frame + 1) % self.frame_count

        # --- knockback (early out) ---
        if self.knockback_timer > 0:
            self.knockback_timer -= dt

            new_x = self.x + self.knockback_velocity[0] * dt
            new_z = self.z + self.knockback_velocity[1] * dt

            if not game_map.is_blocked_by_wall(new_x, new_z):
                self.x, self.z = new_x, new_z
            else:
                if not game_map.is_blocked_by_wall(self.x + self.knockback_velocity[0] * dt, self.z):
                    self.x += self.knockback_velocity[0] * dt
                elif not game_map.is_blocked_by_wall(self.x, self.z + self.knockback_velocity[1] * dt):
                    self.z += self.knockback_velocity[1] * dt
                else:
                    self.knockback_velocity = [0.0, 0.0]
                    self.knockback_timer = 0

            # friction
            self.knockback_velocity[0] *= self.knockback_decay
            self.knockback_velocity[1] *= self.knockback_decay
            return

        # --- target & distance ---
        tx, _, tz = target_pos
        dx, dz = tx - self.x, tz - self.z
        dist = math.hypot(dx, dz)

        # --- ensure aggro flag exists ---
        if not hasattr(self, "aggro"):
            self.aggro = False

        # --- effective aggro ranges ---
        if self.temporary_aggro_timer > 0:
            start_range = 999.0   # extremely large while hit-aggro is active
            end_range   = 1200.0  # prevents de-aggro during window
            self.aggro = True     # guarantee aggro ON during the window
        else:
            start_range = self.aggro_start_range
            end_range   = self.aggro_end_range

        # --- aggro state transitions (no de-aggro while timer > 0) ---
        if not self.aggro and dist <= start_range:
            self.aggro = True
        elif self.aggro and dist >= end_range and self.temporary_aggro_timer <= 0:
            self.aggro = False

        # --- movement ---
        if self.aggro and dist > 0.5:
            self.navigate_toward_player_through_doors(target_pos, dt, game_map)
     
    def take_damage(self, amount, knockback_dir=(0, 0), knockback_strength=5, knockback_duration=0.2, coin_drops=None):
        self.health -= amount
        
        s = random.choice(self.hit_sounds)
        # If your list holds keys: ["enemy_hit1", "enemy_hit2", ...]
        if isinstance(s, str):
            play_sound(s, one_shot_vol=1.0)
        else:
            # If your list holds Sound objects
            play_sound_obj(s, one_shot_vol=1.0)
            
            if self.health <= 0:
                self.dead = True
                self.drop_loot()

        # Set knockback state (but don't handle movement here)
        dx, dz = knockback_dir
        self.knockback_velocity = [dx * knockback_strength, dz * knockback_strength]
        self.knockback_timer = knockback_duration
        self.temporary_aggro_timer = 5.0  # Reset temporary aggro timer
        self.aggro = True
        
    def drop_loot(self):
        """Drop coins and potentially a health orb when the enemy dies."""

        # 💰 Drop 1 coin at center
        if self.pending_coin is None:
            self.pending_coin = CoinDrop(self.x, self.z, 1)

        # 💧 10% chance to drop a health orb, slightly offset from coin
        if self.pending_health_orb is None:
            if random.randint(1, 100) <= 20:
                angle = random.uniform(0, 2 * math.pi)
                radius = random.uniform(0.3, 1.5)
                offset_x = math.cos(angle) * radius
                offset_z = math.sin(angle) * radius
                self.pending_health_orb = HealthOrb(self.x + offset_x, self.z + offset_z)
                
        if not self.pending_exp_orbs:
            angle = random.uniform(0, 2 * math.pi)
            radius = random.uniform(0.2, 1.5)
            offset_x = math.cos(angle) * radius
            offset_z = math.sin(angle) * radius
            orb = ExpOrb(self.x + offset_x, self.z + offset_z)
            self.pending_exp_orbs.append(orb)
        

    def knockback(self, dx, dz, strength=5, duration=0.2):
        
        self.knockback_velocity = (dx * strength, dz * strength)
        self.knockback_timer = duration

    def is_dead(self):
        return self.health <= 0

    def draw_shadow_circle(self, outer_radius=1.8, inner_radius=1.3, segments=48):
        glPushMatrix()
        glTranslatef(self.x, 0.01, self.z)  # Slightly above ground

        glDisable(GL_TEXTURE_2D)
        glColor3f(0.3, 0.0, 0.0)  # Solid dark red

        glBegin(GL_TRIANGLE_STRIP)
        for i in range(segments + 1):
            angle = 2 * math.pi * i / segments
            cos_angle = math.cos(angle)
            sin_angle = math.sin(angle)

            glVertex3f(cos_angle * outer_radius, 0, sin_angle * outer_radius)
            glVertex3f(cos_angle * inner_radius, 0, sin_angle * inner_radius)
        glEnd()

        glPopMatrix()
        

    def draw(self):
        if not self.sprite_texture:
            return

        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.sprite_texture)
        glColor4f(1.0, 1.0, 1.0, 1.0)

        frame_width = 1.0 / self.frame_count
        u0 = self.current_frame * frame_width
        u1 = u0 + frame_width

        size = self.size
        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1.0); glVertex3f(-size, 0, 0)
        glTexCoord2f(u1, 1.0); glVertex3f(size, 0, 0)
        glTexCoord2f(u1, 0.0); glVertex3f(size, size * 2, 0)
        glTexCoord2f(u0, 0.0); glVertex3f(-size, size * 2, 0)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glPopMatrix()
# enemies/bosses/demon_boss.py  (SlimeKing)
from enemies.base_enemy import BaseEnemy
from OpenGL.GL import *
from PIL import Image
import os, time, math, random

# adjust this import to your small slime class
# from enemies.slime import Slime as SlimeMinion
class SlimeMinion(BaseEnemy):  # temporary minimal; replace with your real Slime
    def __init__(self, pos):
        super().__init__(pos, color=(0.3, 0.9, 0.5), speed=7.0, health=30)
        self.size = 2.0
        self.name = "Small Slime"

class SlimeKing(BaseEnemy):
    def __init__(self, pos):
        super().__init__(pos, color=(0.9, 0.2, 0.2), speed=7.0, health=1000)
        self.name = "Slime King Boss"
        self.size = 5.0
        self.max_hp = 1000

        # facing / anim
        self.facing_left = False
        self.anim_timer = 0.0
        self.anim_speed = 0.10
        self.frame = 0

        # state
        self.state = "walk"  # walk | slam | laser | summon | hurt
        self.is_attacking = False
        self.attack_timer = 0.0
        self.attack_choice = None
        self.attack_cooldown = 2.2
        self.attack_cd_timer = 1.0

        # frames (walking sheet is 7 frames)
        self.walk_cols = 7
        self.walk_rows = 1
        self.walk_margin = 0
        self.walk_spacing = 0
        self.walk_frames = self.walk_cols * self.walk_rows

        # move frame counts (adjust to your sheets later)
        self.slam_frames = 10
        self.laser_frames = 10
        self.summon_frames = 10
        
        self.slam_cols,   self.slam_rows   = 10, 1
        self.laser_cols,  self.laser_rows  = 10, 1
        self.summon_cols, self.summon_rows = 10, 1
        self.hurt_cols,   self.hurt_rows   = 10, 1

        # move timings (seconds inside animation timeline)
        self.slam_hit_time = 0.8
        self.laser_fire_time = 0.9
        self.summon_spawn_time = 0.9

        # projectiles (laser)
        self.projectiles = []  # dicts: x,z,angle,speed,lifetime, radius

        # summon limits
        self.max_summon_uses = 30      # total times boss can summon this fight
        self.summon_uses = 0
        self.max_minions_alive = 6    # cap on-screen
        self.minions_per_cast = 3

        # textures (walk needs size for UVs)
        base_dir = r"C:\Users\dream\OneDrive\Desktop\1000 Down\enemy_sprites\Bosses\Slime Boss"
        walk_path  = os.path.join(base_dir, "King Slime Walking.png")
        slam_path  = os.path.join(base_dir, "Slime boss slamming.png")
        laser_path = os.path.join(base_dir, "Slime boss staff attack.png")
        summon_path= os.path.join(base_dir, "Slime boss call slimes.png")
        hurt_path  = os.path.join(base_dir, "Slime boss hit.png")

        self.tex_walk, self.walk_w, self.walk_h = self._load_texture_with_size(walk_path)
        self.tex_slam,   self.slam_w,  self.slam_h  = self._load_texture_with_size(slam_path)
        self.tex_laser,  self.laser_w, self.laser_h = self._load_texture_with_size(laser_path)
        self.tex_summon, self.summon_w,self.summon_h= self._load_texture_with_size(summon_path)
        self.tex_hurt,   self.hurt_w,  self.hurt_h  = self._load_texture_with_size(hurt_path)


        # compute walk frame px
        W, H = self.walk_w, self.walk_h
        c, r, m, s = self.walk_cols, self.walk_rows, self.walk_margin, self.walk_spacing
        self.walk_frame_w = (W - 2*m - (c - 1)*s) // c
        self.walk_frame_h = (H - 2*m - (r - 1)*s) // r

        self.did_slam_damage = False
        self.did_laser_fire = False
        self.did_summon_spawn = False

        self.last_update_time = time.time()
        
    def _strip_uv(self, index, sheet_w, sheet_h, cols, rows, margin=0, spacing=0):
        total = cols * rows
        i = index % total
        c = i % cols
        r = i // cols
        fw = (sheet_w - 2*margin - (cols - 1)*spacing) // cols
        fh = (sheet_h - 2*margin - (rows - 1)*spacing) // rows
        x = margin + c * (fw + spacing)
        y = margin + r * (fh + spacing)
        u0 = x / sheet_w; v0 = y / sheet_h
        u1 = (x + fw) / sheet_w; v1 = (y + fh) / sheet_h
        return u0, v0, u1, v1



    def _load_texture_with_size(self, path):
        if not os.path.exists(path):
            return 0, 1, 1
        img = Image.open(path).transpose(Image.FLIP_TOP_BOTTOM).convert("RGBA")
        w, h = img.size
        tex_id = glGenTextures(1)
        glBindTexture(GL_TEXTURE_2D, tex_id)
        glTexImage2D(GL_TEXTURE_2D, 0, GL_RGBA, w, h, 0, GL_RGBA, GL_UNSIGNED_BYTE, img.tobytes())
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MIN_FILTER, GL_LINEAR)
        glTexParameteri(GL_TEXTURE_2D, GL_TEXTURE_MAG_FILTER, GL_LINEAR)
        return tex_id, w, h

    def _walk_uv(self, index):
        index = index % self.walk_frames
        c = index % self.walk_cols
        r = index // self.walk_cols
        m, s = self.walk_margin, self.walk_spacing
        fw, fh = self.walk_frame_w, self.walk_frame_h
        W, H = self.walk_w, self.walk_h
        x = m + c * (fw + s)
        y = m + r * (fh + s)
        u0 = x / W; v0 = y / H
        u1 = (x + fw) / W; v1 = (y + fh) / H
        return u0, v0, u1, v1

    # ---------- AI ----------
    def _choose_attack(self, game_map):
        choices = ["slam", "laser", "summon"]
        # gate summon if over limits
        if self.summon_uses >= self.max_summon_uses or self._minions_alive(game_map) >= self.max_minions_alive:
            choices.remove("summon")
        self.attack_choice = random.choice(choices)

    def _minions_alive(self, game_map):
        cnt = 0
        for room in game_map.rooms:
            if hasattr(room, 'enemies'):
                for e in room.enemies:
                    if isinstance(e, SlimeMinion) and not e.dead:
                        cnt += 1
        return cnt

    # ---------- Update ----------
    def _current_frames(self):
        if self.state == "slam":
            return max(1, self.slam_cols * self.slam_rows)   # use cols*rows
        if self.state == "laser":
            return max(1, self.laser_cols * self.laser_rows)
        if self.state == "summon":
            return max(1, self.summon_cols * self.summon_rows)
        if self.state == "hurt":
            # if hurt is a sheet, set self.hurt_cols/rows; otherwise return 1
            return max(1, getattr(self, "hurt_cols", 1) * getattr(self, "hurt_rows", 1))
        return max(1, self.walk_frames)

    
    def update_animation(self, dt):
        self.anim_timer += dt
        if self.anim_timer >= self.anim_speed:
            self.anim_timer = 0.0
            self.frame = (self.frame + 1) % self._current_frames()


    def update(self, dt, target_pos, game_map):
        if self.dead:
            return

        # projectiles
        for p in self.projectiles[:]:
            p["x"] += math.cos(p["angle"]) * p["speed"] * dt
            p["z"] += math.sin(p["angle"]) * p["speed"] * dt
            p["lifetime"] -= dt
            if p["lifetime"] <= 0:
                self.projectiles.remove(p)

        # knockback
        if self.knockback_timer > 0:
            self.knockback_timer -= dt
            vx, vz = self.knockback_velocity
            nx = self.x + vx * dt
            nz = self.z + vz * dt
            if not game_map.is_blocked_by_wall(nx, self.z): self.x = nx
            if not game_map.is_blocked_by_wall(self.x, nz): self.z = nz
            self.knockback_velocity = [vx * 0.85, vz * 0.85]
            self.update_animation(dt)
            return

        # target/facing
        tx, _, tz = target_pos
        dx = tx - self.x; dz = tz - self.z
        dist = math.hypot(dx, dz)
        if dx < -0.1: self.facing_left = True
        elif dx > 0.1: self.facing_left = False

        # attack state machine
        if self.is_attacking:
            self.attack_timer += dt
            # slam
            if self.state == "slam":
                if not self.did_slam_damage and self.attack_timer >= self.slam_hit_time:
                    self.did_slam_damage = True
                    # damage application handled in check function; we just mark timing
                if self.attack_timer >= 0.9:
                    self._end_attack()
            # laser
            elif self.state == "laser":
                if not self.did_laser_fire and self.attack_timer >= self.laser_fire_time:
                    self.did_laser_fire = True
                    ang = math.atan2(dz, dx)
                    self._fire_laser(ang)
                if self.attack_timer >= 1.0:
                    self._end_attack()
            # summon
            elif self.state == "summon":
                if not self.did_summon_spawn and self.attack_timer >= self.summon_spawn_time:
                    self.did_summon_spawn = True
                    self._do_summon(game_map)
                if self.attack_timer >= 1.0:
                    self._end_attack()

            self.update_animation(dt)
            return

        # not attacking → maybe choose one
        if self.attack_cd_timer > 0:
            self.attack_cd_timer -= dt

        if dist < 20.0 and self.attack_cd_timer <= 0:
            self._choose_attack(game_map)
            self._begin_attack(self.attack_choice)
            return

        # else: walk toward player
        if dist > 1.5:
            dx /= dist; dz /= dist
            self.x += dx * self.speed * dt
            self.z += dz * self.speed * dt
            self.state = "walk"
        else:
            self.state = "walk"

        self.update_animation(dt)

    def _begin_attack(self, move):
        self.is_attacking = True
        self.attack_timer = 0.0
        self.frame = 0
        self.anim_timer = 0.0
        self.state = move
        self.attack_cd_timer = self.attack_cooldown
        self.did_slam_damage = False
        self.did_laser_fire = False
        self.did_summon_spawn = False

    def _end_attack(self):
        self.is_attacking = False
        self.state = "walk"
        self.attack_choice = None

    def _fire_laser(self, angle):
        # single fast projectile
        self.projectiles.append({
            "x": self.x,
            "z": self.z,
            "angle": angle,
            "speed": 22.0,
            "lifetime": 2.0,
            "radius": 1.2
        })

    def _do_summon(self, game_map):
        if self.summon_uses >= self.max_summon_uses:
            return
        if self._minions_alive(game_map) >= self.max_minions_alive:
            return
        room = next((r for r in game_map.rooms if getattr(r, 'type', '') == 'boss'), None)
        if room is None:
            return
        n = self.minions_per_cast
        for i in range(n):
            ang = random.uniform(0, 2*math.pi)
            rad = random.uniform(3.0, 6.0)
            sx = self.x + math.cos(ang) * rad
            sz = self.z + math.sin(ang) * rad
            m = SlimeMinion((sx, 0.0, sz))
            if not hasattr(room, 'enemies'):
                room.enemies = []
            room.enemies.append(m)
        self.summon_uses += 1

    # ---------- Draw ----------
    def draw(self):
        self.draw_shadow_circle()  # remove if your render queue draws shadows

        # --- projectiles (delete this block if render queue draws them) ---
        for p in self.projectiles:
            glPushMatrix()
            glTranslatef(p["x"], 1.2, p["z"])
            s = 2.0
            glBegin(GL_QUADS)
            glVertex3f(-s, 0, 0); glVertex3f(s, 0, 0); glVertex3f(s, s, 0); glVertex3f(-s, s, 0)
            glEnd()
            glPopMatrix()

        # --- pick texture + UVs based on state ---
        if self.state == "slam":
            tex = self.tex_slam
            u0, v0, u1, v1 = self._strip_uv(self.frame, self.slam_w, self.slam_h,
                                            self.slam_cols, self.slam_rows)
        elif self.state == "laser":
            tex = self.tex_laser
            u0, v0, u1, v1 = self._strip_uv(self.frame, self.laser_w, self.laser_h,
                                            self.laser_cols, self.laser_rows)
        elif self.state == "summon":
            tex = self.tex_summon
            u0, v0, u1, v1 = self._strip_uv(self.frame, self.summon_w, self.summon_h,
                                            self.summon_cols, self.summon_rows)
        elif self.state == "hurt":
            tex = self.tex_hurt
            # if hurt is a single full-frame image, skip _strip_uv
            if getattr(self, "hurt_cols", 1) * getattr(self, "hurt_rows", 1) > 1:
                u0, v0, u1, v1 = self._strip_uv(self.frame, self.hurt_w, self.hurt_h,
                                                self.hurt_cols, self.hurt_rows)
            else:
                u0, v0, u1, v1 = 0.0, 0.0, 1.0, 1.0
        else:
            tex = self.tex_walk
            u0, v0, u1, v1 = self._walk_uv(self.frame)  # 7-frame strip you already computed

        # --- draw boss sprite quad ---
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, tex)
        glColor4f(1, 1, 1, 1)

        glPushMatrix()
        glTranslatef(self.x, self.y, self.z)
        glBegin(GL_QUADS)
        if self.facing_left:
            glTexCoord2f(u1, v0); glVertex3f(-self.size, 0, 0)
            glTexCoord2f(u0, v0); glVertex3f(self.size, 0, 0)
            glTexCoord2f(u0, v1); glVertex3f(self.size, self.size * 2.2, 0)
            glTexCoord2f(u1, v1); glVertex3f(-self.size, self.size * 2.2, 0)
        else:
            glTexCoord2f(u0, v0); glVertex3f(-self.size, 0, 0)
            glTexCoord2f(u1, v0); glVertex3f(self.size, 0, 0)
            glTexCoord2f(u1, v1); glVertex3f(self.size, self.size * 2.2, 0)
            glTexCoord2f(u0, v1); glVertex3f(-self.size, self.size * 2.2, 0)
        glEnd()
        glPopMatrix()

        glBindTexture(GL_TEXTURE_2D, 0)
        glDisable(GL_TEXTURE_2D)

        # --- slam telegraph (delete if render queue draws it) ---
        if self.state == "slam" and self.is_attacking:
            self._draw_slam_aoe()
            
    def draw_shadow_circle(self):
        r = getattr(self, "shadow_radius", self.size * 0.9)
        a = getattr(self, "shadow_alpha", 0.45)
        y = getattr(self, "shadow_y", 0.05)

        glColor4f(1, 1, 1, 1)
        glPushMatrix()
        glTranslatef(self.x, y, self.z)

        segments = 40
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)
        for i in range(segments + 1):
            ang = 2 * math.pi * i / segments
            glVertex3f(math.cos(ang) * r, 0, math.sin(ang) * r)
        glEnd()

        glPopMatrix()



    def _draw_slam_aoe(self):
        
        active = self.attack_timer >= self.slam_hit_time
        glColor4f(1.0, 0.3, 0.1, 0.65 if active else 0.35)
        glPushMatrix()
        glTranslatef(self.x, 0.8, self.z)
        radius = 6.0
        glBegin(GL_TRIANGLE_FAN)
        glVertex3f(0, 0, 0)
        for i in range(40):
            ang = 2*math.pi * i / 39.0
            glVertex3f(math.cos(ang)*radius, 0, math.sin(ang)*radius)
        glEnd()
        glPopMatrix()
        glColor4f(1,1,1,1)

import math
from OpenGL.GL import *
from utils import load_texture_from_image
from Town_Objects.butterfly import Butterfly
from Town_Objects.chicken import Chicken   


class TownMap:
    def __init__(self):
        self.rooms = []  # Optional if you want modular town parts
        self.boundary_min_x = -50
        self.boundary_max_x = 50
        self.boundary_min_z = -50
        self.boundary_max_z = 50
        self.ground_thickness = 70.0  # adjust depth as desired
        self.portal_zone = (35, -35)  # Coordinates of dungeon portal
        self.portal_radius = 3.5
        self.ground_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\Town_Ground.png")
         # 🏠 Load house wall textures
        self.wall_front_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\house front.png")
        self.wall_back_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\house back.png")
        self.wall_left_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\house left side.png")
        self.wall_right_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\house right side.png")
        
        self.house_positions = [
            (-35, -30),
            (-20, -30),
            (-35, -15),
            (-20, -15)
        ]
        
        # Define house placement and dimensions
        self.house_x = -20  # adjust as needed
        self.house_z = 10
        self.house_width = 8
        self.house_depth = 6
        self.house_height = 5
        
        self.roof_left_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\house roof 1.png")
        self.roof_right_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\house roof 2.png")
        self.triangle_front_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\house roof siding actual.png")
        self.triangle_back_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\house roof siding actual.png")
        
        self.fence_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\fence actual final.png")
        
        self.inner_fence_center_x = -24
        self.inner_fence_center_z = 24
        self.inner_fence_half_size = 15

        self.inner_fence_min_x = self.inner_fence_center_x - self.inner_fence_half_size
        self.inner_fence_max_x = self.inner_fence_center_x + self.inner_fence_half_size
        self.inner_fence_min_z = self.inner_fence_center_z - self.inner_fence_half_size
        self.inner_fence_max_z = self.inner_fence_center_z + self.inner_fence_half_size
        
        self.portal_sprite_sheet = load_texture_from_image(
            r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\portal_sprite.png"
        )
        self.portal_frame_count = 6
        self.portal_columns = 6
        self.portal_rows = 1
        self.portal_frame = 0
        self.portal_anim_timer = 0.0
        self.portal_anim_speed = 0.1  # seconds per frame
        
        self.skill_tree_texture = load_texture_from_image(
            r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\The_skill_tree.png"
        )
        self.skill_tree_pos = (10, -35)  # (x, z) — feel free to move this
        self.skill_tree_size = (7, 7)  # width and height of the sprite on screen
        
        self.merchant_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\Merchant.png")
        self.merchant_frame = 0
        self.merchant_frame_time = 0.0
        self.merchant_total_frames = 16
        self.merchant_frame_duration = 0.1  # seconds per frame
        self.merchant_pos = (10, -8)
        
        self.chest_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\treasure-1.png")

        self.fountain_texture = load_texture_from_image(r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\fountain.png")
        self.fountain_frame = 0
        self.fountain_timer = 0.0
        self.fountain_anim_speed = 0.15  # seconds per frame
        self.fountain_frame_count = 3
        
        self.butterflies = [
            Butterfly(12, 10),
            Butterfly(15, 14),
            Butterfly(17, 20),
            Butterfly(22, 17),
            Butterfly(26, 18),
            Butterfly(30, 22),
            Butterfly(24, 28),
            Butterfly(20, 32),
            Butterfly(28, 12),
            Butterfly(33, 25),
        ]
        
        
    def draw_fountain(self):
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBindTexture(GL_TEXTURE_2D, self.fountain_texture)

        x, z = 22, 22
        y = 0.0  # top of the rectangular prism
        w = 8.0  # width of sprite in world units
        h = 8.0  # height of sprite

        frame_index = self.fountain_frame
        tex_w = 1.0 / self.fountain_frame_count
        u0 = frame_index * tex_w
        u1 = u0 + tex_w

        glColor4f(1, 1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1); glVertex3f(x - w / 2, y, z)
        glTexCoord2f(u1, 1); glVertex3f(x + w / 2, y, z)
        glTexCoord2f(u1, 0); glVertex3f(x + w / 2, y + h, z)
        glTexCoord2f(u0, 0); glVertex3f(x - w / 2, y + h, z)
        glEnd()

        glDisable(GL_BLEND)
        glDisable(GL_TEXTURE_2D)
        
    def update_fountain(self, dt):
        self.fountain_timer += dt
        if self.fountain_timer >= self.fountain_anim_speed:
            self.fountain_timer = 0
            self.fountain_frame = (self.fountain_frame + 1) % self.fountain_frame_count

    def draw_treasure_chest(self):
        x, z = 35, -8
        width, height = 7 ,7
        y = 0.1  # base height off the ground

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBindTexture(GL_TEXTURE_2D, self.chest_texture)
        glColor4f(1, 1, 1, 1)

        glBegin(GL_QUADS)
        # Facing the camera, upright (Y-axis) orientation
        glTexCoord2f(0, 1); glVertex3f(x - width / 2, y, z)
        glTexCoord2f(1, 1); glVertex3f(x + width / 2, y, z)
        glTexCoord2f(1, 0); glVertex3f(x + width / 2, y + height, z)
        glTexCoord2f(0, 0); glVertex3f(x - width / 2, y + height, z)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)
            
    def update_merchant(self, dt):
        self.merchant_frame_time += dt
        if self.merchant_frame_time >= self.merchant_frame_duration:
            self.merchant_frame_time -= self.merchant_frame_duration
            self.merchant_frame = (self.merchant_frame + 1) % self.merchant_total_frames
            
    def draw_merchant(self):
        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBindTexture(GL_TEXTURE_2D, self.merchant_texture)

        x, z = self.merchant_pos
        y = 0.1
        w = 5.0
        h = 5.5

        frame_index = self.merchant_frame
        tex_w = 1.0 / self.merchant_total_frames
        u0 = frame_index * tex_w
        u1 = u0 + tex_w

        glColor4f(1, 1, 1, 1)
        glBegin(GL_QUADS)
        glTexCoord2f(u0, 1); glVertex3f(x - w / 2, y, z)
        glTexCoord2f(u1, 1); glVertex3f(x + w / 2, y, z)
        glTexCoord2f(u1, 0); glVertex3f(x + w / 2, y + h, z)
        glTexCoord2f(u0, 0); glVertex3f(x - w / 2, y + h, z)
        glEnd()

        glDisable(GL_BLEND)
        glDisable(GL_TEXTURE_2D)
        
    def draw_skill_tree_terminal(self):
        x, z = self.skill_tree_pos
        width, height = self.skill_tree_size
        y = 0.1  # base height off the ground

        glEnable(GL_TEXTURE_2D)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glBindTexture(GL_TEXTURE_2D, self.skill_tree_texture)
        glColor4f(1, 1, 1, 1)

        glBegin(GL_QUADS)
        # Facing the camera, upright (Y-axis) orientation
        glTexCoord2f(0, 1); glVertex3f(x - width / 2, y, z)
        glTexCoord2f(1, 1); glVertex3f(x + width / 2, y, z)
        glTexCoord2f(1, 0); glVertex3f(x + width / 2, y + height, z)
        glTexCoord2f(0, 0); glVertex3f(x - width / 2, y + height, z)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)
        
    def update_portal(self, dt):
        self.portal_anim_timer += dt
        if self.portal_anim_timer >= self.portal_anim_speed:
            self.portal_anim_timer = 0
            self.portal_frame = (self.portal_frame + 1) % self.portal_frame_count
            
    def draw_portal(self):
        frame = self.portal_frame
        cols = self.portal_columns
        rows = self.portal_rows

        u = (frame % cols) / cols
        v = (frame // cols) / rows
        u_step = 1 / cols
        v_step = 1 / rows

        x, z = self.portal_zone
        y = 0.1  # height off the ground
        half_size = self.portal_radius  # visual size of portal

        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.portal_sprite_sheet)
        glEnable(GL_BLEND)
        glBlendFunc(GL_SRC_ALPHA, GL_ONE_MINUS_SRC_ALPHA)
        glColor4f(1, 1, 1, 1)

        glBegin(GL_QUADS)
        # Now rendering in the Y-Z plane, upright like a standing sign facing the camera
        glTexCoord2f(u, v + v_step);     glVertex3f(x - half_size, y, z)
        glTexCoord2f(u + u_step, v + v_step); glVertex3f(x + half_size, y, z)
        glTexCoord2f(u + u_step, v);     glVertex3f(x + half_size, y + 2 * half_size, z)
        glTexCoord2f(u, v);              glVertex3f(x - half_size, y + 2 * half_size, z)
        glEnd()

        glDisable(GL_TEXTURE_2D)
        glDisable(GL_BLEND)

    def draw_fence_segment(self, x, z, orientation):
        """Draw a single fence segment at (x,z) with vertical flip and corrected orientation."""
        glBindTexture(GL_TEXTURE_2D, self.fence_texture)
        glBegin(GL_QUADS)

        size = 2.0  # ~1 world unit per PNG

        if orientation == "EW":  # fence should face front-back
            glTexCoord2f(0, 1); glVertex3f(x - size/2, 0, z)
            glTexCoord2f(1, 1); glVertex3f(x + size/2, 0, z)
            glTexCoord2f(1, 0); glVertex3f(x + size/2, size, z)
            glTexCoord2f(0, 0); glVertex3f(x - size/2, size, z)

        elif orientation == "NS":  # fence should face left-right
            glTexCoord2f(0, 1); glVertex3f(x, 0, z - size/2)
            glTexCoord2f(1, 1); glVertex3f(x, 0, z + size/2)
            glTexCoord2f(1, 0); glVertex3f(x, size, z + size/2)
            glTexCoord2f(0, 0); glVertex3f(x, size, z - size/2)

        glEnd()
        
    def draw_fenced_area(self):
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.fence_texture)

        min_x = self.inner_fence_min_x
        max_x = self.inner_fence_max_x
        min_z = self.inner_fence_min_z
        max_z = self.inner_fence_max_z

        door_width = 4
        door_start_x = self.inner_fence_center_x - door_width // 2
        door_end_x = door_start_x + door_width

        # North side
        for x in range(int(min_x), int(max_x - 1)):
            self.draw_fence_segment(x + 1.0, min_z, "EW")

        # South side with doorway gap
        for x in range(int(min_x), int(max_x - 1)):
            if door_start_x <= x + 1.0 < door_end_x:
                continue
            self.draw_fence_segment(x + 1.0, max_z, "EW")

        # West side
        for z in range(int(min_z), int(max_z - 1)):
            self.draw_fence_segment(min_x, z + 1.0, "NS")

        # East side
        for z in range(int(min_z), int(max_z - 1)):
            self.draw_fence_segment(max_x, z + 1.0, "NS")

        glDisable(GL_TEXTURE_2D)

        # ✅ Store doorway coords if needed elsewhere
        self.inner_doorway_coords = (door_start_x + 1, max_z, door_end_x - 2)
            
    def draw_fences(self):
        glEnable(GL_TEXTURE_2D)
        
        glBindTexture(GL_TEXTURE_2D, self.fence_texture)

        # North edge (z = boundary_min_z)
        z = self.boundary_min_z
        for x in range(int(self.boundary_min_x), int(self.boundary_max_x -1)):
            self.draw_fence_segment(x + 1.0, z, "EW")

        # South edge (z = boundary_max_z)
        z = self.boundary_max_z
        for x in range(int(self.boundary_min_x), int(self.boundary_max_x -1)):
            self.draw_fence_segment(x + 1.0, z, "EW")

        # West edge (x = boundary_min_x)
        x = self.boundary_min_x
        for z in range(int(self.boundary_min_z), int(self.boundary_max_z -1)):
            self.draw_fence_segment(x, z + 1.0, "NS")

        # East edge (x = boundary_max_x)
        x = self.boundary_max_x
        for z in range(int(self.boundary_min_z), int(self.boundary_max_z -1)):
            self.draw_fence_segment(x, z + 1.0, "NS")
        
        glDisable(GL_TEXTURE_2D) 
                
    def is_blocked_by_wall(self, x, z):
        # Walls along the edge of the town map
        buffer = 0.5  # how close to edge before blocked
        if x <= self.boundary_min_x + buffer or x >= self.boundary_max_x - buffer:
            return True
        if z <= self.boundary_min_z + buffer or z >= self.boundary_max_z - buffer:
            return True

        # ✅ Future: add buildings or objects blocking logic here
        for hx, hz in self.house_positions:
            w, d = 8, 4
            if (hx <= x <= hx + w) and (hz - d <= z <= hz + d):
                return True
            
        # SOUTH wall (facing camera), allow doorway gap
        if (
            self.inner_fence_min_x <= x <= self.inner_fence_max_x and
            math.isclose(z, self.inner_fence_max_z, abs_tol=0.4) and
            not (self.inner_doorway_coords[0] <= x <= self.inner_doorway_coords[2])
        ):
            return True

        # NORTH wall (opposite side)
        if (
            self.inner_fence_min_x <= x <= self.inner_fence_max_x and
            math.isclose(z, self.inner_fence_min_z, abs_tol=0.4)
        ):
            return True

        # WEST wall (left side)
        if (
            math.isclose(x, self.inner_fence_min_x, abs_tol=0.4) and
            self.inner_fence_min_z <= z <= self.inner_fence_max_z
        ):
            return True

        # EAST wall (right side)
        if (
            math.isclose(x, self.inner_fence_max_x, abs_tol=0.4) and
            self.inner_fence_min_z <= z <= self.inner_fence_max_z
        ):
            return True

        return False
    
    def draw_house(self, x, z):
        w = 8  # width
        d = 4  # depth
        h = 6  # wall height
        roof_height = h + 4

        glEnable(GL_TEXTURE_2D)

        # 🔄 Front wall (flipped vertically)
        glBindTexture(GL_TEXTURE_2D, self.wall_front_texture)
        glBegin(GL_QUADS)
        glTexCoord2f(0,1); glVertex3f(x, 0, z + d)
        glTexCoord2f(1,1); glVertex3f(x + w, 0, z + d)
        glTexCoord2f(1,0); glVertex3f(x + w, h, z + d)
        glTexCoord2f(0,0); glVertex3f(x, h, z + d)
        glEnd()

        # 🔄 Back wall (flipped vertically)
        glBindTexture(GL_TEXTURE_2D, self.wall_back_texture)
        glBegin(GL_QUADS)
        glTexCoord2f(0,1); glVertex3f(x, 0, z - d)
        glTexCoord2f(1,1); glVertex3f(x + w, 0, z - d)
        glTexCoord2f(1,0); glVertex3f(x + w, h, z - d)
        glTexCoord2f(0,0); glVertex3f(x, h, z - d)
        glEnd()

        # 🔄 Left wall (flipped vertically)
        glBindTexture(GL_TEXTURE_2D, self.wall_left_texture)
        glBegin(GL_QUADS)
        glTexCoord2f(0,1); glVertex3f(x, 0, z - d)
        glTexCoord2f(1,1); glVertex3f(x, 0, z + d)
        glTexCoord2f(1,0); glVertex3f(x, h, z + d)
        glTexCoord2f(0,0); glVertex3f(x, h, z - d)
        glEnd()

        # 🔄 Right wall (flipped vertically)
        glBindTexture(GL_TEXTURE_2D, self.wall_right_texture)
        glBegin(GL_QUADS)
        glTexCoord2f(0,1); glVertex3f(x + w, 0, z - d)
        glTexCoord2f(1,1); glVertex3f(x + w, 0, z + d)
        glTexCoord2f(1,0); glVertex3f(x + w, h, z + d)
        glTexCoord2f(0,0); glVertex3f(x + w, h, z - d)
        glEnd()

        # ✅ Draw roof slopes (leave as is unless you see flipped issues)
        glBindTexture(GL_TEXTURE_2D, self.roof_left_texture)
        glBegin(GL_QUADS)
        glTexCoord2f(0,0); glVertex3f(x, h, z - d)
        glTexCoord2f(1,0); glVertex3f(x, h, z + d)
        glTexCoord2f(1,1); glVertex3f(x + w/2, roof_height, z + d)
        glTexCoord2f(0,1); glVertex3f(x + w/2, roof_height, z - d)
        glEnd()

        glBindTexture(GL_TEXTURE_2D, self.roof_right_texture)
        glBegin(GL_QUADS)
        glTexCoord2f(1,0); glVertex3f(x + w/2, roof_height, z - d)
        glTexCoord2f(0,0); glVertex3f(x + w/2, roof_height, z + d)
        glTexCoord2f(0,1); glVertex3f(x + w, h, z + d)
        glTexCoord2f(1,1); glVertex3f(x + w, h, z - d)
        glEnd()

        #### ✅ Front triangular siding
        glBindTexture(GL_TEXTURE_2D, self.triangle_front_texture)
        glBegin(GL_TRIANGLES)
        glTexCoord2f(0.5,0); glVertex3f(x + w/2, roof_height, z + d)  # apex
        glTexCoord2f(0,1); glVertex3f(x, h, z + d)                   # bottom left
        glTexCoord2f(1,1); glVertex3f(x + w, h, z + d)               # bottom right
        glEnd()

        #### ✅ Back triangular siding
        glBindTexture(GL_TEXTURE_2D, self.triangle_back_texture)
        glBegin(GL_TRIANGLES)
        glTexCoord2f(0.5,0); glVertex3f(x + w/2, roof_height, z - d)  # apex
        glTexCoord2f(0,1); glVertex3f(x, h, z - d)                   # bottom left
        glTexCoord2f(1,1); glVertex3f(x + w, h, z - d)               # bottom right
        glEnd()

        glDisable(GL_TEXTURE_2D)

        # 🔄 Reset color state for OpenGL
        glColor4f(1,1,1,1)
        

    def draw(self):
        glEnable(GL_TEXTURE_2D)
        glBindTexture(GL_TEXTURE_2D, self.ground_texture)

        size = 50  # half-width and half-height
        y_top = 0
        y_bottom = -self.ground_thickness

        glColor3f(1, 1, 1)

        # Top face (textured)
        glBegin(GL_QUADS)
        glTexCoord2f(0, 0); glVertex3f(-size, y_top, -size)
        glTexCoord2f(1, 0); glVertex3f( size, y_top, -size)
        glTexCoord2f(1, 1); glVertex3f( size, y_top,  size)
        glTexCoord2f(0, 1); glVertex3f(-size, y_top,  size)
        glEnd()
        
        self.draw_fences()
        self.draw_fenced_area()
        self.draw_portal()
        self.update_portal(0.016)  # Update portal animation (assuming ~60 FPS)
        self.draw_skill_tree_terminal()
        self.draw_merchant()
        self.update_merchant(0.016)  # Update merchant animation
        self.draw_treasure_chest()
        self.draw_fountain()
        self.update_fountain(0.016)  # Update fountain animation
        for b in self.butterflies:
            b.draw()
        for b in self.butterflies:
            b.update(0.016)  # Update butterflies

        glDisable(GL_TEXTURE_2D)

        # Side faces (untextured grey stone)
        glColor3f(0.5, 0.5, 0.5)
        glBegin(GL_QUADS)
        # North side
        glVertex3f(-size, y_top, -size)
        glVertex3f( size, y_top, -size)
        glVertex3f( size, y_bottom, -size)
        glVertex3f(-size, y_bottom, -size)
        # South side
        glVertex3f(-size, y_top, size)
        glVertex3f( size, y_top, size)
        glVertex3f( size, y_bottom, size)
        glVertex3f(-size, y_bottom, size)
        # West side
        glVertex3f(-size, y_top, -size)
        glVertex3f(-size, y_top, size)
        glVertex3f(-size, y_bottom, size)
        glVertex3f(-size, y_bottom, -size)
        # East side
        glVertex3f(size, y_top, -size)
        glVertex3f(size, y_top, size)
        glVertex3f(size, y_bottom, size)
        glVertex3f(size, y_bottom, -size)
        glEnd()

        # Bottom face (untextured grey)
        glBegin(GL_QUADS)
        glVertex3f(-size, y_bottom, -size)
        glVertex3f( size, y_bottom, -size)
        glVertex3f( size, y_bottom,  size)
        glVertex3f(-size, y_bottom,  size)
        glEnd()
        

        for pos in self.house_positions:
            self.draw_house(*pos)

    def is_all_players_in_portal(self, players):
        count = 0
        for p in players:
            dx = p.x - self.portal_zone[0]
            dz = p.z - self.portal_zone[1]
            if math.sqrt(dx ** 2 + dz ** 2) <= self.portal_radius:
                count += 1
        return count == len([p for p in players if not p.dead])
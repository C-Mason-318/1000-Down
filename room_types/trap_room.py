from room_types.base_room import Room
from utils import load_texture_from_image
from Special_Room_Sprite_Objects import TrapGateSpriteObject
import random
from enemies.enemy_factory import EnemyFactory


BLOCKED_DOORS = set()

class TrapRoom(Room):
    def __init__(self, width, height, floor_textures, wall_textures, grid_position):
        super().__init__(width, height, floor_textures, wall_textures, grid_position)
        self.type = "trap"
        self.trap_triggered = False
        self.doors_locked = False
        self.trigger_margin = 1
        self.conditions_met_for_unlock = False
        self.trap_cleared = False
        self.trap_skip_update = False
        
        self.gates = []
        self.enemies = []
        self.enemies_to_spawn = random.randint(20, 30)
        self.active_enemies = []  # stores instantiated enemies
        self.spawn_timer = 0.0
        self.spawn_interval = 1.5  # seconds between spawns (adjust as needed)

        # ✅ Load gate textures once
        gate_up_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\trap gate up.png"
        gate_static_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\trap gate.png"
        gate_down_path = r"C:\Users\dream\OneDrive\Desktop\1000 Down\asset sprites and images\trap gate down.png"

        self.gate_up_sheet = load_texture_from_image(gate_up_path)
        self.gate_static_texture = load_texture_from_image(gate_static_path)
        self.gate_down_sheet = load_texture_from_image(gate_down_path)

    def unlock_trap(self):
        for gate in self.gates:
            gate.gate_state = "down"
            
        BLOCKED_DOORS.clear()
        

    def contains_for_trap(self, x, z):
        half_width = self.width / 2 - self.trigger_margin
        half_height = self.height / 2 - self.trigger_margin

        return (
            self.cx - half_width <= x <= self.cx + half_width and
            self.cz - half_height <= z <= self.cz + half_height
        )

    def check_and_trigger_trap(self, player):
        if self.contains_for_trap(player.x, player.z):
            self.trap_triggered = True
            return True

    def trigger_trap(self, players):

        for player in players:
            player.x = self.cx
            player.z = self.cz

        for gate in self.gates:
            gate.trigger_up()

        # Block doors when trap is active
        for door in self.doors:
            dir = door['dir']
            door_x = int(door['x'])
            door_z = int(door['z'])

            if dir in ['N', 'S']:
                min_x = door_x - 3
                max_x = door_x + 2
                min_z = door_z - 1
                max_z = door_z + 1
            elif dir in ['E', 'W']:
                min_x = door_x - 1
                max_x = door_x + 1
                min_z = door_z - 3
                max_z = door_z + 2

            BLOCKED_DOORS.add((min_x, min_z, max_x, max_z))
        
        self.gates = []
        for door in self.doors:
            dir = door['dir']
            gate_obj = TrapGateSpriteObject(
                x=door['x'],
                z=door['z'],
                orientation = "NS" if dir in ['N', 'S'] else "EW",
                up_texture=self.gate_up_sheet,
                static_texture=self.gate_static_texture,
                down_texture=self.gate_down_sheet,
                frame_count=8
            )
            gate_obj.gate_state = "up"
            self.gates.append(gate_obj)

        self.trap_triggered = True
        
    def update_trap(self, dt, level):
        
        if not self.trap_triggered:
            return
        
        self.update_gates(dt)

        # 🕒 Handle spawning at intervals
        if self.enemies_to_spawn > 0:
            self.spawn_timer += dt
            if self.spawn_timer >= self.spawn_interval:
                self.spawn_timer = 0.0

                spawn_x = self.cx + random.randint(-self.width // 2 + 1, self.width // 2 - 1)
                spawn_z = self.cz + random.randint(-self.height // 2 + 1, self.height // 2 - 1)
                enemy = EnemyFactory.spawn_random_enemy_for_trap(level, spawn_x, spawn_z)

                self.active_enemies.append(enemy)
                self.enemies_to_spawn -= 1

        # ✅ Keep enemies until ALL pending drops are harvested
        def _has_pending(e):
            return (
                getattr(e, "pending_coin", None)
                or getattr(e, "pending_health_orb", None)
                or (getattr(e, "pending_health_orbs", []) or [])
                or (getattr(e, "pending_exp_orbs", []) or [])
            )

        self.active_enemies = [e for e in self.active_enemies if (not e.dead) or _has_pending(e)]

        # ✅ Sync self.enemies to reflect active_enemies
        self.enemies = self.active_enemies.copy()


        if self.enemies_to_spawn == 0 and len(self.active_enemies) == 0 and not self.trap_cleared:
            self.trap_cleared = True
            self.unlock_trap()

    def update_gates(self, dt):
        for gate in self.gates:
            if gate.set_end_flag:
                self.trap_skip_update = True
            gate.update(dt)

    def draw_gates(self, cam_x, cam_y, cam_z):
        for gate in self.gates:
            gate.draw(cam_x, cam_y, cam_z)
            
            
# input_devices.py
import pygame, time

_controllers = {}           # instance_id -> Joystick
controller_to_player = {}   # instance_id -> Player
player_to_controller = {}   # player_id -> instance_id
player_preferred_guid = {}  # player_id -> guid string

_hotplug_dirty = False      # set True when add/remove occurs (for throttled rebind)

def _guid(js):
    try:
        return js.get_guid()
    except Exception:
        return str(js.get_instance_id())

def init():
    if not pygame.joystick.get_init():
        pygame.joystick.init()
    scan()

def scan():
    _controllers.clear()
    for i in range(pygame.joystick.get_count()):
        js = pygame.joystick.Joystick(i)
        js.init()
        _controllers[js.get_instance_id()] = js

def handle_hotplug_event(event):
    global _hotplug_dirty
    try:
        if event.type == pygame.JOYDEVICEADDED:
            idx = getattr(event, "device_index", -1)
            if idx is None or idx < 0:
                return
            js = pygame.joystick.Joystick(idx)
            js.init()
            inst = js.get_instance_id()
            # Ignore duplicate adds
            if inst not in _controllers:
                _controllers[inst] = js
                _hotplug_dirty = True

        elif event.type == pygame.JOYDEVICEREMOVED:
            inst = getattr(event, "instance_id", None)
            if inst is None:
                return
            # Safe pops everywhere (no KeyError)
            _controllers.pop(inst, None)
            player = controller_to_player.pop(inst, None)
            if player is not None:
                player_to_controller.pop(id(player), None)
            _hotplug_dirty = True
    except Exception as e:
        # Swallow errors so SDL’s event pump never gets left with an exception set
        # (those manifest as SystemError from pygame.event.get()).
        print(f"[hotplug] swallowed error: {e}")

def update_from_events(events):
    for ev in events:
        if ev.type in (pygame.JOYDEVICEADDED, pygame.JOYDEVICEREMOVED):
            handle_hotplug_event(ev)

def all_controllers():
    return list(_controllers.values())

def assign_controllers_to_players(players):
    # keep still-valid bindings
    bound = set()
    for p in players:
        pid = id(p)
        inst = player_to_controller.get(pid)
        if inst in _controllers:
            controller_to_player[inst] = p
            bound.add(inst)
        else:
            player_to_controller.pop(pid, None)

    # try sticky GUID rebinding first
    by_guid = { _guid(js): inst for inst, js in _controllers.items() }
    free = [inst for inst in _controllers if inst not in bound and inst not in controller_to_player]

    for p in players:
        pid = id(p)
        if pid in player_to_controller:
            continue
        pref = player_preferred_guid.get(pid)
        inst = by_guid.get(pref)
        if inst in free:
            player_to_controller[pid] = inst
            controller_to_player[inst] = p
            free.remove(inst)

    # fill remaining players first-come-first-serve
    for p in players:
        pid = id(p)
        if pid not in player_to_controller and free:
            inst = free.pop(0)
            player_to_controller[pid] = inst
            controller_to_player[inst] = p

    # record (or refresh) each player's preferred GUID
    for p in players:
        pid = id(p)
        inst = player_to_controller.get(pid)
        js = _controllers.get(inst)
        if js:
            player_preferred_guid[pid] = _guid(js)

def get_player_joystick(player):
    inst = player_to_controller.get(id(player))
    return _controllers.get(inst)  # returns None safely

def hotplug_rebind_needed():
    return _hotplug_dirty

def clear_hotplug_flag():
    global _hotplug_dirty
    _hotplug_dirty = False

def clear_mappings():
    controller_to_player.clear()
    player_to_controller.clear()  
    player_preferred_guid.clear()
    
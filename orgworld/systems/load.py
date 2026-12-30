import importlib, json
from orgworld.systems.world import World, SYSTEMS


def load_env(env):
    if isinstance(env, str):
        env = json.load(open(env))
    world = World()
    for s in SYSTEMS:
        importlib.import_module(f"orgworld.systems.{s}").load(world, env)
    return world

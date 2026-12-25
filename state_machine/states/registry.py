registry = {}

def register(cls):
    name = cls.__name__

    if name in registry:
        raise ValueError(f"{name} already registered")

    registry[name] = cls
    return cls


def create_state(name, *args, **kwargs):
    if name not in registry:
        raise ValueError(f"Unknown class: {name}")

    return registry[name](*args, **kwargs)
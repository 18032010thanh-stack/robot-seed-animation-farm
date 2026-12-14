"""Reusable source-specific elderly cleaner; Blender imports are lazy."""

def build(*args,**kwargs):
    from .character import build as implementation
    return implementation(*args,**kwargs)

def pose(*args,**kwargs):
    from .character import pose as implementation
    return implementation(*args,**kwargs)

def build_head(*args,**kwargs):
    from .head import build_head as implementation
    return implementation(*args,**kwargs)

def set_head_view(*args,**kwargs):
    from .head import set_head_view as implementation
    return implementation(*args,**kwargs)

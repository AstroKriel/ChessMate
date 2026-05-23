## { MODULE

##
## === DEPENDENCIES
##

## third-party
import pyffish

##
## === CONSTANTS
##

WALL_VARIANT_NAME: str = "wallchess"

## variant inherits standard chess; `wallingRule = none` keeps walls baked into
## the FEN as `*` characters without forcing the player to place a wall each turn.
_VARIANT_CONFIG: str = f"[{WALL_VARIANT_NAME}:chess]\nwallingRule = none\n"

##
## === REGISTRATION
##

def register_wall_variant() -> None:
    """Register the `wallchess` variant with pyffish; idempotent."""
    pyffish.load_variant_config(_VARIANT_CONFIG)

## eagerly register on import so downstream modules can call pyffish APIs
## with `WALL_VARIANT_NAME` without an explicit setup step.
register_wall_variant()

## } MODULE

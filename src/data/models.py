"""Pydantic data models for YAML validation."""

from typing import Dict, List, Optional, Union
from pydantic import BaseModel, Field


class NaturalWeaponData(BaseModel):
    """Natural weapon data for creatures without equipment."""
    damage: str = "1d3"
    damage_type: str = "melee"
    range: int = 1


class BeingData(BaseModel):
    """
    Being (creature/monster) data from YAML.

    Validates and normalizes data loaded from beings.yaml.
    """
    id: str
    name: str
    ascii: str = Field(min_length=1, max_length=1)
    color: str

    # Stats
    hp: int = Field(ge=1, default=10)
    armor: int = Field(ge=0, default=0)
    speed: int = Field(ge=1, le=300, default=100)
    accuracy: int = 0
    strength: int = 0
    to_hit: int = 0
    vision_range: int = 8

    # Spawning
    min_level: int = Field(ge=0, default=0, alias="min_lev")
    max_level: int = Field(ge=0, default=25, alias="max_lev")

    # Progression
    xp_value: int = Field(ge=0, default=0, alias="xp")

    # AI
    ai_type: str = "simple"

    # Weapon (can be item ID string or natural weapon data)
    weapon: Optional[Union[str, NaturalWeaponData]] = None

    # Starting equipment
    starting_ammo: Optional[List[Dict]] = None

    # Resistances (damage type -> percentage)
    resist: Optional[Dict[str, int]] = None

    class Config:
        populate_by_name = True  # Allow both field name and alias


class ItemData(BaseModel):
    """
    Item (weapon/armor/consumable) data from YAML.

    Validates and normalizes data loaded from items.yaml.
    """
    id: str
    name: str
    type: str  # ranged, melee, armor, ammo, consumable, boots

    # Rendering
    ascii: str = Field(min_length=1, max_length=1, default=')')
    color: str = "lightgray"

    # Weapon properties
    damage: Optional[str] = None
    damage_type: str = Field(default="bullet", alias="damagetype")
    ammo_type: Optional[str] = Field(default=None, alias="ammo_id")
    ammo_max: int = Field(ge=0, default=0, alias="ammomax")
    accuracy: int = Field(default=0, alias="acc")
    fire_time: int = Field(ge=0, default=100, alias="shotcost")
    reload_time: int = Field(ge=0, default=100, alias="reloadtime")
    range: int = Field(ge=0, default=0)
    radius: int = Field(ge=0, default=0)

    # Armor properties
    armor_value: int = Field(ge=0, default=0, alias="armor")
    armor_durability: int = Field(ge=0, default=0, alias="durability")
    protection: Optional[Dict[str, int]] = Field(default=None, alias="resist")

    # Missile appearance
    missile_char: str = Field(default='-', alias="misascii")
    missile_color: str = Field(default="white", alias="miscolor")

    # Description
    description: str = Field(default="", alias="desc")

    class Config:
        populate_by_name = True  # Allow both field name and alias

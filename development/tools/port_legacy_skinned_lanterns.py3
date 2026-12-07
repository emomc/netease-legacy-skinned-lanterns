#!/usr/bin/env python3
"""Convert Steven-Baez/legacy-skinned-lanterns into a Bedrock add-on.

The source project is a Java Edition mod.  This converter keeps its block ids,
recipes, textures, model elements, and UVs while emitting separate behavior and
resource pack block definitions for Bedrock.
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
from copy import deepcopy
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw


NAMESPACE = "emomcgddl"
FORMAT_VERSION = "1.21.40"
GEOMETRY_VERSION = "1.21.0"
CREATIVE_PAGE = "skinned_lanterns"
CREATIVE_PAGE_LABEL = "itemCategory.name.skinned_lanterns"
CREATIVE_PAGE_ICON = "textures/ui/skinned_lanterns_tab"
FLAT_ELEMENT_THICKNESS = 0.01
CHAIN_CONNECTOR_THICKNESS = 0.5

DIRECTION_ROTATIONS = {
    "south": 0,
    "north": 180,
    # Java and Bedrock use opposite handedness after the required X mirror.
    "west": 270,
    "east": 90,
}

"""Legacy display-name tables are replaced below with valid UTF-8-safe values.
COLOR_NAMES = {
    "black": "黑色",
    "blue": "蓝色",
    "brown": "棕色",
    "cyan": "青色",
    "gray": "灰色",
    "green": "绿色",
    "light_blue": "淡蓝色",
    "light_gray": "淡灰色",
    "lime": "黄绿色",
    "magenta": "品红色",
    "orange": "橙色",
    "pink": "粉色",
    "purple": "紫色",
    "red": "红色",
    "white": "白色",
    "yellow": "黄色",
}

EN_COLOR_NAMES = {
    "black": "Black",
    "blue": "Blue",
    "brown": "Brown",
    "cyan": "Cyan",
    "gray": "Gray",
    "green": "Green",
    "light_blue": "Light Blue",
    "light_gray": "Light Gray",
    "lime": "Lime",
    "magenta": "Magenta",
    "orange": "Orange",
    "pink": "Pink",
    "purple": "Purple",
    "red": "Red",
    "white": "White",
    "yellow": "Yellow",
}

SPECIAL_NAMES = {
    "bee": "蜜蜂",
    "blinky": "红色吃豆人",
    "blue_jellyfish": "蓝色水母",
    "clyde": "橙色吃豆人",
    "creeper": "苦力怕",
    "ghost": "幽灵",
    "guardian": "守卫者",
    "honey": "蜂蜜",
    "inky": "蓝色吃豆人",
    "jack_o_lantern": "南瓜",
    "jellyfish": "粉色水母",
    "pacman": "吃豆人",
    "pinky": "粉色吃豆人",
    "pufferfish": "河豚",
    "skeleton": "骷髅",
    "slime": "史莱姆",
    "snowman": "雪傀儡",
    "tiny_potato": "小土豆",
    "wither_skeleton": "凋零骷髅",
    "zombie": "僵尸",
}

"""
COLOR_NAMES = {
    "black": "\u9ed1\u8272",
    "blue": "\u84dd\u8272",
    "brown": "\u68d5\u8272",
    "cyan": "\u9752\u8272",
    "gray": "\u7070\u8272",
    "green": "\u7eff\u8272",
    "light_blue": "\u6d45\u84dd\u8272",
    "light_gray": "\u6d45\u7070\u8272",
    "lime": "\u9ec4\u7eff\u8272",
    "magenta": "\u54c1\u7ea2\u8272",
    "orange": "\u6a59\u8272",
    "pink": "\u7c89\u8272",
    "purple": "\u7d2b\u8272",
    "red": "\u7ea2\u8272",
    "white": "\u767d\u8272",
    "yellow": "\u9ec4\u8272",
}

SPECIAL_NAMES = {
    "bee": "\u871c\u8702",
    "blinky": "\u7ea2\u8272\u5403\u8c46\u4eba",
    "blue_jellyfish": "\u84dd\u8272\u6c34\u6bcd",
    "clyde": "\u6a59\u8272\u5403\u8c46\u4eba",
    "creeper": "\u82e6\u529b\u6015",
    "ghost": "\u5e7d\u7075",
    "guardian": "\u5b88\u536b\u8005",
    "honey": "\u8702\u871c",
    "inky": "\u84dd\u8272\u5403\u8c46\u4eba",
    "jack_o_lantern": "\u5357\u74dc",
    "jellyfish": "\u7c89\u8272\u6c34\u6bcd",
    "pacman": "\u5403\u8c46\u4eba",
    "pinky": "\u7c89\u8272\u5403\u8c46\u4eba",
    "pufferfish": "\u6cb3\u8c5a",
    "skeleton": "\u9ab7\u9ac5",
    "slime": "\u53f2\u83b1\u59c6",
    "snowman": "\u96ea\u5080\u5121",
    "tiny_potato": "\u5c0f\u571f\u8c46",
    "wither_skeleton": "\u51cb\u96f6\u9ab7\u9ac5",
    "zombie": "\u50f5\u5c38",
}

EN_COLOR_NAMES = {
    "black": "Black",
    "blue": "Blue",
    "brown": "Brown",
    "cyan": "Cyan",
    "gray": "Gray",
    "green": "Green",
    "light_blue": "Light Blue",
    "light_gray": "Light Gray",
    "lime": "Lime",
    "magenta": "Magenta",
    "orange": "Orange",
    "pink": "Pink",
    "purple": "Purple",
    "red": "Red",
    "white": "White",
    "yellow": "Yellow",
}

EN_SPECIAL_NAMES = {
    "bee": "Bee",
    "blinky": "Blinky",
    "blue_jellyfish": "Blue Jellyfish",
    "clyde": "Clyde",
    "creeper": "Creeper",
    "ghost": "Ghost",
    "guardian": "Guardian",
    "honey": "Honey",
    "inky": "Inky",
    "jack_o_lantern": "Jack o' Lantern",
    "jellyfish": "Jellyfish",
    "pacman": "Pac-Man",
    "pinky": "Pinky",
    "pufferfish": "Pufferfish",
    "skeleton": "Skeleton",
    "slime": "Slime",
    "snowman": "Snowman",
    "tiny_potato": "Tiny Potato",
    "wither_skeleton": "Wither Skeleton",
    "zombie": "Zombie",
}

CREATIVE_GROUPS = {
    "paper": "itemGroup.name.skinned_lanterns.paper",
    "ornament": "itemGroup.name.skinned_lanterns.ornament",
    "creature": "itemGroup.name.skinned_lanterns.creature",
    "present": "itemGroup.name.skinned_lanterns.present",
    "special": "itemGroup.name.skinned_lanterns.special",
}

CREATIVE_GROUP_ICONS = {
    "paper": f"{NAMESPACE}:paper_lantern_block",
    "ornament": f"{NAMESPACE}:ornament_red_lantern_block",
    "creature": f"{NAMESPACE}:creeper_lantern_block",
    "present": f"{NAMESPACE}:present_red_lantern_block",
}

CREATIVE_GROUP_NAMES_ZH = {
    "paper": "\u7eb8\u706f\u7b3c",
    "ornament": "\u88c5\u9970\u706f\u7b3c",
    "present": "\u793c\u7269\u706f\u7b3c",
    "creature": "\u751f\u7269\u706f\u7b3c",
    "special": "\u7279\u8272\u706f\u7b3c",
}

CREATIVE_GROUP_NAMES_EN = {
    "paper": "Paper Lanterns",
    "ornament": "Ornament Lanterns",
    "present": "Present Lanterns",
    "creature": "Creature Lanterns",
    "special": "Special Lanterns",
}


def creative_family(base_id: str) -> str:
    """Return the Netease creative group family for a lantern."""
    stem = base_id.removesuffix("_lantern_block")
    if stem == "paper" or stem.startswith("paper_"):
        return "paper"
    elif stem.startswith("ornament_"):
        return "ornament"
    elif stem.startswith("present_"):
        return "present"
    elif stem in {"bee", "blinky", "blue_jellyfish", "clyde", "creeper", "ghost", "guardian", "honey", "inky", "jack_o_lantern", "jellyfish", "pacman", "pinky", "pufferfish", "skeleton", "slime", "snowman", "tiny_potato", "wither_skeleton", "zombie"}:
        return "creature"
    return "special"


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def read_json(path: Path) -> dict[str, Any]:
    return json.loads(path.read_text(encoding="utf-8"))


def clean_output(path: Path) -> None:
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True, exist_ok=True)


def merge_model(model_dir: Path, name: str, cache: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Resolve the small parent-model graph used by the Java assets."""
    if name in cache:
        return cache[name]
    path = model_dir / f"{name}.json"
    if not path.exists():
        cache[name] = {"textures": {}, "elements": []}
        return cache[name]
    source = read_json(path)
    result: dict[str, Any] = {}
    parent = source.get("parent")
    if parent and ":" in parent:
        parent_name = parent.split(":", 1)[1]
        if parent_name.startswith("block/"):
            parent_name = parent_name[6:]
        if parent_name not in {"block", "cube", "orientable", "cube_all"}:
            result = merge_model(model_dir, parent_name, cache).copy()
        else:
            result = {"textures": {}, "elements": []}
    elif parent:
        result = merge_model(model_dir, parent, cache).copy()
    result["textures"] = {**result.get("textures", {}), **source.get("textures", {})}
    if "elements" in source:
        result["elements"] = source["elements"]
    if "display" in source:
        result["display"] = source["display"]
    cache[name] = result
    return result


def resolve_texture(textures: dict[str, str], reference: str) -> str:
    seen: set[str] = set()
    while reference.startswith("#") and reference not in seen:
        seen.add(reference)
        reference = textures.get(reference[1:], "")
    return reference


def normalize_texture_source(source: str) -> str:
    if source.startswith("minecraft:"):
        return source.split(":", 1)[1]
    return source


def source_texture_path(source: str, upstream: Path, vanilla: Path) -> Path | None:
    if source.startswith("skinned_lanterns:blocks/"):
        candidate = upstream / "textures" / "blocks" / f"{source.split('/', 1)[1]}.png"
        return candidate if candidate.exists() else None
    if source.startswith("minecraft:"):
        source = source.split(":", 1)[1]
    vanilla_map = {
        "block/lantern": vanilla / "textures" / "blocks" / "lantern.png",
        "block/soul_lantern": vanilla / "textures" / "blocks" / "soul_lantern.png",
        # Bedrock's chain uses chain2 for the visible vertical side faces.
        "block/chain": vanilla / "textures" / "blocks" / "chain2.png",
        "block/chain1": vanilla / "textures" / "blocks" / "chain1.png",
        "block/chain2": vanilla / "textures" / "blocks" / "chain2.png",
        "entity/snow_golem": vanilla / "textures" / "entity" / "snow_golem.png",
    }
    candidate = vanilla_map.get(source)
    return candidate if candidate and candidate.exists() else None


def generic_model(texture: str) -> dict[str, Any]:
    """Fallback for an incomplete upstream soul model."""
    return {
        "textures": {"0": texture, "1": "block/lantern"},
        "elements": [
            {
                "from": [4, 0, 4],
                "to": [12, 8, 12],
                "faces": {face: {"uv": [0, 0, 8, 8], "texture": "#0"} for face in ("north", "east", "south", "west", "up", "down")},
            },
            {
                "from": [6, 8, 6],
                "to": [10, 9, 10],
                "faces": {face: {"uv": [0, 0, 4, 1], "texture": "#1"} for face in ("north", "east", "south", "west", "up", "down")},
            },
            {
                "from": [7, 9, 7],
                "to": [9, 11, 9],
                "faces": {face: {"uv": [0, 0, 2, 2], "texture": "#1"} for face in ("north", "east", "south", "west", "up", "down")},
            },
        ],
    }


def select_variant_model(
    state: dict[str, Any],
    model_dir: Path,
    base_id: str,
    soul: bool,
    *,
    hanging: bool,
    facing: str | None,
) -> str:
    """Resolve one floor/hanging model, including the missing soul-potato aliases."""
    for variant_key, variant in state.get("variants", {}).items():
        if not isinstance(variant, dict):
            continue
        properties = dict(
            part.split("=", 1)
            for part in variant_key.split(",")
            if "=" in part
        )
        if properties.get("hanging") != str(hanging).lower():
            continue
        if facing is None and "facing" in properties:
            continue
        if facing is not None and properties.get("facing") != facing:
            continue
        candidate = str(variant.get("model", "")).split("/")[-1]
        candidates = [candidate]
        if soul:
            candidates.append(candidate.replace("_soul_lantern", "_lantern"))
        for name in candidates:
            if name and (model_dir / f"{name}.json").exists():
                return name

    suffix = "_lantern_block"
    if hanging and facing in {"east", "west"}:
        suffix = "_lantern_hanging_east_west_block"
    elif hanging:
        suffix = "_lantern_hanging_block"
    fallback = base_id.removesuffix("_lantern_block") + suffix
    if (model_dir / f"{fallback}.json").exists():
        return fallback
    raise SystemExit(
        f"Cannot resolve {'hanging' if hanging else 'floor'} model for {base_id}"
    )


def retarget_hanging_connector(model: dict[str, Any]) -> dict[str, Any]:
    """Keep the upstream hanging loop and mark its planes for Bedrock."""
    result = deepcopy(model)
    textures = result.get("textures", {})
    for element in result.get("elements", []):
        start = element.get("from", [0, 0, 0])
        end = element.get("to", [16, 16, 16])
        if min(float(start[1]), float(end[1])) < 10:
            continue
        for face_data in element.get("faces", {}).values():
            source = normalize_texture_source(
                resolve_texture(textures, str(face_data.get("texture", "")))
            )
            if source in {"block/lantern", "block/soul_lantern"}:
                element["_bedrock_hanging_connector"] = True
                break
    return result


def make_geometry(
    model: dict[str, Any],
    texture_offsets: dict[str, int],
    texture_scales: dict[str, tuple[float, float]],
    texture_width: int,
    texture_height: int,
) -> dict[str, Any]:
    faces = ("north", "east", "south", "west", "up", "down")
    cubes: list[dict[str, Any]] = []
    textures = model.get("textures", {})
    for element in model.get("elements", []):
        start = element.get("from", [0, 0, 0])
        end = element.get("to", [16, 16, 16])
        element_sources = {
            normalize_texture_source(
                resolve_texture(textures, str(face_data.get("texture", "")))
            )
            for face_data in element.get("faces", {}).values()
        }
        flat_thickness = (
            CHAIN_CONNECTOR_THICKNESS
            if element.get("_bedrock_hanging_connector")
            or "block/chain" in element_sources
            else FLAT_ELEMENT_THICKNESS
        )
        raw_size = [float(end[index] - start[index]) for index in range(3)]
        size = [
            flat_thickness if abs(extent) < 0.0001 else extent
            for extent in raw_size
        ]
        origin = [
            8 - float(end[0]),
            float(start[1]),
            float(start[2]) - 8,
        ]
        for axis, extent in enumerate(raw_size):
            if abs(extent) < 0.0001:
                origin[axis] -= flat_thickness / 2
        cube: dict[str, Any] = {
            # Bedrock geometry mirrors the X axis relative to Java block
            # models. Center both formats on the block before exporting.
            "origin": [round(value, 4) for value in origin],
            # NetEase block geometry drops zero-size cubes. Keep general
            # details extremely thin, but give the hanging connector enough
            # depth separation to render without Z-fighting.
            "size": [round(value, 4) for value in size],
        }
        rotation = element.get("rotation")
        if rotation and float(rotation.get("angle", 0)) != 0:
            angle = float(rotation.get("angle", 0))
            axis = rotation.get("axis", "y")
            values = {"x": [-angle, 0, 0], "y": [0, -angle, 0], "z": [0, 0, angle]}
            pivot = rotation.get("origin", [8, 8, 8])
            cube["rotation"] = [round(v, 4) for v in values[axis]]
            cube["pivot"] = [round(8 - float(pivot[0]), 4), round(float(pivot[1]), 4), round(float(pivot[2]) - 8, 4)]
        uv: dict[str, Any] = {}
        for face in faces:
            face_data = element.get("faces", {}).get(face)
            if not face_data:
                continue
            rectangle = face_data.get("uv")
            if not rectangle or len(rectangle) != 4:
                continue
            # Java uses zero-area UV rectangles for the hidden sides of
            # zero-thickness planes. Bedrock treats those as malformed faces,
            # so leave those faces out of the converted cube.
            if float(rectangle[2]) == float(rectangle[0]) or float(rectangle[3]) == float(rectangle[1]):
                continue
            texture_source = normalize_texture_source(resolve_texture(textures, str(face_data.get("texture", ""))))
            scale_x, scale_y = texture_scales.get(texture_source, (1.0, 1.0))
            offset = texture_offsets.get(texture_source, 0)
            x1 = float(rectangle[0]) * scale_x
            y1 = float(rectangle[1]) * scale_y
            x2 = float(rectangle[2]) * scale_x
            y2 = float(rectangle[3]) * scale_y
            uv_x, uv_y = x1, y1
            uv_width, uv_height = x2 - x1, y2 - y1
            # Bedrock addresses top and bottom faces from the opposite UV
            # corner. This is the same transform used by Blockbench's
            # official Bedrock geometry exporter.
            if face in {"up", "down"}:
                uv_x, uv_y = x2, y2
                uv_width, uv_height = -uv_width, -uv_height
            uv_entry: dict[str, Any] = {
                # Java block-model UVs are expressed in a logical 16x16
                # texture space. Bedrock geometry UVs are actual atlas pixels.
                "uv": [round(uv_x + offset, 4), round(uv_y, 4)],
                "uv_size": [round(uv_width, 4), round(uv_height, 4)],
            }
            if "rotation" in face_data:
                uv_entry["uv_rotation"] = int(face_data["rotation"])
            uv[face] = uv_entry
        if uv:
            cube["uv"] = uv
            cubes.append(cube)
    if not cubes:
        return make_geometry(
            generic_model("block/lantern"),
            texture_offsets,
            texture_scales,
            texture_width,
            texture_height,
        )
    return {
        "format_version": GEOMETRY_VERSION,
        "minecraft:geometry": [
            {
                "description": {
                    "identifier": "geometry.placeholder",
                    "texture_width": texture_width,
                    "texture_height": texture_height,
                    "visible_bounds_width": 2.2,
                    "visible_bounds_height": 2.1,
                    "visible_bounds_offset": [0, 0.05, 0],
                },
                "bones": [{"name": "lantern", "pivot": [0, 8, 0], "cubes": cubes}],
            }
        ],
    }


"""Legacy block-name implementation retained only for source history.
def block_name(base: str, soul: bool) -> tuple[str, str]:
    stem = base.removesuffix("_lantern_block")
    if stem == "paper" or stem.startswith("paper_"):
        color = "red" if stem == "paper" else stem.removeprefix("paper_")
        chinese = (COLOR_NAMES.get(color, "红色") if color else "红色") + "纸灯笼"
        english = f"{EN_COLOR_NAMES.get(color, color.title()) if color else 'Red'} Paper Lantern"
    elif stem.startswith("ornament_"):
        color = stem.removeprefix("ornament_")
        chinese = COLOR_NAMES.get(color, color.title()) + "装饰灯笼"
        english = f"{EN_COLOR_NAMES.get(color, color.title())} Ornament Lantern"
    elif stem.startswith("present_"):
        color = stem.removeprefix("present_")
        chinese = COLOR_NAMES.get(color, color.title()) + "礼物灯笼"
        english = f"{EN_COLOR_NAMES.get(color, color.title())} Present Lantern"
    else:
        chinese = SPECIAL_NAMES.get(stem, stem.replace("_", " ").title())
        if not chinese.endswith("灯笼"):
            chinese += "灯笼"
        english = EN_SPECIAL_NAMES.get(stem, stem.replace("_", " ").title())
        if not english.endswith("Lantern"):
            english += " Lantern"
    if soul:
        chinese += "（灵魂）"
        english = "Soul " + english
    return chinese, english


"""
def block_name(base: str, soul: bool) -> tuple[str, str]:
    """Return stable Chinese and English names for generated items."""
    stem = base.removesuffix("_lantern_block")
    if stem == "paper" or stem.startswith("paper_"):
        color = "red" if stem == "paper" else stem.removeprefix("paper_")
        chinese = COLOR_NAMES.get(color, "\u7ea2\u8272") + "\u7eb8\u706f\u7b3c"
        english = f"{EN_COLOR_NAMES.get(color, color.title())} Paper Lantern"
    elif stem.startswith("ornament_"):
        color = stem.removeprefix("ornament_")
        chinese = COLOR_NAMES.get(color, color.title()) + "\u88c5\u9970\u706f\u7b3c"
        english = f"{EN_COLOR_NAMES.get(color, color.title())} Ornament Lantern"
    elif stem.startswith("present_"):
        color = stem.removeprefix("present_")
        chinese = COLOR_NAMES.get(color, color.title()) + "\u793c\u7269\u706f\u7b3c"
        english = f"{EN_COLOR_NAMES.get(color, color.title())} Present Lantern"
    else:
        chinese = SPECIAL_NAMES.get(stem, stem.replace("_", " ").title()) + "\u706f\u7b3c"
        english = EN_SPECIAL_NAMES.get(stem, stem.replace("_", " ").title()) + " Lantern"
    if soul:
        chinese += "\uFF08\u7075\u9B42\uFF09"
        english = "Soul " + english
    return chinese, english


def convert_item(item: dict[str, Any], recipe_namespace: str) -> dict[str, Any]:
    converted = dict(item)
    if isinstance(converted.get("item"), str) and converted["item"].startswith("skinned_lanterns:"):
        converted["item"] = recipe_namespace + converted["item"].split(":", 1)[1]
    # NetEase's Bedrock item registry uses the legacy ids for these two
    # vanilla blocks, while the Java source recipe names use Java ids.
    if isinstance(converted.get("item"), str):
        converted["item"] = {
            "minecraft:slime_block": "minecraft:slime",
            "minecraft:snow_block": "minecraft:snow",
        }.get(converted["item"], converted["item"])
    return converted


def create_pack_icon(images: list[Path], destination: Path) -> None:
    canvas = Image.new("RGBA", (256, 256), (24, 28, 34, 255))
    draw = ImageDraw.Draw(canvas)
    tile = 112
    for index, path in enumerate(images[:4]):
        image = Image.open(path).convert("RGBA")
        bbox = image.getbbox()
        if bbox:
            image = image.crop(bbox)
        image.thumbnail((tile, tile), Image.Resampling.NEAREST)
        x = 16 + (index % 2) * 120
        y = 16 + (index // 2) * 120
        canvas.alpha_composite(image, (x + (tile - image.width) // 2, y + (tile - image.height) // 2))
    draw.rectangle((4, 4, 251, 251), outline=(232, 184, 92, 255), width=4)
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(destination)


def draw_textured_parallelogram(
    canvas: Image.Image,
    texture: Image.Image,
    origin: tuple[int, int],
    u_vector: tuple[int, int],
    v_vector: tuple[int, int],
    brightness: float,
) -> None:
    """Project a pixel-art texture onto one face of an isometric cube."""
    draw = ImageDraw.Draw(canvas)
    texture = texture.convert("RGBA")
    width, height = texture.size
    for y in range(height):
        for x in range(width):
            red, green, blue, alpha = texture.getpixel((x, y))
            if alpha == 0:
                continue
            color = (
                min(255, round(red * brightness)),
                min(255, round(green * brightness)),
                min(255, round(blue * brightness)),
                alpha,
            )
            points = []
            for corner_x, corner_y in ((x, y), (x + 1, y), (x + 1, y + 1), (x, y + 1)):
                points.append((
                    round(origin[0] + u_vector[0] * corner_x / width + v_vector[0] * corner_y / height),
                    round(origin[1] + u_vector[1] * corner_x / width + v_vector[1] * corner_y / height),
                ))
            draw.polygon(points, fill=color)


def create_creative_tab_icon(texture_path: Path, destination: Path) -> None:
    """Render one lantern as a clean isometric icon instead of showing its UV atlas."""
    with Image.open(texture_path) as source:
        atlas = source.convert("RGBA")
    if atlas.width < 26 or atlas.height < 16:
        raise SystemExit(f"Lantern texture is too small for the creative icon: {texture_path}")

    canvas = Image.new("RGBA", (32, 32), (0, 0, 0, 0))
    handle = atlas.crop((11, 1, 14, 5)).resize((6, 8), Image.Resampling.NEAREST)
    canvas.alpha_composite(handle, (13, 0))

    body_side = atlas.crop((16, 8, 24, 16))
    body_top = atlas.crop((16, 0, 24, 8))
    draw_textured_parallelogram(canvas, body_top, (16, 3), (10, 5), (-10, 5), 1.05)
    draw_textured_parallelogram(canvas, body_side, (6, 8), (10, 5), (0, 14), 0.9)
    draw_textured_parallelogram(canvas, body_side, (16, 13), (10, -5), (0, 14), 0.68)

    tassel = atlas.crop((24, 0, 26, 3)).resize((4, 6), Image.Resampling.NEAREST)
    canvas.alpha_composite(tassel, (14, 26))
    destination.parent.mkdir(parents=True, exist_ok=True)
    canvas.save(destination)


def validate_generated_outputs(bp: Path, rp: Path, block_ids: list[str]) -> tuple[int, int]:
    """Fail generation if any block, geometry, texture, or UV is incomplete."""
    expected = set(block_ids)
    output_sets = {
        "behavior blocks": {path.stem for path in (bp / "blocks").glob("*.json")},
        "recipes": {path.stem for path in (bp / "recipes").glob("*.json")},
        "loot tables": {path.stem for path in (bp / "loot_tables" / "blocks").glob("*.json")},
        "textures": {path.stem for path in (rp / "textures" / "blocks" / "skinned_lanterns").glob("*.png")},
    }
    for label, actual in output_sets.items():
        if actual != expected:
            missing = sorted(expected - actual)
            extra = sorted(actual - expected)
            raise SystemExit(f"Invalid {label}: missing={missing}, extra={extra}")

    expected_tab = {
        "category": [{
            "name": CREATIVE_PAGE,
            "labelText": CREATIVE_PAGE_LABEL,
            "icon": CREATIVE_PAGE_ICON,
            "sort_by_identifier": False,
        }],
    }
    if read_json(bp / "netease_tab" / "category_config.json") != expected_tab:
        raise SystemExit("Invalid Netease creative tab configuration")
    creative_icon_path = rp / f"{CREATIVE_PAGE_ICON}.png"
    with Image.open(creative_icon_path) as creative_icon_source:
        creative_icon = creative_icon_source.convert("RGBA")
    if creative_icon.size != (32, 32) or creative_icon.getbbox() is None:
        raise SystemExit("Invalid Netease creative tab icon")
    if any(creative_icon.getpixel(point)[3] for point in ((0, 0), (31, 0), (0, 31), (31, 31))):
        raise SystemExit("Netease creative tab icon lacks transparent padding")

    grouped_items: dict[str, list[str]] = {family: [] for family in CREATIVE_GROUPS}
    for block_id in block_ids:
        base_id = block_id.replace("_soul_lantern_block", "_lantern_block")
        grouped_items[creative_family(base_id)].append(f"{NAMESPACE}:{block_id}")
    expected_groups = []
    for family, group_name in CREATIVE_GROUPS.items():
        items = grouped_items[family]
        if not items:
            continue
        icon = CREATIVE_GROUP_ICONS.get(family)
        if len(items) < 2 or icon not in items:
            raise SystemExit(f"Invalid Netease creative group {family}")
        expected_groups.append({
            "group_name": group_name,
            "icon": icon,
            "list": items,
        })
    if read_json(bp / "netease_group" / "group_config.json") != {"groups": expected_groups}:
        raise SystemExit("Invalid Netease creative group configuration")

    recipe_signatures: dict[tuple[str, ...], str] = {}
    for block_id in block_ids:
        recipe = read_json(bp / "recipes" / f"{block_id}.json")["minecraft:recipe_shapeless"]
        signature = tuple(sorted(json.dumps(item, ensure_ascii=False, sort_keys=True) for item in recipe["ingredients"]))
        duplicate = recipe_signatures.get(signature)
        if duplicate is not None:
            raise SystemExit(f"Duplicate recipe ingredients: {duplicate} and {block_id}")
        recipe_signatures[signature] = block_id

    cube_count = 0
    face_count = 0
    referenced_geometry_names: set[str] = set()
    for block_id in block_ids:
        block = read_json(bp / "blocks" / f"{block_id}.json")["minecraft:block"]
        description = block["description"]
        if description.get("category") != CREATIVE_PAGE or "menu_category" in description:
            raise SystemExit(f"Invalid Netease creative page for {block_id}")
        traits = description.get("traits", {})
        placement_direction = traits.get("minecraft:placement_direction")
        if placement_direction != {"enabled_states": ["minecraft:cardinal_direction"]}:
            raise SystemExit(f"Invalid placement direction trait for {block_id}")
        placement_position = traits.get("minecraft:placement_position")
        if placement_position != {"enabled_states": ["minecraft:block_face"]}:
            raise SystemExit(f"Invalid placement position trait for {block_id}")

        actual_rotations: dict[str, int] = {}
        for permutation in block.get("permutations", []):
            condition = permutation.get("condition", "")
            direction = next((name for name in DIRECTION_ROTATIONS if f"== '{name}'" in condition), None)
            rotation = permutation.get("components", {}).get("minecraft:transformation", {}).get("rotation")
            if rotation is None:
                continue
            if direction is None or not isinstance(rotation, list) or len(rotation) != 3:
                raise SystemExit(f"Invalid direction permutation for {block_id}: {permutation}")
            actual_rotations[direction] = rotation[1]
        if actual_rotations != DIRECTION_ROTATIONS:
            raise SystemExit(f"Invalid direction rotations for {block_id}: {actual_rotations}")

        components = block["components"]
        placement_filter = components.get("minecraft:placement_filter")
        if placement_filter != {"conditions": [{"allowed_faces": ["up", "down"]}]}:
            raise SystemExit(f"Invalid placement filter for {block_id}")

        base_geometry = f"geometry.{NAMESPACE}.{block_id}"
        if components.get("minecraft:geometry") != base_geometry:
            raise SystemExit(f"Invalid geometry reference for {block_id}")
        geometry_references = {base_geometry}
        for permutation in block.get("permutations", []):
            geometry_reference = permutation.get("components", {}).get("minecraft:geometry")
            if geometry_reference is None:
                continue
            if "q.block_state('minecraft:block_face') == 'down'" not in permutation.get("condition", ""):
                raise SystemExit(f"Hanging geometry lacks a down-face condition for {block_id}")
            geometry_references.add(geometry_reference)
        required_geometries = {
            base_geometry,
            f"geometry.{NAMESPACE}.{block_id}_hanging",
        }
        if not required_geometries.issubset(geometry_references):
            raise SystemExit(f"Missing hanging geometry reference for {block_id}")

        geometry_names = {
            reference.removeprefix(f"geometry.{NAMESPACE}.")
            for reference in geometry_references
        }
        allowed_geometry_names = {
            block_id,
            f"{block_id}_hanging",
            f"{block_id}_hanging_east_west",
        }
        if not geometry_names.issubset(allowed_geometry_names):
            raise SystemExit(f"Unexpected geometry reference for {block_id}: {geometry_names}")
        referenced_geometry_names.update(geometry_names)

        material = components["minecraft:material_instances"]["*"]
        expected_texture = f"sl_{block_id}"
        if material.get("texture") != expected_texture:
            raise SystemExit(f"Invalid texture reference for {block_id}")

        texture_path = rp / "textures" / "blocks" / "skinned_lanterns" / f"{block_id}.png"
        with Image.open(texture_path) as texture:
            texture_width, texture_height = texture.size
            alpha_histogram = texture.convert("RGBA").getchannel("A").histogram()
        expected_render_method = "blend" if any(alpha_histogram[1:255]) else "alpha_test"
        if material.get("render_method") != expected_render_method:
            raise SystemExit(f"Invalid render method for {block_id}")

        for geometry_name in sorted(geometry_names):
            expected_geometry = f"geometry.{NAMESPACE}.{geometry_name}"
            geometry_path = rp / "models" / "blocks" / f"{geometry_name}.geo.json"
            geometry_root = read_json(geometry_path)
            if geometry_root.get("format_version") != GEOMETRY_VERSION:
                raise SystemExit(f"Invalid geometry version for {geometry_name}")
            geometry = geometry_root["minecraft:geometry"][0]
            geometry_description = geometry["description"]
            if geometry_description.get("identifier") != expected_geometry:
                raise SystemExit(f"Invalid geometry identifier for {geometry_name}")
            if (texture_width, texture_height) != (
                geometry_description.get("texture_width"),
                geometry_description.get("texture_height"),
            ):
                raise SystemExit(f"Geometry and texture dimensions differ for {geometry_name}")

            cubes = [cube for bone in geometry.get("bones", []) for cube in bone.get("cubes", [])]
            if not cubes:
                raise SystemExit(f"Geometry has no cubes for {geometry_name}")
            cube_count += len(cubes)
            for cube in cubes:
                if cube.get("rotation") == [0, 0, 0]:
                    raise SystemExit(f"Redundant zero rotation in {geometry_name}")
                for face, uv_data in cube.get("uv", {}).items():
                    uv = uv_data.get("uv")
                    uv_size = uv_data.get("uv_size")
                    if not isinstance(uv, list) or len(uv) != 2 or not isinstance(uv_size, list) or len(uv_size) != 2:
                        raise SystemExit(f"Malformed {face} UV in {geometry_name}")
                    uv_rotation = uv_data.get("uv_rotation", 0)
                    if uv_rotation not in {0, 90, 180, 270}:
                        raise SystemExit(f"Invalid {face} UV rotation in {geometry_name}: {uv_rotation}")
                    x1, y1 = float(uv[0]), float(uv[1])
                    x2, y2 = x1 + float(uv_size[0]), y1 + float(uv_size[1])
                    if min(x1, x2) < 0 or max(x1, x2) > texture_width or min(y1, y2) < 0 or max(y1, y2) > texture_height:
                        raise SystemExit(f"Out-of-bounds {face} UV in {geometry_name}: {uv_data}")
                    face_count += 1

    actual_geometry_names = {
        path.name.removesuffix(".geo.json")
        for path in (rp / "models" / "blocks").glob("*.geo.json")
    }
    if actual_geometry_names != referenced_geometry_names:
        missing = sorted(referenced_geometry_names - actual_geometry_names)
        extra = sorted(actual_geometry_names - referenced_geometry_names)
        raise SystemExit(f"Invalid geometries: missing={missing}, extra={extra}")
    return cube_count, face_count


def find_vanilla_root() -> Path:
    """Select the newest installed MinecraftPE_Netease vanilla resources."""
    install_root = Path(r"D:\MCStudioDownload\game\MinecraftPE_Netease")
    candidates: list[tuple[tuple[int, ...], Path]] = []
    if install_root.exists():
        for version_dir in install_root.iterdir():
            if not version_dir.is_dir():
                continue
            match = re.fullmatch(r"(\d+(?:\.\d+)+)", version_dir.name)
            vanilla = version_dir / "data" / "resource_packs" / "vanilla"
            if match and vanilla.exists():
                candidates.append((tuple(int(part) for part in match.group(1).split(".")), vanilla))
    if candidates:
        return max(candidates, key=lambda item: item[0])[1]
    raise SystemExit(
        "Cannot find an installed MinecraftPE_Netease vanilla resource pack "
        "under D:\\MCStudioDownload\\game"
    )


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--workspace", type=Path, required=True)
    parser.add_argument("--upstream", type=Path)
    args = parser.parse_args()
    workspace = args.workspace.resolve()
    upstream_root = args.upstream
    if upstream_root is None:
        upstream_root = Path(__file__).resolve().parents[1] / ".src" / "common"
        if not upstream_root.exists():
            raise SystemExit("Cannot find the extracted upstream repository beside the generator under .src")
    upstream_root = upstream_root.resolve()
    source_assets = upstream_root / "src" / "main" / "resources" / "assets" / "skinned_lanterns"
    source_data = upstream_root / "src" / "main" / "resources" / "data" / "skinned_lanterns"
    model_dir = source_assets / "models" / "block"
    blockstate_dir = source_assets / "blockstates"
    recipe_dir = source_data / "recipes"
    vanilla_root = find_vanilla_root()

    bp = workspace / "behavior_pack_dtkJIRvi"
    rp = workspace / "resource_pack_yrSEwfWe"
    clean_output(bp / "blocks")
    clean_output(bp / "recipes")
    clean_output(bp / "loot_tables" / "blocks")
    clean_output(bp / "netease_tab")
    clean_output(bp / "netease_group")
    clean_output(rp / "blocks")
    clean_output(rp / "models" / "blocks")
    clean_output(rp / "textures" / "blocks" / "skinned_lanterns")
    clean_output(rp / "texts")
    (rp / "textures").mkdir(parents=True, exist_ok=True)

    source_ids = sorted(path.stem for path in blockstate_dir.glob("*.json"))
    if len(source_ids) != 108:
        raise SystemExit(f"Expected 108 upstream blockstates, found {len(source_ids)}")
    write_json(bp / "netease_tab" / "category_config.json", {
        "category": [{
            "name": CREATIVE_PAGE,
            "labelText": CREATIVE_PAGE_LABEL,
            "icon": CREATIVE_PAGE_ICON,
            "sort_by_identifier": False,
        }],
    })
    grouped_items: dict[str, list[str]] = {family: [] for family in CREATIVE_GROUPS}
    for block_id in source_ids:
        base_id = block_id.replace("_soul_lantern_block", "_lantern_block")
        grouped_items[creative_family(base_id)].append(f"{NAMESPACE}:{block_id}")
    group_config = []
    for family, group_name in CREATIVE_GROUPS.items():
        items = grouped_items[family]
        if not items:
            continue
        group_config.append({
            "group_name": group_name,
            "icon": CREATIVE_GROUP_ICONS[family],
            "list": items,
        })
    write_json(bp / "netease_group" / "group_config.json", {"groups": group_config})
    model_cache: dict[str, dict[str, Any]] = {}
    terrain_data: dict[str, Any] = {}
    item_data: dict[str, Any] = {}
    block_resource_data: dict[str, Any] = {"format_version": FORMAT_VERSION}
    lang_zh = [f"{CREATIVE_PAGE_LABEL}=\u66f4\u591a\u706f\u7b3c"]
    lang_en = [f"{CREATIVE_PAGE_LABEL}=More Lanterns"]
    for family, group_key in CREATIVE_GROUPS.items():
        lang_zh.append(f"{group_key}={CREATIVE_GROUP_NAMES_ZH[family]}")
        lang_en.append(f"{group_key}={CREATIVE_GROUP_NAMES_EN[family]}")
    generated_images: list[Path] = []
    source_recipes = {path.stem: read_json(path) for path in recipe_dir.glob("*.json")}

    for block_id in source_ids:
        soul = "_soul_" in block_id
        base_id = block_id.replace("_soul_lantern_block", "_lantern_block")
        state = read_json(blockstate_dir / f"{block_id}.json")
        faceable = any("facing=" in key for key in state.get("variants", {}))
        floor_name = select_variant_model(
            state,
            model_dir,
            base_id,
            soul,
            hanging=False,
            facing="south" if faceable else None,
        )
        hanging_name = select_variant_model(
            state,
            model_dir,
            base_id,
            soul,
            hanging=True,
            facing="south" if faceable else None,
        )
        model_variants = {
            "": merge_model(model_dir, floor_name, model_cache),
            "_hanging": retarget_hanging_connector(
                merge_model(model_dir, hanging_name, model_cache)
            ),
        }
        if faceable:
            hanging_east_west_name = select_variant_model(
                state,
                model_dir,
                base_id,
                soul,
                hanging=True,
                facing="west",
            )
            model_variants["_hanging_east_west"] = merge_model(
                model_dir, hanging_east_west_name, model_cache
            )
            model_variants["_hanging_east_west"] = retarget_hanging_connector(
                model_variants["_hanging_east_west"]
            )
        fallback_texture = f"skinned_lanterns:blocks/{base_id.removesuffix('_lantern_block')}_lantern"
        for suffix, model in model_variants.items():
            if not model.get("elements"):
                model_variants[suffix] = generic_model(fallback_texture)

        # Every placement variant shares one atlas so permutations can switch
        # geometries without changing material instances.
        texture_sources: list[str] = []
        for model in model_variants.values():
            for element in model.get("elements", []):
                for face_data in element.get("faces", {}).values():
                    source = normalize_texture_source(resolve_texture(model.get("textures", {}), str(face_data.get("texture", ""))))
                    if source and source not in texture_sources:
                        texture_sources.append(source)
        custom_sources = [source for source in texture_sources if source.startswith("skinned_lanterns:")]
        if not custom_sources:
            custom_sources = [f"skinned_lanterns:blocks/{base_id.removesuffix('_lantern_block')}_lantern"]
            texture_sources.insert(0, custom_sources[0])
        if "block/soul_lantern" not in texture_sources and "block/lantern" not in texture_sources:
            texture_sources.append("block/soul_lantern" if soul else "block/lantern")
        images: list[tuple[str, Image.Image]] = []
        for source in texture_sources:
            normal_lantern_sources = {"block/lantern"}
            image_source = "block/soul_lantern" if soul and source in normal_lantern_sources else source
            source_path = source_texture_path(image_source, source_assets, vanilla_root)
            if source_path is None:
                raise SystemExit(f"Missing texture for {block_id}: {image_source}")
            image = Image.open(source_path).convert("RGBA")
            # Bedrock stores lanterns as three vertically stacked animation
            # frames, while Java block-model UVs address one 16x16 frame.
            if image_source in {"block/lantern", "block/soul_lantern"} and image.height > image.width:
                image = image.crop((0, 0, image.width, image.width))
            images.append((source, image))
        width = sum(image.width for _, image in images)
        height = max(image.height for _, image in images)
        atlas = Image.new("RGBA", (width, height), (0, 0, 0, 0))
        offsets: dict[str, int] = {}
        scales: dict[str, tuple[float, float]] = {}
        offset = 0
        for source, image in images:
            offsets[source] = offset
            scales[source] = (image.width / 16.0, image.height / 16.0)
            atlas.alpha_composite(image, (offset, 0))
            offset += image.width
            image.close()
        texture_output = rp / "textures" / "blocks" / "skinned_lanterns" / f"{block_id}.png"
        alpha_histogram = atlas.getchannel("A").histogram()
        render_method = "blend" if any(alpha_histogram[1:255]) else "alpha_test"
        atlas.save(texture_output)
        generated_images.append(texture_output)
        terrain_data[f"sl_{block_id}"] = {"textures": f"textures/blocks/skinned_lanterns/{block_id}"}
        item_data[f"{NAMESPACE}:{block_id}"] = {"textures": f"textures/blocks/skinned_lanterns/{block_id}"}

        geometry_identifiers: dict[str, str] = {}
        for suffix, model in model_variants.items():
            geometry_name = block_id + suffix
            geometry_identifier = f"geometry.{NAMESPACE}.{geometry_name}"
            geometry = make_geometry(model, offsets, scales, width, height)
            geometry["minecraft:geometry"][0]["description"]["identifier"] = geometry_identifier
            write_json(rp / "models" / "blocks" / f"{geometry_name}.geo.json", geometry)
            geometry_identifiers[suffix] = geometry_identifier

        direction_permutations = [
            {
                "condition": f"q.block_state('minecraft:cardinal_direction') == '{direction}'",
                "components": {
                    "minecraft:transformation": {"rotation": [0, rotation, 0]},
                },
            }
            for direction, rotation in DIRECTION_ROTATIONS.items()
        ]
        if faceable:
            hanging_permutations = [
                {
                    "condition": (
                        "q.block_state('minecraft:block_face') == 'down' && "
                        f"q.block_state('minecraft:cardinal_direction') == '{direction}'"
                    ),
                    "components": {
                        "minecraft:geometry": geometry_identifiers[
                            "_hanging_east_west" if direction in {"east", "west"} else "_hanging"
                        ],
                    },
                }
                for direction in DIRECTION_ROTATIONS
            ]
        else:
            hanging_permutations = [
                {
                    "condition": "q.block_state('minecraft:block_face') == 'down'",
                    "components": {
                        "minecraft:geometry": geometry_identifiers["_hanging"],
                    },
                }
            ]

        block_resource_data[f"{NAMESPACE}:{block_id}"] = {"sound": "lantern"}
        write_json(bp / "blocks" / f"{block_id}.json", {
            "format_version": FORMAT_VERSION,
            "minecraft:block": {
                "description": {
                    "identifier": f"{NAMESPACE}:{block_id}",
                    "category": CREATIVE_PAGE,
                    "traits": {
                        "minecraft:placement_direction": {
                            "enabled_states": ["minecraft:cardinal_direction"],
                        },
                        "minecraft:placement_position": {
                            "enabled_states": ["minecraft:block_face"],
                        },
                    },
                },
                "components": {
                    "minecraft:geometry": geometry_identifiers[""],
                    "minecraft:material_instances": {"*": {"texture": f"sl_{block_id}", "render_method": render_method}},
                    "minecraft:collision_box": {"origin": [-4, 0, -4], "size": [8, 11, 8]},
                    "minecraft:selection_box": {"origin": [-5, 0, -5], "size": [10, 12, 10]},
                    "minecraft:placement_filter": {
                        "conditions": [{"allowed_faces": ["up", "down"]}],
                    },
                    "minecraft:destructible_by_mining": {"seconds_to_destroy": 0.5},
                    "minecraft:destructible_by_explosion": {"explosion_resistance": 3.5},
                    "minecraft:light_dampening": 0,
                    "minecraft:light_emission": 10 if soul else 15,
                    "minecraft:friction": 0.6,
                    "minecraft:loot": f"loot_tables/blocks/{block_id}.json",
                },
                "permutations": direction_permutations + hanging_permutations,
            },
        })
        write_json(bp / "loot_tables" / "blocks" / f"{block_id}.json", {
            "pools": [{"rolls": 1, "entries": [{"type": "item", "name": f"{NAMESPACE}:{block_id}", "weight": 1}], "functions": [{"function": "set_count", "count": 1}]}]
        })
        chinese, english = block_name(base_id, soul)
        lang_zh.extend([f"tile.{NAMESPACE}:{block_id}.name={chinese}", f"item.{NAMESPACE}:{block_id}={chinese}"])
        lang_en.extend([f"tile.{NAMESPACE}:{block_id}.name={english}", f"item.{NAMESPACE}:{block_id}={english}"])

    # Preserve upstream recipes, and add the six resource-only lanterns.
    missing_ingredients = {
        "jellyfish_lantern_block": "minecraft:pink_dye",
        "jellyfish_soul_lantern_block": "minecraft:pink_dye",
        "blue_jellyfish_lantern_block": "minecraft:blue_dye",
        "blue_jellyfish_soul_lantern_block": "minecraft:blue_dye",
        "tiny_potato_lantern_block": "minecraft:carrot",
        "tiny_potato_soul_lantern_block": "minecraft:carrot",
    }
    for block_id in source_ids:
        source = source_recipes.get(block_id)
        if source is None:
            base_item = "minecraft:soul_lantern" if "_soul_" in block_id else "minecraft:lantern"
            source = {"ingredients": [{"item": base_item}, {"item": missing_ingredients[block_id]}]}
        ingredients = [convert_item(ingredient, NAMESPACE + ":") for ingredient in source.get("ingredients", [])]
        unlock = [{key: ingredient[key]} for ingredient in ingredients for key in ("item", "tag") if key in ingredient]
        write_json(bp / "recipes" / f"{block_id}.json", {
            "format_version": FORMAT_VERSION,
            "minecraft:recipe_shapeless": {
                "description": {"identifier": f"{NAMESPACE}:{block_id}"},
                "tags": ["crafting_table"],
                "unlock": unlock,
                "ingredients": ingredients,
                "result": {"item": f"{NAMESPACE}:{block_id}", "count": 1},
            },
        })

    write_json(rp / "textures" / "terrain_texture.json", {
        "resource_pack_name": "legacy_skinned_lanterns",
        "texture_name": "atlas.terrain",
        "texture_data": terrain_data,
    })
    write_json(rp / "textures" / "item_texture.json", {
        "resource_pack_name": "legacy_skinned_lanterns",
        "texture_name": "atlas.items",
        "texture_data": item_data,
    })
    write_json(rp / "blocks.json", block_resource_data)
    (rp / "texts" / "languages.json").write_text('["en_US", "zh_CN"]\n', encoding="utf-8")
    (rp / "texts" / "zh_CN.lang").write_text("\n".join(lang_zh) + "\n", encoding="utf-8")
    (rp / "texts" / "en_US.lang").write_text("\n".join(lang_en) + "\n", encoding="utf-8")
    create_creative_tab_icon(
        rp / "textures" / "blocks" / "skinned_lanterns" / "paper_lantern_block.png",
        rp / f"{CREATIVE_PAGE_ICON}.png",
    )
    create_pack_icon(generated_images, bp / "pack_icon.png")
    shutil.copy2(bp / "pack_icon.png", rp / "pack_icon.png")
    cube_count, face_count = validate_generated_outputs(bp, rp, source_ids)
    print(
        f"Generated and validated {len(source_ids)} blocks, {len(source_ids)} recipes, "
        f"{len(generated_images)} atlases, {cube_count} cubes, and {face_count} faces"
    )


if __name__ == "__main__":
    main()

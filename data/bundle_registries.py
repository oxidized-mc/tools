#!/usr/bin/env python3
"""Bundle Minecraft registry JSON files into a single registries.json.

Reads per-entry JSON files from mc-server-ref/mc-extracted/data/minecraft/
and writes a combined JSON file for compile-time inclusion.

Usage:
    python3 data/bundle_registries.py
    python3 data/bundle_registries.py --ref-dir /path/to/mc-server-ref
"""

import argparse
import json
import sys
from pathlib import Path

TOOLS_ROOT = Path(__file__).resolve().parent.parent

# The 28 synchronized registries in vanilla order (from RegistryDataLoader.java).
SYNCHRONIZED_REGISTRIES = [
    "minecraft:worldgen/biome",
    "minecraft:chat_type",
    "minecraft:trim_pattern",
    "minecraft:trim_material",
    "minecraft:wolf_variant",
    "minecraft:wolf_sound_variant",
    "minecraft:pig_variant",
    "minecraft:pig_sound_variant",
    "minecraft:frog_variant",
    "minecraft:cat_variant",
    "minecraft:cat_sound_variant",
    "minecraft:cow_sound_variant",
    "minecraft:cow_variant",
    "minecraft:chicken_sound_variant",
    "minecraft:chicken_variant",
    "minecraft:zombie_nautilus_variant",
    "minecraft:painting_variant",
    "minecraft:dimension_type",
    "minecraft:damage_type",
    "minecraft:banner_pattern",
    "minecraft:enchantment",
    "minecraft:jukebox_song",
    "minecraft:instrument",
    "minecraft:test_environment",
    "minecraft:test_instance",
    "minecraft:dialog",
    "minecraft:world_clock",
    "minecraft:timeline",
]


def registry_dir(registry_name: str, extracted_dir: Path) -> Path:
    """Convert a registry name like 'minecraft:worldgen/biome' to its data directory."""
    rel = registry_name.removeprefix("minecraft:")
    return extracted_dir / rel


def bundle_registry(registry_name: str, extracted_dir: Path) -> dict:
    """Load all JSON entries for a single registry."""
    data_dir = registry_dir(registry_name, extracted_dir)
    if not data_dir.is_dir():
        print(f"  WARNING: directory not found: {data_dir}", file=sys.stderr)
        return {}

    entries = {}
    for json_file in sorted(data_dir.glob("*.json")):
        entry_name = f"minecraft:{json_file.stem}"
        with open(json_file, "r", encoding="utf-8") as f:
            entries[entry_name] = json.load(f)

    return entries


def main() -> None:
    parser = argparse.ArgumentParser(description="Bundle Minecraft registry JSON files.")
    parser.add_argument(
        "--ref-dir",
        type=Path,
        default=TOOLS_ROOT.parent / "mc-server-ref",
        help="mc-server-ref directory (default: ../mc-server-ref)",
    )
    parser.add_argument(
        "--project-dir",
        type=Path,
        default=TOOLS_ROOT.parent / "server",
        help="Project directory for output (default: ../server)",
    )
    parser.add_argument(
        "--output",
        type=Path,
        default=None,
        help="Output file path (default: <project>/crates/oxidized-protocol/src/data/registries.json)",
    )
    args = parser.parse_args()

    ref_dir = args.ref_dir.resolve()
    project_dir = args.project_dir.resolve()
    extracted_dir = ref_dir / "mc-extracted" / "data" / "minecraft"
    output_file = args.output or (
        project_dir / "crates" / "oxidized-protocol" / "src" / "data" / "registries.json"
    )

    if not extracted_dir.is_dir():
        print(f"ERROR: extracted data not found at {extracted_dir}", file=sys.stderr)
        sys.exit(1)

    registries = {}
    total_entries = 0

    for reg_name in SYNCHRONIZED_REGISTRIES:
        entries = bundle_registry(reg_name, extracted_dir)
        registries[reg_name] = entries
        count = len(entries)
        total_entries += count
        print(f"  {reg_name}: {count} entries")

    output_file.parent.mkdir(parents=True, exist_ok=True)
    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(registries, f, separators=(",", ":"), ensure_ascii=False)

    size_kb = output_file.stat().st_size / 1024
    print(f"\nBundled {total_entries} entries across {len(registries)} registries")
    print(f"Output: {output_file} ({size_kb:.1f} KB)")


if __name__ == "__main__":
    main()

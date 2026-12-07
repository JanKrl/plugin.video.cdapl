#!/usr/bin/env python3
"""Build a Kodi repository site (zips, addons.xml, MD5, index.html) for GitHub Pages."""

import argparse
import hashlib
import os
import re
import shutil
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path

BASE_URL = "https://jankrl.github.io/plugin.video.cdapl"
REPO_ADDON_ID = "repository.jankrl.cdapl"
REPO_ADDON_VERSION = "1.0.0"

EXCLUDE_DIRS = {".git", ".github", "__pycache__", "site", "dist", "build"}
EXCLUDE_FILES = {".gitignore", "AGENTS.md", ".DS_Store"}
EXCLUDE_SUFFIXES = {".pyc", ".pyo", ".bak", ".zip"}


def strip_xml_header(xml_text: str) -> str:
    """Remove UTF-8 BOM and XML declaration so <addon> blocks nest cleanly."""
    cleaned = xml_text.lstrip("\ufeff").strip()
    cleaned = re.sub(r"^<\?xml[^?]*\?>\s*", "", cleaned)
    return cleaned


def should_exclude(rel_path: Path) -> bool:
    """Return True if a repository file should not be packed into the addon zip."""
    if any(part in EXCLUDE_DIRS for part in rel_path.parts):
        return True
    if rel_path.name in EXCLUDE_FILES:
        return True
    if rel_path.suffix in EXCLUDE_SUFFIXES:
        return True
    return False


def build_plugin_zip(src_dir: Path, addon_id: str, zip_path: Path) -> None:
    """Package the plugin directory under a single top-level <addon_id>/ folder."""
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        for item in sorted(src_dir.rglob("*")):
            rel = item.relative_to(src_dir)
            if should_exclude(rel) or item.is_dir():
                continue
            zf.write(item, arcname=f"{addon_id}/{rel.as_posix()}")


def make_repo_addon_xml() -> str:
    """Return the addon.xml content for the Kodi repository addon."""
    return (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        f'<addon id="{REPO_ADDON_ID}" name="JanKrl CDA.pl Repository" '
        f'version="{REPO_ADDON_VERSION}" provider-name="JanKrl">\n'
        '    <extension point="xbmc.addon.repository" name="JanKrl CDA.pl Repository">\n'
        '        <dir>\n'
        f'            <info compressed="false">{BASE_URL}/zips/addons.xml</info>\n'
        f'            <checksum>{BASE_URL}/zips/addons.xml.md5</checksum>\n'
        f'            <datadir zip="true">{BASE_URL}/zips/</datadir>\n'
        '        </dir>\n'
        '    </extension>\n'
        '    <extension point="xbmc.addon.metadata">\n'
        '        <summary lang="en">JanKrl CDA.pl Kodi Repository</summary>\n'
        '        <summary lang="pl">Repozytorium Kodi dla wtyczki CDA.pl (JanKrl)</summary>\n'
        '        <description lang="en">Repository for plugin.video.cdapl (community fork of CDA.pl + CDA TV).</description>\n'
        '        <description lang="pl">Repozytorium dla wtyczki plugin.video.cdapl (CDA.pl + CDA TV).</description>\n'
        '        <platform>all</platform>\n'
        '        <assets>\n'
        '            <icon>icon.png</icon>\n'
        '            <fanart>fanart.jpg</fanart>\n'
        '        </assets>\n'
        '    </extension>\n'
        '</addon>\n'
    )


def build_repo_zip(src_dir: Path, repo_xml: str, zip_path: Path) -> None:
    """Package the repository addon zip with addon.xml and icon/fanart assets."""
    zip_path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as zf:
        zf.writestr(f"{REPO_ADDON_ID}/addon.xml", repo_xml.encode("utf-8"))
        for asset in ("icon.png", "fanart.jpg"):
            asset_path = src_dir / asset
            if asset_path.is_file():
                zf.write(asset_path, arcname=f"{REPO_ADDON_ID}/{asset}")


def copy_assets(src_dir: Path, dest_dir: Path) -> None:
    """Copy icon.png and fanart.jpg alongside addon.xml in zips/<addon_id>/."""
    for asset in ("icon.png", "fanart.jpg"):
        asset_path = src_dir / asset
        if asset_path.is_file():
            shutil.copy2(asset_path, dest_dir / asset)


def build_site(src_dir: Path, out_dir: Path) -> None:
    """Generate the complete GitHub Pages Kodi repository directory."""
    addon_xml_path = src_dir / "addon.xml"
    tree = ET.parse(addon_xml_path)
    root = tree.getroot()
    addon_id = root.attrib["id"]
    addon_version = root.attrib["version"]

    if out_dir.exists():
        shutil.rmtree(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)

    zips_root = out_dir / "zips"
    plugin_zips_dir = zips_root / addon_id
    repo_zips_dir = zips_root / REPO_ADDON_ID
    plugin_zips_dir.mkdir(parents=True, exist_ok=True)
    repo_zips_dir.mkdir(parents=True, exist_ok=True)

    plugin_zip_name = f"{addon_id}-{addon_version}.zip"
    repo_zip_name = f"{REPO_ADDON_ID}-{REPO_ADDON_VERSION}.zip"

    # Build plugin zip and metadata directory
    plugin_zip_in_zips = plugin_zips_dir / plugin_zip_name
    build_plugin_zip(src_dir, addon_id, plugin_zip_in_zips)
    shutil.copy2(plugin_zip_in_zips, out_dir / plugin_zip_name)
    plugin_addon_xml_text = addon_xml_path.read_text(encoding="utf-8")
    (plugin_zips_dir / "addon.xml").write_text(plugin_addon_xml_text, encoding="utf-8")
    copy_assets(src_dir, plugin_zips_dir)

    # Build repository addon zip and metadata directory
    repo_xml_text = make_repo_addon_xml()
    repo_zip_in_zips = repo_zips_dir / repo_zip_name
    build_repo_zip(src_dir, repo_xml_text, repo_zip_in_zips)
    shutil.copy2(repo_zip_in_zips, out_dir / repo_zip_name)
    (repo_zips_dir / "addon.xml").write_text(repo_xml_text, encoding="utf-8")
    copy_assets(src_dir, repo_zips_dir)

    # Generate addons.xml and addons.xml.md5
    addons_xml = (
        '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>\n'
        "<addons>\n"
        f"{strip_xml_header(plugin_addon_xml_text)}\n"
        f"{strip_xml_header(repo_xml_text)}\n"
        "</addons>\n"
    )
    addons_bytes = addons_xml.encode("utf-8")
    ET.fromstring(addons_bytes)
    (zips_root / "addons.xml").write_bytes(addons_bytes)
    md5_hex = hashlib.md5(addons_bytes).hexdigest()
    (zips_root / "addons.xml.md5").write_text(md5_hex, encoding="utf-8")

    # Generate Kodi File Manager friendly index.html and .nojekyll
    index_html = (
        "<!DOCTYPE html>\n"
        "<html lang=\"en\">\n"
        "<head><meta charset=\"utf-8\"><title>JanKrl CDA.pl Kodi Repository</title></head>\n"
        "<body>\n"
        "<h1>JanKrl CDA.pl Kodi Repository</h1>\n"
        "<ul>\n"
        f'  <li><a href="{repo_zip_name}">{repo_zip_name}</a></li>\n'
        f'  <li><a href="{plugin_zip_name}">{plugin_zip_name}</a></li>\n'
        "</ul>\n"
        "</body>\n"
        "</html>\n"
    )
    (out_dir / "index.html").write_text(index_html, encoding="utf-8")
    (out_dir / ".nojekyll").write_text("", encoding="utf-8")


def main() -> None:
    parser = argparse.ArgumentParser(description="Build Kodi repository site.")
    parser.add_argument("--src", default=".", help="Addon source root (default: .)")
    parser.add_argument("--out", default="site", help="Output site directory (default: site)")
    args = parser.parse_args()
    build_site(Path(args.src).resolve(), Path(args.out).resolve())


if __name__ == "__main__":
    main()

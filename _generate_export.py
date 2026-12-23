#!/usr/bin/env python3
"""Assemble MediaWiki 0.11 XML export (mediawiki_import.xml) and offline HTML wiki browser (index.html)."""

from __future__ import annotations

import hashlib
import html
import json
import re
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Tuple

WIKI_DIR = Path(__file__).resolve().parent
TIMESTAMP = "2026-12-23T05:30:00Z"
SITE_NAME = "Bodycam Hide & Seek Wiki"
GENERATOR = "BodycamHideAndSeekWikiExporter/1.0"

# Ordered manifest: (wiki_title, relative_path, category_group, subtitle)
PAGE_MANIFEST: List[Tuple[str, str, str, str]] = [
    ("Main_Page", "Main_Page.wikitext", "Overview", "Game Overview & Core Mechanics"),
    ("Lore", "Lore.wikitext", "Lore", "Master Timeline, Factions & Metro City Conspiracy"),
    ("Game_Modes_and_Special_Rounds", "Game_Modes_and_Special_Rounds.wikitext", "Modes", "Hide & Seek, Juggernaut, Team War & Mutators"),
    ("Weapons", "Weapons.wikitext", "Weapons", "Master Arsenal & Comparison Table (21 Items)"),
    ("M4A1", "weapons/M4A1.wikitext", "Weapons", "5.56mm Full-Auto Carbine"),
    ("AK47", "weapons/AK47.wikitext", "Weapons", "7.62mm Full-Auto Rifle"),
    ("M249", "weapons/M249.wikitext", "Weapons", "5.56mm Belt-Fed LMG (100-Rnd)"),
    ("LaserAR15", "weapons/LaserAR15.wikitext", "Weapons", "Orbital Plasma Carbine"),
    ("LaserAK47", "weapons/LaserAK47.wikitext", "Weapons", "ISS Juggernaut Crimson Plasma Rifle"),
    ("M1Garand", "weapons/M1Garand.wikitext", "Weapons", ".30-06 Semi-Auto Rifle (En-Bloc Ping)"),
    ("SPAS12", "weapons/SPAS12.wikitext", "Weapons", "Free 12-Gauge Pump Shotgun (8 Pellets)"),
    ("RPG", "weapons/RPG.wikitext", "Weapons", "Single-Shot Explosive Launcher (R$250 Pass)"),
    ("Glock19", "weapons/Glock19.wikitext", "Weapons", "9mm Semi-Auto Pistol"),
    ("Uzi", "weapons/Uzi.wikitext", "Weapons", "9mm Machine Pistol (R$100 Pass)"),
    ("HiderPistol", "weapons/HiderPistol.wikitext", "Weapons", "9mm Defensive Service Pistol"),
    ("Fists", "weapons/Fists.wikitext", "Weapons", "Universal Unarmed Melee & Block"),
    ("BoxCutter", "weapons/BoxCutter.wikitext", "Weapons", "Fast Bleed Blade"),
    ("Crowbar", "weapons/Crowbar.wikitext", "Weapons", "Heavy Breaching Tool (3x Glass)"),
    ("Baton", "weapons/Baton.wikitext", "Weapons", "Crowd-Control Slow Baton"),
    ("SamuraiBlade", "weapons/SamuraiBlade.wikitext", "Weapons", "4,000 HP Juggernaut Katana"),
    ("Bandage", "weapons/Bandage.wikitext", "Weapons", "+50 HP Medical Dressing"),
    ("Adrenaline", "weapons/Adrenaline.wikitext", "Weapons", "6s Speed & Infinite Stamina Shot"),
    ("SmokeCanister", "weapons/SmokeCanister.wikitext", "Weapons", "16-Stud AI-Blocking Smoke"),
    ("Flashbang", "weapons/Flashbang.wikitext", "Weapons", "24-Stud Blinding & Stun Grenade"),
    ("Phone", "weapons/Phone.wikitext", "Weapons", "Flappy Bird & Live Stream Hub"),
    ("Maps", "Maps.wikitext", "Maps", "9-Map Loop Pool & Rules Table"),
    ("First National Bank", "maps/First_National_Bank.wikitext", "Maps", "Hide & Seek • 1 Armed Hider"),
    ("Metro PD Precinct 09", "maps/Metro_PD_Precinct_09.wikitext", "Maps", "Juggernaut 750 HP AK-47"),
    ("St. Mercy General Hospital", "maps/St_Mercy_General_Hospital.wikitext", "Maps", "Hide & Seek • Unarmed Survival"),
    ("Horizon Tower High Rise", "maps/Horizon_Tower_High_Rise.wikitext", "Maps", "Daytime 88F Penthouse • 1 Armed"),
    ("MegaMart Abandoned Superstore", "maps/MegaMart_Abandoned_Superstore.wikitext", "Maps", "Juggernaut Raid 3,500 HP M249"),
    ("Oakridge Estates Neighborhood", "maps/Oakridge_Estates_Neighborhood.wikitext", "Maps", "Team War 6v6 Pistols + 1:00 SWAT"),
    ("Warehouse Shipping Depot", "maps/Warehouse_Shipping_Depot.wikitext", "Maps", "Team War 6v6 M1 Garands + 1:00 SWAT"),
    ("ISS International Space Station", "maps/ISS_International_Space_Station.wikitext", "Maps", "Juggernaut 3,000 HP + 1:00 Pods"),
    ("Metro International Airport Terminal B", "maps/Metro_International_Airport_Terminal_B.wikitext", "Maps", "Juggernaut 4,000 HP Samurai Blade"),
]

TEMPLATE_INFOBOX_WEAPON = """<includeonly>{| class="infobox" style="float:right; clear:right; width:280px; margin:0 0 1em 1.2em; border:1px solid #3a4659; background:#141923; color:#e6edf7; font-size:90%; border-collapse:collapse;"
|-
! colspan="2" style="background:#1f2a3d; color:#f4f7fc; padding:8px; font-size:115%; text-align:center;" | {{{title|{{PAGENAME}}}}}
{{#if:{{{subtitle|}}}|{{!}}-
{{!}} colspan="2" style="background:#192231; color:#9db4d4; padding:4px 8px; text-align:center; font-size:88%;" {{!}} {{{subtitle}}} }}
{{#if:{{{internal_name|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Internal ID
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} <code>{{{internal_name}}}</code> }}
{{#if:{{{kind|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Type
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{kind}}} }}
{{#if:{{{mode|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Fire Mode
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{mode}}} }}
{{#if:{{{damage|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Damage
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{damage}}} }}
{{#if:{{{headshot_mult|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Headshot
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{headshot_mult}}} }}
{{#if:{{{fire_rate|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Fire Rate
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{fire_rate}}} }}
{{#if:{{{mag_size|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Magazine
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{mag_size}}} }}
{{#if:{{{reload_time|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Reload Time
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{reload_time}}} }}
{{#if:{{{equip_time|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Equip Time
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{equip_time}}} }}
{{#if:{{{range|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Range
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{range}}} }}
{{#if:{{{hip_spread|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Hip / ADS Spread
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{hip_spread}}} / {{{ads_spread|—}}} }}
{{#if:{{{walk_speed|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Speed Bonus
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{walk_speed}}} }}
{{#if:{{{stamina_cap|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Stamina Cap
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{stamina_cap}}} }}
{{#if:{{{availability|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Availability
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{availability}}} }}
|}</includeonly><noinclude>Infobox template for Bodycam Hide & Seek weapons and items.</noinclude>"""

TEMPLATE_INFOBOX_MAP = """<includeonly>{| class="infobox" style="float:right; clear:right; width:290px; margin:0 0 1em 1.2em; border:1px solid #3a4659; background:#141923; color:#e6edf7; font-size:90%; border-collapse:collapse;"
|-
! colspan="2" style="background:#1f2a3d; color:#f4f7fc; padding:8px; font-size:115%; text-align:center;" | {{{title|{{PAGENAME}}}}}
{{#if:{{{internal_name|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Map Key
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} <code>{{{internal_name}}}</code> }}
{{#if:{{{game_mode|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Game Mode
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{game_mode}}} }}
{{#if:{{{seeker_hp|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Seeker HP
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{seeker_hp}}} }}
{{#if:{{{forced_weapon|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Forced Weapon
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{forced_weapon}}} }}
{{#if:{{{armed_hiders|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Armed Hiders
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{armed_hiders}}} }}
{{#if:{{{hiding_phase|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Hiding Delay
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{hiding_phase}}} }}
{{#if:{{{police_arrival|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Police / Escape
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{police_arrival}}} }}
{{#if:{{{time_of_day|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Lighting
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} {{{time_of_day}}} }}
{{#if:{{{bounds|}}}|{{!}}-
{{!}} style="padding:4px 8px; font-weight:bold; border-top:1px solid #2b3545;" {{!}} Bounds
{{!}} style="padding:4px 8px; border-top:1px solid #2b3545;" {{!}} <code>{{{bounds}}}</code> }}
|}</includeonly><noinclude>Infobox template for Bodycam Hide & Seek maps.</noinclude>"""

TEMPLATE_NOTE = """<includeonly><div style="background:#1c2433; border-left:4px solid #f0b44c; padding:10px 14px; margin:10px 0; color:#e6edf7;">{{{1}}}</div></includeonly><noinclude>Callout note banner.</noinclude>"""


def xml_escape(text: str) -> str:
    return html.escape(text, quote=False)


def base36_sha1(text: str) -> str:
    digest = int.from_bytes(hashlib.sha1(text.encode("utf-8")).digest(), "big")
    chars = "0123456789abcdefghijklmnopqrstuvwxyz"
    out = []
    while digest:
        digest, rem = divmod(digest, 36)
        out.append(chars[rem])
    return "".join(reversed(out)).rjust(31, "0")


def build_mediawiki_xml(pages: List[Tuple[str, int, str]]) -> str:
    """Build MediaWiki 0.11 XML export string."""
    parts: List[str] = [
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<mediawiki xmlns="http://www.mediawiki.org/xml/export-0.11/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance" '
        'xsi:schemaLocation="http://www.mediawiki.org/xml/export-0.11/ '
        'http://www.mediawiki.org/xml/export-0.11.xsd" version="0.11" xml:lang="en">',
        "  <siteinfo>",
        f"    <sitename>{xml_escape(SITE_NAME)}</sitename>",
        "    <dbname>bodycam_hide_and_seek_wiki</dbname>",
        "    <base>https://wiki.example.org/wiki/Main_Page</base>",
        f"    <generator>{xml_escape(GENERATOR)}</generator>",
        "    <case>first-letter</case>",
        "    <namespaces>",
        '      <namespace key="-2" case="first-letter">Media</namespace>',
        '      <namespace key="-1" case="first-letter">Special</namespace>',
        '      <namespace key="0" case="first-letter" />',
        '      <namespace key="1" case="first-letter">Talk</namespace>',
        '      <namespace key="2" case="first-letter">User</namespace>',
        '      <namespace key="4" case="first-letter">Project</namespace>',
        '      <namespace key="10" case="first-letter">Template</namespace>',
        '      <namespace key="14" case="first-letter">Category</namespace>',
        "    </namespaces>",
        "  </siteinfo>",
    ]

    for idx, (title, ns, content) in enumerate(pages, start=1):
        page_id = 1000 + idx
        rev_id = 2000 + idx
        text_bytes = len(content.encode("utf-8"))
        sha1 = base36_sha1(content)
        parts.extend([
            "  <page>",
            f"    <title>{xml_escape(title)}</title>",
            f"    <ns>{ns}</ns>",
            f"    <id>{page_id}</id>",
            "    <revision>",
            f"      <id>{rev_id}</id>",
            f"      <timestamp>{TIMESTAMP}</timestamp>",
            "      <contributor>",
            "        <username>WikiExporter</username>",
            "        <id>1</id>",
            "      </contributor>",
            "      <comment>Initial import from Bodycam Hide &amp; Seek codebase</comment>",
            "      <origin>{0}</origin>".format(rev_id),
            "      <model>wikitext</model>",
            "      <format>text/x-wiki</format>",
            f'      <text bytes="{text_bytes}" sha1="{sha1}" xml:space="preserve">{xml_escape(content)}</text>',
            f"      <sha1>{sha1}</sha1>",
            "    </revision>",
            "  </page>",
        ])

    parts.append("</mediawiki>")
    return "\n".join(parts) + "\n"


# ---------------------------------------------------------------------------
# Lightweight MediaWiki -> HTML Converter for Offline Browser
# ---------------------------------------------------------------------------

def _inline_wiki_to_html(text: str, title_lookup: Dict[str, str]) -> str:
    # Extract <code>...</code> spans first so we don't mutate inside them
    code_tokens: List[str] = []

    def _save_code(m: re.Match) -> str:
        code_tokens.append(f"<code>{html.escape(m.group(1))}</code>")
        return f"\x00CODE{len(code_tokens) - 1}\x00"

    text = re.sub(r"<code>(.*?)</code>", _save_code, text, flags=re.DOTALL)
    text = html.escape(text, quote=False)

    # Restore <code> tokens
    for i, tok in enumerate(code_tokens):
        text = text.replace(f"\x00CODE{i}\x00", tok)

    # Unescape safe <i> tags if present
    text = text.replace("&lt;i&gt;", "<i>").replace("&lt;/i&gt;", "</i>")

    # Links [[Target|Label]] or [[Target]]
    def _link_repl(m: re.Match) -> str:
        raw_target = m.group(1).strip()
        label = m.group(2).strip() if m.group(2) else raw_target
        page_part = raw_target.split("#", 1)[0].strip()
        norm = page_part.replace(" ", "_")
        target_title = title_lookup.get(page_part.lower()) or title_lookup.get(norm.lower()) or page_part
        return f'<a href="#{html.escape(target_title)}" class="wiki-link" data-page="{html.escape(target_title)}">{label}</a>'

    text = re.sub(r"\[\[([^\]|]+?)(?:\|([^\]]+?))?\]\]", _link_repl, text)
    # Bold & Italic
    text = re.sub(r"'''(.*?)'''", r"<strong>\1</strong>", text)
    text = re.sub(r"''(.*?)''", r"<em>\1</em>", text)
    return text


def _render_infobox(block: str, kind: str, title_lookup: Dict[str, str]) -> str:
    lines = block.strip().splitlines()
    params: List[Tuple[str, str]] = []
    title = ""
    subtitle = ""
    for line in lines[1:]:
        line = line.strip()
        if line == "}}":
            break
        if line.startswith("|") and "=" in line:
            k, v = line[1:].split("=", 1)
            k = k.strip()
            v = v.strip()
            if k == "title":
                title = v
            elif k == "subtitle":
                subtitle = v
            else:
                params.append((k, v))

    label_map = {
        "internal_name": "Internal ID",
        "kind": "Category",
        "mode": "Fire Mode",
        "damage": "Base Damage",
        "headshot_mult": "Headshot",
        "fire_rate": "Fire Rate / Cooldown",
        "mag_size": "Magazine",
        "reload_time": "Reload Time",
        "equip_time": "Equip Time",
        "use_time": "Use Time",
        "heal_amount": "Heal Amount",
        "boost_duration": "Boost Duration",
        "speed_bonus": "Sprint Boost",
        "smoke_radius": "Smoke Radius",
        "smoke_duration": "Smoke Duration",
        "stun_radius": "Stun Radius",
        "stun_duration": "Stun Duration",
        "range": "Range",
        "hip_spread": "Hip Spread",
        "ads_spread": "ADS Spread",
        "recoil_pitch": "Recoil Pitch",
        "recoil_yaw": "Recoil Yaw",
        "walk_speed": "Walk Speed Bonus",
        "stamina_cap": "Stamina Rule",
        "can_block": "RMB Block",
        "bleed": "Bleed DoT",
        "glass_mult": "Glass Multiplier",
        "slow_effect": "Slow Effect",
        "knockback": "Knockback",
        "stat_damage": "Stat: Damage",
        "stat_rate": "Stat: Fire Rate",
        "stat_mobility": "Stat: Mobility",
        "availability": "Availability",
        "game_mode": "Game Mode",
        "seeker_hp": "Seeker HP",
        "forced_weapon": "Forced Weapon",
        "armed_hiders": "Armed Hiders",
        "hiding_phase": "Hiding Delay",
        "police_arrival": "Police / Escape",
        "time_of_day": "Lighting",
        "bounds": "Playable Bounds",
    }

    badge = "WEAPON / GEAR" if kind == "weapon" else "MAP DOSSIER"
    rows_html = []
    for k, v in params:
        lbl = label_map.get(k, k.replace("_", " ").title())
        val_html = _inline_wiki_to_html(v, title_lookup)
        if k == "internal_name":
            val_html = f"<code>{html.escape(v)}</code>"
        rows_html.append(f"<tr><th>{html.escape(lbl)}</th><td>{val_html}</td></tr>")

    sub_html = f'<div class="ib-sub">{html.escape(subtitle)}</div>' if subtitle else ""
    return (
        f'<aside class="infobox">'
        f'<div class="ib-badge">{badge}</div>'
        f'<div class="ib-title">{html.escape(title)}</div>'
        f'{sub_html}'
        f'<table class="ib-table">{"".join(rows_html)}</table>'
        f'</aside>'
    )


def wikitext_to_html(wikitext: str, default_title: str, title_lookup: Dict[str, str]) -> Tuple[str, str]:
    display_title = default_title.replace("_", " ")
    m_dt = re.search(r"\{\{DISPLAYTITLE:(.*?)\}\}", wikitext)
    if m_dt:
        display_title = m_dt.group(1).strip()
        wikitext = re.sub(r"\{\{DISPLAYTITLE:.*?\}\}\n?", "", wikitext)

    # Extract Categories
    categories = re.findall(r"\[\[Category:(.*?)\]\]", wikitext)
    wikitext = re.sub(r"\[\[Category:.*?\]\]\n?", "", wikitext)

    # Extract Infobox
    infobox_html = ""
    m_ib = re.search(r"\{\{Infobox (weapon|map)\n.*?\n\}\}", wikitext, flags=re.DOTALL)
    if m_ib:
        infobox_html = _render_infobox(m_ib.group(0), m_ib.group(1), title_lookup)
        wikitext = wikitext[:m_ib.start()] + wikitext[m_ib.end():]

    # Convert {{Note|...}}
    def _note_repl(m: re.Match) -> str:
        return f'<div class="wiki-note">{_inline_wiki_to_html(m.group(1), title_lookup)}</div>'

    wikitext = re.sub(r"\{\{Note\|(.*?)\}\}", _note_repl, wikitext, flags=re.DOTALL)

    lines = wikitext.strip().splitlines()
    out: List[str] = [infobox_html] if infobox_html else []
    i = 0
    n = len(lines)

    while i < n:
        line = lines[i]
        stripped = line.strip()

        if not stripped:
            i += 1
            continue

        # Already converted block HTML
        if stripped.startswith('<div class="wiki-note">'):
            out.append(stripped)
            i += 1
            continue

        # Table {| ... |}
        if stripped.startswith("{|"):
            table_lines = [stripped]
            i += 1
            while i < n and not lines[i].strip().startswith("|}"):
                table_lines.append(lines[i].strip())
                i += 1
            i += 1  # consume |}
            t_html = ['<div class="table-wrap"><table class="wikitable">']
            in_row = False
            for tl in table_lines[1:]:
                if tl.startswith("|-"):
                    if in_row:
                        t_html.append("</tr>")
                    t_html.append("<tr>")
                    in_row = True
                elif tl.startswith("!"):
                    if not in_row:
                        t_html.append("<tr>")
                        in_row = True
                    cells = [c.strip() for c in tl[1:].split("!!")]
                    for c in cells:
                        t_html.append(f"<th>{_inline_wiki_to_html(c, title_lookup)}</th>")
                elif tl.startswith("|"):
                    if not in_row:
                        t_html.append("<tr>")
                        in_row = True
                    cells = [c.strip() for c in tl[1:].split("||")]
                    for c in cells:
                        t_html.append(f"<td>{_inline_wiki_to_html(c, title_lookup)}</td>")
            if in_row:
                t_html.append("</tr>")
            t_html.append("</table></div>")
            out.append("".join(t_html))
            continue

        # Headings
        if stripped.startswith("===") and stripped.endswith("==="):
            h_txt = stripped[3:-3].strip()
            out.append(f"<h3>{_inline_wiki_to_html(h_txt, title_lookup)}</h3>")
            i += 1
            continue
        if stripped.startswith("==") and stripped.endswith("=="):
            h_txt = stripped[2:-2].strip()
            out.append(f"<h2>{_inline_wiki_to_html(h_txt, title_lookup)}</h2>")
            i += 1
            continue

        # Lists (* or #) with one level of nesting (** / ##)
        if stripped.startswith("* ") or stripped.startswith("# "):
            is_ord = stripped.startswith("# ")
            tag = "ol" if is_ord else "ul"
            out.append(f"<{tag}>")
            sub_open = False
            while i < n:
                cur = lines[i].strip()
                if cur.startswith("** ") or cur.startswith("## "):
                    if not sub_open:
                        out.append("<ul>")
                        sub_open = True
                    out.append(f"<li>{_inline_wiki_to_html(cur[3:], title_lookup)}</li>")
                    i += 1
                elif (not is_ord and cur.startswith("* ")) or (is_ord and cur.startswith("# ")):
                    if sub_open:
                        out.append("</ul>")
                        sub_open = False
                    out.append(f"<li>{_inline_wiki_to_html(cur[2:], title_lookup)}</li>")
                    i += 1
                else:
                    break
            if sub_open:
                out.append("</ul>")
            out.append(f"</{tag}>")
            continue

        # Paragraph
        para_lines = [stripped]
        i += 1
        while i < n:
            nxt = lines[i].strip()
            if not nxt or nxt.startswith(("==", "{|", "*", "#", "<div")):
                break
            para_lines.append(nxt)
            i += 1
        para_text = " ".join(para_lines)
        out.append(f"<p>{_inline_wiki_to_html(para_text, title_lookup)}</p>")

    if categories:
        cat_pills = "".join(f'<span class="cat-pill">{html.escape(c)}</span>' for c in categories)
        out.append(f'<div class="cat-bar"><span class="cat-label">Categories:</span>{cat_pills}</div>')

    return display_title, "\n".join(out)


def build_offline_html(articles: List[dict]) -> str:
    data_json = json.dumps(articles, ensure_ascii=False).replace("</", "<\\/")
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Bodycam Hide &amp; Seek — Official Knowledge Base</title>
  <style>
    :root {{
      --bg: #0b0e14;
      --bg-panel: #111621;
      --bg-card: #161d2b;
      --bg-elev: #1d2638;
      --border: #273247;
      --text: #e6edf7;
      --text-muted: #93a4bf;
      --accent: #4aa8ff;
      --accent-red: #ff5454;
      --accent-gold: #f5b942;
      --accent-green: #4ed98a;
      --mono: "JetBrains Mono", "Cascadia Code", Consolas, monospace;
      --sans: Inter, "Segoe UI", system-ui, -apple-system, sans-serif;
    }}
    * {{ box-sizing: border-box; }}
    html, body {{
      margin: 0; padding: 0; height: 100%;
      background: var(--bg); color: var(--text);
      font-family: var(--sans); line-height: 1.6;
    }}
    .layout {{
      display: grid;
      grid-template-columns: 300px 1fr;
      min-height: 100vh;
    }}
    .sidebar {{
      background: var(--bg-panel);
      border-right: 1px solid var(--border);
      display: flex; flex-direction: column;
      position: sticky; top: 0; height: 100vh; overflow: hidden;
    }}
    .brand {{
      padding: 18px 18px 14px;
      border-bottom: 1px solid var(--border);
      background: linear-gradient(135deg, #131a28, #0e131d);
    }}
    .brand-rec {{
      font-family: var(--mono); font-size: 11px; letter-spacing: 0.08em;
      color: var(--accent-red); display: flex; align-items: center; gap: 7px;
      margin-bottom: 6px;
    }}
    .rec-dot {{
      width: 8px; height: 8px; border-radius: 50%; background: var(--accent-red);
      box-shadow: 0 0 8px var(--accent-red); animation: pulse 1.4s infinite;
    }}
    @keyframes pulse {{ 0%,100%{{opacity:1}} 50%{{opacity:0.35}} }}
    .brand h1 {{
      margin: 0; font-size: 17px; font-weight: 800; letter-spacing: -0.01em;
    }}
    .brand-sub {{
      font-size: 12px; color: var(--text-muted); margin-top: 2px;
    }}
    .search-box {{ padding: 12px 14px 8px; }}
    .search-box input {{
      width: 100%; padding: 9px 12px; border-radius: 8px;
      background: var(--bg-card); border: 1px solid var(--border);
      color: var(--text); font-size: 13px; outline: none;
    }}
    .search-box input:focus {{ border-color: var(--accent); }}
    .cat-filters {{
      display: flex; flex-wrap: wrap; gap: 6px; padding: 0 14px 12px;
      border-bottom: 1px solid var(--border);
    }}
    .cat-btn {{
      background: var(--bg-card); color: var(--text-muted);
      border: 1px solid var(--border); border-radius: 999px;
      padding: 4px 10px; font-size: 11px; font-weight: 600; cursor: pointer;
    }}
    .cat-btn.active {{
      background: rgba(74,168,255,0.16); color: var(--accent); border-color: var(--accent);
    }}
    .nav-list {{
      overflow-y: auto; flex: 1; padding: 10px;
    }}
    .nav-group-label {{
      font-family: var(--mono); font-size: 10px; font-weight: 700;
      text-transform: uppercase; letter-spacing: 0.09em;
      color: var(--text-muted); padding: 10px 8px 4px;
    }}
    .nav-item {{
      display: block; width: 100%; text-align: left; background: transparent;
      border: 1px solid transparent; border-radius: 8px;
      padding: 7px 10px; margin-bottom: 2px; cursor: pointer; color: var(--text);
    }}
    .nav-item:hover {{ background: var(--bg-card); }}
    .nav-item.active {{
      background: rgba(74,168,255,0.14); border-color: rgba(74,168,255,0.45);
    }}
    .nav-item-title {{ font-size: 13px; font-weight: 600; }}
    .nav-item-sub {{ font-size: 11px; color: var(--text-muted); white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }}

    .main {{
      padding: 32px 44px 64px;
      max-width: 1120px; width: 100%; margin: 0 auto;
    }}
    .topbar-meta {{
      display: flex; justify-content: space-between; align-items: center;
      margin-bottom: 14px; font-family: var(--mono); font-size: 12px; color: var(--text-muted);
    }}
    .article-title {{
      margin: 0 0 18px; font-size: 32px; font-weight: 800; letter-spacing: -0.02em;
      border-bottom: 1px solid var(--border); padding-bottom: 12px;
    }}
    .article-body::after {{ content: ""; display: table; clear: both; }}
    .article-body h2 {{
      font-size: 21px; margin: 28px 0 10px; padding-bottom: 6px;
      border-bottom: 1px solid var(--border); color: #f4f8ff;
    }}
    .article-body h3 {{
      font-size: 16px; margin: 18px 0 8px; color: var(--accent);
    }}
    .article-body p {{ margin: 0 0 12px; color: #d5dfef; }}
    .article-body ul, .article-body ol {{ margin: 0 0 14px 20px; padding: 0; color: #d5dfef; }}
    .article-body li {{ margin-bottom: 5px; }}
    .article-body code {{
      font-family: var(--mono); font-size: 12.5px;
      background: #1a2334; border: 1px solid #2b3850;
      padding: 1px 5px; border-radius: 5px; color: #8ad0ff;
    }}
    .wiki-link {{ color: var(--accent); text-decoration: none; font-weight: 600; }}
    .wiki-link:hover {{ text-decoration: underline; }}
    .wiki-note {{
      background: rgba(245,185,66,0.09); border-left: 4px solid var(--accent-gold);
      padding: 12px 16px; border-radius: 0 8px 8px 0; margin: 14px 0 18px;
      color: #f6e7c4; font-size: 14px;
    }}
    .infobox {{
      float: right; width: 310px; margin: 0 0 18px 24px;
      background: var(--bg-card); border: 1px solid var(--border);
      border-radius: 10px; overflow: hidden; box-shadow: 0 10px 28px rgba(0,0,0,0.35);
    }}
    .ib-badge {{
      background: #0d121c; color: var(--accent-gold); font-family: var(--mono);
      font-size: 10px; font-weight: 700; letter-spacing: 0.1em; text-align: center;
      padding: 6px; border-bottom: 1px solid var(--border);
    }}
    .ib-title {{
      background: var(--bg-elev); text-align: center; font-size: 17px;
      font-weight: 800; padding: 10px 12px 4px;
    }}
    .ib-sub {{
      background: var(--bg-elev); text-align: center; font-size: 12px;
      color: var(--text-muted); padding: 0 12px 10px; border-bottom: 1px solid var(--border);
    }}
    .ib-table {{ width: 100%; border-collapse: collapse; font-size: 12.5px; }}
    .ib-table th {{
      text-align: left; padding: 6px 10px; color: var(--text-muted);
      border-bottom: 1px solid var(--border); width: 42%; vertical-align: top;
    }}
    .ib-table td {{
      padding: 6px 10px; border-bottom: 1px solid var(--border); color: var(--text);
    }}
    .table-wrap {{ overflow-x: auto; margin: 14px 0 20px; }}
    .wikitable {{
      width: 100%; border-collapse: collapse; font-size: 13px;
      background: var(--bg-card); border: 1px solid var(--border);
      border-radius: 8px; overflow: hidden;
    }}
    .wikitable th {{
      background: var(--bg-elev); color: #f4f8ff; text-align: left;
      padding: 9px 11px; border-bottom: 1px solid var(--border); font-weight: 700;
    }}
    .wikitable td {{
      padding: 8px 11px; border-bottom: 1px solid var(--border); color: #d5dfef; vertical-align: top;
    }}
    .wikitable tr:hover td {{ background: rgba(74,168,255,0.05); }}
    .cat-bar {{
      margin-top: 28px; padding-top: 14px; border-top: 1px solid var(--border);
      display: flex; flex-wrap: wrap; align-items: center; gap: 8px;
    }}
    .cat-label {{ font-size: 12px; color: var(--text-muted); font-weight: 600; }}
    .cat-pill {{
      font-size: 11px; background: var(--bg-elev); border: 1px solid var(--border);
      color: var(--accent-green); padding: 3px 9px; border-radius: 999px;
    }}
    @media (max-width: 900px) {{
      .layout {{ grid-template-columns: 1fr; }}
      .sidebar {{ position: static; height: auto; max-height: 45vh; }}
      .main {{ padding: 20px 18px 48px; }}
      .infobox {{ float: none; width: 100%; margin: 0 0 18px 0; }}
    }}
  </style>
</head>
<body>
<div class="layout">
  <aside class="sidebar">
    <div class="brand">
      <div class="brand-rec"><span class="rec-dot"></span> AXON BODY 4 // ARCHIVE</div>
      <h1>Bodycam Hide &amp; Seek</h1>
      <div class="brand-sub">Offline Tactical Wiki • {len(articles)} Articles</div>
    </div>
    <div class="search-box">
      <input id="searchInput" type="search" placeholder="Search weapons, maps, stats..." autocomplete="off" />
    </div>
    <div class="cat-filters" id="catFilters">
      <button class="cat-btn active" data-cat="All">All</button>
      <button class="cat-btn" data-cat="Overview">Overview</button>
      <button class="cat-btn" data-cat="Lore">Lore</button>
      <button class="cat-btn" data-cat="Weapons">Weapons</button>
      <button class="cat-btn" data-cat="Maps">Maps</button>
      <button class="cat-btn" data-cat="Modes">Modes</button>
    </div>
    <nav class="nav-list" id="navList"></nav>
  </aside>
  <main class="main">
    <div class="topbar-meta">
      <span id="crumbCat">OVERVIEW</span>
      <span>EARLY ACCESS BUILD • VERIFIED DATA</span>
    </div>
    <h1 class="article-title" id="articleTitle"></h1>
    <article class="article-body" id="articleBody"></article>
  </main>
</div>

<script>
const ARTICLES = {data_json};
const BY_KEY = {{}};
for (const a of ARTICLES) {{
  BY_KEY[a.key.toLowerCase()] = a;
  BY_KEY[a.key.replace(/_/g, " ").toLowerCase()] = a;
  BY_KEY[a.displayTitle.toLowerCase()] = a;
}}

let currentCat = "All";
let currentQuery = "";
let activeKey = "Main_Page";

const navList = document.getElementById("navList");
const searchInput = document.getElementById("searchInput");
const articleTitle = document.getElementById("articleTitle");
const articleBody = document.getElementById("articleBody");
const crumbCat = document.getElementById("crumbCat");

function renderNav() {{
  const q = currentQuery.trim().toLowerCase();
  const filtered = ARTICLES.filter(a => {{
    if (currentCat !== "All" && a.category !== currentCat) return false;
    if (!q) return true;
    return a.displayTitle.toLowerCase().includes(q)
      || a.subtitle.toLowerCase().includes(q)
      || a.plainText.toLowerCase().includes(q);
  }});

  navList.innerHTML = "";
  const groups = ["Overview", "Lore", "Modes", "Weapons", "Maps"];
  for (const g of groups) {{
    const items = filtered.filter(a => a.category === g);
    if (!items.length) continue;
    const lbl = document.createElement("div");
    lbl.className = "nav-group-label";
    lbl.textContent = `${{g}} (${{items.length}})`;
    navList.appendChild(lbl);
    for (const a of items) {{
      const btn = document.createElement("button");
      btn.className = "nav-item" + (a.key === activeKey ? " active" : "");
      btn.innerHTML = `<div class="nav-item-title">${{a.displayTitle}}</div><div class="nav-item-sub">${{a.subtitle}}</div>`;
      btn.onclick = () => openPage(a.key);
      navList.appendChild(btn);
    }}
  }}
}}

function openPage(keyOrTitle) {{
  const found = BY_KEY[String(keyOrTitle).replace(/_/g, " ").toLowerCase()]
    || BY_KEY[String(keyOrTitle).toLowerCase()]
    || ARTICLES[0];
  activeKey = found.key;
  crumbCat.textContent = found.category.toUpperCase() + " // " + found.key;
  articleTitle.textContent = found.displayTitle;
  articleBody.innerHTML = found.html;
  window.location.hash = encodeURIComponent(found.key);
  document.querySelector(".main").scrollTop = 0;
  window.scrollTo({{ top: 0, behavior: "instant" }});
  renderNav();
}}

document.getElementById("catFilters").addEventListener("click", (e) => {{
  const btn = e.target.closest(".cat-btn");
  if (!btn) return;
  document.querySelectorAll(".cat-btn").forEach(b => b.classList.remove("active"));
  btn.classList.add("active");
  currentCat = btn.dataset.cat;
  renderNav();
}});

searchInput.addEventListener("input", () => {{
  currentQuery = searchInput.value;
  renderNav();
}});

articleBody.addEventListener("click", (e) => {{
  const a = e.target.closest("a.wiki-link");
  if (!a) return;
  e.preventDefault();
  openPage(a.dataset.page);
}});

window.addEventListener("hashchange", () => {{
  const h = decodeURIComponent(window.location.hash.replace(/^#/, ""));
  if (h) openPage(h);
}});

const initialHash = decodeURIComponent(window.location.hash.replace(/^#/, ""));
openPage(initialHash || "Main_Page");
</script>
</body>
</html>
"""


def main() -> None:
    xml_pages: List[Tuple[str, int, str]] = [
        ("Template:Infobox weapon", 10, TEMPLATE_INFOBOX_WEAPON),
        ("Template:Infobox map", 10, TEMPLATE_INFOBOX_MAP),
        ("Template:Note", 10, TEMPLATE_NOTE),
    ]

    title_lookup: Dict[str, str] = {}
    raw_articles = []
    for title, rel_path, cat, sub in PAGE_MANIFEST:
        p = WIKI_DIR / rel_path
        content = p.read_text(encoding="utf-8")
        xml_pages.append((title, 0, content))
        title_lookup[title.lower()] = title
        title_lookup[title.replace("_", " ").lower()] = title
        raw_articles.append((title, cat, sub, content))

    # Build and strictly validate mediawiki_import.xml
    xml_str = build_mediawiki_xml(xml_pages)
    xml_out = WIKI_DIR / "mediawiki_import.xml"
    xml_out.write_text(xml_str, encoding="utf-8")

    tree = ET.parse(xml_out)
    root = tree.getroot()
    ns = {"mw": "http://www.mediawiki.org/xml/export-0.11/"}
    parsed_pages = root.findall("mw:page", ns)
    assert len(parsed_pages) == len(xml_pages), f"Expected {len(xml_pages)} pages, got {len(parsed_pages)}"

    # Build standalone offline index.html
    html_articles = []
    for title, cat, sub, content in raw_articles:
        disp, rendered_html = wikitext_to_html(content, title, title_lookup)
        plain = re.sub(r"<[^>]+>", " ", rendered_html)
        plain = re.sub(r"\s+", " ", plain).strip()
        html_articles.append({
            "key": title,
            "displayTitle": disp,
            "category": cat,
            "subtitle": sub,
            "html": rendered_html,
            "plainText": plain,
        })

    html_out = WIKI_DIR / "index.html"
    html_out.write_text(build_offline_html(html_articles), encoding="utf-8")

    print(f"Generated {xml_out} ({len(parsed_pages)} XML pages: {len(raw_articles)} content + 3 templates)")
    print(f"Generated {html_out} ({len(html_articles)} embedded articles)")


if __name__ == "__main__":
    main()

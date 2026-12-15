"""Contract between localized UI, saved numeric identifiers and protocol v1."""

import ast
import json
from pathlib import Path
from string import Formatter

from fontTools.ttLib import TTFont
import pytest

from neon_clash.content import FLEET, ITEMS, LEVELS, MAPS, RULES, SKINS, TRAILS, ROUNDS
from neon_clash.game import Match, Rules, Command
from neon_clash.i18n import ASSETS, CATALOGS, activate, lookup, tr, visual, wrap_lines
from neon_clash.store import MODES, BADGES, Store, profile
from neon_clash.wire import VERSION, snapshot, encode, decode, load_snapshot


@pytest.fixture(autouse=True)
def reset_locale():
    yield
    activate("en")


def fields(template):
    return sorted((name, spec, conv) for _, name, spec, conv in Formatter().parse(template) if name)


def test_catalogs_and_substitutions():
    en, fa = CATALOGS["en"], CATALOGS["fa"]
    assert en.keys() == fa.keys()
    for code in CATALOGS:
        pairs = json.loads(
            (ASSETS / "locales" / (code + ".json")).read_text("utf8"), object_pairs_hook=list
        )
        assert len(pairs) == len(en)
    for key in en:
        assert en[key].strip() and fa[key].strip() and en[key] != fa[key], key
        # Locale-specific number formatting is intentional (LEVEL 01 vs سطح ۱).
        assert [n for n, _, _ in fields(en[key])] == [n for n, _, _ in fields(fa[key])], key
        for code in CATALOGS:
            assert lookup(code, key, **{k: 3 for k, _, _ in fields(en[key])})


def test_content_and_dynamic_key_coverage():
    keys = set((*ITEMS, *LEVELS, *RULES, *SKINS, *TRAILS, *ROUNDS, *MODES, *BADGES))
    for tank in FLEET:
        keys.update((tank.name, tank.weapon, tank.summary, tank.ability))
    for arena in MAPS:
        keys.update((arena.name, arena.info))
    for prefix, count in (("tutorial", 6), ("guide", 6), ("rule.help", 4)):
        keys.update(f"{prefix}.{i}" for i in range(count))
    for path in Path("neon_clash").glob("*.py"):
        for node in ast.walk(ast.parse(path.read_text("utf8"))):
            if (
                isinstance(node, ast.Constant)
                and isinstance(node.value, str)
                and node.value.startswith(("net.", "toast.", "settings."))
            ):
                keys.add(node.value)
            if not isinstance(node, ast.Call) or not node.args:
                continue
            fn = getattr(node.func, "id", None) or getattr(node.func, "attr", None)
            index = {"tr": 0, "lookup": 1, "notify": 0}.get(fn)
            if (
                index is not None
                and len(node.args) > index
                and isinstance(node.args[index], ast.Constant)
            ):
                keys.add(node.args[index].value)
            if fn in ("text", "button", "header", "confirm") and len(node.args) > (
                idx := 4 if fn == "button" else 0
            ):
                arg = node.args[idx]
                if isinstance(arg, ast.Constant) and isinstance(arg.value, str):
                    assert not any(ch.isalpha() for ch in arg.value), (path, node.lineno)
    assert keys <= CATALOGS["en"].keys(), keys - CATALOGS["en"].keys()


def test_live_switch_and_english_fallback(monkeypatch):
    activate("fa")
    assert tr("setup.seconds", n=12) == "12 ثانیه"
    monkeypatch.delitem(CATALOGS["fa"], "setup.seconds")
    assert tr("setup.seconds", n=12) == "12 seconds"
    assert tr("future.key") == "future.key"
    activate("en")
    assert tr(FLEET[0].name) == "Phantom"


def test_joining_half_space_and_punctuation():
    assert visual("سلام") == "\ufee1\ufe8e\ufee0\ufeb3"
    assert visual("تک‌نفره") == "\ufee9\ufeae\ufed4\ufee7\ufb8f\ufe97"
    assert visual("تکنفره") != visual("تک‌نفره")
    assert visual("هستهٔ").startswith("\ufba5")
    assert visual("از NEON CLASH خارج می‌شوید؟").startswith("؟")
    assert visual("Hello", False) == "Hello"


def test_mixed_numbers_and_identifiers():
    assert visual("01:24") == "۰۱:۲۴"
    assert visual("15 / 120") == "۱۵ / ۱۲۰"
    assert visual("85.5%") == "۸۵٫۵٪"
    assert visual("نشانی IP میزبان 192.168.43.1").startswith("192.168.43.1 ")
    assert "1.0.1" in visual("نسخه 1.0.1")
    for token in ("IPv4", "NEON CLASH", "WASD", "Shift"):
        assert token in visual("با " + token + " بازی کنید")
    assert visual("Switch to فارسی").startswith("Switch to ")


@pytest.mark.parametrize("weight", ["Medium", "Bold"])
def test_every_persian_rendered_glyph_has_ink(weight):
    with TTFont(ASSETS / f"Vazirmatn-{weight}.ttf") as font:
        cmap = font.getBestCmap()
        for key, template in CATALOGS["fa"].items():
            logical = template.format(**{k: 123 for k, _, _ in fields(template)})
            for ch in visual(logical + " 0123456789 15.3% + 01:54 / — English"):
                if not ch.isspace():
                    assert ord(ch) in cmap and cmap[ord(ch)] != ".notdef", (key, hex(ord(ch)))
                    assert font["glyf"][cmap[ord(ch)]].numberOfContours != 0, (key, ch)


def test_logical_wrapping_keeps_words_intact():
    lines = list(wrap_lines("نبرد تک‌نفره روی دو گوشی\nسطر آخر", 9, len))
    assert lines == ["نبرد", "تک‌نفره", "روی دو", "گوشی", "سطر آخر"]
    assert [visual(line) for line in lines][1] == visual("تک‌نفره")


def test_legacy_save_and_backup_roundtrip(tmp_path):
    old = profile(
        dict(
            version=2,
            xp=912,
            kit=[5, 17, 2, 2],
            settings={"music": 20, "fps": 30},
            stats=[
                dict(matches=23, wins=9, hits=40, shots=45, items=34, tanks=[0, 0, 0, 0, 0, 23]),
                {},
                dict(matches=2),
            ],
            history=[[2, 9, 5, 1, 2, 3]],
        )
    )
    old.pop("language")
    for name in ("pilot.json", "backup.json"):
        (tmp_path / name).write_text(json.dumps(old))
    store = Store(tmp_path)
    assert store.data["language"] is None
    badges = store.badges
    for language in ("fa", "en"):
        store.data["language"] = language
        assert store.save()
        store = Store(tmp_path)
        assert store.data == dict(old, language=language) and store.badges == badges
        assert store.backup(True)
        assert store.data == dict(old, language=language)
    assert profile(dict(old, language="xx"))["language"] is None


@pytest.mark.parametrize("host_code,guest_code", [("fa", "en"), ("en", "fa")])
def test_cross_language_wire(host_code, guest_code):
    assert VERSION == 1
    activate(host_code)
    host = Match(Rules(arena=9, seed=123), [3, 5])
    for _ in range(245):
        host.step([Command(x=1), Command(x=-1)])
    name = tr(host.map.name)
    packet = encode(snapshot(host, []))
    activate(guest_code)
    assert packet == encode(snapshot(host, []))
    guest = Match(host.rules, [3, 5])
    assert load_snapshot(guest, decode(packet))
    assert name != tr(guest.map.name)
    assert guest.tick == host.tick and guest.score == host.score
    assert [p.kind for p in guest.players] == [3, 5]

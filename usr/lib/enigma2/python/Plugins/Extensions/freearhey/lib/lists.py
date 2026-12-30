# -*- coding: utf-8 -*-
"""The playlists of iptv-org: categories, languages, countries, regions."""
from __future__ import print_function

import json
import os
import re
import sys

try:
    from urllib.request import Request, urlopen
except ImportError:
    from urllib2 import Request, urlopen

BASE = "https://iptv-org.github.io/iptv/"
SOURCE = "https://raw.githubusercontent.com/iptv-org/iptv/master/docs/en/playlists.md"
# The same list, saved with the plugin: used when the page cannot be read
SAVED = os.path.join(
    os.path.dirname(
        os.path.abspath(__file__)),
    "playlists.json")
KINDS = {
    "Category": "categories",
    "Language": "languages",
    "Country": "countries",
    "Region": "regions",
}
INDEX = {
    "Category": "index.category.m3u",
    "Language": "index.language.m3u",
    "Country": "index.country.m3u",
}

_LINK = re.compile(r"iptv-org\.github\.io/iptv/(\w+)/([\w-]+)\.m3u")
_CELL = re.compile(r"<td[^>]*>(.*?)</td>")
_TAG = re.compile(r"<[^>]+>")
_START = re.compile(r"^[^\w(]+", re.UNICODE)


def parse(text):
    """{"countries": [[name, id], ...], ...}: one playlist per line of the page."""
    found = dict((kind, []) for kind in KINDS.values())
    for line in text.splitlines():
        link = _LINK.search(line)
        if not link or link.group(1) not in found:
            continue
        before = line[:line.find("<code>")]
        cell = _CELL.search(before)
        name = _TAG.sub("", cell.group(1) if cell else before)
        # no list mark and no flag: the fonts of the receiver have no flags
        name = _START.sub("", name).strip()
        entry = [name, link.group(2)]
        if name and link.group(
                2) != "xxx" and entry not in found[link.group(1)]:
            found[link.group(1)].append(entry)
    return found


def _saved():
    with open(SAVED, "rb") as saved:
        return json.loads(saved.read().decode("utf-8"))


def _online():
    request = Request(SOURCE, headers={"User-Agent": "Enigma2 - freearhey"})
    response = urlopen(request, None, 15)
    try:
        return parse(response.read().decode("utf-8"))
    finally:
        response.close()


def _text(value):
    """Enigma2 wants bytes on Python 2."""
    return value.encode("utf-8") if sys.version_info[0] < 3 else value


def playlists(name):
    """[(title, url), ...] of "Country", "Language", "Category" or "Region"."""
    kind = KINDS[name]
    try:
        rows = _online()[kind]
    except Exception as error:
        print("[freearhey] list of iptv-org not read:", error)
        rows = []
    if not rows:
        rows = _saved()[kind]
    result = [(_text(row[0]), _text("%s%s/%s.m3u" % (BASE, kind, row[1])))
              for row in sorted(rows, key=lambda row: row[0].lower())]
    if name in INDEX:
        result.insert(0, ("All", BASE + INDEX[name]))
    return result

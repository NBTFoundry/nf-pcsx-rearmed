#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-2.0-or-later
"""Keeps the PCSX ReARMed version in release/package.args equal to the pin's:
the phone app shows it before an install (NBT Manager's PROTOCOL.md, "Package
information"). It is the version the pinned libretro core reports
(frontend/libretro.c), with the pinned commit (NBTFoundry/pcsx_rearmed).

With a second file, also writes the original NBT's description from the first:
the same lines with its own licence. That guest links Lightrec
(LGPL-2.1-or-later), TLSF (BSD-3-Clause) and GNU Lightning (LGPL-3.0-or-later)
with PCSX ReARMed (GPL-2.0-or-later): the binary is GPL-3.0-or-later
(legal/README.md).

`make package-args` writes them; with --check (`make test`), fails when a file
lags the pin or the first file.

    package_version.py [--check] release/package.args [release/package-x86.args]
"""
import re
import subprocess
import sys

LABEL = "PCSX ReARMed"
UPSTREAM = "third_party/pcsx_rearmed"
LICENCE = "Licence|GPL-2.0-or-later"
LICENCE_X86 = "Licence|GPL-3.0-or-later"
HEADER_X86 = """# SPDX-License-Identifier: GPL-2.0-or-later
# The original NBT's package description (QNX_CPU=x86; the release workflow's
# package-args-x86). Written by `make package-args` (tools/package_version.py)
# from release/package.args: change that file, not this one. Only the licence
# differs: this guest links Lightrec (LGPL-2.1-or-later), TLSF (BSD-3-Clause)
# and GNU Lightning (LGPL-3.0-or-later) with PCSX ReARMed (GPL-2.0-or-later),
# so the binary is GPL-3.0-or-later (legal/README.md).
"""


def pinned():
    path = UPSTREAM + "/frontend/libretro.c"
    with open(path) as f:
        version = re.search(r'^\s*info->library_version\s*=\s*"([0-9A-Za-z.]+)"', f.read(), re.M)
    if not version:
        sys.exit("%s: no library_version" % path)
    commit = subprocess.run(["git", "-C", UPSTREAM, "rev-parse", "--short=7", "HEAD"],
                            check=True, capture_output=True, text=True).stdout.strip()
    return "%s (%s)" % (version.group(1), commit)


def property_at(path, lines, label):
    at = [i + 1 for i in range(len(lines) - 1)
          if lines[i] == "--property" and lines[i + 1].startswith(label + "|")]
    if len(at) != 1:
        sys.exit("%s: needs one --property %s|<value>" % (path, label))
    return at[0]


def x86_of(path, lines):
    """The original NBT's description: package.args without its leading
    comment, under HEADER_X86, with LICENCE_X86."""
    at = property_at(path, lines, "Licence")
    if lines[at] != LICENCE:
        sys.exit("%s: --property %s expected, found %s" % (path, LICENCE, lines[at]))
    lines = list(lines)
    lines[at] = LICENCE_X86
    start = 0
    while start < len(lines) and lines[start].startswith("#"):
        start += 1
    return HEADER_X86 + "\n".join(lines[start:])


def main():
    args = sys.argv[1:]
    check = args[:1] == ["--check"]
    args = args[1:] if check else args
    if len(args) not in (1, 2):
        sys.exit(__doc__)
    path = args[0]
    with open(path) as f:
        text = f.read()
    lines = text.split("\n")
    at = property_at(path, lines, LABEL)
    want = "%s|%s" % (LABEL, pinned())
    if lines[at] != want:
        if check:
            sys.exit("%s: %s, the pin builds %s: make package-args" % (path, lines[at], want))
        lines[at] = want
        with open(path, "w") as f:
            f.write("\n".join(lines))
    if len(args) == 2:
        x86 = x86_of(path, lines)
        try:
            with open(args[1]) as f:
                have = f.read()
        except FileNotFoundError:
            have = None
        if have != x86:
            if check:
                sys.exit("%s: not what %s gives: make package-args" % (args[1], path))
            with open(args[1], "w") as f:
                f.write(x86)


if __name__ == "__main__":
    main()

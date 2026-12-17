#!/usr/bin/env python3
# Copyright 2026 Timothy Place
"""No allocator, no exception, no run-time type information: read from what the code links to.

    tools/check_no_heap.py [--nm PROGRAM] OBJECT ...

A review can find that code does not allocate, and has to find it again after every change. A
compiled object says it outright: whatever it calls and does not define is in its list of
undefined symbols. This runs `nm` on each object or archive and fails when one of them needs

- the allocator: malloc, calloc, realloc, free and their kin, or any operator new or delete;
- the exception machinery: a throw, a catch, or the unwinder's personality;
- run-time type information: a type_info object or dynamic_cast.

It prints what the objects do need, so the reviewer sees the whole list; for code that claims a
fixed memory it should be short. The objects to give it are those of the code itself, built as
the target builds it, and not a hosted program: that links the C library, which has all of
these. `nm` is binutils' or LLVM's, or a cross toolchain's with `--nm`.

What it does not see, each reproduced: a call into a library that allocates or throws inside
(`std::string::reserve`) is listed and not refused, so the printed list is read; a weak
reference (`w malloc`) is not an undefined symbol and passes; and an object GCC built with
`-flto` holds no machine code, so its calls to the C allocator are not listed. Build the
objects without link-time optimisation.
"""
import argparse
import re
import subprocess
import sys

BANNED = [
    (r"_?(malloc|calloc|realloc|free|aligned_alloc|posix_memalign|memalign|valloc|strdup)", "the allocator"),
    (r"_?_Zn[wa].*", "operator new"),
    (r"_?_Zd[la].*", "operator delete"),
    (r"_?__cxa_(allocate_exception|throw|rethrow|begin_catch|end_catch|bad_cast|bad_typeid).*", "an exception"),
    (r"_?(__gxx_personality_v0|_Unwind_Resume)", "the unwinder"),
    (r"_?_ZT[IS].*", "run-time type information"),
    (r"_?__dynamic_cast", "dynamic_cast"),
]


def undefined(listing: str) -> list:
    """The undefined symbols of `nm -u` output, which may name each object of an archive."""
    found = []
    for line in listing.splitlines():
        fields = line.split()
        if len(fields) >= 2 and fields[-2] in ("U", "u"):
            found.append(fields[-1])
    return sorted(set(found))


def banned(symbols: list) -> list:
    """Each symbol that is refused, with why."""
    return [(symbol, why) for symbol in symbols for pattern, why in BANNED if re.fullmatch(pattern, symbol)]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("--nm", default="nm", help="the nm of the toolchain that built the objects")
    parser.add_argument("objects", nargs="+")
    arguments = parser.parse_args()
    ran = subprocess.run([arguments.nm, "-u", *arguments.objects], capture_output=True, text=True, check=False)
    if ran.returncode != 0:
        print(f"check_no_heap: {arguments.nm} failed: {ran.stderr.strip()}")
        return 1
    symbols = undefined(ran.stdout)
    refused = banned(symbols)
    for symbol, why in refused:
        print(f"check_no_heap: {symbol} is {why}")
    print(f"check_no_heap: {len(arguments.objects)} objects need {len(symbols)} symbols from outside"
          f"{': ' + ', '.join(symbols) if symbols else ''}; {len(refused)} refused")
    return 1 if refused else 0


if __name__ == "__main__":
    sys.exit(main())

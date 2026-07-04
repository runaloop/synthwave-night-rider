#!/usr/bin/env python3
"""Push a file to the watch over MTP via ctypes bindings to libmtp
(the mtp-sendfile CLI fails on the FR970: it never sets storage_id).

Usage: python3 mtp_push.py <local-file> <folder/path/on/device>
       python3 mtp_push.py --delete <folder/path/on/device/file>
Requires `brew install libmtp`; no other MTP client may be running.
"""

import ctypes
import ctypes.util
import os
import sys

LIBMTP_FILETYPE_UNKNOWN = 44  # enum position in libmtp.h


class Folder(ctypes.Structure):
    pass


Folder._fields_ = [
    ("folder_id", ctypes.c_uint32),
    ("parent_id", ctypes.c_uint32),
    ("storage_id", ctypes.c_uint32),
    ("name", ctypes.c_char_p),
    ("sibling", ctypes.POINTER(Folder)),
    ("child", ctypes.POINTER(Folder)),
]


class File(ctypes.Structure):
    pass


File._fields_ = [
    ("item_id", ctypes.c_uint32),
    ("parent_id", ctypes.c_uint32),
    ("storage_id", ctypes.c_uint32),
    ("filename", ctypes.c_char_p),
    ("filesize", ctypes.c_uint64),
    ("modificationdate", ctypes.c_long),
    ("filetype", ctypes.c_int),
    ("next", ctypes.POINTER(File)),
]


def die(msg, code=1):
    print(f"mtp_push: {msg}", file=sys.stderr)
    sys.exit(code)


def say(msg):
    print(msg, file=sys.stderr)


def silence_c_stdout():
    os.dup2(os.open(os.devnull, os.O_WRONLY), 1)


def main():
    if len(sys.argv) != 3:
        die(f"usage: {sys.argv[0]} <local-file> <folder/path/on/device>\n"
            f"       {sys.argv[0]} --delete <folder/path/on/device/file>", 2)
    delete_mode = sys.argv[1] == "--delete"
    if delete_mode:
        local = None
        folder_path, target_name = os.path.split(sys.argv[2])
    else:
        local, folder_path = sys.argv[1], sys.argv[2]
        target_name = os.path.basename(local)
        if not os.path.isfile(local):
            die(f"no such file: {local}")

    silence_c_stdout()
    path = ctypes.util.find_library("mtp") or "/opt/homebrew/lib/libmtp.dylib"
    lib = ctypes.CDLL(path)
    lib.LIBMTP_Get_First_Device.restype = ctypes.c_void_p
    lib.LIBMTP_Get_Folder_List.restype = ctypes.POINTER(Folder)
    lib.LIBMTP_Get_Filelisting_With_Callback.restype = ctypes.POINTER(File)

    lib.LIBMTP_Init()
    dev = lib.LIBMTP_Get_First_Device()
    if not dev:
        die("no MTP device found (watch plugged in? other MTP apps closed?)")
    dev = ctypes.c_void_p(dev)

    try:
        parts = [p for p in folder_path.replace("\\", "/").split("/") if p]
        node = lib.LIBMTP_Get_Folder_List(dev)
        target = None
        for i, part in enumerate(parts):
            target = None
            while node:
                f = node.contents
                if f.name and f.name.decode().lower() == part.lower():
                    target = f
                    break
                node = f.sibling
            if target is None:
                die(f"folder not found on device: {'/'.join(parts[:i + 1])}")
            node = target.child
        parent_id, storage_id = target.folder_id, target.storage_id

        found = False
        listing = lib.LIBMTP_Get_Filelisting_With_Callback(dev, None, None)
        while listing:
            f = listing.contents
            if (f.parent_id == parent_id and f.filename
                    and f.filename.decode().lower() == target_name.lower()):
                found = True
                if lib.LIBMTP_Delete_Object(dev, f.item_id) == 0:
                    say(("deleted" if delete_mode else "replaced existing")
                        + f" {f.filename.decode()}")
                else:
                    die(f"could not delete {target_name}")
            listing = f.next

        if delete_mode:
            if not found:
                say(f"nothing to delete: {folder_path}/{target_name}")
            return

        meta = File()
        meta.filename = target_name.encode()
        meta.filesize = os.path.getsize(local)
        meta.parent_id = parent_id
        meta.storage_id = storage_id
        meta.filetype = LIBMTP_FILETYPE_UNKNOWN
        ret = lib.LIBMTP_Send_File_From_File(
            dev, local.encode(), ctypes.byref(meta), None, None)
        if ret != 0:
            lib.LIBMTP_Dump_Errorstack(dev)
            die("send failed")
        say(f"sent {local} -> {folder_path}/{target_name} "
            f"({meta.filesize} bytes, folder id {parent_id})")
    finally:
        lib.LIBMTP_Release_Device(dev)


if __name__ == "__main__":
    main()

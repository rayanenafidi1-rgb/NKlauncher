import hashlib
import json
import os
import urllib.parse
import urllib.request
import zipfile

API = "https://api.modrinth.com/v2"
GAME_VERSION = "1.21.1"
USER_AGENT = "NKLauncher/2.5.0"
MODS = [
    ("fabric-api", "Fabric API"),
    ("sodium", "Sodium"),
    ("lithium", "Lithium"),
    ("ferrite-core", "FerriteCore"),
    ("entityculling", "Entity Culling"),
    ("modmenu", "Mod Menu"),
]

def get_json(url):
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
    with urllib.request.urlopen(req, timeout=40) as response:
        return json.loads(response.read().decode("utf-8"))

def install_project(slug, loader, folder):
    params = urllib.parse.urlencode({
        "loaders": json.dumps([loader]),
        "game_versions": json.dumps([GAME_VERSION]),
        "version_type": "release",
    })
    versions = get_json(f"{API}/project/{slug}/version?{params}")
    if not versions:
        raise RuntimeError(f"No compatible release found for {slug}.")
    files = versions[0].get("files", [])
    if not files:
        raise RuntimeError(f"No download file found for {slug}.")
    info = next((f for f in files if f.get("primary")), files[0])
    name = os.path.basename(info["filename"])
    os.makedirs(folder, exist_ok=True)
    destination = os.path.join(folder, name)
    expected = info.get("hashes", {}).get("sha1")

    if os.path.isfile(destination) and expected:
        digest = hashlib.sha1()
        with open(destination, "rb") as old:
            for chunk in iter(lambda: old.read(131072), b""):
                digest.update(chunk)
        if digest.hexdigest().lower() == expected.lower():
            return name

    request = urllib.request.Request(info["url"], headers={"User-Agent": USER_AGENT})
    temp = destination + ".download"
    digest = hashlib.sha1()
    with urllib.request.urlopen(request, timeout=120) as response, open(temp, "wb") as out:
        while True:
            chunk = response.read(131072)
            if not chunk:
                break
            out.write(chunk)
            digest.update(chunk)
    if expected and digest.hexdigest().lower() != expected.lower():
        os.remove(temp)
        raise RuntimeError(f"Checksum verification failed for {name}.")
    if not zipfile.is_zipfile(temp):
        os.remove(temp)
        raise RuntimeError(f"Downloaded file is not a valid archive: {name}.")
    os.replace(temp, destination)
    return name

def install_client_pack(game_directory, status=None):
    def say(message):
        if status:
            status(message)

    mods_dir = os.path.join(game_directory, "mods")
    packs_dir = os.path.join(game_directory, "resourcepacks")
    installed = []
    for slug, label in MODS:
        say("Installing " + label + "...")
        installed.append(install_project(slug, "fabric", mods_dir))
    say("Installing Faithful 32x...")
    pack = install_project("faithful-32x", "minecraft", packs_dir)
    return {"mods": installed, "resource_pack": pack}


def search_modrinth(query, game_version="1.21.1", loader="fabric", limit=30):
    facets = [["project_type:mod"], [f"versions:{game_version}"],
              [f"categories:{loader}"]]
    params = urllib.parse.urlencode({
        "query": query, "facets": json.dumps(facets),
        "limit": limit, "index": "relevance"
    })
    return get_json(f"{API}/search?{params}").get("hits", [])

def install_modrinth_project(project_id, game_version, loader, folder):
    params = urllib.parse.urlencode({
        "game_versions": json.dumps([game_version]),
        "loaders": json.dumps([loader]),
        "version_type": "release"
    })
    versions = get_json(f"{API}/project/{project_id}/version?{params}")
    if not versions:
        raise RuntimeError("No compatible released version exists for this game version and loader.")
    files = versions[0].get("files", [])
    if not files:
        raise RuntimeError("Modrinth supplied no downloadable file.")
    info = next((f for f in files if f.get("primary")), files[0])
    filename = os.path.basename(info["filename"])
    os.makedirs(folder, exist_ok=True)
    destination = os.path.join(folder, filename)
    expected = info.get("hashes", {}).get("sha1")
    if os.path.isfile(destination) and expected:
        digest = hashlib.sha1()
        with open(destination, "rb") as old:
            for chunk in iter(lambda: old.read(131072), b""):
                digest.update(chunk)
        if digest.hexdigest().lower() == expected.lower():
            return filename
    temporary = destination + ".download"
    digest = hashlib.sha1()
    request = urllib.request.Request(info["url"], headers={"User-Agent": USER_AGENT})
    try:
        with urllib.request.urlopen(request, timeout=120) as response, open(temporary, "wb") as out:
            while True:
                chunk = response.read(131072)
                if not chunk:
                    break
                out.write(chunk)
                digest.update(chunk)
        if expected and digest.hexdigest().lower() != expected.lower():
            raise RuntimeError("Downloaded mod failed checksum verification.")
        if not zipfile.is_zipfile(temporary):
            raise RuntimeError("Downloaded file is not a valid mod archive.")
        os.replace(temporary, destination)
    finally:
        if os.path.exists(temporary):
            os.remove(temporary)
    return filename

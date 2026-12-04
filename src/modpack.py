import hashlib, json, os, urllib.parse, urllib.request, zipfile
API = "https://api.modrinth.com/v2"
USER_AGENT = "NKLauncher/1.25.0"

def get_json(url):
    req = urllib.request.Request(url,headers={"User-Agent":USER_AGENT})
    with urllib.request.urlopen(req,timeout=45) as response:
        return json.loads(response.read().decode("utf-8"))

def compatible_version(project_id, game_version, loader):
    params = urllib.parse.urlencode({"game_versions":json.dumps([game_version]),"loaders":json.dumps([loader]),"version_type":"release"})
    versions = get_json(f"{API}/project/{project_id}/version?{params}")
    if not versions: raise RuntimeError(f"No compatible release for {project_id} on {game_version} ({loader}).")
    return versions[0]

def download_file(info, folder):
    filename = os.path.basename(info["filename"])
    os.makedirs(folder,exist_ok=True)
    dest = os.path.join(folder,filename)
    expected = info.get("hashes",{}).get("sha1")
    tmp = dest + ".download"
    digest = hashlib.sha1()
    req = urllib.request.Request(info["url"],headers={"User-Agent":USER_AGENT})
    try:
        with urllib.request.urlopen(req,timeout=120) as response, open(tmp,"wb") as out:
            while True:
                chunk = response.read(131072)
                if not chunk: break
                out.write(chunk); digest.update(chunk)
        if expected and digest.hexdigest().lower() != expected.lower():
            raise RuntimeError("Mod checksum verification failed.")
        if not zipfile.is_zipfile(tmp): raise RuntimeError("Downloaded file is not a valid mod archive.")
        os.replace(tmp,dest)
    finally:
        if os.path.exists(tmp): os.remove(tmp)
    return filename

def search_modrinth(query, game_version="1.21.1", loader="fabric", limit=30):
    facets = [["project_type:mod"],[f"versions:{game_version}"],[f"categories:{loader}"]]
    params = urllib.parse.urlencode({"query":query,"facets":json.dumps(facets),"limit":limit,"index":"relevance"})
    return get_json(f"{API}/search?{params}").get("hits",[])

def install_modrinth_project(project_id, game_version, loader, folder):
    version = compatible_version(project_id,game_version,loader)
    files = version.get("files",[])
    if not files: raise RuntimeError("No downloadable file found.")
    primary = next((f for f in files if f.get("primary")),files[0])
    installed = [download_file(primary,folder)]
    for dep in version.get("dependencies",[]):
        if dep.get("dependency_type") != "required": continue
        if dep.get("version_id"):
            dep_version = get_json(f"{API}/version/{dep['version_id']}")
        elif dep.get("project_id"):
            dep_version = compatible_version(dep["project_id"],game_version,loader)
        else: continue
        dep_files = dep_version.get("files",[])
        if dep_files:
            file = next((f for f in dep_files if f.get("primary")),dep_files[0])
            installed.append(download_file(file,folder))
    return ", ".join(installed)

def install_project(slug, loader, folder, game_version="1.21.1"):
    version = compatible_version(slug,game_version,loader)
    files = version.get("files",[])
    if not files: raise RuntimeError(f"No file found for {slug}")
    primary = next((f for f in files if f.get("primary")),files[0])
    return download_file(primary,folder)

def install_client_pack(game_directory, game_version="1.21.1", loader="fabric", status=None):
    if loader != "fabric": raise RuntimeError("Built-in performance pack supports Fabric only.")
    mods = ["fabric-api","sodium","lithium","ferrite-core","entityculling","modmenu"]
    installed = []
    folder = os.path.join(game_directory,"mods")
    for slug in mods:
        if status: status("Installing " + slug)
        installed.append(install_project(slug,"fabric",folder,game_version))
    if status: status("Installing Faithful 32x")
    pack = install_project("faithful-32x","minecraft",os.path.join(game_directory,"resourcepacks"),game_version)
    return {"mods":installed,"resource_pack":pack}

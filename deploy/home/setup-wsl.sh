#!/usr/bin/env bash
# JARVIS home kit, the Ubuntu (WSL2) half of the setup. setup-windows.ps1 runs this for you; you
# can also run it by hand:  bash setup-wsl.sh install | configure | up | update | models | photos-dir FOLDER | link CODE ADDRESS | status | camera | home-camera | kitchen-camera | passwords | ha-token | faces-code
# Re-runnable: every step checks first and skips what is already done.
#
#   install    Docker Engine (from Docker's apt repository) and systemd for Ubuntu
#   configure  copies the kit to ~/jarvis-home, writes bridge.env and frigate.env (passwords made
#              here, kept here; the camera address only in frigate.env), the Mosquitto users
#              (frigate writes, bridge only reads; the file is the broker's own), Frigate's
#              settings, and lets the bridge clean up Frigate's face pictures
#   up         pulls the images, records each image's digest in images.env, gets the model
#              files (two face, two pose), starts everything, prints the laptop Faces page's code
#   update     a newer kit was extracted over the old one: copies it in (this laptop's own
#              bridge.env, frigate.env and images.env are kept), gets the model files and
#              rebuilds and restarts only the bridge (setup-windows.ps1 -Update)
#   models     downloads the model files listed in models/MODELS.txt (two face, two pose, one object)
#              and keeps each only if its SHA-256 is the listed one
#   kitchen-camera  the kitchen camera's address and id for the kitchen coaches (R9.1), into bridge.env
#   photos-dir FOLDER   the photo folder the bridge may READ to find faces (never changed);
#              photos-dir off switches it off (setup-windows.ps1 -PhotosDir)
#   link       links the bridge to JARVIS with the code from Integrations -> Home -> Link
#   status     says in plain words what is running
#   camera     says "Camera works" once Frigate is receiving the phone's picture
#   passwords  prints the Frigate login the first start made (write it down)
#   ha-token   saves the Home Assistant token (HA_TOKEN) once Home Assistant runs; restarts the bridge
#   faces-code prints the laptop Faces page's code again
#
# Environment (set by setup-windows.ps1, all optional):
#   KIT_DIR        where the kit is (default: this script's folder)
#   HOME_DIR       where the running copy lives (default: ~/jarvis-home)
#   CAMERA_URL     the phone camera's RTSP address, with its login (kept only in frigate.env)
#   HA_TOKEN       the Home Assistant token for the "JARVIS bridge" user (ha-token, later)
#   JARVIS_PHOTOS_DIR  the photo folder for photos-dir, when it is not given as an argument
#   KITCHEN_CAMERA_URL, KITCHEN_CAMERA_ID  the kitchen camera's sub-stream address and its id, for
#                  kitchen-camera ("off" takes them out)
#   MODELS_FILE    another list of model files (tests)
set -euo pipefail

KIT_DIR="${KIT_DIR:-$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)}"
HOME_DIR="${HOME_DIR:-$HOME/jarvis-home}"
COMPOSE=(docker compose --env-file bridge.env --env-file images.env)

say() { printf '\n== %s\n' "$*"; }
fail() { printf '\nSomething went wrong: %s\n' "$*" >&2; exit 1; }

# ---- install --------------------------------------------------------------------------------
step_install() {
  say "Installing Docker Engine (free, from Docker's own apt repository)"
  if command -v docker >/dev/null 2>&1 && docker compose version >/dev/null 2>&1; then
    echo "Docker is already installed."
  else
    sudo apt-get update
    sudo apt-get install -y ca-certificates curl openssl acl
    sudo install -m 0755 -d /etc/apt/keyrings
    sudo curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
    sudo chmod a+r /etc/apt/keyrings/docker.asc
    # shellcheck disable=SC1091
    codename="$(. /etc/os-release && echo "${VERSION_CODENAME:-noble}")"
    echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu ${codename} stable" \
      | sudo tee /etc/apt/sources.list.d/docker.list >/dev/null
    sudo apt-get update
    sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
  fi
  if ! grep -qs '^systemd *= *true' /etc/wsl.conf 2>/dev/null; then
    printf '[boot]\nsystemd=true\n' | sudo tee -a /etc/wsl.conf >/dev/null
    echo "RESTART_WSL: Ubuntu must restart once so Docker starts by itself (the Windows script does it)."
  fi
  sudo systemctl enable --now docker >/dev/null 2>&1 || echo "Docker will start after the restart."
}

# ---- configure ------------------------------------------------------------------------------
random_secret() { openssl rand -base64 24 | tr -d '/+=\n' | cut -c1-24; }

set_env() { # file key value : replaces KEY=... or appends it, without printing the value
  local file="$1" key="$2" value="$3"
  if grep -qs "^${key}=" "$file"; then
    # a value never holds a newline or "|", so | is a safe sed separator
    sed -i "s|^${key}=.*|${key}=${value}|" "$file"
  else
    printf '%s=%s\n' "$key" "$value" >> "$file"
  fi
}

get_env() { grep -s "^$2=" "$1" | head -n1 | cut -d= -f2- || true; }

put_env() { # file key value : like set_env, for a value that may hold any character sed would read
  local file="$1" key="$2" value="$3" tmp
  tmp="$(mktemp "${file}.XXXXXX")"
  grep -v "^${key}=" "$file" > "$tmp" || true
  printf '%s=%s\n' "$key" "$value" >> "$tmp"
  chmod 600 "$tmp"
  mv "$tmp" "$file"
}

# The kit's files into the running copy. This laptop's own private files (the Home Assistant
# token, the passwords, the photo folder, the pinned images) are never replaced by the kit's
# blank ones, so a newer kit can be extracted and set up again without losing them.
copy_kit() {
  mkdir -p "$HOME_DIR"
  if [ "$(cd "$KIT_DIR" && pwd -P)" = "$(cd "$HOME_DIR" && pwd -P)" ]; then return 0; fi
  local skip=() name
  for name in bridge.env frigate.env images.env; do
    if [ -f "$HOME_DIR/$name" ]; then skip+=("--exclude=./$name"); fi
  done
  (cd "$KIT_DIR" && tar -cf - ${skip[@]+"${skip[@]}"} .) | (cd "$HOME_DIR" && tar -xf -)
}

# Frigate (root in its container) writes face and doorstep pictures; the bridge (uid and gid 10001)
# must be able to delete them (a removed person's pictures, strangers' after 72 hours). Deleting a
# file needs write access to its folder: the folders belong to group 10001, new files and folders
# inside keep that group (setgid) and stay group-writable (default ACL).
share_face_folders() {
  say "Letting the bridge clean up Frigate's face pictures"
  local dirs=(frigate/media/clips/faces frigate/media/clips/doorstep)
  sudo mkdir -p frigate/media/clips/faces/train frigate/media/clips/doorstep/train
  sudo chgrp -R 10001 "${dirs[@]}"
  sudo chmod -R g+rwX "${dirs[@]}"
  sudo find "${dirs[@]}" -type d -exec chmod g+s {} +
  if command -v setfacl >/dev/null 2>&1; then
    sudo setfacl -R -d -m g:10001:rwX "${dirs[@]}"
  else
    echo "Note: install the acl package (sudo apt-get install acl) and run configure again."
  fi
}

step_configure() {
  say "Preparing the home folder $HOME_DIR"
  copy_kit
  cd "$HOME_DIR"
  mkdir -p bridge-data mosquitto-data frigate/config frigate/media homeassistant models photos-off
  sudo chown 10001:10001 bridge-data
  chmod 700 bridge-data
  if [ ! -f bridge.env ]; then cp bridge.env.example bridge.env; fi
  chmod 600 bridge.env
  if [ -z "$(get_env bridge.env MQTT_USER)" ]; then set_env bridge.env MQTT_USER bridge; fi
  if [ -z "$(get_env bridge.env MQTT_PASSWORD)" ]; then set_env bridge.env MQTT_PASSWORD "$(random_secret)"; fi
  if [ -n "${HA_TOKEN:-}" ]; then set_env bridge.env HA_TOKEN "$HA_TOKEN"; fi
  touch images.env
  chmod 600 images.env

  say "Writing Frigate's private settings (only Frigate reads frigate.env)"
  touch frigate.env
  chmod 600 frigate.env
  local frigate_pw camera
  frigate_pw="$(get_env frigate.env FRIGATE_MQTT_PASSWORD)"
  if [ -z "$frigate_pw" ]; then frigate_pw="$(random_secret)"; fi
  camera="${CAMERA_URL:-$(get_env frigate.env FRIGATE_GATE_RTSP)}"
  # printf, not sed: the camera's password may hold characters sed would read as commands
  printf 'FRIGATE_MQTT_USER=frigate\nFRIGATE_MQTT_PASSWORD=%s\nFRIGATE_GATE_RTSP=%s\n' \
    "$frigate_pw" "$camera" > frigate.env

  say "Making the Mosquitto users (frigate writes, bridge only reads; nobody without a password)"
  local mqtt_pw; mqtt_pw="$(get_env bridge.env MQTT_PASSWORD)"
  sudo rm -f mosquitto/passwd # a re-run replaces it (the last run gave it to the broker)
  : > mosquitto/passwd
  docker run --rm -v "$HOME_DIR/mosquitto:/work" "${MOSQUITTO_IMAGE:-eclipse-mosquitto:2.0.20}" \
    mosquitto_passwd -b -c /work/passwd frigate "$frigate_pw" >/dev/null
  docker run --rm -v "$HOME_DIR/mosquitto:/work" "${MOSQUITTO_IMAGE:-eclipse-mosquitto:2.0.20}" \
    mosquitto_passwd -b /work/passwd bridge "$mqtt_pw" >/dev/null
  # Mosquitto runs as its own user (uid 1883) and reads this file itself: its own, private
  sudo chown 1883:1883 mosquitto/passwd
  sudo chmod 600 mosquitto/passwd

  share_face_folders

  if [ -f frigate/config.yml ] && [ ! -f frigate/config/config.yml ]; then
    say "Copying Frigate's settings (the camera address stays in frigate.env, not here)"
    cp frigate/config.yml frigate/config/config.yml
  fi
  echo "Configured."
}

# ---- up -------------------------------------------------------------------------------------
pin_digest() { # VARIABLE image : records image@sha256 in images.env after a pull
  local var="$1" image="$2" digest
  digest="$(docker image inspect --format '{{index .RepoDigests 0}}' "$image" 2>/dev/null || true)"
  if [ -n "$digest" ]; then set_env images.env "$var" "$digest"; fi
}

# ---- the model files: two face models (R11.1), two pose models (R8) ----------------------------
# models/MODELS.txt lists each one: sha256, size, licence, file name, address. A file is kept
# only when its SHA-256 is the listed one; the bridge checks it again before it loads it.
MODELS_LATER="Photos, face groups and the home coaches wait for the model files. Later run:  bash ~/jarvis-home/setup-wsl.sh models"

fetch_model() { # sha256 file address
  local sha="$1" file="models/$2" url="$3"
  if [ -f "$file" ] && printf '%s  %s\n' "$sha" "$file" | sha256sum -c --status 2>/dev/null; then
    return 0
  fi
  rm -f "$file.part"
  # https only, also after a redirect; TLS 1.2 or newer; no file larger than 64 MB is taken
  if ! curl -fsSL --proto '=https' --proto-redir '=https' --tlsv1.2 --max-filesize 67108864 \
      --retry 3 --max-time 900 -o "$file.part" "$url"; then
    rm -f "$file.part"
    echo "Couldn't download $2. Check the internet and run this again." >&2
    return 1
  fi
  if ! printf '%s  %s\n' "$sha" "$file.part" | sha256sum -c --status 2>/dev/null; then
    rm -f "$file.part"
    echo "$2 is not the reviewed file (its checksum is different), so it was thrown away." >&2
    return 1
  fi
  mv "$file.part" "$file"
  chmod 644 "$file"
}

step_models() {
  cd "$HOME_DIR"
  mkdir -p models
  local list="${MODELS_FILE:-models/MODELS.txt}" sha file url failed=0
  if [ ! -f "$list" ]; then  # only warns: the camera and the rest go on without the models
    echo "The list of model files is missing. Download the home kit again." >&2
    return 1
  fi
  say "Getting the model files: two face models, two pose models and an object model (about 65 MB, once)"
  while read -r sha _ _ file url; do
    case "$sha" in ''|'#'*) continue ;; esac
    fetch_model "$sha" "$file" "$url" || failed=1
  done < "$list"
  if [ "$failed" -ne 0 ]; then return 1; fi
  echo "The model files are ready."
}

# ---- update: a newer kit, the same laptop -------------------------------------------------------
step_update() {
  [ -f "$HOME_DIR/bridge.env" ] || fail "JARVIS Home is not set up on this laptop yet. Run setup-windows.ps1 without -Update first."
  say "Updating JARVIS Home (your camera, passwords, Home Assistant token and link are kept)"
  copy_kit
  cd "$HOME_DIR"
  mkdir -p models photos-off
  chmod 600 bridge.env
  touch images.env
  step_models || echo "$MODELS_LATER"
  "${COMPOSE[@]}" up -d --build bridge || fail "couldn't restart the bridge. Run  bash setup-wsl.sh status  and tell Claude what it says."
  echo "Updated. JARVIS -> Integrations -> Home should say Online within two minutes."
  show_faces_code
}

# ---- the photo folder the bridge may read ------------------------------------------------------
restart_bridge() {
  "${COMPOSE[@]}" up -d --force-recreate bridge >/dev/null || fail "couldn't restart the bridge. Run  bash setup-wsl.sh status  and tell Claude what it says."
}

photos_dir_ok() { # a resolved folder: never a whole disk, a system folder or the kit itself
  local dir="$1" kit
  case "$dir" in
    /|/bin|/boot|/dev|/dev/*|/etc|/etc/*|/home|/lib|/lib32|/lib64|/media|/mnt|/opt|/proc|/proc/*) return 1 ;;
    /root|/run|/run/*|/sbin|/srv|/sys|/sys/*|/tmp|/usr|/usr/*|/var|/var/*|/snap|/snap/*) return 1 ;;
    /mnt/[a-z]|/mnt/wsl|/mnt/wsl/*|/mnt/wslg|/mnt/wslg/*|/mnt/[a-z]/Users|/mnt/[a-z]/Windows|/mnt/[a-z]/Windows/*) return 1 ;;
    /mnt/[a-z]/Program\ Files*|/mnt/[a-z]/ProgramData|/mnt/[a-z]/ProgramData/*) return 1 ;;
  esac
  if [[ "$dir" =~ ^/mnt/[a-z]/Users/[^/]+$ ]] || [[ "$dir" =~ ^/home/[^/]+$ ]]; then
    return 1  # a whole user profile or home folder, not a folder of photos
  fi
  kit="$(realpath -m -- "$HOME_DIR")"
  case "$kit/" in "$dir"/*) return 1 ;; esac  # the kit's folder, or a folder that holds it
  case "$dir/" in "$kit"/*) return 1 ;; esac  # inside the kit's folder
  return 0
}

step_photos_dir() { # a folder on this laptop, or "off" (setup-windows.ps1 -PhotosDir)
  local dir="${1:-${JARVIS_PHOTOS_DIR:-}}"
  [ -n "$dir" ] || fail "usage: bash setup-wsl.sh photos-dir /path/to/your/photo/folder   (or: photos-dir off)"
  cd "$HOME_DIR"
  if [ "$dir" = "off" ]; then
    put_env bridge.env PHOTOS_DIR ""
    restart_bridge
    echo "The photo folder is off. Nothing in it was changed."
    return 0
  fi
  case "$dir" in
    /*) ;;
    *) fail "give the folder's full path (it starts with /). setup-windows.ps1 -PhotosDir does that for you." ;;
  esac
  [ -d "$dir" ] || fail "no such folder: $dir. Check the path and try again."
  # the folder itself, with every "//", "..", link and trailing slash resolved (review C-sec L1)
  dir="$(realpath -e -- "$dir" 2>/dev/null)" || fail "no such folder. Check the path and try again."
  photos_dir_ok "$dir" || fail "choose a folder of photos, not a whole disk, a system folder or the home kit's own folder."
  case "$dir" in
    *[\$\#\"\'\\:]*|*$'\n'*|*$'\r'*) fail "that folder's name has a character the settings file can't hold (\$ # : \\ or a quote). Rename the folder and try again." ;;
  esac
  put_env bridge.env PHOTOS_DIR "$dir"
  restart_bridge
  echo "The bridge now reads photos from that folder. It is read-only: nothing in it is changed, moved or deleted."
  echo "See the groups of faces on this laptop at http://localhost:8098/faces"
  echo "To switch it off:  bash ~/jarvis-home/setup-wsl.sh photos-dir off"
}

step_up() {
  cd "$HOME_DIR"
  say "Downloading the programs (a few minutes the first time)"
  "${COMPOSE[@]}" pull --ignore-buildable || fail "couldn't download the images. Check the internet and run this again."
  docker pull "${BASE_IMAGE:-python:3.12-slim}" >/dev/null || fail "couldn't download the base image. Check the internet and run this again."
  pin_digest BASE_IMAGE "${BASE_IMAGE:-python:3.12-slim}"
  pin_digest MOSQUITTO_IMAGE "${MOSQUITTO_IMAGE:-eclipse-mosquitto:2.0.20}"
  pin_digest FRIGATE_IMAGE "${FRIGATE_IMAGE:-ghcr.io/blakeblackshear/frigate:0.17.2}"
  pin_digest HOMEASSISTANT_IMAGE "${HOMEASSISTANT_IMAGE:-ghcr.io/home-assistant/home-assistant:2026.10.0}"
  step_models || echo "$MODELS_LATER"
  say "Starting JARVIS Home"
  "${COMPOSE[@]}" up -d --build || fail "couldn't start. Run  bash setup-wsl.sh status  and tell Claude what it says."
  echo "Started."
  show_faces_code
}

# ---- the laptop Faces page's code ------------------------------------------------------------
show_faces_code() { # the bridge makes the code on its first start, in its private data folder
  local code="" tries=0
  while [ "$tries" -lt 10 ]; do
    code="$("${COMPOSE[@]}" exec -T bridge cat /data/faces_code.txt 2>/dev/null | tr -d '\r\n' || true)"
    if [ -n "$code" ]; then break; fi
    tries=$((tries + 1))
    sleep 3
  done
  if [ -n "$code" ]; then
    echo "Faces page on this laptop: http://localhost:8098/faces   code: $code"
  else
    echo "The Faces page code is not ready yet. Later run:  bash ~/jarvis-home/setup-wsl.sh faces-code"
  fi
}

# ---- the Home Assistant token, later ----------------------------------------------------------
step_ha_token() { # once Home Assistant runs and has its accounts (setup-windows.ps1 -HaToken)
  cd "$HOME_DIR"
  [ -n "${HA_TOKEN:-}" ] || fail "no Home Assistant token was given. Run setup-windows.ps1 -HaToken and paste it."
  set_env bridge.env HA_TOKEN "$HA_TOKEN"
  "${COMPOSE[@]}" up -d --force-recreate bridge >/dev/null || fail "couldn't restart the bridge. Run  bash setup-wsl.sh status  and tell Claude what it says."
  echo "Saved. The bridge now talks to Home Assistant."
}

# ---- link -----------------------------------------------------------------------------------
step_link() {
  local code="${1:-}" address="${2:-}"
  [ -n "$code" ] && [ -n "$address" ] || fail "usage: bash setup-wsl.sh link CODE https://your-laptop.your-tailnet.ts.net:8443"
  cd "$HOME_DIR"
  say "Linking to JARVIS (the first time Tailscale's address can take up to 10 minutes to start working)"
  local tries=0
  until "${COMPOSE[@]}" exec -T bridge python -m jarvis.homebridge link "$code" "$address"; do
    tries=$((tries + 1))
    if [ "$tries" -ge 22 ]; then fail "still not linked after about 10 minutes. Make a new code in JARVIS and run this again."; fi
    echo "Not yet. Trying again in 30 seconds ($tries)..."
    sleep 30
  done
  echo "Linked. JARVIS should now say Online."
  show_faces_code
}

# ---- status ---------------------------------------------------------------------------------
step_status() {
  cd "$HOME_DIR"
  "${COMPOSE[@]}" ps
}

# ---- the home camera for the desk coaches (R8; setup-windows.ps1 -HomeCamera) ---------------
# Its sub-stream's address with its user name and password goes into bridge.env on this laptop
# only (the bridge reads it; JARVIS never sees it). "off" takes it out again.
step_home_camera() {
  cd "$HOME_DIR"
  local url="${HOME_CAMERA_URL:-}" id="${HOME_CAMERA_ID:-}"
  [ -n "$url" ] || fail "no camera address was given. Run setup-windows.ps1 -HomeCamera and type it."
  if [ "$url" = "off" ]; then
    put_env bridge.env HOMEVISION_RTSP_URL ""
    put_env bridge.env HOMEVISION_CAMERA ""
    restart_bridge
    echo "The home camera's coaches are off on this laptop. The camera and the alarm are not changed."
    return 0
  fi
  case "$url" in
    rtsp://*) ;;
    *) fail "the camera's address starts with rtsp:// (JARVIS -> Camera -> Cameras -> Check a camera shows it)." ;;
  esac
  case "$url" in
    *[[:space:]\$\"\'\\]*) fail "that address has a character the settings file can't hold (a space, \$, a quote or \\). Type it again." ;;
  esac
  printf '%s' "$id" | grep -Eq '^[a-z0-9_]{1,24}$' || fail "the camera's id is a-z, 0-9 and _ (up to 24): the one JARVIS -> Camera -> Cameras shows."
  put_env bridge.env HOMEVISION_RTSP_URL "$url"
  put_env bridge.env HOMEVISION_CAMERA "$id"
  restart_bridge
  echo "Saved on this laptop only. The desk coaches you switch on in JARVIS now look through this camera."
}

# ---- the kitchen camera for the kitchen coaches (R9.1, docs/plans/r9-1-kitchen-camera.md 4.3) ----
# A second camera over the counter, read by the bridge only (never Frigate). Its sub-stream's address
# with its login goes into bridge.env on this laptop only; JARVIS never sees it. "off" takes it out.
step_kitchen_camera() {
  cd "$HOME_DIR"
  local url="${KITCHEN_CAMERA_URL:-}" id="${KITCHEN_CAMERA_ID:-}"
  [ -n "$url" ] || fail "no kitchen camera address was given. Set KITCHEN_CAMERA_URL and run this again."
  if [ "$url" = "off" ]; then
    put_env bridge.env KITCHEN_RTSP_URL ""
    put_env bridge.env KITCHEN_CAMERA ""
    restart_bridge
    echo "The kitchen camera's coaches are off on this laptop."
    return 0
  fi
  case "$url" in
    rtsp://*) ;;
    *) fail "the camera's address starts with rtsp:// (JARVIS -> Camera -> Cameras -> Check a camera shows it)." ;;
  esac
  case "$url" in
    *[[:space:]\$\"\'\\]*) fail "that address has a character the settings file can't hold (a space, \$, a quote or \\). Type it again." ;;
  esac
  printf '%s' "$id" | grep -Eq '^[a-z0-9_]{1,24}$' || fail "the camera's id is a-z, 0-9 and _ (up to 24): the one JARVIS -> Camera -> Cameras shows."
  put_env bridge.env KITCHEN_RTSP_URL "$url"
  put_env bridge.env KITCHEN_CAMERA "$id"
  restart_bridge
  echo "Saved on this laptop only. Mark your kitchen spots at http://localhost:8098/kitchen once Check a camera has passed."
}

# ---- camera, passwords ---------------------------------------------------------------------
step_camera() {
  cd "$HOME_DIR"
  local tries=0 stats=""
  while [ "$tries" -lt 12 ]; do
    stats="$("${COMPOSE[@]}" exec -T frigate curl -s http://127.0.0.1:5000/api/stats 2>/dev/null || true)"
    if printf '%s' "$stats" | grep -Eq '"camera_fps": *[1-9]'; then echo "Camera works."; return 0; fi
    tries=$((tries + 1))
    sleep 5
  done
  echo "Frigate does not see the camera's picture yet. Check the phone's address, login and password,"
  echo "that the IP Webcam app says it is running, and that both are on the same Wi-Fi."
  return 1
}

step_passwords() {
  cd "$HOME_DIR"
  "${COMPOSE[@]}" logs frigate 2>/dev/null | grep -i -m1 'password' || echo "Frigate has not printed a password yet."
}

case "${1:-}" in
  install) step_install ;;
  configure) step_configure ;;
  up) step_up ;;
  update) step_update ;;
  models) step_models ;;
  photos-dir) shift; step_photos_dir "$@" ;;
  link) shift; step_link "$@" ;;
  status) step_status ;;
  camera) step_camera ;;
  home-camera) step_home_camera ;;
  kitchen-camera) step_kitchen_camera ;;
  passwords) step_passwords ;;
  ha-token) step_ha_token ;;
  faces-code) cd "$HOME_DIR"; show_faces_code ;;
  *) echo "Usage: bash setup-wsl.sh install | configure | up | update | models | photos-dir FOLDER | link CODE ADDRESS | status | camera | home-camera | kitchen-camera | passwords | ha-token | faces-code" >&2; exit 2 ;;
esac

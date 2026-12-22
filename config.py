"""Fixed constants. User-facing options live in settings.py / the settings window."""

VERSION = "1.4.1"

# Discord application ID. If you fork this, create your own application at
# https://discord.com/developers/applications, upload a Rich Presence art asset
# named FALLBACK_IMAGE below, and put your own ID here.
CLIENT_ID = "1573820368626385046"
# Shown when a pack has no icon. An image link works like the pack icons do (an art asset
# key such as "mc_icon" needs uploading to the Discord application, and without it Discord
# shows its app icon and no hover text).
FALLBACK_IMAGE = "https://raw.githubusercontent.com/TempeNava/PrismRPC/main/docs/icon.png"

# "owner/repo" of the GitHub repository that hosts the releases, used by the
# update check. A full URL ("https://github.com/owner/repo") works too, so a
# fork can paste the address straight from the browser. Leave empty to disable
# the update check.
GITHUB_REPO = "TempeNava/PrismRPC"

POLL_SECONDS = 5            # how often the game log is checked
MIN_UPDATE_INTERVAL = 15    # Discord rate-limits presence updates
RECONNECT_INTERVAL = 15     # retry delay while Discord is closed

# If one of these mods is installed, PrismRPC stays out of the way.
# (Bare "presence" is NOT listed: it matches unrelated mods like Presence Footsteps.)
RPC_MODS = (
    "craftpresence",
    "simple-rpc",
    "simplerpc",
    "discordrpc",
    "discord-rpc",
    "mc-rpc",
)

LOADERS = {
    "net.fabricmc.fabric-loader": "Fabric",
    "net.neoforged": "NeoForge",
    "net.minecraftforge": "Forge",
    "org.quiltmc.quilt-loader": "Quilt",
}

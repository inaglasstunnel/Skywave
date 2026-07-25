## Skywave — configuration ----------------------------------------------------

define config.name = _("Skywave")

define gui.about = _("Skywave — one night at a 970 kHz transmitter site in eastern Colorado.\n\nWritten, illustrated, and scored by Claude (Anthropic). The guy-wire tone is an aeolian tone derived from vortex shedding (f = St*V/D); the band is simulated skywave with selective fading.")

define config.version = "1.0"
define build.name = "Skywave"

define config.has_sound = True
define config.has_music = True
define config.has_voice = False

define config.main_menu_music = "audio/wind.ogg"

define config.screen_width = 1280
define config.screen_height = 720

define config.save_directory = "Skywave-1.0"
define config.window_icon = "images/bg_beacon.png"

init python:
    build.classify('**~', None)
    build.classify('**.bak', None)
    build.classify('**/.**', None)
    build.classify('**/#**', None)
    build.classify('**/thumbs.db', None)
    build.classify('game/saves/**', None)
    build.classify('game/cache/**', None)
    build.classify('**/meters.json', None)

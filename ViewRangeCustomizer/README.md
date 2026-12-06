# View Range Customizer (VRC)
Enables customization/styling of view range circles on the minimap and allows the ability to add up to 3 additional circles. Useful for missions with distance requirements such as 300m or 400m!

Settings are changed through **Aslain's Mod Menu**, including the mod's enabled switch.

Compatible with other minimap mods without conflict. Tested with:
- YaYa's Tactical Minimap
- WOTInspector HD Minimaps
- Enlarged location icons
- Camouflage assistant

## Important
- The mod is only active in **Random Battles**! All other modes use the game's native minimap circles. *Subject to change*
- It does not change spotting, visibility, or native view range distances - only styling and additional circles.

> [!IMPORTANT]
> Since this is my first mod, some help was received from **GitHub Copilot**. All prompts were interactive and code was double checked by me. 
> It turns out WoT modding is not the most intuitive or well documented so I apologize, but it is safe and tested in game.

## Showcase

<details open>
<summary>Customized Minimap Example</summary>
Contains an extra circle (pink) at 400m and a customized draw range circle (deep orange).

![Customized minimap](media/minimap_example.png)

</details>

# Contribution

## Translations
The Mod Menu currently supports 🇬🇧 🇺🇦 🇯🇵 🇪🇸 🇵🇱 🇮🇹 🇫🇷 🇩🇪.\
To help contribute in adding another language:

1. Copy [`i18n.template.json`](i18n.template.json) and translate every value. Keep every JSON key unchanged and preserve any placeholders exactly.
1. Either:
    >- Open an issue and attach the completed JSON translation.

    >**OR**:

    >- Open a pull request that adds a new dictionary to `_TRANSLATIONS` in `src/viewrangecustomizer/i18n.py`, using the language code as its key and keeping the same keys as the English dictionary.

Do not edit key names, change the JSON structure, or leave values in English.

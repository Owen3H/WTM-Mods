## WTM-Mods
All of my mods for World of Tanks in one repo.
> WTM is short for WindowsTaskManager, my in-game name. :)

## List of Mods
A mod may be available on GitHub before WGMods Hub, please check the [releases](../../releases) page.

| Name | Description | Latest Version |
| --- | --- | --- |
| [View Range Customizer](ViewRangeCustomizer/) | Customize minimap view range circles and add up to three additional circles. | [v1.0.3](https://wgmods.net/8184) |
| [Display Tech Tree Roles](DisplayTechTreeRoles/) | Displays vehicle roles above tank icons in the tech tree. | [v1.0.0](https://wgmods.net/8254/edit/) |

## Contribution
### Prerequisites
1. Read [WGMods Documentation](https://wgmods.dev/docs/wot/getting-started/setup#quick-start) to get started. Ensure Python 2.7 and 3.8 are both installed.
1. Install Bun + Typescript for compiling, testing and packaging WTM mods.
1. Run `bun install` to install the shared workspace dependencies.
1. Run `bun run update:wot-src` to fetch the decompiled WoT client into `tooling/wot-src`. Every mod in this repo will pick it up and receive Pylance hints for easier development. It is gitignored and only exists locally.

### Developing a mod within this repo
1. Run `cd ViewRangeCustomizer` (or another mod of your choice) in the terminal.
1. Make your changes and run `bun run validate` to run any existing unit tests.
1. Run `bun run test` to automatically compile the mod and launch WoT for in-game testing.
1. Create a pull request, ideally one for each different feature/concern and clearly describe the intended changes.

>[!NOTE]
>Each mod's build script sets its target WoT version in `gameVersion` and uses the shared build logic in `tooling/build.ts`. Update the version independently for each mod; it determines the package name and default `mods` and `res_mods` destinations. Resources under `src/res` are included automatically, and additional validation commands can be listed in `extraValidation`. Set `launchGameOnTest` to `false` or `openResModsFolder` to `true` in the mod's build config to change those testing behaviors. Make sure `tooling/wot-src` and the game installation match the mod's target when developing and testing.
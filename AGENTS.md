# Project Overview
You are working within a monorepo that has multiple projects inside it, these are World of Tanks mods; some of which may be published to [wgmods](https://wgmods.net) to be reviewed by moderators and downloaded by the general public.

Visit the AGENTS.md file within each mod to guide you when developing any of them. You can identify a mod folder by these signs:
- Named with uppercased words without spaces.
- Contains 'src' and 'dist' folders within.
- A meta.xml file in the root (though not guaranteed).
- A build.ts file in the root.

# Project-wide Rules (across all mods)

## General
- NEVER EVER leak, upload, store or use secrets/env variables outside of the local development environment. This is non-negotiable, secrets MUST ONLY be kept on the local PC and MUST NOT be sent in requests or to any outbound destination, including Git.
- Do NOT excessively tell the user you are sorry or refuse unless you can point to a rule. Keep trying and researching until completion.
- Do NOT repeat an action if you already know something or the end result will be one that you already have stored, only gather new information and be conservative with token usage. If you are certain a task will incur a large amount of tokens and time, let the user decide.

## Development
- Never dump files (of any format) in the root of the project that solely relate to a single project. If a build system or configuration is involved, always ask first.
- Never allow dev sources, build systems and related DX tooling to be anywhere but the `tooling` directory; regardless of what you are asked.
- Big files and folders that are only required for development should be gitignored. Warn the user if you have reasonable degree of certainty it is never used outside of being a source of Pylance hints or build system etc. that will go unused in the actual code.
- Always adhere to the modding guide (https://modding.wot-tools.dev) when working in any mod project in this repo. You do not have to use it in every turn or situation, but is highly recommended if there is any doubt about safety, performance, conventions or potential bugs. However, it must ALWAYS be used when implementing a new feature, fix or internal hook/teardown/init changes. 
- Always adhere to the WoT modding rules (https://worldoftanks.eu/en/content/guide/fair-play/prohibited-mods/) when changing or adding features within a mod to ensure every mod in this repo is legal. Never make workarounds, always let the user know if something is prohibited.
- Warn the user when a settings key has been changed from a previous name and may break existing configs when the mod is updated. Remind them of the `settingsVersion` property of Aslain's Mod Menu and its purpose.
- When a Mod Menu label, tooltip, tab, setting name, key, or any setting relating to the Mod Menu is added or changed, ENSURE update all related localization sources: runtime Python, translator JSON, and existing tests.

## Testing
- Only use `bun run validate` and `bun run compile`, never "test" or "package". When tests have ran, always tell the user how many passed/max.
- Always run tests with -B flag to prevent .pyc files from being left in random places.
- Never create NEW tests in any project without asking. Avoid using one file to dump tests, but do NOT make too many files either. Seperate concerns and decide which tests to group neatly. For example, `test_hooks.py` and `test_marker.py` are good, while `test_mod` is bad.
- Add or update EXISTING tests for the code you change, even if nobody asked. Always keep them up to date with the code so that failure is less often when we change var names or other functionality that will break any existing test(s).
- Do not test silly things that will only break in <0.1% of cases.
- Always tell the user which tests you are creating and why they are necessary.
- You must only use Bun, TypeScript and Python. Never bring in new package managers or frameworks.

# Assumptions and Conventions.
- This repo will be contributed to. Hardcoded paths and bad practices that do not take this into account should be avoided.
- Code with human-like syntax using the existing code for reference and prefer variables to inlining code where easily applicable.
- DTTR means DisplayTechTreeRoles
- VRC means ViewRangeCustomizer
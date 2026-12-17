/// <reference types="bun-types" />
import { copyFileSync, existsSync, mkdirSync, readFileSync, readdirSync, rmSync } from "node:fs"
import { basename, dirname, join, relative } from "node:path"
import { spawn } from "node:child_process"

type BuildConfig = {
    projectDir: string
    gameVersion: string
    extraValidation?: string[][]
    pythonArchiveRoot?: string
    openResModsFolder?: boolean
    launchGameOnTest?: boolean
}

type BuildCommand = "compile" | "validate" | "test" | "package" // Each mod's package.json should specify these.

type CompiledModule = {
    source: string
    output: string
    archivePath: string
}

const PYTHON_COMPILE_SCRIPT = [
    "import os, py_compile, sys, tempfile, xml.etree.ElementTree as ET",
    "source_path, output_path, meta_path = sys.argv[1:4]",
    "with open(source_path, 'rb') as f: source = f.read()",
    "if 'MOD_AUTHOR = None' in source or 'MOD_VERSION = None' in source:",
    "    metadata = ET.parse(meta_path).getroot()",
    "    for field in ('author', 'version'):",
    "        value = metadata.findtext(field)",
    "        marker = 'MOD_' + field.upper() + ' = None'",
    "        if not value or not value.strip() or source.count(marker) != 1: raise ValueError('Missing metadata or placeholder: ' + field)",
    "        source = source.replace(marker, 'MOD_' + field.upper() + ' = ' + repr(value.strip()))",
    "    temp = tempfile.NamedTemporaryFile(suffix='.py', delete=False)",
    "    try:",
    "        with temp: temp.write(source)",
    "        py_compile.compile(temp.name, cfile=output_path, dfile=source_path, doraise=True)",
    "    finally: os.remove(temp.name)",
    "else:",
    "    py_compile.compile(source_path, cfile=output_path, dfile=source_path, doraise=True)",
]

export const PACKAGE_SCRIPT = [
    "import sys, zipfile",
    "meta_path, output_path = sys.argv[1:3]",
    "file_args = sys.argv[3:]",
    "if len(file_args) % 2: raise ValueError('Package files must be source/archive-path pairs')",
    "with zipfile.ZipFile(output_path, 'w', compression=zipfile.ZIP_STORED) as package:",
    "    package.write(meta_path, 'meta.xml')",
    "    for source, archive_path in zip(file_args[::2], file_args[1::2]):",
    "        package.write(source, archive_path)",
]

/**
 * Runs a mod's build command. When omitted, command is read from the CLI:
 * `bun build.ts compile` passes "compile" as process.argv[2].
 */
export function runBuild(config: BuildConfig, command?: BuildCommand): void {
    if (!/^\d+\.\d+\.\d+\.\d+$/.test(config.gameVersion)) {
        throw new Error("gameVersion must be a four-part version, e.g. 2.4.2.0")
    }
    const buildCmd = (command === undefined ? process.argv[2] : command) as BuildCommand
    if (buildCmd !== "compile" && buildCmd !== "validate" &&
        buildCmd !== "test" && buildCmd !== "package") {
        throw new Error("Unknown build command: " + buildCmd)
    }
    const PROJECT_DIR = config.projectDir
    const META_FILE = join(PROJECT_DIR, "meta.xml")
    const DIST_DIR = join(PROJECT_DIR, "dist")
    const SOURCE_DIR = join(PROJECT_DIR, "src")
    const RESOURCES_DIR = join(SOURCE_DIR, "res")
    const GAME_VER = config.gameVersion
    const PYTHON_ARCHIVE_ROOT = config.pythonArchiveRoot || "res/scripts/client/gui/mods"

    function getGameDir(): string {
        const gameDir = process.env.WOT_GAME_DIR
        if (!gameDir) throw new Error("WOT_GAME_DIR variable is not set in .env file or system environment.")
        return gameDir
    }

    function discoverPythonModules(): CompiledModule[] {
        const sources: string[] = []
        const visit = (directory: string): void => {
            for (const entry of readdirSync(directory, { withFileTypes: true })) {
                const path = join(directory, entry.name)
                if (entry.isDirectory()) visit(path)
                else if (entry.isFile() && entry.name.endsWith(".py")) sources.push(path)
            }
        }
        visit(SOURCE_DIR)
        if (sources.length === 0) throw new Error(`No Python modules found under ${SOURCE_DIR}`)
        return sources.sort().map((source) => {
            const output = relative(SOURCE_DIR, source).replace(/\.py$/, ".pyc")
            const archivePath = PYTHON_ARCHIVE_ROOT + "/" + output.replace(/\\/g, "/")
            return { source, output, archivePath }
        })
    }

    function runPython(script: string[], args: string[], stdout: "inherit" | "pipe" = "inherit") {
        const result = Bun.spawnSync(["py", "-2.7", "-B", "-c", script.join("\n"), ...args], {
            cwd: PROJECT_DIR,
            stdout,
            stderr: "inherit",
        })
        if (result.exitCode !== 0) throw new Error("Python command failed with exit code " + result.exitCode)
        return stdout === "pipe" ? result.stdout : undefined
    }

    function metadataValue(name: string): string {
        const metadata = readFileSync(META_FILE, "utf8")
        const match = metadata.match(new RegExp("<" + name + ">\\s*([^<]+)\\s*</" + name + ">"))
        if (!match) throw new Error("meta.xml must define " + name + ".")
        return match[1].trim()
    }

    function compile(): void {
        mkdirSync(DIST_DIR, { recursive: true })
        console.log("Compiling Python 2.7 modules...")
        for (const module of discoverPythonModules()) {
            const outputPath = join(DIST_DIR, module.output)
            mkdirSync(dirname(outputPath), { recursive: true })
            runPython(PYTHON_COMPILE_SCRIPT, [module.source, outputPath, META_FILE])
        }
        console.log("Compilation complete.")
    }

    function packageMod(): string {
        console.log("Packaging mod...")
        const modId = metadataValue("id")
        const modVersion = metadataValue("version")
        const output = join(DIST_DIR, `${modId}_${GAME_VER}_${modVersion}.wotmod`)
        const files: { source: string; archivePath: string }[] = discoverPythonModules().map((module) => ({
            source: join(DIST_DIR, module.output),
            archivePath: module.archivePath,
        }))

        for (const path of resourceFiles(RESOURCES_DIR)) {
            const archivePath = "res/" + relative(RESOURCES_DIR, path).replace(/\\/g, "/")
            files.push({ source: path, archivePath })
        }

        const args = [META_FILE, output]
        for (const file of files) args.push(file.source, file.archivePath)
        runPython(PACKAGE_SCRIPT, args)
        console.log("Created package at " + output)
        return output
    }

    function copyPackageToMods(packagePath: string): void {
        const PACKAGED_MODS_DIR = process.env.WOT_PACKAGED_MODS_DIR || join(getGameDir(), "mods", GAME_VER)
        mkdirSync(PACKAGED_MODS_DIR, { recursive: true })
        const destination = join(PACKAGED_MODS_DIR, basename(packagePath))
        copyFileSync(packagePath, destination)
        console.log("Copied packaged mod to " + destination)
    }

    const resModsDir = () => process.env.WOT_MODS_DIR || join(getGameDir(), "res_mods", GAME_VER, "scripts", "client", "gui", "mods")

    function resourceFiles(directory: string): string[] {
        const files: string[] = []
        if (!existsSync(directory)) return files
        for (const entry of readdirSync(directory, { withFileTypes: true })) {
            const path = join(directory, entry.name)
            if (entry.isDirectory()) files.push(...resourceFiles(path))
            else if (entry.isFile()) files.push(path)
        }
        return files
    }

    function copyToResMods(): void {
        const modules = discoverPythonModules()
        const destinationRoot = resModsDir()
        console.log("Copying compiled mods to res_mods...")
        for (const module of modules) {
            const destination = join(destinationRoot, module.output)
            mkdirSync(dirname(destination), { recursive: true })
            copyFileSync(join(DIST_DIR, module.output), destination)
        }
        if (existsSync(RESOURCES_DIR)) {
            const resourceRoot = join(getGameDir(), "res_mods", GAME_VER)
            for (const file of resourceFiles(RESOURCES_DIR)) {
                const destination = join(resourceRoot, relative(RESOURCES_DIR, file))
                mkdirSync(dirname(destination), { recursive: true })
                copyFileSync(file, destination)
            }
        }
        console.log("Copied mods to " + destinationRoot)
        if (config.openResModsFolder) {
            const explorer = spawn("explorer.exe", [destinationRoot], { detached: true, stdio: "ignore" })
            explorer.unref()
            console.log("Opened mods folder in File Explorer.")
        }
    }

    function removeResModsCopies(): void {
        const destinationRoot = resModsDir()
        for (const module of discoverPythonModules()) {
            const file = join(destinationRoot, module.output)
            if (existsSync(file)) rmSync(file)
        }
        if (existsSync(RESOURCES_DIR)) {
            const resourceRoot = join(getGameDir(), "res_mods", GAME_VER)
            for (const source of resourceFiles(RESOURCES_DIR)) {
                const file = join(resourceRoot, relative(RESOURCES_DIR, source))
                if (existsSync(file)) rmSync(file)
            }
        }
    }

    function launchGame(): void {
        const gameDir = getGameDir()
        const gameExecutable = join(gameDir, "WorldOfTanks.exe")
        if (!existsSync(gameExecutable)) throw new Error("World of Tanks executable not found: " + gameExecutable)
        const game = spawn(gameExecutable, [], { cwd: gameDir, detached: true, stdio: "ignore" })
        game.unref()
    }

    function validate(): void {
        const commands = [
            ["py", "-2.7", "-B", "-m", "unittest", "discover", "-s", "tests"],
            ["py", "-3", "-B", "-m", "unittest", "discover", "-s", "tests"],
            ...(config.extraValidation || []),
        ]
        const decoder = new TextDecoder()
        let passedTests = 0
        for (const [index, command] of commands.entries()) {
            const result = Bun.spawnSync(command, { cwd: PROJECT_DIR, stdout: "pipe", stderr: "pipe" })
            const output = decoder.decode(result.stdout) + decoder.decode(result.stderr)
            const visibleOutput = output.replace(/^OK\r?\n?/gm, "")
            if (visibleOutput) process.stdout.write(visibleOutput.endsWith("\n") ? visibleOutput : visibleOutput + "\n")

            const unittestMatch = output.match(/Ran (\d+) tests? in /g)
            if (unittestMatch) {
                passedTests += unittestMatch.reduce((total, match) => {
                    return total + Number(match.match(/\d+/)?.[0] || 0)
                }, 0)
            }

            const bunMatches = [...output.replace(/\x1b\[[0-9;]*m/g, "").matchAll(/^\s*(\d+)\s+pass\s*$/gm)]
            for (const match of bunMatches) passedTests += Number(match[1])

            if (result.exitCode !== 0) {
                console.log(`\x1b[31mValidation failed: check ${index + 1}/${commands.length} (exit code ${result.exitCode})\x1b[0m`)
                process.exitCode = result.exitCode
                return
            }
        }
        const total = passedTests > 0 ? `${passedTests}/${passedTests} tests` : `${commands.length}/${commands.length} checks`
        console.log(`\x1b[32mValidation passed: ${total}\x1b[0m`)
    }

    function testInGame(): void {
        compile()
        copyToResMods()
        if (config.launchGameOnTest === true) launchGame()
    }

    if (buildCmd === "compile") compile()
    else if (buildCmd === "validate") validate()
    else if (buildCmd === "test") testInGame()
    else if (buildCmd === "package") {
        compile()
        copyPackageToMods(packageMod())
        removeResModsCopies()
    }
}

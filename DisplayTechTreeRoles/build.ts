import { runBuild } from "../tooling/build"
export { PACKAGE_SCRIPT } from "../tooling/build"

if (import.meta.main) runBuild({
    projectDir: import.meta.dir,
    gameVersion: "2.4.2.1",
    extraValidation: [["bun", "test", "tests/renderer.test.ts"]],
})

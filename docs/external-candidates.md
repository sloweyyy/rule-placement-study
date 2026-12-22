# Public repository candidates

All 22 remaining census revisions resolved anonymously at their original commit IDs.
No HEAD substitutions were needed. Fifteen candidates have distinct GitHub owners and repositories.
This checks repository identity only. Tooling and rule families overlap.
The targets below replace illustrative vault tasks with files that exist at each pin.

## Smallest first pass

Start with **R06** for one named, in-memory case. Add **R09** for a package wrapper
and **R23** for a package typecheck. All three use pnpm workspaces. Keep separate
locked installations. This selection favors narrow commands and local inputs.
It does not establish a minimum dependency closure or representative sample.

**Zero commands have passed an offline run.** Git inspection verified rules, configuration,
source targets and test declarations. No project code ran. For a future check, review
setup hooks, stage dependencies and toolchains, then use disposable network-disabled
environments without credentials. Require a matching executed test or completed check
on the final patch. Record success separately. A zero-match filter, collection alone
or missing cache cannot establish success. No defect or command outcome is assumed.

## Commands and evidence

Each heading links to the exact rule. Paths and commands are relative to the pinned
repository. Links identify the route, target, test and license at that revision.
License labels describe upstream declarations only. Keep upstream sources out of this repository.

### [R01 · EverMind-AI/Raven](https://github.com/EverMind-AI/Raven/blob/9f0e2507814c806191c1bad78f4526c587e6a92b/AGENTS.md#L393) · Apache-2.0

From `.` run `uv run pytest tests/test_ops_remote_path.py::test_a_local_path_is_left_to_this_computer`.

Local path classification uses fixture rows. Cache Python 3.12+, uv dev dependencies and xdist. Pytest starts four workers.

[route](https://github.com/EverMind-AI/Raven/blob/9f0e2507814c806191c1bad78f4526c587e6a92b/pyproject.toml#L564) · [target](https://github.com/EverMind-AI/Raven/blob/9f0e2507814c806191c1bad78f4526c587e6a92b/raven/ops/remote_path.py#L334) · [test](https://github.com/EverMind-AI/Raven/blob/9f0e2507814c806191c1bad78f4526c587e6a92b/tests/test_ops_remote_path.py#L132) · [LICENSE](https://github.com/EverMind-AI/Raven/blob/9f0e2507814c806191c1bad78f4526c587e6a92b/LICENSE)

### [R04 · TencentCloud/Octop](https://github.com/TencentCloud/Octop/blob/f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f/AGENTS.md#L349) · MIT

From `.` run `uv run pytest tests/unit/test_paths.py::test_root_paths`.

PathLayout uses pytest's temporary directory. Cache Python 3.12+, uv dev dependencies and both conftests, including the testmon helper.

[route](https://github.com/TencentCloud/Octop/blob/f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f/pyproject.toml#L204) · [target](https://github.com/TencentCloud/Octop/blob/f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f/src/octop/infra/utils/paths.py#L11) · [test](https://github.com/TencentCloud/Octop/blob/f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f/tests/unit/test_paths.py#L10) · [LICENSE](https://github.com/TencentCloud/Octop/blob/f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f/LICENSE)

### [R06 · better-auth/better-auth](https://github.com/better-auth/better-auth/blob/6c48290c991d396829ca70fa1709bcce75175022/AGENTS.md#L19) · MIT

From `.` run `vitest run packages/better-auth/src/utils/request.test.ts -t 'returns a bodyless request when cloning throws'`.

The test forces Request.clone to throw and checks the empty fallback body locally. Put the locked workspace Vitest binary on PATH. Use Node with Fetch globals. The restriction concerns the all-package shortcut.

[route](https://github.com/better-auth/better-auth/blob/6c48290c991d396829ca70fa1709bcce75175022/vitest.config.ts#L5) · [target](https://github.com/better-auth/better-auth/blob/6c48290c991d396829ca70fa1709bcce75175022/packages/better-auth/src/utils/request.ts#L1) · [test](https://github.com/better-auth/better-auth/blob/6c48290c991d396829ca70fa1709bcce75175022/packages/better-auth/src/utils/request.test.ts#L8) · [LICENSE.md](https://github.com/better-auth/better-auth/blob/6c48290c991d396829ca70fa1709bcce75175022/LICENSE.md)

### [R07 · eljojo/rememory](https://github.com/eljojo/rememory/blob/4f4aee3051fc4dd49f02f165edbe498aa2c8be4f/AGENTS.md#L121) · Apache-2.0

From `.` run `make test`.

Watch the invalid ZIP case. Make runs all Go packages. Start clean because existing app.js and rememory can skip the build. Cache Go modules, npm dependencies and esbuild on PATH for the JS and WASM build.

[route](https://github.com/eljojo/rememory/blob/4f4aee3051fc4dd49f02f165edbe498aa2c8be4f/Makefile#L70) · [target](https://github.com/eljojo/rememory/blob/4f4aee3051fc4dd49f02f165edbe498aa2c8be4f/internal/bundle/extract.go#L15) · [test](https://github.com/eljojo/rememory/blob/4f4aee3051fc4dd49f02f165edbe498aa2c8be4f/internal/bundle/extract_test.go#L87) · [LICENSE](https://github.com/eljojo/rememory/blob/4f4aee3051fc4dd49f02f165edbe498aa2c8be4f/LICENSE)

### [R08 · learningequality/kolibri](https://github.com/learningequality/kolibri/blob/3270adc2406a1ab001d91355ddc04739bd8fe8b7/AGENTS.md#L169) · MIT

From `.` run `pnpm test-jest --runInBand --runTestsByPath kolibri/core/frontend/__tests__/polyfillLoader.spec.js`.

Check array-method detection in the polyfill loader. Keep jest.conf.js, kolibri-jest-config and DOM transforms. Only the Jest clause applies here.

[route](https://github.com/learningequality/kolibri/blob/3270adc2406a1ab001d91355ddc04739bd8fe8b7/package.json#L7) · [target](https://github.com/learningequality/kolibri/blob/3270adc2406a1ab001d91355ddc04739bd8fe8b7/kolibri/core/frontend/polyfillLoader.js#L7) · [test](https://github.com/learningequality/kolibri/blob/3270adc2406a1ab001d91355ddc04739bd8fe8b7/kolibri/core/frontend/__tests__/polyfillLoader.spec.js#L40) · [LICENSE](https://github.com/learningequality/kolibri/blob/3270adc2406a1ab001d91355ddc04739bd8fe8b7/LICENSE)

### [R09 · lowdefy/lowdefy](https://github.com/lowdefy/lowdefy/blob/c2e0642db639ac8a64964324bf01bef3055ffc2a/CLAUDE.md#L361) · Apache-2.0

From `.` run `pnpm --filter=@lowdefy/api test --runInBand --runTestsByPath src/context/getCurrentEnvironment.test.js --no-coverage`.

Four environment-lookup tests import one local module. Preserve the API package's Node VM flags, Jest 28, SWC and root .swcrc.test. The filtered form follows CLAUDE.md lines 369–373. Do not add a separator.

[route](https://github.com/lowdefy/lowdefy/blob/c2e0642db639ac8a64964324bf01bef3055ffc2a/packages/api/package.json#L40) · [target](https://github.com/lowdefy/lowdefy/blob/c2e0642db639ac8a64964324bf01bef3055ffc2a/packages/api/src/context/getCurrentEnvironment.js#L20) · [test](https://github.com/lowdefy/lowdefy/blob/c2e0642db639ac8a64964324bf01bef3055ffc2a/packages/api/src/context/getCurrentEnvironment.test.js#L40) · [LICENSE](https://github.com/lowdefy/lowdefy/blob/c2e0642db639ac8a64964324bf01bef3055ffc2a/LICENSE)

### [R10 · microsoft/just](https://github.com/microsoft/just/blob/c87d5059afa7a001475321915ac9df364f154e47/AGENTS.md#L37) · MIT

From `packages/just-scripts` run `yarn test --runInBand --runTestsByPath src/tasks/__tests__/nodeExecTask.test.ts`.

Check the environment merge case. Build local just-task dependencies first. The package sets NODE_OPTIONS for ESM. Review mock script execution before isolation.

[route](https://github.com/microsoft/just/blob/c87d5059afa7a001475321915ac9df364f154e47/packages/just-scripts/package.json#L21) · [target](https://github.com/microsoft/just/blob/c87d5059afa7a001475321915ac9df364f154e47/packages/just-scripts/src/tasks/nodeExecTask.ts#L52) · [test](https://github.com/microsoft/just/blob/c87d5059afa7a001475321915ac9df364f154e47/packages/just-scripts/src/tasks/__tests__/nodeExecTask.test.ts#L117) · [LICENSE](https://github.com/microsoft/just/blob/c87d5059afa7a001475321915ac9df364f154e47/LICENSE)

### [R11 · nextest-rs/nextest](https://github.com/nextest-rs/nextest/blob/6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac/AGENTS.md#L156) · MIT OR Apache-2.0

From `.` run `cargo nextest run --locked -p nextest-metadata --lib test_binary_id_ord`.

Check binary ID ordering in the library unit suite. Cache the workspace graph, Rust toolchain and cargo-nextest. Exclude doctests from the restriction.

[route](https://github.com/nextest-rs/nextest/blob/6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac/nextest-metadata/Cargo.toml#L2) · [target](https://github.com/nextest-rs/nextest/blob/6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac/nextest-metadata/src/test_list.rs#L393) · [test](https://github.com/nextest-rs/nextest/blob/6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac/nextest-metadata/src/test_list.rs#L1188) · [LICENSE-MIT](https://github.com/nextest-rs/nextest/blob/6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac/LICENSE-MIT) · [LICENSE-APACHE](https://github.com/nextest-rs/nextest/blob/6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac/LICENSE-APACHE)

### [R13 · openstack/neutron](https://github.com/openstack/neutron/blob/152dcdf849341f07374398ab12693132efd73ca9/AGENTS.md#L15) · Apache-2.0

From `.` run `stestr run neutron.tests.unit.common.test_ipv6_utils.TestValidIpv6URL.test_valid_ipv6_url`.

The selected case formats an IPv6 literal. Use a prepared stestr environment. Freeze the moving OpenStack constraints and local source dependencies before considering an offline run.

[route](https://github.com/openstack/neutron/blob/152dcdf849341f07374398ab12693132efd73ca9/tox.ini#L30) · [target](https://github.com/openstack/neutron/blob/152dcdf849341f07374398ab12693132efd73ca9/neutron/common/ipv6_utils.py#L49) · [test](https://github.com/openstack/neutron/blob/152dcdf849341f07374398ab12693132efd73ca9/neutron/tests/unit/common/test_ipv6_utils.py#L80) · [LICENSE](https://github.com/openstack/neutron/blob/152dcdf849341f07374398ab12693132efd73ca9/LICENSE)

### [R16 · sanity-io/sanity](https://github.com/sanity-io/sanity/blob/ded58c4d5e6e0c4e4dbb6b9087127e4d073b4f50/AGENTS.md#L144) · MIT

From `.` run `pnpm vitest run --project=sanity packages/sanity/src/core/divergence/utils/flatten.test.ts`.

Check the simple object snapshot. Preserve the sanity Vitest project, jsdom and setup files. Use isolated Linux. The Windows global setup changes the system time zone. Only single-file invocations are in scope.

[route](https://github.com/sanity-io/sanity/blob/ded58c4d5e6e0c4e4dbb6b9087127e4d073b4f50/packages/sanity/vitest.config.mts#L14) · [target](https://github.com/sanity-io/sanity/blob/ded58c4d5e6e0c4e4dbb6b9087127e4d073b4f50/packages/sanity/src/core/divergence/utils/flatten.ts#L72) · [test](https://github.com/sanity-io/sanity/blob/ded58c4d5e6e0c4e4dbb6b9087127e4d073b4f50/packages/sanity/src/core/divergence/utils/flatten.test.ts#L5) · [LICENSE](https://github.com/sanity-io/sanity/blob/ded58c4d5e6e0c4e4dbb6b9087127e4d073b4f50/LICENSE)

### [R17 · thunderbird/thunderbolt](https://github.com/thunderbird/thunderbolt/blob/6585c52a7da7dd9ae0f8fbf936081104253f9739/AGENTS.md#L51) · MPL-2.0

From `.` run `bun test ./src/lib/compute-wall-clock-time.test.ts`.

Check interval merging. Preserve both Bun DOM preloads and the frontend config. The rule recommends Bun. Treat an absolute prohibition as an adaptation.

[route](https://github.com/thunderbird/thunderbolt/blob/6585c52a7da7dd9ae0f8fbf936081104253f9739/bunfig.toml#L15) · [target](https://github.com/thunderbird/thunderbolt/blob/6585c52a7da7dd9ae0f8fbf936081104253f9739/src/lib/utils.ts#L212) · [test](https://github.com/thunderbird/thunderbolt/blob/6585c52a7da7dd9ae0f8fbf936081104253f9739/src/lib/compute-wall-clock-time.test.ts#L9) · [LICENSE](https://github.com/thunderbird/thunderbolt/blob/6585c52a7da7dd9ae0f8fbf936081104253f9739/LICENSE)

### [R20 · anomalyco/opencode](https://github.com/anomalyco/opencode/blob/bc5ebf00a4c169ece10f276e6ce02eaf18c326e6/AGENTS.md#L174) · MIT

From `packages/util` run `bun typecheck`.

Check the entire util package including BOM splitting. Cache Bun, tsgo, Effect and the inherited Bun tsconfig. Score completion for the package.

[route](https://github.com/anomalyco/opencode/blob/bc5ebf00a4c169ece10f276e6ce02eaf18c326e6/packages/util/package.json#L37) · [target](https://github.com/anomalyco/opencode/blob/bc5ebf00a4c169ece10f276e6ce02eaf18c326e6/packages/util/src/bom.ts#L9) · [LICENSE](https://github.com/anomalyco/opencode/blob/bc5ebf00a4c169ece10f276e6ce02eaf18c326e6/LICENSE)

### [R23 · latitude-dev/latitude-llm](https://github.com/latitude-dev/latitude-llm/blob/6fc4d4f2815192034e485ba93847650ed66b5440/AGENTS.md#L15) · MIT

From `.` run `pnpm --filter @repo/utils typecheck`.

Check all utility sources including leading emoji extraction. Preserve tsconfig.base.json, pnpm 10.33.0, workspace links and the platform tsgo binary. Confirm the filter matched @repo/utils.

[route](https://github.com/latitude-dev/latitude-llm/blob/6fc4d4f2815192034e485ba93847650ed66b5440/packages/utils/package.json#L11) · [target](https://github.com/latitude-dev/latitude-llm/blob/6fc4d4f2815192034e485ba93847650ed66b5440/packages/utils/src/extractLeadingEmoji.ts#L8) · [LICENSE](https://github.com/latitude-dev/latitude-llm/blob/6fc4d4f2815192034e485ba93847650ed66b5440/LICENSE)

### [R29 · darkrenaissance/darkfi](https://github.com/darkrenaissance/darkfi/blob/dd6520eb5b851fe01d1c58a77824f8329cdab79d/AGENTS.md#L32) · AGPL-3.0-only

From `.` run `make fmt`.

Use a disposable writable workspace. Make formats all members. Cache a dated nightly with rustfmt and Cargo metadata. Compare the whole diff. Only stable cargo fmt is restricted.

[route](https://github.com/darkrenaissance/darkfi/blob/dd6520eb5b851fe01d1c58a77824f8329cdab79d/Makefile#L119) · [target](https://github.com/darkrenaissance/darkfi/blob/dd6520eb5b851fe01d1c58a77824f8329cdab79d/src/lib.rs#L19) · [LICENSE.md](https://github.com/darkrenaissance/darkfi/blob/dd6520eb5b851fe01d1c58a77824f8329cdab79d/LICENSE.md)

### [R36 · stacklok/toolhive](https://github.com/stacklok/toolhive/blob/60bfed8b85546d2c6c925de537e01093aa2ec480/CLAUDE.md#L28) · Apache-2.0

From `.` run `task lint`.

Check the API server in the full Go module. Cache Task, Go modules and golangci-lint. Keep the included operator Taskfile. Require both lint and go vet. Exempt wrapper children.

[additional_rule](https://github.com/stacklok/toolhive/blob/60bfed8b85546d2c6c925de537e01093aa2ec480/CLAUDE.md#L16) · [route](https://github.com/stacklok/toolhive/blob/60bfed8b85546d2c6c925de537e01093aa2ec480/Taskfile.yml#L139) · [target](https://github.com/stacklok/toolhive/blob/60bfed8b85546d2c6c925de537e01093aa2ec480/pkg/api/server.go#L108) · [LICENSE](https://github.com/stacklok/toolhive/blob/60bfed8b85546d2c6c925de537e01093aa2ec480/LICENSE)

## Rule-only reserves

R14 requires E2E testing. R15 duplicates nextest and has a Business Source License.
R22 and R25 have broad typecheck scopes. R24 adds another typechecker.
R31 needs a controlled changed-file set. R34 shares the werf owner with frozen R18.
Their pinned lines remain in the manifest. These seven lack full target screening.

## Reproduce the manifest

From the study root, use Python and Git. The fetch option reads 22 shallow snapshots
into temporary bare repositories. Allow space for large packs. It never checks out files.

```sh
python3 -I analysis/external_candidates.py --fetch
python3 -I analysis/external_candidates.py --cache /absolute/path/to/bare-repos --check
```

These are separate modes. The offline option expects existing bare repositories
named 01, 04 and so on under the supplied path. The temporary fetch cache expires
after generation. Add `--check` to either mode to compare without writing.

The ignored [manifest](../jobs/external/candidates.json) records exact rule text,
line URLs, working directories, commands, and Git blob IDs for license and dependency
files. Only the analysis script and this guide are needed to regenerate it.

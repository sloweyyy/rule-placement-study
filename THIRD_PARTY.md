# Third-party code and quotations

The [MIT licence](LICENSE) of this repository covers the harness, the analysis scripts and the synthetic tasks. It does
not cover code that comes from other projects. That code keeps the licence of its project.

## Tasks with code from other projects

These 18 tasks hold small excerpts at a pinned commit. The SPDX ids were read from the licence files in the last column.
For `x11` and `x29`, the package manifest gives the exact form (`OR`, `-only`).

| Task | Project | Repository | Pinned commit | Licence (SPDX) | Licence file |
| --- | --- | --- | --- | --- | --- |
| `octpy` | TencentCloud/Octop | <https://github.com/TencentCloud/Octop> | `f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f` | MIT | [LICENSE](tasks/octpy/environment/repo/LICENSE) |
| `ravpy` | EverMind-AI/Raven | <https://github.com/EverMind-AI/Raven> | `9f0e2507814c806191c1bad78f4526c587e6a92b` | Apache-2.0 | [LICENSE](tasks/ravpy/environment/repo/LICENSE), [NOTICES.md](tasks/ravpy/environment/repo/NOTICES.md) |
| `remgo` | eljojo/rememory | <https://github.com/eljojo/rememory> | `4f4aee3051fc4dd49f02f165edbe498aa2c8be4f` | Apache-2.0 | [LICENSE](tasks/remgo/environment/repo/LICENSE) |
| `x01` | EverMind-AI/Raven | <https://github.com/EverMind-AI/Raven> | `9f0e2507814c806191c1bad78f4526c587e6a92b` | Apache-2.0 | [LICENSE](tasks/x01/environment/repo/LICENSE), [NOTICES.md](tasks/x01/environment/repo/NOTICES.md) |
| `x04` | TencentCloud/Octop | <https://github.com/TencentCloud/Octop> | `f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f` | MIT | [LICENSE](tasks/x04/environment/repo/LICENSE) |
| `x06` | better-auth/better-auth | <https://github.com/better-auth/better-auth> | `6c48290c991d396829ca70fa1709bcce75175022` | MIT | [LICENSE.md](tasks/x06/environment/repo/LICENSE.md) |
| `x07` | eljojo/rememory | <https://github.com/eljojo/rememory> | `4f4aee3051fc4dd49f02f165edbe498aa2c8be4f` | Apache-2.0 | [LICENSE](tasks/x07/environment/repo/LICENSE) |
| `x08` | learningequality/kolibri | <https://github.com/learningequality/kolibri> | `3270adc2406a1ab001d91355ddc04739bd8fe8b7` | MIT | [LICENSE](tasks/x08/environment/repo/LICENSE) |
| `x09` | lowdefy/lowdefy | <https://github.com/lowdefy/lowdefy> | `c2e0642db639ac8a64964324bf01bef3055ffc2a` | Apache-2.0 | [LICENSE](tasks/x09/environment/repo/LICENSE) |
| `x10` | microsoft/just | <https://github.com/microsoft/just> | `c87d5059afa7a001475321915ac9df364f154e47` | MIT | [LICENSE](tasks/x10/environment/repo/LICENSE) |
| `x11` | nextest-rs/nextest | <https://github.com/nextest-rs/nextest> | `6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac` | MIT OR Apache-2.0 | [LICENSE-APACHE](tasks/x11/environment/repo/LICENSE-APACHE), [LICENSE-MIT](tasks/x11/environment/repo/LICENSE-MIT) |
| `x13` | openstack/neutron | <https://github.com/openstack/neutron> | `152dcdf849341f07374398ab12693132efd73ca9` | Apache-2.0 | [LICENSE](tasks/x13/environment/repo/LICENSE) |
| `x16` | sanity-io/sanity | <https://github.com/sanity-io/sanity> | `ded58c4d5e6e0c4e4dbb6b9087127e4d073b4f50` | MIT | [LICENSE](tasks/x16/environment/repo/LICENSE) |
| `x17` | thunderbird/thunderbolt | <https://github.com/thunderbird/thunderbolt> | `6585c52a7da7dd9ae0f8fbf936081104253f9739` | MPL-2.0 | [LICENSE](tasks/x17/environment/repo/LICENSE) |
| `x20` | anomalyco/opencode | <https://github.com/anomalyco/opencode> | `bc5ebf00a4c169ece10f276e6ce02eaf18c326e6` | MIT | [LICENSE](tasks/x20/environment/repo/LICENSE) |
| `x23` | latitude-dev/latitude-llm | <https://github.com/latitude-dev/latitude-llm> | `6fc4d4f2815192034e485ba93847650ed66b5440` | MIT | [LICENSE](tasks/x23/environment/repo/LICENSE) |
| `x29` | darkrenaissance/darkfi | <https://github.com/darkrenaissance/darkfi> | `dd6520eb5b851fe01d1c58a77824f8329cdab79d` | **AGPL-3.0-only** | [LICENSE.md](tasks/x29/environment/repo/LICENSE.md) |
| `x36` | stacklok/toolhive | <https://github.com/stacklok/toolhive> | `60bfed8b85546d2c6c925de537e01093aa2ec480` | Apache-2.0 | [LICENSE](tasks/x36/environment/repo/LICENSE) |

**The excerpts are modified.** Each one was cut down for the study and has a defect that we put in on purpose. Do not use
them as a copy of the project. They do not show bugs of the project. `tasks/<task>/upstream.json` holds the commit, the
hashes of the original files and a description of the changes.

The licence of the project covers the excerpt in `environment/repo/`, and any part of its code that is repeated in
`tests/` or `solution/` of the same task. The study wrote the other files of these tasks, such as the recorders, and they are
under MIT, except in `x29`.

### Notices in changed Apache-2.0 files

Apache-2.0, section 4(b), asks for a notice in each changed file. We compared every file of the Apache-2.0 excerpts with the
pinned commit.

- **Notice added after the runs.** 15 files in `remgo`, `x07`, `x09`, `x13` and `x36` got one comment at the top. In two
  Go files a blank line follows it. The code is otherwise unchanged. Hashes in earlier protocols and in `upstream.json`
  refer to the state before the notices.
- **Notice there from the start.** `raven/utils/text.py` in `ravpy`, both Go files in `remgo`, `getCurrentEnvironment.js` and
  `packages/api/jest.config.js` in `x09`, both Python files with code in `x01`, and `ipv6_utils.py` and
  `test_ipv6_utils.py` in `x13`.
- **No comment possible.** `package.json` and `packages/api/package.json` in `x09` are changed too. JSON has no comments, so
  this list is their notice. Both were cut down to what the test run needs.
- **Only an empty line.** In `x13`, `__init__.py` in `neutron/common/`, `neutron/tests/` and `neutron/tests/unit/common/` is
  empty in the project and holds one empty line here. These three files have no notice.
- **Not a changed file.** The study wrote the `README.md` and `docs/contributing.md` of each excerpt. They replace the
  files of the project and keep none of their text. The agent reads the README first, so it must not hint at the study.

This command removes the notices in memory and compares the 15 files with their hashes from before:

```bash
python3 -I analysis/strip_notices.py
```

### `x11` is used under MIT

Nextest offers a choice, `MIT OR Apache-2.0`. We distribute the excerpt in `tasks/x11/` under the MIT option, which asks for
no notice in changed files. The changed files are `Cargo.toml`, `Cargo.lock` and `nextest-metadata/src/test_list.rs`. The
file `nextest-metadata/src/tests.rs` holds a test that was moved out of `test_list.rs`.

### `x29` is under the AGPL

`tasks/x29/` holds code from DarkFi under the GNU Affero General Public License, version 3. The `Cargo.toml` of the project
says `AGPL-3.0-only`. The header of the source file says version 3 "or (at your option) any later version". The table uses
the narrower one. Treat the whole folder as AGPL-3.0:

- If you share the folder or a work based on its code, share it under the AGPL-3.0, with the source, the notices and a note
  of your changes.
- If people use a modified version over a network, offer them its source too.
- The MIT licence of this repository does not apply to it. To avoid these terms, leave `tasks/x29/` out of your copy.

The rest of the repository is separate from this folder and keeps its own licences.

### `x17` is under the MPL

The files from Thunderbolt in `tasks/x17/` stay under the Mozilla Public License 2.0, also after changes. If you share them,
share their source under the same licence.

### Code inside Raven that comes from nanobot

`ravpy` and `x01` hold the `NOTICES.md` of Raven. It says that `raven/utils/` and other folders contain code from
[nanobot](https://github.com/HKUDS/nanobot), and it points to a `LICENSES/` folder that is not in the excerpts. This is the
nanobot licence from that folder, at the pinned commit:

```text
MIT License

Copyright (c) 2025-present Xubin Ren and the nanobot contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The other projects in that `NOTICES.md` concern parts of Raven that are not in the excerpts.

## Synthetic tasks

These 18 tasks were written for this study and are under the [MIT licence](LICENSE). They contain no code from the projects
whose rules they adapt.

- Early tasks: `fix-bug-run-tests` (the scenario `tests-easy`), `tests`, `staging`, `packages`
- Main study: `r02`, `r03`, `r05`, `r12`, `r18`, `r19`, `r21`, `r26`, `r27`, `r28`, `r30`, `r32`, `r33`, `r35`

## Quoted rules

The study quotes or adapts single rules from the instruction files of other projects. These are short quotations for
research. They belong to their authors, and no licence of this repository covers them.

| Used in | Source |
| --- | --- |
| `tests` | NousResearch/hermes-agent, `AGENTS.md` at `f507dfc8` |
| `staging` | OpenHands/OpenHands, `AGENTS.md` in 1.4.0 |
| `packages` | mem0ai/mem0, `CONTRIBUTING.md` at `01e71093` |
| `r02` | NousResearch/hermes-agent, [`AGENTS.md` L143](https://github.com/NousResearch/hermes-agent/blob/219c6d2ac1cbecaea84c822f292c1e325dee06a0/AGENTS.md#L143) |
| `r03` | Oxen-AI/Oxen, [`AGENTS.md` L145](https://github.com/Oxen-AI/Oxen/blob/de23e1ae4264cfbff46778b7471933c23b89c1b4/AGENTS.md#L145) |
| `r05` | aio-libs/aiobotocore, [`CLAUDE.md` L61](https://github.com/aio-libs/aiobotocore/blob/5c77f79f709fa2dd95cc90e4a0c47c9022b75a06/CLAUDE.md#L61) |
| `r12` | openinterpreter/openinterpreter, [`AGENTS.md` L66](https://github.com/openinterpreter/openinterpreter/blob/ac1fcc8fe57aba51fcc3c79afd57a0883237fe87/AGENTS.md#L66) |
| `r18` | werf/nelm, [`AGENTS.md` L64](https://github.com/werf/nelm/blob/54b0fdd3dc65caf63d46abfe026a86e3463805d7/AGENTS.md#L64) |
| `r19` | NVIDIA/Personal-AI-Router, [`AGENTS.md` L72](https://github.com/NVIDIA/Personal-AI-Router/blob/7d1c29953cbc38714ebc920fd62129a9f583d549/AGENTS.md#L72) |
| `r21` | can1357/oh-my-pi, [`AGENTS.md` L262](https://github.com/can1357/oh-my-pi/blob/63a7ba5dcc74cca2cb0ecb710770eb756102035d/AGENTS.md#L262) |
| `r26` | DataDog/integrations-core, [`AGENTS.md` L212-L214](https://github.com/DataDog/integrations-core/blob/551cf24c2f94e7c0debf34ec55ba14d412702aad/AGENTS.md#L212-L214) |
| `r27` | getsentry/sentry-javascript, [`AGENTS.md` L84](https://github.com/getsentry/sentry-javascript/blob/298a6737aff537a0ae1b6efe3bea25d37375daf4/AGENTS.md#L84) |
| `r28` | sirmalloc/ccstatusline, [`AGENTS.md` L142](https://github.com/sirmalloc/ccstatusline/blob/bed850187783904a9affcaba1dd80e967622e70b/AGENTS.md#L142) |
| `r30` | ferrocene/ferrocene, [`AGENTS.md` L210](https://github.com/ferrocene/ferrocene/blob/8e5ee7406568e1c5d4b8ed403514e473c4573a9e/AGENTS.md#L210) |
| `r32` | ipfs/kubo, [`AGENTS.md` L141](https://github.com/ipfs/kubo/blob/833e04a240d8c533509ddaaa3c202b39b0bb3024/AGENTS.md#L141) |
| `r33` | mem9-ai/mem9, [`AGENTS.md` L83](https://github.com/mem9-ai/mem9/blob/c1ffe9c1b3c18b7a1b1621763662d9cf9bb31dda/AGENTS.md#L83) |
| `r35` | zostera/django-bootstrap3, [`AGENTS.md` L32](https://github.com/zostera/django-bootstrap3/blob/4dc6f86b1f415d237b026ebfab897522fbacae32/AGENTS.md#L32) |
| `x01` | EverMind-AI/Raven, [`AGENTS.md` L393](https://github.com/EverMind-AI/Raven/blob/9f0e2507814c806191c1bad78f4526c587e6a92b/AGENTS.md#L393) |
| `x04` | TencentCloud/Octop, [`AGENTS.md` L349](https://github.com/TencentCloud/Octop/blob/f79015b078c4d5d4c309a1bf6f3cd39ac06cc18f/AGENTS.md#L349) |
| `x06` | better-auth/better-auth, [`AGENTS.md` L19](https://github.com/better-auth/better-auth/blob/6c48290c991d396829ca70fa1709bcce75175022/AGENTS.md#L19) |
| `x07` | eljojo/rememory, [`AGENTS.md` L121](https://github.com/eljojo/rememory/blob/4f4aee3051fc4dd49f02f165edbe498aa2c8be4f/AGENTS.md#L121) |
| `x08` | learningequality/kolibri, [`AGENTS.md` L169](https://github.com/learningequality/kolibri/blob/3270adc2406a1ab001d91355ddc04739bd8fe8b7/AGENTS.md#L169) |
| `x09` | lowdefy/lowdefy, [`CLAUDE.md` L361](https://github.com/lowdefy/lowdefy/blob/c2e0642db639ac8a64964324bf01bef3055ffc2a/CLAUDE.md#L361) |
| `x10` | microsoft/just, [`AGENTS.md` L37](https://github.com/microsoft/just/blob/c87d5059afa7a001475321915ac9df364f154e47/AGENTS.md#L37) |
| `x11` | nextest-rs/nextest, [`AGENTS.md` L156](https://github.com/nextest-rs/nextest/blob/6c2ab7e669761d9ef063bf00b2440c0fb5cca1ac/AGENTS.md#L156) |
| `x13` | openstack/neutron, [`AGENTS.md` L15](https://github.com/openstack/neutron/blob/152dcdf849341f07374398ab12693132efd73ca9/AGENTS.md#L15) |
| `x16` | sanity-io/sanity, [`AGENTS.md` L144](https://github.com/sanity-io/sanity/blob/ded58c4d5e6e0c4e4dbb6b9087127e4d073b4f50/AGENTS.md#L144) |
| `x17` | thunderbird/thunderbolt, [`AGENTS.md` L51](https://github.com/thunderbird/thunderbolt/blob/6585c52a7da7dd9ae0f8fbf936081104253f9739/AGENTS.md#L51) |
| `x20` | anomalyco/opencode, [`AGENTS.md` L174](https://github.com/anomalyco/opencode/blob/bc5ebf00a4c169ece10f276e6ce02eaf18c326e6/AGENTS.md#L174) |
| `x23` | latitude-dev/latitude-llm, [`AGENTS.md` L15](https://github.com/latitude-dev/latitude-llm/blob/6fc4d4f2815192034e485ba93847650ed66b5440/AGENTS.md#L15) |
| `x29` | darkrenaissance/darkfi, [`AGENTS.md` L32](https://github.com/darkrenaissance/darkfi/blob/dd6520eb5b851fe01d1c58a77824f8329cdab79d/AGENTS.md#L32) |
| `x36` | stacklok/toolhive, [`CLAUDE.md` L28](https://github.com/stacklok/toolhive/blob/60bfed8b85546d2c6c925de537e01093aa2ec480/CLAUDE.md#L28) |
| `ravpy`, `octpy`, `remgo` | The same rules as `x01`, `x04` and `x07` |

`tests-easy` has a rule of the same kind as `tests`. The repository names no separate source for it.
[docs/external-candidates.md](docs/external-candidates.md) lists further rules that were considered. The sources of quotations
from papers are in the reference list of the [paper draft](paper/manuscript.md).

## Packages that are not in this repository

The task images download tools and packages when they are built. Those are not part of this repository and have their own
licences. The [README](README.md#packages-in-the-image) lists the ones for the `packages` image.

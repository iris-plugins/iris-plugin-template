# Iris 插件模板（Rust → Wasm）

用来写 [Iris](https://github.com/Alpenl/iris) 插件的起点。点右上角 **Use this template**，在你自己的账号下建一个仓库，不需要 clone Iris。

模板里是一个能直接运行的最小插件：底栏显示「Hello Iris · 0」徽标，点它或在命令面板执行「Hello Iris：触发示例命令」，计数加一并弹出提示。

*English below.*

## 需要

- [rustup](https://rustup.rs)。`rust-toolchain.toml` 固定了 Rust 版本和 `wasm32-unknown-unknown` 目标，第一次构建时自动安装。
- Python 3.9 及以上（macOS 自带的就行），只用来打包。
- Iris v0.0.43 或更新版本。

## 第一次改名

| 文件 | 改什么 |
|---|---|
| `plugin.json` | `id`（推荐 `<你的用户名>.<名称>`，不能用 `iris.*`）、`name`、`description`、`author` |
| `Cargo.toml` | `name`、`description` |
| `LICENSE-MIT` | 版权行换成你的名字（或换成你想用的许可证） |
| `README.md` | 换成你的插件说明 |

`id` 还是 `yourname.*` 时，发版工作流会拒绝发布，防止忘改。

## 开发

```bash
cargo test            # SDK 自带 MockHost，单测不需要 Iris
python3 pack.py       # 构建并打包到 dist/<id>-v<version>.irisplugin 和 dist/SHA256SUMS，同时解包到 dist/dev/
```

在 Iris 的「设置 → 插件 → 发现 → 手动安装 → 本地安装包…」选 `dist/` 里的文件，审核权限后即可试用。

边改边试更快的办法（Iris v0.0.30 起）：在「设置 → 插件 → 发现」打开 **开发者模式**，点「开发目录…」选 `dist/dev/`。之后每次 `python3 pack.py`，到插件详情页点「热重载」即可，凭据和插件状态都会保留；新增权限时会重新审核。

插件做什么由 `src/lib.rs` 里的 `on_event` 决定：宿主发来事件，插件返回要执行的命令。能做的事和每个权限的含义见 [开发文档](https://iris-plugins.github.io/iris-website/plugins/overview/) 和 [`plugin.json` 参考](https://iris-plugins.github.io/iris-website/reference/manifest/)。

## 发版

1. 同时改 `plugin.json` 和 `Cargo.toml` 里的 `version`。
2. 打标签并推送：

   ```bash
   git tag v0.1.0 && git push origin v0.1.0
   ```

3. `release.yml` 会跑测试、校验标签与版本一致、打包，并在 GitHub Releases 上传 `.irisplugin` 和 `SHA256SUMS`。

之后别人在 Iris 的「手动安装 → GitHub 仓库…」输入 `你的用户名/仓库名` 就能安装，你每次发版他们会自动收到更新；新增权限时 Iris 会重新询问用户。

## 进入社区目录

仓库留在你自己的账号下，给 [iris-plugins/.github](https://github.com/iris-plugins/.github) 的 `registry.json` 提一个 PR 即可，详见 [贡献指南](https://github.com/iris-plugins/.github/blob/main/CONTRIBUTING.md)。

## 跟进 Iris 新版本

SDK 来自 crates.io（[`iris-plugin-sdk`](https://crates.io/crates/iris-plugin-sdk)），版本跟随插件接口版本，不跟随 Iris 版本。SDK 出新版时运行：

```bash
cargo update -p iris-plugin-sdk
```

模板用接口 `0.0.3`，做出来的插件能装在 Iris v0.0.43 及之后的版本上，包括接口是 `0.1.1` 的 v0.0.59，平时不用升级。用到新接口的功能时，再把 `Cargo.toml` 里的 SDK 版本和 `plugin.json` 的 `api_version` 改成同一个版本，更早的 Iris 会装不上：`0.1.0` 需要 v0.0.44，`0.1.1` 需要 v0.0.54。见 [插件开发概览](https://iris-plugins.github.io/iris-website/plugins/overview/#兼容性)。

想做自定义工作台（换掉整个窗口的布局），见 [工作台指南](https://iris-plugins.github.io/iris-website/plugins/workbench/)，不写 Rust 也能做。

遇到问题欢迎到 [讨论区](https://github.com/iris-plugins/.github/discussions) 提问。

---

## English

A starting point for an [Iris](https://github.com/Alpenl/iris) plugin. Click **Use this template** to create a repository in your own account; no Iris checkout needed.

1. **Rename**: `id`, `name`, `description` and `author` in `plugin.json` (use `<you>.<name>`, never `iris.*`); `name` and `description` in `Cargo.toml`; the copyright line in `LICENSE-MIT`. The release workflow refuses to publish while the id is still `yourname.*`.
2. **Develop**: `cargo test` (the SDK ships a `MockHost`, no Iris needed), then `python3 pack.py` to build `dist/<id>-v<version>.irisplugin` and `dist/SHA256SUMS`. Install it via *Settings → Plugins → Discover → Manual install → Local package…*. Requires rustup, Python 3.9+, Iris v0.0.43+.
3. **Release**: bump `version` in both `plugin.json` and `Cargo.toml`, then push a `v<version>` tag. The workflow tests, packs and uploads the release. Users install with `you/repo` under *Manual install → GitHub repository…* and get updates automatically.
4. **Community directory**: keep the repository where it is and open a PR against `registry.json` in [iris-plugins/.github](https://github.com/iris-plugins/.github).
5. **Hot reload** (Iris v0.0.30+): turn on *Developer Mode* under *Settings → Plugins → Discover*, pick `dist/dev/` with *Dev Folder…*, then after each `python3 pack.py` press *Hot Reload* on the plugin page.
6. **SDK updates**: the SDK comes from crates.io and follows the plugin interface version, not the Iris version; run `cargo update -p iris-plugin-sdk`. The template uses API `0.0.3`, so your plugin installs on Iris v0.0.43 and later, including v0.0.59 with API `0.1.1`; there is normally no need to upgrade. If you need a newer API, set the SDK version in `Cargo.toml` and `api_version` in `plugin.json` to the same version. Earlier Iris releases then can't install the plugin: `0.1.0` needs v0.0.44 and `0.1.1` needs v0.0.54. See [Compatibility](https://iris-plugins.github.io/iris-website/en/plugins/overview/#compatibility).
7. **Workbenches** (Iris v0.0.43+): a plugin can replace the whole window layout, with or without Rust. See the [workbench guide](https://iris-plugins.github.io/iris-website/en/plugins/workbench/).

Docs: [plugin overview](https://iris-plugins.github.io/iris-website/en/plugins/overview/) · [manifest reference](https://iris-plugins.github.io/iris-website/en/reference/manifest/) · questions in [Discussions](https://github.com/iris-plugins/.github/discussions).

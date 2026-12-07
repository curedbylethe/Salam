# Salam for Zed

Salam support includes English and Persian syntax highlighting, outline, bracket
matching, comments, indentation, and the compiler's built-in language server.
This extension is tested with Salam v0.7.5. Zed runs `salam lsp` using the
compiler and shell environment it finds in the worktree.

## Install from source

1. Install the [Salam compiler](https://github.com/SalamLang/Salam/releases) on
   the machine where the Zed worktree runs. Make sure `salam version` works from
   its shell. Restart Zed after updating PATH if the compiler is missing.
2. Install Rust with the `wasm32-wasip2` target. Zed uses Cargo to build the dev
   extension and its WASI SDK to build the grammar.
3. Once the official grammar pin is active in `extension.toml`, open Zed's
   Extensions view. Select **Install Dev Extension**, then select this directory.
4. Open a `.salam` file. Zed should select Salam and start the language server.

The official grammar pin is pending the first v0.7.5 snapshot from
[SalamLang/Salam#4792](https://github.com/SalamLang/Salam/pull/4792). To test
locally in the meantime, copy this directory and generate the parser from the
v0.7.5 canonical grammar with CLI 0.24.7. Commit the standalone grammar directory
to a local Git repository. The commit must include `grammar.js`,
`tree-sitter.json`, `keywords.json`, `src/parser.c`, `src/scanner.c`,
`src/keywords.h`, and the generated headers. In the copy, enable
`[grammars.salam]` and set `repository` to its absolute `file://` URL and
`rev` to the local commit SHA. Install that copy as the dev extension.

See [Salam LSP](../../docs/LSP.md) for server capabilities and configuration.
This adapter passes the documented default server invocation. It does not expose
compiler command-line flags or initialization options through Zed settings.

## Update and verify

Generate highlights from the repository root:

```sh
SALAM_STD="$PWD/std" salam run --backend=vm extensions/tools/gen_syntaxes.salam --timeout=300000
```

Generate and test the canonical parser with Tree-sitter CLI 0.24.7 available on
PATH. Check Zed queries against both the generated source and the pinned
standalone grammar snapshot. Use separate Tree-sitter caches if running with
different grammar revisions.

```sh
sh extensions/tree-sitter-salam/build.sh
python3 extensions/zed/tests/check-queries.py
python3 extensions/zed/tests/check-queries.py /path/to/standalone/grammar
cargo build --manifest-path extensions/zed/Cargo.toml --release --locked --target wasm32-wasip2
salam run tools/lsp/test_lsp.salam "$(command -v salam)"
```

Keep the immutable official artifact pin and query updates together. Check its
`PROVENANCE` and parser ABI before updating the extension manifest. Bracket and
outline queries live here. The shared Salam generator owns the highlights.

Imported from [curedbylethe/zed-salam at 363329f](https://github.com/curedbylethe/zed-salam/tree/363329f4b3d2672aa9e2e962ff605846dae52a5f).
See [LICENSE](LICENSE) for the original MIT attribution.

# mlua-sys

Low level (FFI) bindings to Lua 5.5/5.4/5.3/5.2/5.1 (including [LuaJIT]) and [Luau].

Intended to be consumed by the [mlua] crate.

[LuaJIT]: https://github.com/LuaJIT/LuaJIT
[Luau]: https://github.com/luau-lang/luau
[mlua]: https://crates.io/crates/mlua

## rustudio patch: `lua_Integer` is `i64` on 32-bit targets (2026-12)

`src/luau/lua.rs`: `lua_Integer` (mlua's `Integer`, the payload of
`Value::Integer`) is `i64` on every target. Upstream defines it as `i32` when
`target_pointer_width = "32"`, which makes the engine (written against `i64`)
fail to compile for Android armeabi-v7a (`expected i32, found i64`). Luau's
numbers are doubles; `lua_pushinteger` and `lua_tointegerx` (`compat.rs`)
convert through `f64`, so the wider type changes no script-visible value.
64-bit targets are unchanged.

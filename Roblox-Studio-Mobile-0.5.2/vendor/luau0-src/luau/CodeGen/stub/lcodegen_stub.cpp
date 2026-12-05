// rustudio: stands in for Luau's CodeGen library on 32-bit targets (Android
// armeabi-v7a and x86), where Luau has no native back end (CodeGen supports
// x86_64 and arm64 only). Every function has the signature of luacodegen.h
// and lcodegen.cpp; luau_codegen_supported() answers 0, which is how mlua
// (vendor/mlua, state.rs / raw.rs) decides never to create a code generator,
// so scripts marked --!native or @native run in the interpreter. Nothing
// else in the Luau build calls into CodeGen.
#include "luacodegen.h"

int luau_codegen_supported()
{
    return 0;
}

void luau_codegen_create(lua_State* L)
{
    (void)L;
}

void luau_codegen_compile(lua_State* L, int idx)
{
    (void)L;
    (void)idx;
}

void luau_codegen_compile_native(lua_State* L, int idx)
{
    (void)L;
    (void)idx;
}

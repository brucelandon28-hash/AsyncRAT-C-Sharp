#!/usr/bin/env python3
import os
import re
import sys
import json
from collections import defaultdict

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CS_ROOT = os.path.join(ROOT, "AsyncRAT-C#")
OUT_DIR = os.path.join(ROOT, "docs", "api")

# Regex patterns
NAMESPACE_RE = re.compile(r"^\s*namespace\s+([A-Za-z0-9_.]+)\s*(?:\{|;)?\s*$")
TYPE_RE = re.compile(r"^\s*(public)\s+(?:(?:sealed|static|abstract|partial|readonly|new)\s+)*\s*(class|struct|interface|enum|record)\s+([A-Za-z_][A-Za-z0-9_`]*(?:\s*<[^>]+>)?)")
# Method and constructor patterns
# Methods with explicit return type
METHOD_RE = re.compile(r"^\s*public\s+(?:static\s+)?(?:virtual\s+|override\s+|async\s+|unsafe\s+|sealed\s+|new\s+|extern\s+)*([A-Za-z0-9_<>,\[\].]+)\s+([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*(\{|;)?\s*$")
# Constructors (no return type before name)
CTOR_RE = re.compile(r"^\s*public\s+(?:unsafe\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*\(([^)]*)\)\s*(\{|;)?\s*$")
# Properties and fields
PROP_RE = re.compile(r"^\s*public\s+(?:static\s+)?(?:(?!class|struct|interface|enum|record)[^=;{}()]+)\b([A-Za-z_][A-Za-z0-9_]*)\s*\{[^}]*\}\s*$")
FIELD_RE = re.compile(r"^\s*public\s+(?:const\s+)?(?:static\s+)?(?:(?!class|struct|interface|enum|record)[^=;{}()]+)\b([A-Za-z_][A-Za-z0-9_]*)\s*(?:=\s*[^;]+)?;\s*$")
ENUM_MEMBER_RE = re.compile(r"^\s*([A-Za-z_][A-Za-z0-9_]*)\s*(?:=\s*[^,}]+)?\s*(?:,|})")
DOC_COMMENT_RE = re.compile(r"^\s*///\s?(.*)$")
SUMMARY_OPEN_RE = re.compile(r"<\s*summary\s*>")
SUMMARY_CLOSE_RE = re.compile(r"<\s*/\s*summary\s*>")
STATIC_RE = re.compile(r"\bstatic\b")

class Member:
    def __init__(self, kind, name, signature, is_static=False, doc=None, params=None):
        self.kind = kind  # method, property, field, enum_member, constructor
        self.name = name
        self.signature = signature
        self.is_static = is_static
        self.doc = doc or ""
        self.params = params or ""

class TypeInfo:
    def __init__(self, namespace, name, kind, file_path):
        self.namespace = namespace
        self.name = name
        self.kind = kind  # class, struct, interface, enum, record
        self.file_paths = {file_path}
        self.doc = ""
        self.members = []  # list[Member]

    def add_file(self, path):
        self.file_paths.add(path)


def ensure_dir(path):
    os.makedirs(path, exist_ok=True)


def parse_cs_files(cs_root):
    namespaces = defaultdict(dict)  # {namespace: {type_name: TypeInfo}}

    for dirpath, dirnames, filenames in os.walk(cs_root):
        # Skip bin/obj if any
        if any(part.lower() in ("bin", "obj") for part in dirpath.split(os.sep)):
            continue
        for fn in filenames:
            if not fn.endswith('.cs'):
                continue
            file_path = os.path.join(dirpath, fn)
            try:
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    lines = f.readlines()
            except Exception:
                continue

            current_namespace = None
            type_stack = []  # stack of TypeInfo
            brace_depth = 0
            pending_doc = []  # list of doc comment lines
            decl_buffer = ""
            collecting_decl = False

            def flush_pending_doc():
                nonlocal pending_doc
                if not pending_doc:
                    return ""
                # Extract <summary> if present
                content = "\n".join(pending_doc)
                pending_doc = []
                # remove XML tags but keep summary content
                summary = []
                in_summary = False
                for line in content.splitlines():
                    if SUMMARY_OPEN_RE.search(line):
                        in_summary = True
                        # text after <summary>
                        after = SUMMARY_OPEN_RE.split(line, maxsplit=1)[-1]
                        if after:
                            summary.append(after)
                        continue
                    if SUMMARY_CLOSE_RE.search(line):
                        before = SUMMARY_CLOSE_RE.split(line, maxsplit=1)[0]
                        if before:
                            summary.append(before)
                        in_summary = False
                        continue
                    if in_summary:
                        summary.append(line)
                text = "\n".join(summary).strip()
                if not text:
                    # fall back to raw doc comment text
                    text = re.sub(r"<[^>]+>", "", content)
                return re.sub(r"\s+", " ", text).strip()

            for raw_line in lines:
                line = raw_line.rstrip("\n")

                # Track doc comments
                m_doc = DOC_COMMENT_RE.match(line)
                if m_doc:
                    pending_doc.append(m_doc.group(1))
                    continue

                # Update namespace (file-scoped or block)
                m_ns = NAMESPACE_RE.match(line)
                if m_ns:
                    current_namespace = m_ns.group(1)
                    # If it's a block namespace, a '{' increases depth automatically below
                    # If it's file-scoped (;) there is no brace change

                # Buffer multi-line public declarations (methods/properties/fields)
                if collecting_decl:
                    decl_buffer += " " + line.strip()
                    if '{' in line or ';' in line or ')' in line:
                        collecting_decl = False
                        line_to_process = decl_buffer
                        decl_buffer = ""
                    else:
                        continue
                else:
                    if line.strip().startswith('public') and not TYPE_RE.match(line):
                        # might be a multi-line member; start buffering
                        if not (line.strip().endswith('{') or line.strip().endswith(';') or line.strip().endswith(')')):
                            collecting_decl = True
                            decl_buffer = line.strip()
                            continue
                        else:
                            line_to_process = line
                    else:
                        line_to_process = line

                # Type declaration
                m_type = TYPE_RE.match(line_to_process)
                if m_type:
                    kind = m_type.group(2)
                    type_name = m_type.group(3).strip()
                    # strip generic constraints in name display
                    type_name_display = re.sub(r"\s*<.*>", "", type_name)
                    ns = current_namespace or "<global>"
                    type_map = namespaces[ns]
                    if type_name_display not in type_map:
                        type_info = TypeInfo(ns, type_name_display, kind, file_path)
                        type_map[type_name_display] = type_info
                    else:
                        type_info = type_map[type_name_display]
                        type_info.add_file(file_path)
                    doc = flush_pending_doc()
                    if doc:
                        # Only set type doc if not already set
                        if not type_info.doc:
                            type_info.doc = doc
                    type_stack.append((type_info, brace_depth))

                # Member declarations within the current type
                current_type = type_stack[-1][0] if type_stack else None
                if current_type:
                    handled = False
                    # Constructors first
                    mc = CTOR_RE.match(line_to_process)
                    if mc and mc.group(1) == current_type.name:
                        ctor_name = mc.group(1)
                        params = mc.group(2).strip()
                        signature = line_to_process.strip()
                        is_static = bool(STATIC_RE.search(signature))
                        doc = flush_pending_doc()
                        current_type.members.append(Member('constructor', ctor_name, signature, is_static, doc, params))
                        handled = True

                    # Methods with return type
                    if not handled:
                        mm = METHOD_RE.match(line_to_process)
                        if mm:
                            method_name = mm.group(2)
                            params = mm.group(3).strip()
                            signature = line_to_process.strip()
                            is_static = bool(STATIC_RE.search(signature))
                            doc = flush_pending_doc()
                            current_type.members.append(Member('method', method_name, signature, is_static, doc, params))
                            handled = True

                    # Properties
                    if not handled:
                        mp = PROP_RE.match(line_to_process)
                        if mp:
                            prop_name = mp.group(1)
                            signature = line_to_process.strip()
                            is_static = bool(STATIC_RE.search(signature))
                            doc = flush_pending_doc()
                            current_type.members.append(Member('property', prop_name, signature, is_static, doc))
                            handled = True

                    # Fields
                    if not handled:
                        mf = FIELD_RE.match(line_to_process)
                        if mf:
                            field_name = mf.group(1)
                            signature = line_to_process.strip()
                            is_static = bool(STATIC_RE.search(signature))
                            doc = flush_pending_doc()
                            current_type.members.append(Member('field', field_name, signature, is_static, doc))
                            handled = True

                    # Enum members
                    if not handled and current_type.kind == 'enum':
                        me = ENUM_MEMBER_RE.match(line_to_process)
                        if me:
                            enum_name = me.group(1)
                            current_type.members.append(Member('enum_member', enum_name, enum_name))
                            handled = True

                # Track braces to know when to pop types
                # Count braces in the original raw line to be accurate
                open_braces = raw_line.count('{')
                close_braces = raw_line.count('}')
                prev_depth = brace_depth
                brace_depth += open_braces - close_braces
                # Pop types that have closed
                while type_stack and brace_depth <= type_stack[-1][1]:
                    type_stack.pop()

    return namespaces


def write_markdown(namespaces):
    ensure_dir(OUT_DIR)

    # Build index content
    index_lines = [
        "# AsyncRAT C# API 文档",
        "",
        "本目录为自动生成的公共 API 文档，包含命名空间、类型、方法、属性与字段。",
        "文档依据 C# 源码中的 `public` 声明与 `/// <summary>` 注释提取。",
        "",
        "> 说明：示例代码仅供参考，实际调用需结合上下文与实际类型。",
        "",
        "## 命名空间与类型",
    ]

    for ns in sorted(namespaces.keys()):
        safe_ns_dir = os.path.join(OUT_DIR, ns.replace('.', os.sep))
        ensure_dir(safe_ns_dir)
        index_lines.append(f"- `{ns}`")
        type_map = namespaces[ns]
        for type_name in sorted(type_map.keys()):
            type_info = type_map[type_name]
            type_md_path = os.path.join(safe_ns_dir, f"{type_info.name}.md")
            rel_md_path = os.path.relpath(type_md_path, OUT_DIR)
            index_lines.append(f"  - [{type_info.name}]({rel_md_path}) ({type_info.kind})")
            # Write type markdown
            lines = []
            lines.append(f"# {type_info.name} ({type_info.kind})")
            lines.append("")
            lines.append(f"**命名空间**: `{type_info.namespace}`")
            lines.append("")
            if type_info.file_paths:
                rel_files = [os.path.relpath(p, ROOT) for p in sorted(type_info.file_paths)]
                lines.append("**定义位置**:")
                for p in rel_files:
                    lines.append(f"- `{p}`")
                lines.append("")
            if type_info.doc:
                lines.append("## 简介")
                lines.append(type_info.doc)
                lines.append("")

            # Group members
            methods = [m for m in type_info.members if m.kind == 'method']
            ctors = [m for m in type_info.members if m.kind == 'constructor']
            props = [m for m in type_info.members if m.kind == 'property']
            fields = [m for m in type_info.members if m.kind == 'field']
            enums = [m for m in type_info.members if m.kind == 'enum_member']

            def add_member_section(title, members):
                if not members:
                    return
                lines.append(f"## {title}")
                lines.append("")
                for m in members:
                    sig = m.signature or m.name
                    lines.append(f"### {m.name}")
                    lines.append("")
                    lines.append("```csharp")
                    lines.append(sig)
                    lines.append("```")
                    if m.doc:
                        lines.append("")
                        lines.append(m.doc)
                    # Usage example (best-effort)
                    if type_info.kind != 'enum' and m.kind in ('method', 'constructor', 'property', 'field'):
                        lines.append("")
                        lines.append("**示例**:")
                        lines.append("")
                        lines.append("```csharp")
                        if m.kind == 'constructor':
                            lines.append(f"var obj = new {type_info.name}({example_args(m.params)});")
                        elif m.kind == 'method':
                            if m.is_static:
                                lines.append(f"var result = {type_info.name}.{m.name}({example_args(m.params)});")
                            else:
                                lines.append(f"var obj = new {type_info.name}();")
                                lines.append(f"var result = obj.{m.name}({example_args(m.params)});")
                        elif m.kind == 'property':
                            if m.is_static:
                                lines.append(f"var value = {type_info.name}.{m.name};")
                            else:
                                lines.append(f"var obj = new {type_info.name}();")
                                lines.append(f"var value = obj.{m.name};")
                        elif m.kind == 'field':
                            if m.is_static:
                                lines.append(f"var value = {type_info.name}.{m.name};")
                            else:
                                lines.append(f"var obj = new {type_info.name}();")
                                lines.append(f"var value = obj.{m.name};")
                        lines.append("```")
                        lines.append("")

            def example_args(param_str):
                if not param_str:
                    return ""
                # Very rough examples based on parameter list
                # Split by comma outside angle brackets
                parts = []
                depth = 0
                current = []
                for ch in param_str:
                    if ch == '<':
                        depth += 1
                    elif ch == '>':
                        depth = max(0, depth - 1)
                    if ch == ',' and depth == 0:
                        parts.append(''.join(current))
                        current = []
                    else:
                        current.append(ch)
                if current:
                    parts.append(''.join(current))
                examples = []
                for p in parts:
                    p = p.strip()
                    if not p:
                        continue
                    # p like: "int count" or "string name" or "IList<string> names" or "out int x" or "ref Foo bar = default" etc
                    tokens = p.split()
                    if not tokens:
                        examples.append("default")
                        continue
                    # Remove modifiers
                    tokens = [t for t in tokens if t not in ("out", "ref", "in", "params", "this")] 
                    if len(tokens) >= 2:
                        param_type = tokens[-2]
                    else:
                        # Fallback: assume last is type
                        param_type = tokens[-1]
                    t = param_type.lower()
                    if t in ("int", "int32", "long", "int64", "short", "byte"): examples.append("0")
                    elif t in ("double", "float", "decimal"): examples.append("0")
                    elif t in ("bool", "boolean"): examples.append("false")
                    elif t in ("string", "char"): examples.append('""')
                    elif t.endswith("[]"): examples.append("new [] { }")
                    elif t.startswith("ilist") or t.endswith("list>") or t.endswith("collection>"):
                        examples.append("new List<object>()")
                    else:
                        examples.append("default")
                return ", ".join(examples)

            add_member_section("构造函数", ctors)
            add_member_section("方法", methods)
            add_member_section("属性", props)
            add_member_section("字段", fields)
            if type_info.kind == 'enum' and enums:
                lines.append("## 枚举成员")
                for e in enums:
                    lines.append(f"- `{e.name}`")
                lines.append("")

            with open(type_md_path, 'w', encoding='utf-8') as outf:
                outf.write("\n".join(lines))

    # Write README index
    readme_path = os.path.join(OUT_DIR, "README.md")
    # Append usage instructions
    index_lines += [
        "",
        "## 如何重新生成本文档",
        "",
        "```bash",
        "python3 scripts/gen_cs_api_docs.py",
        "```",
        "",
        "生成后打开 `docs/api/README.md` 浏览命名空间与类型索引，进入各类型页面查看方法/属性/字段与示例。",
    ]
    with open(readme_path, 'w', encoding='utf-8') as outf:
        outf.write("\n".join(index_lines))


def main():
    if not os.path.isdir(CS_ROOT):
        print(f"C# 源码目录不存在: {CS_ROOT}", file=sys.stderr)
        sys.exit(1)
    namespaces = parse_cs_files(CS_ROOT)
    write_markdown(namespaces)
    # Print stats
    num_namespaces = len(namespaces)
    num_types = sum(len(t) for t in namespaces.values())
    print(json.dumps({
        "namespaces": num_namespaces,
        "types": num_types,
        "out": OUT_DIR
    }, ensure_ascii=False))

if __name__ == "__main__":
    main()

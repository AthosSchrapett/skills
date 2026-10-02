#!/usr/bin/env python3
"""Inspect and scaffold an AI Project Workspace; stdlib only, no code execution."""

import argparse
import hashlib
import json
import os
from pathlib import Path, PurePosixPath
import re
import sys
import tempfile
from urllib.parse import quote, unquote, urlsplit

VERSION = "1.0.0"
TEMPLATES = Path(__file__).resolve().parent.parent / "assets" / "templates"
EXCLUDED = {".git", "node_modules", "bin", "obj", "dist", ".angular", ".venv", "venv", "__pycache__", ".obsidian", ".cache"}
MODULES = {
    "product": ("Product", "Produto", "Descreva usuários, problema, objetivos, limites e critérios de sucesso. Diferencie hipóteses de decisões."),
    "features": ("Features", "Features", "Use o modelo de feature para capacidades relevantes. Separe descrição durável, plano de mudança e status no tracker."),
    "architecture": ("Architecture", "Arquitetura", ""),
    "domain": ("Domain", "Domínio", "Registre vocabulário, regras e invariantes reais com identificadores únicos e referências. Não invente um domínio para preencher estrutura."),
    "operations": ("Operations", "Operações", "Registre comandos, ambientes, implantação e recuperação existentes. Identifique operações propostas e configuração pendente; não invente infraestrutura."),
    "plans": ("Plans", "Planos", "Use o modelo de plano em mudanças que precisem de coordenação. Ligue ao tracker, decisões e handoff; não espelhe o backlog inteiro."),
    "reference": ("Reference", "Referências", "Inclua apenas referências úteis, com origem e contexto. Fonte externa não equivale a decisão do projeto."),
}
MANIFEST_NAME = ".ai-workspace.json"
BEGIN = "<!-- ai-project-workspace:begin -->"
END = "<!-- ai-project-workspace:end -->"
IGNORE_BEGIN = "# ai-project-workspace:begin"
IGNORE_END = "# ai-project-workspace:end"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def json_bytes(value):
    return (json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True) + "\n").encode("utf-8")


def read_json(path):
    if path.stat().st_size > 1_000_000:
        raise ValueError("JSON maior que o limite de 1 MB")
    return json.loads(path.read_text(encoding="utf-8-sig"))


def safe_relative(value):
    if not isinstance(value, str) or not value.strip():
        raise ValueError("Caminho relativo vazio ou inválido")
    value = value.replace("\\", "/")
    path = PurePosixPath(value)
    if path.is_absolute() or any(part in {".", ".."} for part in value.split("/")):
        raise ValueError("Caminho deve ser relativo, sem . ou ..")
    if re.search(r'[:*?<>|#\[\]\x00-\x1f]', value) or any(part.endswith((" ", ".")) for part in path.parts):
        raise ValueError("Caminho contém caracteres não portáveis")
    return path.as_posix()


def target(root, relative):
    relative = safe_relative(relative)
    current = root
    parts = PurePosixPath(relative).parts
    for index, part in enumerate(parts):
        current = current / part
        if current.exists() or current.is_symlink():
            info = current.lstat()
            if current.is_symlink() or getattr(info, "st_file_attributes", 0) & 0x400:
                raise ValueError("Destino atravessa symlink/junction: " + relative)
            if index < len(parts) - 1 and not current.is_dir():
                raise ValueError("Destino atravessa arquivo: " + relative)
    if not current.resolve().is_relative_to(root):
        raise ValueError("Destino fora do workspace: " + relative)
    return current


def config_from(path):
    raw = read_json(path)
    allowed = {"project_name", "purpose", "docs_root", "modules", "obsidian", "extend_agents", "tracker"}
    if not isinstance(raw, dict) or set(raw) - allowed:
        raise ValueError("Configuração deve ser objeto com campos conhecidos")
    name = raw.get("project_name")
    if not isinstance(name, str) or not name.strip() or "\n" in name or "\r" in name:
        raise ValueError("project_name deve ser texto não vazio em uma linha")
    docs = safe_relative(raw.get("docs_root"))
    first_folder = PurePosixPath(docs).parts[0].lower()
    if first_folder.startswith(".") or first_folder in {"src", "app", "lib", "test", "tests", "tools", "scripts", "node_modules", "bin", "obj", "dist"}:
        raise ValueError("docs_root deve ser uma pasta documental visível")
    modules = raw.get("modules", [])
    if not isinstance(modules, list) or any(not isinstance(x, str) or x not in MODULES for x in modules):
        raise ValueError("modules contém opção inválida")
    purpose = raw.get("purpose", "A definir com requisitos e usuários.")
    if not isinstance(purpose, str) or not purpose.strip() or BEGIN in purpose or END in purpose:
        raise ValueError("purpose deve ser texto não vazio sem marcadores do gerador")
    for flag in ("obsidian", "extend_agents"):
        if flag in raw and not isinstance(raw[flag], bool):
            raise ValueError(flag + " deve ser booleano")
    tracker = raw.get("tracker", {})
    tracker_keys = {"provider", "status", "team", "project", "url", "labels", "issue_conventions"}
    if not isinstance(tracker, dict) or set(tracker) - tracker_keys:
        raise ValueError("tracker contém campos desconhecidos")
    provider = tracker.get("provider", "none")
    if provider not in {"none", "linear", "other"}:
        raise ValueError("tracker.provider deve ser none, linear ou other")
    for key in tracker_keys - {"labels"}:
        if key in tracker and not isinstance(tracker[key], str):
            raise ValueError("tracker." + key + " deve ser texto")
    labels = tracker.get("labels", [])
    if not isinstance(labels, list) or any(not isinstance(x, str) for x in labels):
        raise ValueError("tracker.labels deve ser lista de textos")
    url = tracker.get("url", "")
    if url and (urlsplit(url).scheme not in {"https", "http"} or not urlsplit(url).netloc or urlsplit(url).username):
        raise ValueError("tracker.url deve ser URL HTTP(S) sem credenciais")
    tracker = {"provider": provider, "status": tracker.get("status", "não escolhido" if provider == "none" else "conexão a verificar"),
               "team": tracker.get("team", ""), "project": tracker.get("project", ""), "url": url,
               "labels": labels, "issue_conventions": tracker.get("issue_conventions", "")}
    return {"project_name": name.strip(), "purpose": purpose.strip(), "docs_root": docs,
            "modules": sorted(set(modules)), "obsidian": raw.get("obsidian", False),
            "extend_agents": raw.get("extend_agents", False), "tracker": tracker}


def inventory(root):
    artifacts, manifests, docs_candidates, seen = [], [], set(), 0
    manifest_names = {"package.json", "pyproject.toml", "Cargo.toml", "go.mod", "pom.xml", "Gemfile", "composer.json", "global.json"}
    for base, dirs, files in os.walk(root, followlinks=False):
        folder = Path(base)
        if ".obsidian" in dirs:
            docs_candidates.add(folder.relative_to(root).as_posix())
        dirs[:] = sorted(d for d in dirs if d not in EXCLUDED and not (folder / d).is_symlink()
                         and not (getattr((folder / d).lstat(), "st_file_attributes", 0) & 0x400))
        for name in sorted(files):
            seen += 1
            relative = (folder / name).relative_to(root).as_posix()
            lower = name.lower()
            if name in manifest_names or name.endswith((".csproj", ".sln", ".slnx")):
                manifests.append(relative)
            if lower.endswith(".md") or name in {"config.toml", ".mcp.json", "openai.yaml", MANIFEST_NAME} or relative.startswith((".github/workflows/", ".codex/agents/", ".claude/agents/")):
                if len(artifacts) < 500:
                    artifacts.append(relative)
            if lower in {"home.md", "map.md"}:
                docs_candidates.add(folder.relative_to(root).as_posix())
        if seen >= 20000:
            break
    for name in ("docs", "documentation"):
        if (root / name).is_dir():
            docs_candidates.add(name)
    return {"root": str(root), "stage_hint": "existing" if manifests else "new-or-undetermined",
            "manifests": manifests, "documentation_candidates": sorted(docs_candidates), "artifacts": artifacts,
            "limited": seen >= 20000 or len(artifacts) >= 500,
            "note": "Inventário heurístico por nomes; não escolhe raiz documental, stack ou arquitetura e não verifica integrações."}


def render(name, values):
    text = (TEMPLATES / name).read_text(encoding="utf-8")
    def replace(match):
        key = match.group(1)
        if key not in values:
            raise ValueError("Campo de template desconhecido: " + key)
        return values[key]
    return re.sub(r"@@([A-Z_]+)@@", replace, text)


def tracker_text(tracker):
    if tracker["provider"] == "none":
        return "Tracker ainda não escolhido. Mantenha somente o trabalho local atual em AI/Context.md até definir a ferramenta. Nenhuma integração foi criada pelo scaffold."
    lines = ["- Ferramenta: " + tracker["provider"], "- Estado da conexão: " + tracker["status"]]
    for key, label in (("team", "Team"), ("project", "Project"), ("url", "Referência"), ("issue_conventions", "Convenções de issues")):
        lines.append("- " + label + ": " + (tracker[key] or "A definir/verificar"))
    lines += ["- Labels: " + (", ".join(tracker["labels"]) or "Consultar opções reais"),
              "\nO scaffold registra a escolha; não autentica nem cria recursos externos. Confirme disponibilidade e estados pelo conector autorizado."]
    return "\n".join(lines)


def specifications(config):
    docs = config["docs_root"]
    values = {"PROJECT_NAME": config["project_name"], "PURPOSE": config["purpose"], "DOCS_ROOT": quote(docs, safe="/"),
              "TRACKER": tracker_text(config["tracker"]), "MODULE_LINKS": "", "MODULE_ROWS": ""}
    for name in config["modules"]:
        folder, label, _ = MODULES[name]
        values["MODULE_LINKS"] += f"- [{label}]({folder}/Index.md).\n"
        values["MODULE_ROWS"] += f"| {label} | [{label}]({folder}/Index.md) |\n"
    mapping = {"Home.md": "home.md.tmpl", "MAP.md": "map.md.tmpl", "Project.md": "project.md.tmpl",
               "Working-Agreement.md": "agreement.md.tmpl", "AI/Context.md": "context.md.tmpl", "Decisions/Index.md": "decisions.md.tmpl",
               "Templates/Decision.md": "decision-template.md.tmpl", "Templates/Feature.md": "feature-template.md.tmpl",
               "Templates/Plan.md": "plan-template.md.tmpl", "Templates/Execution.md": "execution-template.md.tmpl"}
    specs = {docs + "/" + path: {"mode": "file", "data": render(template, values).encode("utf-8")}
             for path, template in mapping.items()}
    for name in config["modules"]:
        folder, label, body = MODULES[name]
        text = render("architecture.md.tmpl", values) if name == "architecture" else f"# {label}\n\n{body}\n\n## Referências\n\n[Home](../Home.md), [Decisões](../Decisions/Index.md), [Modelos](../Home.md#conhecimento).\n"
        specs[docs + "/" + folder + "/Index.md"] = {"mode": "file", "data": text.encode("utf-8")}
    specs["AGENTS.md"] = {"mode": "agents", "data": render("agents.md.tmpl", values).encode("utf-8"),
                          "block": (BEGIN + "\n" + render("agents-block.md.tmpl", values).rstrip() + "\n" + END).encode("utf-8")}
    if config["obsidian"]:
        specs[docs + "/.obsidian/app.json"] = {"mode": "file", "data": json_bytes({"alwaysUpdateLinks": True, "useMarkdownLinks": True})}
        prefix = "/" + docs.replace(" ", "\\ ") + "/.obsidian/"
        block = "\n".join([IGNORE_BEGIN, prefix + "workspace*.json", prefix + "cache/", IGNORE_END])
        specs[".gitignore"] = {"mode": "block", "data": block.encode("utf-8")}
    return specs


def markers(mode):
    return (IGNORE_BEGIN, IGNORE_END) if mode == "block" else (BEGIN, END)


def extract_block(data, mode):
    text = data.decode("utf-8-sig")
    start, end = markers(mode)
    if text.count(start) != 1 or text.count(end) != 1 or text.index(end) < text.index(start):
        raise ValueError("Bloco ausente, duplicado ou malformado")
    first, last = text.index(start), text.index(end) + len(end)
    return text[first:last].encode("utf-8"), first, last, text


def plan(root, config):
    # A root change is a migration; do not create a parallel workspace silently.
    manifest_rel = config["docs_root"] + "/" + MANIFEST_NAME
    for base, dirs, names in os.walk(root, followlinks=False):
        parent = Path(base)
        dirs[:] = [d for d in dirs if d not in EXCLUDED and not (parent / d).is_symlink()
                   and not (getattr((parent / d).lstat(), "st_file_attributes", 0) & 0x400)]
        if MANIFEST_NAME in names and (parent / MANIFEST_NAME).relative_to(root).as_posix() != manifest_rel:
            raise ValueError("Outra raiz gerenciada já existe; migração exige conciliação explícita")
    manifest_path = target(root, manifest_rel)
    old = read_json(manifest_path) if manifest_path.exists() else {"files": {}}
    if old.get("schema_version", 1) != 1 or not isinstance(old.get("files"), dict):
        raise ValueError("Manifesto incompatível; preservar e revisar")
    files = dict(old["files"])
    for path, entry in files.items():
        target(root, path)
        if not isinstance(entry, dict) or entry.get("mode") not in {"file", "agents-block", "block"} or not re.fullmatch(r"[0-9a-f]{64}", entry.get("hash", "")):
            raise ValueError("Entrada de manifesto inválida: " + path)
    operations = []
    for relative, spec in specifications(config).items():
        path = target(root, relative)
        if path.exists() and not path.is_file():
            operations.append({"path": relative, "action": "conflict", "reason": "Destino existente não é arquivo"})
            continue
        current = path.read_bytes() if path.exists() else None
        owned = files.get(relative)
        mode, data = spec["mode"], spec["data"]
        if mode == "agents":
            if owned and owned["mode"] == "agents-block":
                mode, data = "agents-block", spec["block"]
            elif not owned and current is not None:
                if not config["extend_agents"]:
                    operations.append({"path": relative, "action": "preserve", "reason": "AGENTS humano; adaptar navegação pelo agente"})
                    continue
                mode, data = "agents-block", spec["block"]
            else:
                mode = "file"
        baseline = digest(current) if current is not None else None
        expected = digest(data)
        final_data, action, reason = data, "skip", "Sem mudança"
        if current is None:
            action, reason = ("conflict", "Arquivo gerado foi removido") if owned else ("create", "Novo arquivo")
            if mode in {"block", "agents-block"}:
                final_data = data + b"\n"
        elif mode in {"block", "agents-block"}:
            try:
                block, first, last, text = extract_block(current, mode)
            except (ValueError, UnicodeError):
                start, end = markers(mode)
                if owned or start.encode() in current or end.encode() in current:
                    action, reason = "conflict", "Bloco removido/malformado ou manifesto divergente"
                else:
                    action, reason = "update-managed", "Acrescentar bloco; preservar conteúdo existente"
                    final_data = current + (b"\n" if current.endswith(b"\n") else b"\n\n") + data + b"\n"
            else:
                if not owned:
                    action, reason = "preserve", "Bloco existente sem propriedade registrada"
                elif digest(block) != owned["hash"]:
                    action, reason = ("preserve", "Bloco personalizado pelo humano") if expected == owned["hash"] else ("conflict", "Bloco personalizado e nova proposta")
                elif digest(block) != expected:
                    action, reason = "update-managed", "Atualizar bloco gerado intacto"
                    # Preserve UTF-8 BOM and bytes outside the block.
                    start_bytes = markers(mode)[0].encode()
                    end_bytes = markers(mode)[1].encode()
                    offset = current.index(start_bytes)
                    tail = current.index(end_bytes) + len(end_bytes)
                    final_data = current[:offset] + data + current[tail:]
        elif not owned:
            action, reason = "preserve", "Arquivo humano/desconhecido"
        elif baseline != owned["hash"]:
            action, reason = ("preserve", "Arquivo personalizado pelo humano") if expected == owned["hash"] else ("conflict", "Arquivo personalizado e nova proposta")
        elif baseline != expected:
            action, reason = "update-managed", "Atualizar arquivo gerado intacto"
        entry = {"path": relative, "action": action, "reason": reason, "before_sha256": baseline, "proposed_sha256": expected}
        if action in {"create", "update-managed"}:
            entry["_data"] = final_data
            files[relative] = {"mode": mode, "hash": expected}
        operations.append(entry)
    new_manifest = {"schema_version": 1, "generator_version": VERSION, "settings": config, "files": files}
    manifest_data = json_bytes(new_manifest)
    current_manifest = manifest_path.read_bytes() if manifest_path.exists() else None
    operations.append({"path": manifest_rel, "action": "skip" if current_manifest == manifest_data else ("update-managed" if current_manifest is not None else "create"),
                       "reason": "Manifesto de propriedade", "before_sha256": digest(current_manifest) if current_manifest is not None else None,
                       "proposed_sha256": digest(manifest_data), "_data": manifest_data})
    return operations


def public(operations):
    return [{key: value for key, value in op.items() if not key.startswith("_")} for op in operations]


def verify_baseline(root, op):
    path = target(root, op["path"])
    if path.exists() and not path.is_file():
        raise ValueError("Destino mudou de tipo depois do plano: " + op["path"])
    actual = digest(path.read_bytes()) if path.exists() else None
    if actual != op.get("before_sha256"):
        raise ValueError("Arquivo mudou depois do plano: " + op["path"])
    return path


def atomic_write(root, op):
    path = verify_baseline(root, op)
    path.parent.mkdir(parents=True, exist_ok=True)
    target(root, op["path"])
    fd, temporary = tempfile.mkstemp(prefix=".ai-workspace-", dir=path.parent)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(op["_data"])
            stream.flush()
            os.fsync(stream.fileno())
        verify_baseline(root, op)
        os.replace(temporary, path)
    finally:
        if os.path.exists(temporary):
            os.unlink(temporary)


def check(root, config):
    manifest_path = target(root, config["docs_root"] + "/" + MANIFEST_NAME)
    if not manifest_path.exists():
        return {"issues": ["Manifesto ausente"], "customized": [], "note": "Sem verificação de semântica ou integrações."}
    manifest = read_json(manifest_path)
    issues, customized, documents = [], [], []
    if manifest.get("schema_version") != 1:
        issues.append("Versão de manifesto incompatível")
    if manifest.get("settings") != config:
        issues.append("Configuração difere da aplicação registrada")
    for relative, entry in manifest.get("files", {}).items():
        path = target(root, relative)
        if not path.is_file():
            issues.append("Arquivo gerado ausente: " + relative)
            continue
        data = path.read_bytes()
        try:
            part = extract_block(data, entry["mode"])[0] if entry["mode"] != "file" else data
        except (ValueError, UnicodeError):
            issues.append("Bloco inválido: " + relative)
            continue
        if digest(part) != entry["hash"]:
            customized.append(relative)
        if relative.endswith(".md"):
            documents.append((path, data))
    # This checks local Markdown links in owned files, not arbitrary Obsidian syntax.
    for path, data in documents:
        try:
            text = data.decode("utf-8-sig")
        except UnicodeError:
            issues.append("Markdown não UTF-8: " + str(path.relative_to(root)))
            continue
        text = re.sub(r"```.*?```", "", text, flags=re.S)
        for href in re.findall(r"\]\(([^)]+)\)", text):
            href = href.strip().strip("<>")
            if not href or href.startswith("#") or urlsplit(href).scheme:
                continue
            link = unquote(href.split("#", 1)[0])
            resolved = (path.parent / link).resolve()
            if not resolved.is_relative_to(root) or not resolved.exists():
                issues.append(f"Link local quebrado: {path.relative_to(root).as_posix()} -> {href}")
    return {"issues": issues, "customized": customized, "note": "Personalizações são preservadas. Checagem de links Markdown locais em arquivos registrados; não valida âncoras, wikilinks, fatos, decisões, código ou serviços externos."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("inspect", "plan", "apply", "check"))
    parser.add_argument("--root", required=True, type=Path)
    parser.add_argument("--config", type=Path)
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.is_dir():
        raise ValueError("--root deve existir e ser um diretório")
    if args.mode == "inspect":
        result = inventory(root)
    else:
        if args.config is None:
            raise ValueError("--config obrigatório neste modo")
        config = config_from(args.config)
        docs = target(root, config["docs_root"])
        # Standard helper must not introduce a parallel index into an established vault taxonomy.
        if (docs / "00-Indice" / "MAP.md").exists() or (docs / "00-Indice" / "Home.md").exists():
            raise ValueError("Taxonomia existente detectada: adaptar índices reais pelo agente, sem gerar outra estrutura")
        if args.mode == "check":
            result = check(root, config)
            print(json.dumps(result, ensure_ascii=False, indent=2))
            return 2 if result["issues"] else 0
        operations = plan(root, config)
        conflicts = any(op["action"] == "conflict" for op in operations)
        if args.mode == "apply" and not conflicts:
            writable = [op for op in operations if op["action"] in {"create", "update-managed"}]
            for op in writable:
                verify_baseline(root, op)
            for op in writable:
                atomic_write(root, op)
        result = {"mode": args.mode, "root": str(root), "conflicts": conflicts, "applied": args.mode == "apply" and not conflicts,
                  "operations": public(operations)}
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if conflicts else 0
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    # Stable JSON encoding when Windows defaults stdout to a legacy code page.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
        sys.stderr.reconfigure(encoding="utf-8")
    try:
        sys.exit(main())
    except (ValueError, OSError, KeyError, TypeError) as error:
        print(json.dumps({"error": str(error)}, ensure_ascii=False), file=sys.stderr)
        sys.exit(1)

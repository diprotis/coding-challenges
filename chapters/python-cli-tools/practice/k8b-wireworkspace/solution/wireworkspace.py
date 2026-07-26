"""wireworkspace — emit the root pyproject snippet wiring a member. Reference solution."""
from __future__ import annotations


def wire_member(dist_name: str, existing_members: list[str]) -> str:
    """Return a root-pyproject TOML snippet wiring DIST_NAME as a workspace dep.

    We build the TOML by hand (the stdlib has a TOML *reader*, tomllib, but no
    writer). The shape mirrors this repo's real root pyproject: a workspace
    table, a dependency, and a `{ workspace = true }` source redirect.
    """
    members = sorted(existing_members)
    if members:
        body = "".join(f'    "{m}",\n' for m in members)
        members_block = f"[\n{body}]"
    else:
        members_block = "[]"

    # dist_name is a valid TOML bare key (letters/digits/-/_), so it needs no
    # quoting either as a source key or as a dependency string element.
    return (
        "[project]\n"
        'name = "coding-challenges"\n'
        'version = "0.1.0"\n'
        'requires-python = ">=3.12"\n'
        "dependencies = [\n"
        f'    "{dist_name}",\n'
        "]\n"
        "\n"
        "[tool.uv]\n"
        "package = false\n"
        "\n"
        "[tool.uv.workspace]\n"
        f"members = {members_block}\n"
        "\n"
        "[tool.uv.sources]\n"
        f"{dist_name} = {{ workspace = true }}\n"
    )

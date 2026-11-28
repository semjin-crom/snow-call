#!/usr/bin/env python3
"""Publish this project's source to GitHub through the Sprites connector.

Run inside the Sprite. Creates a single commit with every project file
using the Git Data API via the connector gateway (no token needed — the
gateway authenticates). Safe to re-run: later runs commit on top of the
current main branch.
"""

import base64
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from snowcall.github import GATEWAY_BASE, REPO, _request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

FILES = [
    "app.py",
    "publish_code.py",
    "README.md",
    ".gitignore",
    "submission-form-draft.md",
    "x-post-draft.md",
    "snowcall/__init__.py",
    "snowcall/weather.py",
    "snowcall/logic.py",
    "snowcall/render.py",
    "snowcall/llm.py",
    "snowcall/github.py",
    "sample/brief-2026-11-28.html",
    "sample/brief-sample-snowy.html",
]


def main():
    api = "/repos/%s" % REPO

    parent_sha = None
    base_tree = None
    try:
        ref = _request("GET", api + "/git/ref/heads/main")
        parent_sha = ref["object"]["sha"]
        commit = _request("GET", api + "/git/commits/" + parent_sha)
        base_tree = commit["tree"]["sha"]
        print("existing main at %s; committing on top" % parent_sha[:7])
    except Exception:
        # A completely empty repository rejects the Git Data API (HTTP 409),
        # so seed it with one file through the Contents API first; that
        # creates the main branch and the initial commit.
        print("no main branch yet; seeding via the Contents API")
        with open(os.path.join(BASE_DIR, "README.md"), "rb") as fh:
            readme = base64.b64encode(fh.read()).decode("ascii")
        _request("PUT", api + "/contents/README.md",
                 {"message": "Snow Call: initial commit", "content": readme})
        ref = _request("GET", api + "/git/ref/heads/main")
        parent_sha = ref["object"]["sha"]
        commit = _request("GET", api + "/git/commits/" + parent_sha)
        base_tree = commit["tree"]["sha"]
        print("seeded; main at %s" % parent_sha[:7])

    tree_items = []
    for rel in FILES:
        path = os.path.join(BASE_DIR, rel)
        with open(path, "rb") as fh:
            content = base64.b64encode(fh.read()).decode("ascii")
        blob = _request("POST", api + "/git/blobs",
                        {"content": content, "encoding": "base64"})
        tree_items.append({"path": rel, "mode": "100644",
                           "type": "blob", "sha": blob["sha"]})
        print("blob %s" % rel)

    tree_payload = {"tree": tree_items}
    if base_tree:
        tree_payload["base_tree"] = base_tree
    tree = _request("POST", api + "/git/trees", tree_payload)

    commit_payload = {
        "message": "Snow Call: winter morning brief agent (Fly.io Hacksgiving)",
        "tree": tree["sha"],
    }
    if parent_sha:
        commit_payload["parents"] = [parent_sha]
    new_commit = _request("POST", api + "/git/commits", commit_payload)

    if parent_sha:
        _request("PATCH", api + "/git/refs/heads/main",
                 {"sha": new_commit["sha"]})
    else:
        _request("POST", api + "/git/refs",
                 {"ref": "refs/heads/main", "sha": new_commit["sha"]})

    print("committed %s to %s (main)" % (new_commit["sha"][:7], REPO))
    print("gateway:", GATEWAY_BASE)


if __name__ == "__main__":
    main()

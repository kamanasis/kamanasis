"""Rewrites the "Selected work" table in README.md from your pinned repositories."""
import html, json, os, sys, urllib.request

START, END = "<!-- PINS:START -->", "<!-- PINS:END -->"

# Used only when a repo has nothing set on GitHub. A repo's own description and website always win.
ABOUT = {
    "Resumix": "AI resume analysis and tailoring with ATS evaluation",
    "HealthSetu": "Connects patients, doctors and hospitals around health records",
}
DEMO = {"multi-agent-finance": "https://multi-agent-finance-theta.vercel.app/"}
STACK = {"HealthSetu": ["React", "FastAPI"]}


def fetch():
    query = """query($u:String!){user(login:$u){pinnedItems(first:6,types:REPOSITORY){nodes{
      ... on Repository{name url description homepageUrl primaryLanguage{name}}}}}}"""
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        json.dumps({"query": query, "variables": {"u": os.environ["GH_USER"]}}).encode(),
        {"Authorization": "bearer " + os.environ["GH_TOKEN"]})
    data = json.load(urllib.request.urlopen(req, timeout=30))
    if data.get("errors"):
        sys.exit(str(data["errors"]))       # leave the README as it is
    return data["data"]["user"]["pinnedItems"]["nodes"]


def clean(text):
    return html.escape(" ".join(text.split()), quote=False).replace("|", "\\|").replace("@", "&#64;")


def table(repos):
    if not repos:
        return "_No pinned repositories yet._"
    rows = ["| Project | What it does | Built with |", "|:--|:--|:--|"]
    for repo in repos:
        name = repo["name"]
        about = clean(repo.get("description") or ABOUT.get(name, ""))
        site = (repo.get("homepageUrl") or DEMO.get(name, "")).strip()
        if site.startswith(("https://", "http://")) and not any(c in site for c in " ()|"):
            about += (" · " if about else "") + f"[Live demo]({site})"
        language = (repo.get("primaryLanguage") or {}).get("name")
        stack = STACK.get(name) or ([language] if language else [])
        built = " ".join(f"`{s}`" for s in stack) or "—"
        rows.append(f"| [**{name} →**]({repo['url']}) | {about or '—'} | {built} |")
    return "\n".join(rows)


def update(readme, repos):
    if START not in readme or END not in readme:
        sys.exit("README.md is missing the PINS markers")
    before, rest = readme.split(START, 1)
    after = rest.split(END, 1)[1]
    return f"{before}{START}\n{table(repos)}\n{END}{after}"


if __name__ == "__main__":
    with open("README.md", encoding="utf-8") as f:
        old = f.read()
    new = update(old, fetch())
    if new != old:
        with open("README.md", "w", encoding="utf-8") as f:
            f.write(new)

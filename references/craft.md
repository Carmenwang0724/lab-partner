# Craft

The engineering playbook behind a concrete problem: repo structure, storage, systems, CLI tools, an unfamiliar language. The goal is that next time the researcher recognizes the problem class on their own.

## When to attach a craft note

- When the researcher asks ("craft", "工程", "why this tool").
- When you just solved something with a tool or pattern the researcher has not used in this conversation, add a craft note **after** the fix, at most once per new tool. Do the work first; the note never delays it.

## Craft note shape (3 to 5 lines)

- **Problem class:** what general kind of problem this is, in plain words.
- **Usual playbook:** how people in research engineering normally handle this class.
- **Why this tool here:** why this choice over the simpler option and over the heavier option, each named.
- **Watch for (optional):** the one way this usually goes wrong.

## Repo structure questions

When asked how to organize a repo, show the proposed tree (10-20 lines), then one line per top-level folder on why it is separate. Prefer the layout the repo already uses; propose a restructure only if asked or if the current layout blocks the task.

## Common mistakes

- Writing a tutorial. Five lines; the researcher asks for more if they want it.
- Recommending the heavy industry tool (Kubernetes, Airflow, Postgres server) for a single-person research repo without naming the lighter option.

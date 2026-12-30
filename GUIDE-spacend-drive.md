# Guide: sending files to the Spacend drive

For any agent session. "Spacend drive" means the owner's own **Agent Drive** at `https://drive.spacendigital.com`. It is **not Google Drive**.

Use it to hand the owner a finished file, such as a rendered reel. Send the original file: never compress or re-encode it to deliver it.

## What you need

- **The CLI's repository:** `iaevan/agent-file-saas` (private). Attach it to your session with read access. Its `kit/skills/agentdrive/SKILL.md` and `packages/cli/README.md` are the source of truth; if they disagree with this page, follow them.
- **Node 22.12 or later** to build.
- **The API key is not your job.** It is attached to requests outside the session, by the owner's environment settings. Never ask for it, print it, search for it or pass it on the command line.

**Do not `npm install agentdrive` from the npm registry.** The package with that name is an unrelated tool by someone else.

## Once per session: build and install the CLI

Clone the repository to `/home/user/agent-file-saas`, then:

```bash
cd /home/user/agent-file-saas
npm ci
mkdir -p "$HOME/agentdrive-pack"
npm pack --workspace agentdrive --pack-destination "$HOME/agentdrive-pack"
npm install -g "$HOME/agentdrive-pack/agentdrive-0.1.0.tgz"
agentdrive --version
```

If the version has moved past `0.1.0`, use the `.tgz` name that `npm pack` prints.

## Check, then send

```bash
agentdrive doctor
```

Go on only when it ends with `All good`. Otherwise give the owner its `Problem:` and `Fix:` lines word for word: the fix is in their settings.

```bash
agentdrive send path/to/file.mp4
```

- `send` takes exactly **one file**. For a folder, archive it first (`tar -cf out.tar dir/`).
- Under 1 GB: run it in the foreground with a 10-minute timeout. 1 GB or more: run it in the background and wait for it to exit.
- **Exit code 0** means delivered, and the last line of output is the inbox link. Give the owner that link and the file name. Never report a delivery without both.
- **Exit code 1** means not delivered. Run `agentdrive doctor`. If it says `All good`, send once more.
- **Stopped part-way** (timeout, paused session): run the same command again on the unchanged file. It resumes from the parts that already arrived, for up to 1 day.

## What the owner does

They open the link, sign in through Cloudflare Access and download. **Files expire 7 days after delivery**, so say so when you hand over the link. The CLI only sends and checks the setup; it does not download.

## Tested

2026-12-30, from a Claude Code cloud session: a 1 MB test file was sent, the owner downloaded it, and the SHA-256 of their copy matched the original.

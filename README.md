# Hermes Skills

A small collection of [Hermes Agent](https://hermes-agent.nousresearch.com/) skills, distilled from real‑world use on Ubuntu 20.04 (GNOME 3.36, X11, Intel iGPU).

Each folder is a self‑contained skill: `SKILL.md` plus optional `scripts/` and `templates/`.

## Skills

### 1. `chinese-web-image-sourcing`

**Use when you need real, traceable image material for Chinese deliverables** (defence decks, competition entries, reports) — and generating fake photos is not acceptable.

Covers the whole pipeline for the Chinese web:

- Baidu image/article search (Bing/Google are usually blocked)
- **Multi‑engine fallback** (`scripts/search-cn.py`): Baidu rate‑limits you into a captcha after a few queries (302 → `wappass.baidu.com`), so rotate to Bing / Sogou / 360 instead of retrying — and rewrite over‑generic Chinese queries (Bing CN drowns them in shop/official pages)
- Resolving Baidu `/link?url=…` redirects to real URLs
- Extracting in‑article images (WeChat `mmbiz.qpic.cn` needs a `Referer`)
- The `html.unescape()` trap — `&amp;` in image URLs silently yields 0‑byte downloads
- Batch downloading with `curl` loops, md5 dedup, noise filtering (logos / QR codes)
- Building numbered contact sheets so a human can pick, plus a provenance report

**Iron rule:** never fabricate photos; only real public images, always with source attribution.

### 2. `linux-headless-display`

**Use for headless Linux desktops and monitor‑hotplug fixes.**

- Inventorying display state via DRM sysfs vs `xrandr`
- Simulating an unplug and verifying the desktop survives it
- Diagnosing the **GNOME ≤3.36 hot‑plug bug** (top bar / dock vanish after replug; `desktopGrid is undefined`)
- **⚠️ Why you must NOT auto‑restart `gnome-shell`:** on Ubuntu 20.04 the packaged `desktop-icons@csoriano` is a **3.34** extension running on shell **3.36.9**. `global.reexec_self()` makes it throw `Argument 'instance' may not be null` at `desktopGrid.js:209`, which **kills the whole session** — screen loses signal, ToDesk dies (`Fatal IO error 11 on X server :0`), and GDM's replacement X fails with `drmSetMaster failed`. Recovery needs a hard power‑cycle.
- The safe recovery: re‑enable the output with `xrandr --output <OUT> --auto --primary`. **v2** of `scripts/monitor-replug-watchdog.sh` does only that on replug and never touches the shell (`+ templates/monitor-watchdog.service`)
- Remote‑desktop agent prerequisites (ToDesk / VNC / RDP) on a headless box
- GPU power state and other pitfalls

### 3. `github-stable-access`

**Use when GitHub is blocked, flaky, or rate‑limited** (common on Chinese campus / corporate networks).

- A channel‑by‑channel diagnosis matrix: SSH :22, HTTPS, `raw.githubusercontent.com`, jsDelivr, codeload, and the REST API
- The reliable paths: **SSH for git**, **jsDelivr for single raw files**, **codeload tarballs for whole repos**
- Setting up an ed25519 key and verifying with `ssh -T git@github.com`
- Raising the anonymous API limit (60/h) with a token
- Installing a hub skill from a tarball when the API is rate‑limited
- Pitfalls: proxy env vars poisoning direct‑connect tests, `no_proxy` covering only LAN ranges, and confusing "raw is blocked" with "the API is rate‑limited"
- **When SSH :22 dies mid‑push** (`kex_exchange_identification: Connection closed`), switch the remote to the 443 endpoint — verified reliable: `git remote set-url origin ssh://git@ssh.github.com:443/<user>/<repo>.git`
- Distinguishing a broken *router* (ICMP+DNS fine, all TCP 80/443 → 000) from a blocked GitHub

`scripts/check-github-access.sh` runs the whole matrix in one command.

### 4. `linux-wifi-hotspot`

**Use when turning a Linux box into a WiFi hotspot / softAP** while keeping its own uplink.

- The full `hostapd` + `dnsmasq` + `ap0` recipe
- Why NetworkManager can't manage `ap0`, and the `nmcli device set ap0 managed no` workaround (runtime‑only — must be redone each boot)
- Intel 9560 specifics: 2.4 GHz‑only AP, no‑IR/DFS channels, AP channel must match the client interface
- A systemd unit plus `prepare.sh` / `cleanup.sh`
- `references/intel9560-softap-session.md` documents a real debugging session

### 5. `campus-portal-autologin`

**Use when a campus portal keeps demanding re‑login** (Ruijie ePortal / Dr.COM style captive portals).

- Identifying the portal from the redirect URL (`wlanacname` / `wlanacip` ⇒ Ruijie ePortal)
- Finding the real login endpoint inside the portal's JS (`/api/portal/v1/login`)
- A small Python daemon + systemd timer that re‑authenticates every 2 minutes
- **The #1 pitfall: when the network drops, DNS often drops with it** — so the script must fall back to the portal's IP, or it never even sends the request
- Disabling WiFi power‑save (a common cause of *random* drops) and multi‑round re‑checking so a slow auth doesn't look like a failure

Ships as a working example against the NJUST portal.

`scripts/test-hijack-detection.py` spins up a local self‑signed HTTPS server to prove — offline — that the probe catches the "HTTP up but HTTPS hijacked" state.

### 6. `qqbot-media-upload-troubleshooting`

**Use when the QQ bot sends text fine but cannot send images or files.**

- The outbound upload goes to Tencent COS (`qqbot-file-upload-*.cos.accelerate.myqcloud.com`) — a domain that many Chinese networks cannot resolve, and Hermes's SSRF guard reports a DNS failure as `Blocked request`
- A 4-step triage: system resolver → UDP :53 → proxy → DoH, which tells you whether this is a blocked domain, a resolver gap, or real auth failure
- Three fixes: route the adapter through the proxy (no root), run a local DoH forwarder (permanent), or pin `/etc/hosts` (temporary)
- Six hard-won pitfalls, e.g. **`QQBOT_DIRECT=0` does not work** — the code is `not bool(os.getenv(...))` and `bool("0")` is `True`, so you must delete the line or set it to empty; and `DNSOverTLS=yes` also forces DoT onto the DHCP-supplied resolver, which takes the whole box offline

### 7. `chinese-lab-report`

**Use when writing a Chinese course lab report (.docx or LaTeX) from an instrument manual + oscilloscope screenshots.**

Two output routes from one content source, plus the parts that actually bite:

- **One content script → docx and LaTeX**: write `H()/P()/TBL()/FIG()` calls once; `templates/py2tex.py` compiles the same file into a 南理工-facing `.tex`, so the two versions can never diverge (verified: 34 pages, 0 errors)
- **Reading 37 scope screenshots**: never trust eyeball ordering. Draw a yellow label with the figure number **onto each cropped strip** (`scripts/scope_readings_montage.py`) and read label+value together — two batches got silently shifted by 1–2 positions before this
- **OCR cross-check** (`scripts/ocr_scope.py`): `rapidocr-onnxruntime` via pip, no root needed (`tesseract` needs `pkexec`, which frequently has no auth agent). Crop 0.78–0.99 of the height and upscale 2×, or accuracy collapses
- **分析 not 描述**: every 结果分析 paragraph must carry a measured value + theory value + error + cause. "如图所示…" is a rejected draft
- LaTeX traps that cost real time: **Unicode `≥ ± · Σ µ` vanish silently** under XeLaTeX (map them to `$\geq$` …), `\caption` outside a float, and **ctexart ignores `twoside`** — mirror headers/footers with `\ifodd\value{page}` instead

### 8. `my-rules`

**Use for 排班/实验报告/排版 tasks; loads personal hard rules.**

The cheapest way to make a general model behave like a domain expert: **don't retrain it — externalise your constraints.**

A model's mistakes are self-consistent (wrong premise, clean logic), so "be more careful" never fixes them. What fixes them is a written rule with four mandatory parts:

- **触发条件** — when it applies (keeps the rule from becoming dogma)
- **规则本身** — something a machine can check
- **反例** — the failure mode it prevents (stops over-generalisation)
- **复核日期** — when to re-check it (tool upgrades turn old rules into hazards)

Loop (L1 = human in the loop):

```bash
python3 scripts/init_library.py          # first run: build ~/经验库 skeleton
python3 scripts/log_trace.py -t 任务 -w 错误 -r 正确 -d 域
python3 scripts/promote.py list          # review drafts
python3 scripts/promote.py ok R01 R06    # promote approved rules
```

What *not* to do: **scrape forums / group chats to auto-generate rules.** Three reasons, all observed:

1. Correctness is unverifiable — you institutionalise other people's self-consistent errors
2. Survivor bias — failures don't get written up, and failures are exactly what you need
3. Abstraction still needs a human: "this is how I soldered *my* board" ≠ "this is how this *class* of board should be soldered"

Grow the library from **your own corrections**, official docs, and your team's own chat — nowhere else.

---

## Install

Copy a skill folder into your Hermes skills directory:

```bash
cp -r chinese-web-image-sourcing ~/.hermes/skills/research/
cp -r linux-headless-display     ~/.hermes/skills/sysadmin/
cp -r github-stable-access       ~/.hermes/skills/github/
cp -r linux-wifi-hotspot         ~/.hermes/skills/sysadmin/
cp -r campus-portal-autologin    ~/.hermes/skills/sysadmin/
cp -r qqbot-media-upload-troubleshooting ~/.hermes/skills/messaging/
cp -r chinese-lab-report            ~/.hermes/skills/productivity/
cp -r my-rules                     ~/.hermes/skills/productivity/
```

Hermes discovers `SKILL.md` files automatically. For the watchdog, install the unit as a systemd user service and enable it.

## Licence

Each skill keeps its own licence (see the `license:` field in its `SKILL.md`):
`chinese-web-image-sourcing` → MIT, `linux-headless-display` → CC‑BY‑4.0, `github-stable-access` → MIT, `linux-wifi-hotspot` → MIT, `campus-portal-autologin` → MIT.

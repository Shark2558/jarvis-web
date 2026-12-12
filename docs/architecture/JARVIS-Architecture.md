Version v10.0.4 · 7 Dec 2026, 04:48 IST · Release R10 · Status: Current · Owner: 🛠 Mark XXVIII

# JARVIS Architecture & Technology Guide

This guide was checked against JARVIS's real code. This is edition v10.0.4 of the guide (the first
edition was v6.1.1; the change log at the end lists every edition). It describes the JARVIS
program at version v10.0.1: release R6.1 as built, release R11, the free proactive helpers (card
C60), release R11.1, your observations fixed (card C61), release R7 (the phone app, the watch,
SOS and the phone camera; cards C62 to C65) and release R14, "Free hardening" (backups and a
restore drill, self-health, cheaper replies and the skill register; cards C66 to C68), all live,
and release R13, "Wardrobe & laundry, phone first" (cards C69 to C71), built, joined and live (the version
number goes down from 14.0.2 to 13.0.0 on purpose, as nothing compares it), and release R13.1,
"Try-on" (cards C72 and C73), built and joined at its I1 (v13.1.0), live, and release R6.3, "The Build Book:
written by AI, short tour and full book" (card C57; v6.3.0, live), and release R6.3.1, "The Build Book
written at build time" (card C57; v6.3.2, live: the Workshop writes the full book while it builds
JARVIS, and the runtime writer is gone; the version number goes down again on purpose), and release R18,
"Calls from your laptop" (cards C74 to C78; v18.0.0), built and joined at its I1, live, and release
R5.2, "Your voice" (cards C79 to C83; v5.2.0, built after R18: the number names the release, not an order),
built and joined at its I1, live, and release R8, "Vision core & your desk camera" (cards C84 to
C90; v8.0.0), and release R8.1, "Fitness coach at your workout spot" (cards C91 to C95), live together as
v8.1.0 since 1 Dec 2026 (hotfix v8.1.1), and release R9, "Kitchen & nutrition vision" (cards C96 to C99;
v9.0.0), live since 2 Dec 2026, and release R9.1, "Your kitchen camera" (cards C100 to C103;
v9.1.0), live since 2 Dec 2026 (proved on made-up footage: the camera is not bought yet), and
release R10, "Care & health assist" (cards C104 to C109; v10.0.0, and its hotfix v10.0.1), built and
joined at its I1 on made-up photos, live since 3 Dec 2026. Anything that is planned but not built yet is marked PLANNED.

For engineers: it was written from the code, the deploy script, the CI file, the evals and the
plans in `docs/plans/`, not from memory. A fact that could not be checked against the code says
*unverified*. The checks that were run are listed under "How this guide was checked", just before
the change log.

## How to read this guide

- **Page 1 (section 1)** is for you, the owner. It says what JARVIS does, what it costs, where your
  data is, what it can never do without you and what happens when the laptop is off. It needs no
  technical words; the few names it uses are explained where they first appear.
- **Sections 2 to 4** show how the parts fit: the eight layers, one card per component, and the 14
  diagrams.
- **Sections 5 to 11** are for engineers and reviewers: technology choices, outside services and
  their free limits, decisions, data and privacy, security, operations, costs, limits and the
  roadmap.
- **Section 12** is the glossary. Every technical word used here is explained there once.
- Money is in rupees (₹). Google, Anthropic and Tavily bill in US dollars. JARVIS converts at the
  day's rate (₹95.24 to the dollar on 1 Nov 2026 is the stored fallback), so every ₹ figure is an
  **estimate**.
- The first line of this guide is its version line. "Owner" there means the owner of this
  document: 🛠 Mark XIV, the build name of the team that keeps it now (every JARVIS build team gets
  a Mark number, as in the films; release R6.1 was built by Marks XIII and XIV, release R11 by
  Mark XIV). JARVIS itself belongs to you.

## 1. One-page summary

**What JARVIS is.** JARVIS is your own private assistant. It runs in your own Google Cloud
account, in Google's Mumbai data centre. You use it from a web page on your laptop or phone (the
"console"), by voice, or from the Telegram chat app. A small program on your laptop, the "home
bridge", connects it to your house. The console's row of panel buttons fits any screen: on a
smaller screen the buttons that don't fit move behind a **More** button, so nothing scrolls
sideways.

**What it does today (up to R6.1).**

| Area | What JARVIS does for you |
|---|---|
| Talk | Type to it in the console or on Telegram, or say "Hey Jarvis" and speak. You can talk over it to stop it, and switch the microphone off. It answers in a British voice or in the browser's own voice. |
| Day planning | A morning brief: your calendar, mail, parcels, family calendars, documents that need renewing and what the home cameras saw overnight. It adds events, reminders, to-dos and groceries to your Google account. |
| Mail and messages | Reads and sums up your Gmail, writes drafts and reads new mail aloud. It writes WhatsApp messages that you send yourself. |
| Research | Searches the web and shows numbered sources. Reads files you attach and Google Drive folders you choose. Finds places, routes and YouTube videos. Looks up public figures, but only after checking that the person really is public. |
| Memory | Remembers facts about you, which you can see and edit ("About you"). Keeps your notes, the text of voice memos and saved links. Remembers where you put things at home ("Where did I keep it?"). |
| Documents | A locked store for your documents (ID, insurance, certificates) that reminds you before they expire. It takes in documents you share from DigiLocker, the government's document app. |
| Home | Controls your smart-home devices, runs a burglar alarm on the home cameras and can recognise faces (only of people who agreed). It answers "who came yesterday?", tells you about parcels at the door, and tells you when the laptop stops answering. |
| Helpers (R11) | Looks ahead for you, for free, in the Helpers panel: bill reminders, with a UPI payment made ready for your PIN (JARVIS never pays); birthdays from your contacts; your top priority and what is pending; the chores rota and home upkeep; weather and disaster warnings for your district; breach notices from your own mail; nudges to stand up and drink water within the limits you set; a question when a planned walk didn't happen; free-time ideas from your own list; and in the kitchen recipe ideas that keep to your diet, rough nutrition, grocery spend from your e-mailed receipts and cooking times in your calendar. All of it but new recipe ideas works with the AI off. |
| Looking after itself | The Vitals panel shows its keys, free allowances, bills and limits, and at its foot an "About JARVIS" line says which version is running and the day it was built. It can check its own systems and read you the result. It counts every cost in rupees. At each release it writes a "build book" that explains how it is built. |

**What it costs a month (estimates).**

- **A typical month: about ₹110.** About ₹100 is for Claude's answers (20 a day at about ₹0.17
  each). The optional morning summary adds about ₹3 and the optional learning about you about ₹5.
- **Google Cloud: ₹0 to about ₹30.** The server, the database and the clock stay inside Google's
  free allowances. Google's locked store for keys holds 6 of them free. With every feature on,
  JARVIS keeps 11, at about ₹6 a month for each one above 6.
- **What can make it cost more.** An answer that searches the web costs ₹0.5–2. If all 20 answers
  a day searched the web, Claude would cost ₹300–1,200 a month. Listening to your voice is free for
  54 minutes a month (under 2 minutes a day); after that it costs about ₹2.29 a minute, so 10
  minutes a day adds about ₹560 (since R5.2, listening done by the free speech kit on your laptop
  doesn't count against those minutes). JARVIS's own spoken voice is free for 900,000 letters a month,
  then about ₹2.9 per 1,000. The strongest Claude model costs twice the middle one. Learning costs
  ₹24 at most, and a question to the build book about ₹1.5.
- **Free choices.** The free Gemini brain, the brain on your laptop and No-AI mode cost ₹0.
- **Your limit.** A new JARVIS has no monthly limit. Set one in the Vitals panel, from ₹1 to
  ₹1,00,000. When the month's spend reaches it, JARVIS makes no more paid AI or voice calls, and
  says so.
- **Claude is prepaid.** You buy Claude credit from Anthropic in advance. When it runs out, Claude
  stops answering and Vitals shows the Claude key in red. Add credit on Anthropic's website.
- **Google's warning e-mail.** If anything at all is charged to your Google Cloud project, Google
  e-mails the account's billing administrator (you). The alert is set at ₹1. It warns; it doesn't
  stop anything, and Google may send it some hours after the charge (*unverified*).

Details: section 9.

**Safety promises (as built).**

1. **Nothing final without you.** Before JARVIS sends a mail, sends an invitation or does anything
   that can't be undone, it shows an "approval card". The card says exactly what will happen and
   waits for your Approve. Once you add a passkey, these final actions also need it. A passkey is a
   sign-in key kept on your phone or laptop and opened with your fingerprint or PIN. There is no
   "don't ask again".
2. **Other people's words are never orders.** Text from mail, web pages, documents, contacts or the
   cameras is only information to JARVIS. While such text is in the conversation, even small changes
   ask you first.
3. **Only you get in.** Only the Google accounts you listed can sign in. On Telegram, JARVIS answers
   only your paired account. Its clock and the home bridge must prove who they are on every call.
4. **Private by default.** Free AI brains may learn from what they are told. So they never get your
   personal data, and they can't act for you. Camera pictures and the faces JARVIS knows stay on the
   laptop. One small burglar-alert photo may go to Telegram, only if you switch that on.
5. **No money moves.** JARVIS has no way to pay anyone, buy anything or move money. It spends only
   on its own AI and voice, inside your limit.
6. **Everything is written down.** Every action passes one checkpoint and goes into a record that
   can't be changed without it showing. The Activity panel shows what JARVIS did today, in plain
   words.

**Where your data is kept.**

- **Your own Google Cloud project, in Mumbai.** Everything JARVIS keeps is in Google's database
  there. JARVIS's keys and passwords are in Google's locked store in the same project.
- **What JARVIS locks with its own keys.** JARVIS scrambles these before Google stores them: your
  document store, notes, things and Google link; your saved Home and Work, home records, faces and
  VIP list; your browser alerts, GitHub token, the laptop brain's address and the build book.
- **What only Google's lock protects.** Your conversations, the facts JARVIS remembers about you,
  the text of files you attach and the record of actions. Google encrypts everything it stores, but
  JARVIS does not add its own lock to these. Anyone who can open your Google Cloud project could
  read them.
- **Your laptop.** Camera pictures and the face library stay there, and (R5.2) the voice session's
  recordings and your own wake-word files, encrypted by the speech kit.
- **Backups, after your one-time step.** Google copies the whole database every day and keeps
  each copy 7 days, and once a month JARVIS proves a copy opens (C66). A thing you delete leaves
  the live data at once (after 30 days in "Recently deleted", where that applies) and the copies
  within 7 days. Until you run the step, no copy is kept and Vitals says "Backups: not set up".
- **Your Google account, as always.** Your Calendar, Gmail, Tasks, Contacts, Drive and Photos stay
  with Google. JARVIS reads them through the link you gave it.

**Who else sees some of your data.**

| Who | What they see |
|---|---|
| Anthropic, the company that makes Claude (the paid AI brain) | Your recent conversation, the facts about you that fit the question, and what JARVIS's tools found for that answer |
| Google's free Gemini brain | The conversation only, nothing else about you |
| Tavily, the web-search company | Your search words and the pages JARVIS reads (a guard refuses searches that hold your private details) |
| Google's voice service | What JARVIS says aloud, and the sound of your voice when it listens |
| Google Maps and YouTube | What you search for there; your Home and Work only when you ask for a route |
| Telegram | Your Telegram chats with JARVIS and its alerts. Telegram keeps them, and they are not end-to-end encrypted. |
| Open-Meteo, the free weather service | Your place rounded to about 1 km (never your district's name), once an hour, only after you type your district |
| NDMA SACHET, India's official disaster-warning feed | Nothing about you: JARVIS reads your state's public feed and picks your district itself |

Section 6 lists every kind of stored data, and section 6.5 every outside service.

**What if the laptop is off?** Everything in the cloud keeps working: chat, voice, the brief, mail,
calendar, the document store and alerts. Only the home parts stop: devices, cameras, the alarm and
faces. The backup brain on your laptop stops too. That small AI answers only when JARVIS can't
reach Claude over the internet. If you set up the laptop's speech kit (R5.2), JARVIS listens with
Google, then the browser, as before. Within about 6–11 minutes JARVIS tells you once, on Telegram and
as a browser notification. If the alarm is off and it is night, the message waits until your
quiet hours end (23:00–06:30 unless you change them).

**What JARVIS can never do without you.** It always asks you first before it:

- sends an e-mail or a calendar invitation;
- deletes anything that can't be brought back;
- adds an event to a family member's calendar;
- switches the burglar alarm off;
- gets a bill payment ready (it never pays anyone: you confirm it and enter your PIN in your UPI
  app, and the UPI ID is only ever the one you typed);
- opens a file in your document store, or the build book.

You can never approve a final action from Telegram: only in the console, and with your passkey once
you have one. Deletes that can be undone (your own events, to-dos, notes, things and documents) go
to "Recently deleted" for 30 days. More than 10 of them in one message ask first.

## 2. The eight layers, as built

The old reference architecture (the three-page "Reference Architecture v1.0" PDF) split an ideal
assistant into eight layers plus cross-cutting concerns. JARVIS keeps those eight layers. Every
package under `src/jarvis/` sits in exactly one of them; the build book generator
(`src/jarvis/buildbook/gen/layers.py`) refuses a package that has no layer, so the map below cannot
silently go stale. Figure 2 in section 4 draws it.

| Layer | What it does, in plain words | Components (cards in section 3) |
|---|---|---|
| L1 User Interaction | Where you reach JARVIS: the web console, Telegram, the terminal. | C01 Web console, C02 HTTP API and sign-in, C03 Terminal client, C04 Telegram front door, C78 Phone calls on the phone (R18), C90 Your bar, your way (R8), C91 The Workout pane on the tripod phone (R8.1), C99 The Kitchen pane (R9), C103 The Kitchen camera section and the set-up page (R9.1), C109 Camera → Care (R10) |
| L2 Input Processing | Turns speech, files and camera sightings into text and facts. | C05 Voice service, C06 Voice loop in the console, C07 Attached documents, C08 Faces with consent, C76 Call speech and the language check (R18), C80 The kit's link and engine routing, C81 Your voice: profile and voice session, C82 Your own wake word, C83 Speaker check (R5.2), C84 Vision engine v2 and its models (R8), C98 Kitchen measures (R9) |
| L3 Context & Orchestration | Keeps the conversation, long-term memory, the clock that wakes JARVIS, and the undo bin. | C09 Conversations, C10 Long-term memory, C11 Scheduler ticks and watchdog, C12 Recently deleted, C75 Call engine, hub and live listening (R18), C89 Tracking everyone or one person (R8), C104 People in Care and their yes (R10) |
| L4 Core Reasoning Engine | The brain: one loop that reads context, asks a model, calls tools and checks every step. | C13 Brain core loop, C14 Persona and prompts, C15 Guardrails and trust, C16 Brain router and LLM layer, C17 Brain switch, No-AI and offline mode, C18 Approval cards and Approve all |
| L5 Skills & Capabilities | The things JARVIS can do for you. | C19 Morning brief, C20 Web search, C21 People research, C22 WhatsApp drafts, C23 Notes, memos and links, C24 Things, C25 Groceries, C26 Family calendars, C27 Parcels, C60 Helpers (R11), C68 Skill register and the turn's tools (R14), C69 Wardrobe catalog and the ledger, C70 Laundry, C71 Outfits (R13, PLANNED), C72 Try-on figure, C73 See it on me (R13.1), C74 Calls: cards, approvals, limits and records (R18), C86 Posture, your day and screen time, C87 The desk coaches and the blood-pressure reading (R8), C92 Strength and form on the tripod phone, C93 Flow and balance on the tripod phone, C94 Dynamic moves on the tripod phone, C95 Partner stretch, six-minute walk, sit to stand and meal pace (R8.1), C96 Meal log and dish learning, C97 Labels and pantry stock (R9), C101 Tiffin, lid clips and prep, C102 Boil-over, batter and cooking steps (R9.1), C105 Thermometer readings, C106 Fall-hazard survey, C107 Set-up checks: sleep-study camera, bed incline and nebuliser, C108 Skin tracking (R10) |
| L6 Integration & Tools | The doors to outside services and the house, all through one gateway. | C28 Tool gateway and audit, C29 Google account link, C30 Calendar and reminders, C31 Gmail and mail read aloud, C32 To-dos, C33 Contacts, C34 Drive folders, C35 Maps, C36 YouTube and Media, C37 Photos picker and GitHub, C38 Home link, C39 Home bridge, C40 Camera, alarm and history, C77 Call desk on the laptop (R18), C79 Laptop speech kit (R5.2), C85 Camera setup and the no-cloud check, C88 Home vision on the laptop (R8), C100 Kitchen camera on the home laptop (R9.1) |
| L7 Data & Persistence | Where things are kept, and how much of each free allowance is used. | C41 Document store, C42 Document vault, C43 DigiLocker import folder, C44 Free allowance ledger, C66 Backups and restore drill (R14) |
| L8 Response & Output | How JARVIS tells you things: alerts, browser notifications, the Activity log. | C45 Alerts port, C46 Alert policy, C47 Web Push, C48 Activity log |
| X Cross-cutting | Settings, logs, keys, permissions, privacy, costs, health, the build book, delivery and quality. | C49 Configuration, C50 Logging, C51 Keyring, C52 Permissions and passkeys, C53 Privacy dashboard, C54 Costs in ₹ and the monthly limit, C55 Vitals, C56 Systems check, C57 Build book, C58 Delivery, C59 Evals and the visual gate |

### 2.1 Where the build departs from the old blueprint

The old blueprint was drawn before anything was built. Each row below is a real departure,
checked against the code, with the plain reason.

| Area | Old blueprint | As built (R6.1) | Why, in plain words |
|---|---|---|---|
| Hosting | Docker, then Kubernetes on AWS or GCP, Terraform | One container on Google Cloud Run (asia-south1, Mumbai), at most one copy, scaled to zero when idle; one re-runnable script `deploy/cloudrun.sh`; GitHub Actions deploys on merge | Free for one owner, with no server to look after, patch or pay for. The first hosting (slice 2) was Render (`render.yaml` is still in the repo); by slice 4 JARVIS ran on Cloud Run, and from slice 5 beside Firestore in the same project (*unverified*: the plans don't record why it moved). |
| Database | Postgres plus a vector database (Pinecone or Chroma) | Firestore (Native mode) through a tiny document port; Redis only for local Docker runs | Firestore is free at this size, needs no new account or key, and keeps data in your own project. Every part reaches its data through one small adapter (a "port"), so another database can be added later. |
| Search in memory | Vector embeddings | Word matching (BM25) over facts and notes | No extra AI service to pay for or to send private text to; good enough for one person's notes. |
| Speech | Whisper or Deepgram for listening, ElevenLabs voice clone for speaking | Google Cloud Speech-to-Text v1 and Text-to-Speech (Chirp 3: HD and Studio voices), with Chrome's own speech as the free fallback; "Hey Jarvis" is detected on the device; since R5.2, faster-whisper (Whisper's MIT-licensed weights) on the owner's own laptop listens first when his speech kit is up (C79, C80) | Inside Google's free monthly allowance, with no new account or key; the laptop costs nothing and keeps the free minutes for later. No copy of the film voice: copying an actor's voice without consent breaks the voice companies' rules (slice 9, decision 1). |
| Front end | Next.js dashboard, React Native app, Electron desktop | One console page served by the API itself: plain JavaScript modules, no build step, a strict content security policy; phones use the same page in the browser | Nothing to build or host separately. A strict browser rule lets only JARVIS's own scripts run (`script-src 'self' 'wasm-unsafe-eval'`; the second part only lets the wake word run its model), so a script slipped into a page can't run. |
| Brain | Claude Opus as the main model | Claude by tier (fast, balanced, strong), free Gemini (chat only), one OpenAI-compatible slot, the owner's laptop (Ollama) when the cloud can't be reached, and a No-AI mode | Cost control and privacy: you pick the brain, and a brain that may learn from what it is told never gets tools or personal data. |
| Orchestration | LangGraph | A custom brain loop, model router and one tool gateway | Fewer moving parts and one place where every safety rule is enforced. |
| Tool protocol | MCP (Model Context Protocol) servers | In-process tools that call each service's REST API directly (no vendor SDK outside `jarvis.llm`) | Google's ready-made AI connectors (MCP servers) were still a test version when the Google tools were built (slice 6). Calling Google directly keeps every call under JARVIS's one checkpoint. |
| Smart home | Home Assistant and Matter | A home bridge on the owner's laptop running Home Assistant, Frigate (cameras) and Mosquitto (messages), reached through Tailscale Funnel; Matter is not used | Uses the laptop you already have; pictures stay at home. |
| Messaging | Slack, WhatsApp, SMS | Telegram (chat and alerts) and standard browser notifications (Web Push); WhatsApp only as drafts you send yourself | Telegram is free for bots. WhatsApp's business service does not allow general AI assistants (except in the European Economic Area and Brazil) and needs a second number; unofficial WhatsApp tools risk a ban on your own number (slice 12). |
| Observability | OpenTelemetry and Grafana | Structured JSON logs with a per-request trace id, read in Google Cloud Logging; the Vitals board and the systems check | Free and enough for one owner. OpenTelemetry stays planned for Phase 7, the quality phase (`src/jarvis/logging.py` is the one file to swap). |
| Mobile (R7) | React Native app | A small Android app whose main screen is the console drawn by Chrome full screen (a Trusted Web Activity), plus a few native parts (the Talk tile, alerts, Health Connect, SOS, a DigiLocker folder); the console itself becomes installable | One code base for web and phone, and Google sign-in, passkeys and Web Push keep working as they are because Chrome draws the page. The R7 plan chose this instead of Capacitor (in its WebView Google refuses the sign-in and Web Push does not exist). Built in R7 (C62), live. |
| Skills (R7, R8, R8.1, R9, R9.1, R10) | Ten core skills; vision as an input box | An 11th core skill "Health & Wellbeing" and an on-device vision engine in Layer 2 | Owner decision 10 in the 11 Nov 2026 release plan, recorded in the R6.1 plan. The engine is built (R7, C63; R8's driver, `hands` and `digits`, C84), and so are R8's desk coaches (C86, C87) and the home camera's vision on the laptop (C88), and R8.1's workout coaches on the tripod phone (C91 to C95), live since 1 Dec 2026, and R9's kitchen coaches on the phone in your hand (C96 to C98, with the one-photo driver and the `measure` task), live since 2 Dec 2026, and R9.1's kitchen-camera coaches on the home laptop (C100 to C103, with `measure` and `objects` on the laptop), live since 2 Dec 2026, and R10's six care checks on the phone in your hand (C104 to C109, with `digits` v2 and the phone's motion sensor), joined, live since 3 Dec 2026. |

## 3. Component catalogue

One card per component, grouped by layer. Every card has the same 11 fields. "Where in the code"
names folders and files under `src/jarvis/` (console modules are in `src/jarvis/api/static/`);
"Data it keeps" names Firestore collections without the `jarvis_` prefix. The check
`scripts/arch_coverage.py` fails if a package, console module, Scheduler job, outside service or
Firestore collection is missing here, or if a card or technology row is incomplete.

### Layer 1 — User Interaction

#### C01 · Web console

| Field | Value |
|---|---|
| Name | Web console (the "command deck") |
| What it does | The page you use JARVIS from on a laptop or phone: the chat, the dock of panels (in its order: Chat, Brief, Approvals, Activity, History, Memory, Integrations, Vault, Things, Notes, Privacy, Home, Faces, Vitals, Connectors, People, Book, Voice, Media, Construct, Helpers, Camera, Calls), the brain picker and the Night / Day looks. The dock fits every screen: the buttons keep their order, and the ones that don't fit (the last ones first) move into the **More** sheet, which lists exactly those. More appears only when something is behind it and lights up while one of those panels is open. Chat, Brief and Approvals never move for lack of room; but on a mid-size laptop screen (900 to 1180 pixels wide) the Approvals button is narrower than its name, so it moves behind More too, and More then shows its waiting count. Nothing scrolls sideways. It is written in plain JavaScript files that need no build step, and anything the server sends is shown as plain text, never run as part of the page. R8: the bar's editor (Edit the bar, Hide the bar, More's Put back) is C90; the Camera panel gains the Desk, Workout and Cameras panes (C85 to C87; R8.1's Workout pane is C91), and the deep links `?do=desk`, `?do=workout` and `?do=cameras` open a pane, never the camera. |
| Layer | L1 User Interaction |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/api/console.py` (serves the page and its content security policy), `src/jarvis/api/static/console.html`, `console.css` (base look, with the font faces), `console.js` (chat, brains, approvals, audit, conversations), `console-deck.js` (panels, dock buttons, ruler, radar), `console-dock.js` (fits the dock to the screen: buttons that don't fit move behind More, whose entries it builds from the dock since R7 I0), `console-fx.js` (surfaces, themes, motion), `console-3d.js` and `console-3d-scenes.js` (optional three.js scenes), `console-text.js` (shared text helpers), `console-helpers.js` (the Helpers panel's frame and tabs, R11; its four tabs are C60's); vendored three.js 0.187.0 in `static/vendor/` |
| Depends on | C02 HTTP API; every panel's own card |
| Data it keeps | No Firestore data of its own. The browser keeps small conveniences (the open conversation, look and layout). |
| Outside services | None directly (fonts and libraries are served by JARVIS itself, not loaded from another website) |
| Cost (₹ a month) | ₹0 |
| When it fails | A panel whose data can't be fetched shows a plain message and the rest keeps working. If the browser can't draw 3D (no WebGL2) the 3D scenes are skipped. A browser without pop-up sheets shows every dock button, wrapped onto more rows, and no More. The browser visual gate (C59) checks every panel, the dock and the More sheet at desktop and phone size. |
| Since | Slice 2 (before v0.5.0); Command Deck look Slice 5c (v0.5.2); the dock that fits every screen R6.1 (v6.1.0) |

#### C02 · HTTP API and sign-in

| Field | Value |
|---|---|
| Name | HTTP API, Google sign-in and request limits |
| What it does | The FastAPI application every client talks to: the `/v1` routes, Google sign-in for the listed owner accounts only, a signed session cookie (12 hours), a bearer token for the terminal and evals, per-client rate limits and body-size limits. |
| Layer | L1 User Interaction |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/api/` (`app.py` factory, `auth.py`, `identity.py`, `routes.py`, `ratelimit.py`, `body.py`, and the wiring files `feature_wiring.py`, `personal.py`, `home_wiring.py`, `r4_wiring.py`, `selfcheck_wiring.py`, `r6_wiring.py`, `r11_wiring.py`, and `startup_log.py`, the one "jarvis up" log line) |
| Depends on | C49 Configuration, C13 Brain core loop, C41 Document store |
| Data it keeps | No collection of its own; the user id is always derived on the server from the sign-in, never taken from the client. |
| Outside services | Google sign-in (OpenID Connect); Cloud Run (hosting) |
| Cost (₹ a month) | ₹0 (inside Cloud Run's free 2 million requests a month) |
| When it fails | A wrong or missing sign-in gets 401; over the limit (120 requests a minute per client by default) gets 429. Start-up refuses a production setting that is unsafe (no API token, a weak session secret, no owner e-mail). |
| Since | Phase 0 (API); Slice 2 (Google sign-in) |

#### C03 · Terminal client

| Field | Value |
|---|---|
| Name | Terminal client (`jarvis chat`, `jarvis serve`) |
| What it does | Lets an engineer talk to the brain from a terminal without a server (`jarvis chat --stream`) and starts the API (`jarvis serve`). |
| Layer | L1 User Interaction |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/cli.py` |
| Depends on | C13 Brain core loop, C16 Brain router |
| Data it keeps | Nothing of its own; in-memory session by default. |
| Outside services | The configured brain (Anthropic or another, see C16) |
| Cost (₹ a month) | The brain's own cost (see C54) |
| When it fails | Prints the error (the monthly limit, No-AI mode or the brain's own error) and carries on with the next line; an unknown `--brain` stops it with the list of configured brains. |
| Since | Phase 0 |

#### C04 · Telegram front door

| Field | Value |
|---|---|
| Name | Telegram front door |
| What it does | Chat with JARVIS from Telegram after a one-time pairing, and receive alerts there. Reversible approval cards get Approve / Decline buttons; irreversible ones are never approvable on Telegram ("waiting in the console for your approval and passkey"). Mail, Drive, documents, contacts and personal data stay off on Telegram unless you switch them on, because bot chats are not end-to-end encrypted; since R11.1 that includes the whole-inbox summary and an attached picture's research (private reads), and the photo import's face counts (the home switch). A calendar batch, its undo and a re-plan card show their first line, written by code (how many, the dates), and "Open JARVIS to see the full list and approve it", never a button. |
| Layer | L1 User Interaction |
| Skill | Communication |
| Where in the code | `src/jarvis/telegram/`, `src/jarvis/api/telegram.py`, `src/jarvis/notify/telegram_out.py`, `console-telegram.js` |
| Depends on | C13 Brain core loop, C28 Tool gateway, C46 Alert policy |
| Data it keeps | `telegram/{uid}` (the pairing), `telegram_users/{telegram id}` (reverse look-up), `telegram_pairing/{uid}` and `telegram_pairing_tries` (one pending 8-character code, 10 minutes), `telegram_updates/{update id}` (kept 48 hours, so a retry is a no-op), `telegram_alerts/{uid}_{day}` (alert counters, 3 days). |
| Outside services | Telegram (Bot API, webhook with a secret token) |
| Cost (₹ a month) | ₹0 (Telegram's bot API is free); each chat turn costs a normal reply |
| When it fails | Anyone but the paired owner gets no reply and is audited. If Telegram is down, alerts still go to Web Push (C47). Off or unpaired: the console says how to switch it on. |
| Since | R1 (v1.0.0) |

#### C62 · Phone app and the phone's door (R7)

| Field | Value |
|---|---|
| Name | Phone app and the phone's door (R7) |
| What it does | Built in R7 (joined; live). A small Android app (one package name, the only one the server accepts) whose main screen is this console drawn by Chrome full screen with no browser bar (a Trusted Web Activity), plus a few native parts: the "Talk to JARVIS" tile and shortcuts (Talk, Camera, SOS, Set-up), alerts sorted into Urgent, Alerts and Nudges by each notification's kind, Health Connect (C64), the SOS screen (C65) and one DigiLocker folder you pick. The console is installable (a web app manifest with three shortcuts and a share target) and JARVIS is in Android's share sheet: a shared photo, PDF or text waits in this browser's share tray until you press Look at it here (on the device only), Ask the AI, Add to my vault or Attach. A phone is linked once with an 8-character code (made on the laptop after a passkey or a fresh Google sign-in; 10 minutes, once, 5 tries) and a P-256 key that never leaves the phone's secure hardware; afterwards it reaches JARVIS only through four signed routes (hello, health, inbox, sos) that can never read a conversation, the vault or mail, approve anything or call a tool. A launch address only opens a screen: the microphone and the camera always wait for your tap. The app lock asks for your passkey after 5 minutes away; it turns on by itself once a passkey was added from the app, is bound to the phone by a signed `r7_dev` cookie, and the laptop can switch it off or unlink the phone at any time; "Sign out everywhere" ends every session within seconds. The camera button beside the paperclip in the chat box is NOT built (it would change the composer's look). | |
| Layer | L1 User Interaction (and cross-cutting security) |
| Skill | Platform; Security Advisor (the door, the app lock) |
| Where in the code | `src/jarvis/mobile/` (`ports.py`: the four server parts' contract, the door's routes, D21's never-locked list; `contract.py`: the phone's signed request and its one JSON form), `src/jarvis/phone/` (Part C: `service.py` the link and unlink, `door.py` the door's checks in order, `handlers.py` hello and inbox, `applock.py` the app lock and the `r7_dev` cookie, `store.py`, `privacy.py`, `part.py`), `src/jarvis/api/phone.py` (/phone/link, /phone/v1/{hello,health,inbox,sos}, /.well-known/assetlinks.json, /v1/phone, /v1/phone/link-code, /v1/phone/{id}/unlink, /v1/session/{app,here,lock,unlock,end-all}), `src/jarvis/api/app_shell.py` (Part A: /manifest.webmanifest, /static/icons/<name>, /app/share/sw.js, /app/share/in, /app/status), `src/jarvis/api/r7_wiring.py` (the parts, their tools, jobs, phrases, brief and sleep line, privacy rows, the door's handler registry, the app lock's slot, the body caps, the services only one part may offer), `src/jarvis/api/mobile_status.py`, `src/jarvis/webpush/service.py` (alert targets), `scripts/app_icons.py` (draws the icons); the console's `console-r7.js` (loader), `console-r7-links.js` (launch words), `console-r7-share.js`, `console-r7-share.css` and `static/app-share-sw.js` (the share tray and its worker), `console-sw.js` (the Talk action, a tap handed to the open window), `console-r7-phone.js`, `console-r7-phone.css` (Integrations → Phone app), `console-r7-lock.js` (the unlock cover); `android/` (Part E, the Gradle project), `scripts/apk_check.py`, `.github/workflows/android.yml`; `tests/fixtures/r7/phone_vectors.json` and `docs/plans/r7-integration/phone-contract.md`; evals `evals/r7/` (`shell.py`, `phone.py`, `contract.py`, `needles.py`) | |
| Depends on | C01 Web console; C02 HTTP API and sign-in; C47 Web Push; C52 Permissions and passkeys (the purposes `phone_link` and `device_unlock`); C64 and C65 (the door's health and sos routes) |
| Data it keeps | `phone_link/{uid}` (one pending link code: its hash, expiry and tries; 10 minutes), `phone_devices/{uid}` (at most 3 phones: id, model word, public key, package, signing fingerprint, linked and last seen, app version, what the app may do; and `lock {on, keys}`, whether the app lock is on and the passkeys added from the app; until unlinked). Cookie: `r7_dev` (HttpOnly, Secure, SameSite Lax, about 400 days, signed for this owner: which browser is the phone app's; "Sign out everywhere" does not clear it, only clearing Chrome's site data does). Only in this browser: the share tray (Cache Storage `jarvis-share-v1`, each item at most 24 hours, cleared on sign-out) and the app flag. The phone keeps its key in its secure hardware and the SOS numbers sealed for its offline SMS screen; Chrome keeps the session cookie and passkeys. Privacy row: Linked phones. | |
| Outside services | None |
| Cost (₹ a month) | ₹0 (the Android CI is free for a public repository) |
| When it fails | A part whose setup fails is left out ("setup failed") and the others still run. Every failed check on a signed request is a bare 401 (404 for an unknown route, 503 when the phone store can't be read), logged by the check's name and never audited, so a flood cannot fill the audit. If Chrome's check of the site and the app fails, its address bar shows and everything else works. An app-lock check that fails answers 503 and never opens; writes the page sends by itself (the brief seen, the show's beat, a photo import step) never count as you being there. A shared item that is not a JPEG, PNG, WebP or PDF, an eleventh item or one over 10 MB is refused in plain words. | |
| Since | R7 (v7.0.0): I0 the joins, Parts A, C and E the app, the door and the lock, I1 the joins between them |

#### C78 · Phone calls on the phone (R18)

| Field | Value |
|---|---|
| Name | Phone calls on the phone (R18) |
| What it does | Built in R18 (Part D, joined at I1, v18.0.0; live; the Android build is compiled in CI but not yet tried on his phone). The JARVIS phone app (C62), version 18.0.0 (versionCode 2), places, answers and ends calls from his own number on the cloud's signed commands; the call's sound reaches the laptop over Bluetooth through Phone Link. The cloud reaches the phone only by Web Push, so a command goes in two steps (`phone/calls.py`): it is signed and put in the phone's outbox (in memory), and a doorbell push of the kind `call_command`, a plain sentence that never carries a number or a name, makes the app ask the door, POST /phone/v1/calls (the door's fifth route, checked like every door request; it may wait up to 25 s for a command; the app also asks on every call-state change and when it opens). A command (`phone/calls_wire.py`, the app's `Calls.kt`, with shared test vectors) is `call.dial`, `call.answer`, `call.end`, `call.route` or `call.card`, signed with ECDSA P-256 by a key made at each start (`CommandSigner.ephemeral()`, I1: the door's every answer carries the key); the phone acts on one only when it verifies, names this phone, is fresh, lives at most 15 minutes and was never acted on. A dial is queued only while his approval is live for that call, number and owner (A1's `live_until`, which spends nothing), at most 2 minutes after the engine's gate took it; the app dials with Android's `placeCall` while the command is fresh, and when Android holds a background dial back it shows "Tap to let JARVIS call (the card's name)". The app reports only JARVIS's own calls (`CallMachine.kt`: dialling, ended; a ringing call only while answering missed calls is on, its number only when the cloud asks) and the result of each command; events have strict shapes, at most 8 a request, a retry is not delivered twice and an old one is dropped. A call card waiting for his tap is also on the phone: Approve first asks him to unlock it, and a number never called before (or his passkey in force) opens the console's Calls panel for the passkey; Decline needs no unlock. Its permissions, each only after his tap on the first-run screen: place calls, answer and end calls, the phone's state, and the call log only for answering with a saved-contacts rule (Android gives the caller's number only then). That screen says what the app never does: hear a call through the phone, read his call log or contacts, or call anyone without his tap. |
| Layer | L1 User Interaction (the phone; L6 for the cloud's commands) |
| Skill | Communication |
| Where in the code | `src/jarvis/phone/calls.py` (`PhoneCalls`: the outbox, the doorbell, the dial's check, events in, `OwnerPhoneLink` for the engine), `src/jarvis/phone/calls_wire.py` (the commands and the door's body byte for byte, `CommandSigner`), `src/jarvis/phone/part.py` (the phone part offers `phone_calls`), `src/jarvis/mobile/contract.py` (the door's signed path), `android/core/` (`Calls.kt`, `CallMachine.kt`), `android/app/src/main/AndroidManifest.xml` (the four permissions, the calls screens and receivers), `android/app/` (its `calls` package: `CallActions.kt`, `CallsLink.kt`, `CallsWake.kt`, `CallNotices.kt`, `CallTapActivity.kt`, `CallDecisionReceiver.kt`, `CallStateReceiver.kt`, `CallsAccess.kt`, `CallsSetupActivity.kt`, `CallsLauncherActivity.kt`, `CallsStore.kt`), `android/version.properties`; `tests/fixtures/r18/phone_calls_vectors.json`, `tests/test_r18_d_phone_calls.py`, `docs/plans/r18-calls/INTEGRATION-D.md` |
| Depends on | C62 Phone app and the phone's door (R7); C47 Web Push; C74 Calls: cards, approvals, limits and records; C75 Call engine, hub and live listening; C52 Permissions and passkeys |
| Data it keeps | Nothing new in Firestore: the outbox, the event ids seen and the command key live in the server's memory (gone at a restart, like a call). On the phone, in the app's own private preferences (never backed up): the cloud's public command key, what the last door answer said about answering, the call machine's one line (a caller's number only while the phone rings), the events not yet taken and the commands acted on, by id, until they expire. |
| Outside services | Web Push (the doorbell `call_command`; on the phone, the app's own "Calls" notification channel) |
| Cost (₹ a month) | ₹0 (calls are on his own plan; Web Push is free) |
| When it fails | No phone part (mobile off) → nothing can be dialled; a dial without a live approval is never queued (also when the check fails); a dial the phone couldn't place (`refused`, `no_permission`, `expired`, `no_phone`) ends the call at once; Android holding a dial back → the "Tap to let JARVIS call" notification, until the approval runs out; a lost push only delays a command; the engine failing to take an event → 503, and the phone's retry arrives; an event too old or from the future is answered, never delivered; answering off → an incoming number is dropped on arrival; a command that doesn't verify is never acted on. |
| Since | R18 (v18.0.0): I0 the commands and events in the protocol; Part D the cloud half and the app; I1 the join (the door's fifth route, the command key made at each start, the phone's Approve and Decline) |

#### C90 · Your bar, your way (R8)

| Field | Value |
|---|---|
| Name | Your bar, your way: the bar's editor (R8) |
| What it does | Built in R8 (I0's layout model, Part I the editor, joined at I1, v8.0.0; live since 1 Dec 2026). Every item of the console's bar can be moved, taken off the bar into More and put back, and the bar itself can be hidden. **Ways in** (never a new button on the bar): a right-click on the bar ("Edit the bar"), a long-press on touch, Ctrl + Shift + . and the "The bar" line of the Appearance menu. **On a laptop** the bar is edited in place: drag an item (a move of 8 px starts a drag, Esc puts it back), or click it for Move left, Move right or Move to More; its × (or Delete) takes it off the bar into More; Shift + arrow keys move it. The editor's toolbar has Hide the bar, Reset to default (with Undo) and Done. **On a phone** (narrower than 900 px) the bar is edited as a list in a sheet, top first. **More keeps its old behaviour**: it shows only when tabs overflow or he took one off the bar, and its sheet then lists them with Put back. A hidden bar leaves a slim handle; Ctrl + . shows it again. Chat can never leave the bar, and Reset to default puts the shipped bar back. **The layout** (`console-dock-layout.js`, pure: `parse`, `apply`, `isDefault`, `move`, `toMore`, `fromMore`, `hide`, `serialize`) is `{v, order, more, hidden}`: `apply` drops ids the console no longer has, adds a tab a later release brings at the end of the bar and never loses an item; anything it can't read gives the shipped bar. Only the editor (`console-dock-edit.js`) reads and writes it, on this device; `console-dock.js` draws what it is given (`JarvisDock.arrange`). With no saved layout the editor draws and writes nothing, so the 1920 px bar stays exactly the shipped one. Nothing is asked of the server. |
| Layer | L1 User Interaction |
| Skill | Task & Productivity |
| Where in the code | The console's `console-dock-layout.js` (I0: the layout model), `console-dock-edit.js` (Part I: the editor, its ways in, the phone's sheet, the handle), `console-dock-edit.css`, `console-dock.js` (`arrange`: draws his order, More and the hidden bar); tests `tests/test_r8_i_dock.py`, `tests/browser/test_r8_dock_edit.py`, `tests/browser/test_dock_fit.py` |
| Depends on | C01 Web console (the bar and More) |
| Data it keeps | Only in this browser: the bar's layout (`localStorage` `jarvis_dock_layout_v1`: the order, the items in More, hidden or not). Nothing on the server. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | A layout this browser can't read → the shipped bar. A tab the console no longer has is dropped from the layout; a new tab appears at the end of the bar. Chat and More can't be taken off. Each device keeps its own layout, so another device shows its own (or the shipped) bar. A browser that blocks storage keeps the shipped bar. |
| Since | R8 (v8.0.0): I0 the layout model; Part I the editor; I1 the join |

#### C91 · The Workout pane on the tripod phone (R8.1)

| Field | Value |
|---|---|
| Name | The Workout pane: the tripod phone's full-screen session, its setups, recordings and body lines (R8.1) |
| What it does | Built in R8.1 (builder E's pane; the setups, the recordings and the body lines at I1, v8.1.0; live since 1 Dec 2026). Camera → Workout (`console-coach-workout.js`, mounted through the Camera panel's mode hook), on a phone on a tripod 2 to 3 metres away. **Before the first session**: Check my position and Check the space, each a short look (about four seconds) with the space check (C92), which keeps nothing. **The picker**: twenty sessions in four kinds: Strength (warm-up, squats, push-ups, lunges, curls, presses and jacks, plank, band work, kettlebell swing), Flow (yoga, single-leg balance, Pilates, tai chi, dance), Dynamic (shadowboxing, agility, jumps, handstand) and More (partner stretch, six-minute walk, sit to stand, meal pace); the coaches are C92 to C95. **A session** starts only from a tap: the front camera (the screen faces him as his scoreboard), this phone's switches at the workout spot in Cameras (C85, read again every minute), then the driver (C84) with that session's coaches; it fills the phone's screen. Counts and times are big tiles readable from 2 to 3 metres, a score a meter, a tip a card, a checklist a list; the browser's own voice says each new count and tip, then a new pause reason such as "Come down now." so it is the one heard (Voice off mutes all but the safety lines, below); with more than one body in view the screen shows the body with something to keep, else the one alone in view (`pickBody`, the R8.1 review). Pause stops the camera and keeps the counts; Resume needs a tap; Stop or Back keeps each body's tally (`POST /v1/coach/results`, up to four bodies: counts, times and scores only). It follows everyone in view, or only him after "track me" (C89); one named person needs the home camera, so the phone starts nothing then. **Setups** (each session's choices reach only its own coaches, on each Result, through `live(..., {setup})`): handstand "A wall behind me" or "A spotter with me" (never started without one); shadowboxing his front foot, or Skip; agility 2 to 12 marks tapped on the picture in running order (Undo, Done: start); partner stretch "My partner agrees: start" (that session follows everyone and keeps only his own tally, as `me`: the body taken as his first, `hisOnly`); six-minute walk the course length he types, 1 to 100 metres; tai chi and dance "Follow my recording", or "Record it now" (or "Record it again"). **Recordings**: a coach's recording comes back in its tally (of the body recorded longest, `longestRecord`), is joined from chunks of 100 rows and saved with `PUT /v1/coach/routines/{rid}` (`tai-chi-1`, `dance-1`) as joint angles only, never posted as a result; the end line says whether it was kept. **The band's anchor**: he taps it once on the picture; every half second the pane compares that small area (16 brightness numbers, in memory only) with how it looked and says at once when it is out of sight. **Body lines** (the approved mockup's "Body lines only"): the pane's own reader, `body-lines`, keeps only the newest points of each followed body in the page's memory and draws them as lines (bones, joints and the head; scaled by the frame's aspect, mirrored for the front camera), captioned "Body lines only · the picture stays on this phone"; a body unseen for a second is no longer drawn, the points go when the look pauses or ends, and the partner stretch draws none. The picture itself shows only while he taps the band's anchor or the agility marks. **Safety**: "Stop if anything hurts." and "Handstands only with a wall or a spotter." on the picker and every session screen; a battery at 20 % or less, not charging, says so. Never a picture, a point or a box leaves the phone. R9 (row 400, the owner's G58 answer): this pane's speech goes through the one speak helper (C99), so the handstand's three safety lines, "Come down now." among them, are said even with Voice off; a count or a tip is still said only with Voice on. |
| Layer | L1 User Interaction |
| Skill | Health & Wellbeing |
| Where in the code | The console's `console-coach-workout.js` (the pane: the two checks, the picker, the setups, a session, the recordings, the band's anchor, the body lines; `fingerprint`, `anchorMoved`, `bodyLines`, `routineBody`), `console-coach.css` (the pane's `.r8-wo` styles), `console-camera-panel.js` (the Camera panel's mode hook), `console-vision.js` (`live` with a session's `setup` on each Result); `src/jarvis/api/coach.py` (the routes it calls); tests `tests/browser/test_r81_workout_pane.py`, `tests/test_r81_i1_join.py`, `tests/fixtures/r8/driver.mjs` |
| Depends on | C84 Vision engine v2 and its models (the driver, `pose`); C63 Camera and vision engine (the camera's one door); C85 Camera setup and the no-cloud check (this phone's switches); C89 Tracking everyone or one person (the target, whose results are kept); C92, C93, C94 and C95 (the coaches); C87 (the registry and the shared geometry) |
| Data it keeps | Nothing of its own: each body's tally goes to `coach_results` (C89) and his tai-chi and dance recordings to `coach_routines` (C93). Only in the page's memory while a session runs: the newest points of each followed body for the body lines and the band anchor's 16 brightness numbers. Never a picture, a point or a box. |
| Outside services | None (the browser's own voice speaks the counts) |
| Cost (₹ a month) | ₹0 |
| When it fails | The browser blocked the camera → the pane says how to allow it, then Try again; this phone's camera or its room switched off in Cameras → nothing starts, or the session ends within a minute and says so; the target is one named person → "Following one named person needs the home camera." and nothing starts; the camera stopped under it (cameras off, the page hidden) → paused with the counts kept, and only a tap resumes; a tally that can't be kept → dropped, never repaired; a recording that can't be kept → the end line says so and it must be recorded again (no retry). A pose model file whose bytes don't match its pin (C84) → it is never loaded, so no session can look. The body lines have no amber bone for a tip and no upright ghost. |
| Since | R8.1 (v8.1.0): builder E the pane; I1 the setups, the recordings and the body lines |

#### C99 · The Kitchen pane (R9)

| Field | Value |
|---|---|
| Name | The Kitchen pane: Camera → Kitchen, Helpers → Kitchen's new sections and safety lines always spoken (R9) |
| What it does | Built in R9 (I0's tab, deep link and one speak helper; builder E's pane from the four mockups the owner approved on 1 Dec 2026; joined at I1, v9.0.0, with a smoke run of A to D's real modules through it; live since 2 Dec 2026). **Camera → Kitchen**: the Camera panel's seventh tab, the tabs laid 4 + 3 (Look, Results, Cameras, Wardrobe; Desk, Workout, Kitchen); opened by the Camera tab, the deep link `?do=kitchen` (it opens the pane, never the camera), Helpers → Kitchen's "Log a meal" and "Jarvis, log my meal" (registered with the console's own voice commands: it opens the pane and puts Log a meal's Start in focus, never a photo by voice). **The picker**: "Pictures stay on this device." and, the first time, that meal suggestions learn from his own confirmed meals and until then come from a starter list of Indian regional cuisines, the ones he picks in Helpers → Kitchen first (later: today's meals and their rough kcal, with Open in Helpers); eleven coaches in three groups, each a row with Start: Meals and labels (Log a meal, Plate check, Scan a label; C96, C97), Pantry and shopping (Fridge or pantry photo, Basket mix, What's in this jar?, "Live · spoken"; C97) and Measure and check (Fill level, Ripeness, Trim yield, Browning, Door seal check; C98). The pane asks the server nothing until its tab is shown. **A coach** fills the phone's screen, as a Workout session does: the camera starts only from the Start tap (the camera's one door, the "Camera on" chip), "Take the photo" copies one frame into the pane's own canvas and stops the camera; Choose a photo or Type it instead; the photo is looked at through the one-photo driver (C98) and read through its tally; "Is this right?" with Confirm, Correct and Retake (nothing is kept before Confirm, Save or Add, and the photo is emptied on Confirm, Retake or Back); a photo it can't read shows the coach's own words, numbered fixes, Retake, Type it instead or Choose a photo, and "Nothing was kept from this photo.". Each coach's card: the dish's top five from his own meals and the portion (Half, Usual, Large, Double), the numbers after Confirm from the server; the plate's five sliders beside the guide with its source; the label's fields, each fixed by one tap and typing; the fridge's proposals to tick ("Add n to the pantry"); the basket's mix with his ticks and group changes; the jar's spoken words and a big Stop; the fill level's bottles (set up once: a photo empty, a photo full, how much it holds, its name), a reading in ml, his typed amount winning, and the drink since the last reading offered as glasses for the water count on his tick, with Undo; ripeness with the fruit and an optional white tap; trim's before and after and optional weights; browning's score and minutes; the door seal's four sides. **The paid check** ("Ask Claude about this dish", and the seal's look): the price card is read first and the button shows the computed price (about ₹0.03 on the fast brain); a tap shows the amber confirm card (the photo leaves once and is not kept; the server's own words; "Pictures sent from this device today: n"); only "Send once" sends the photo, redrawn as a JPEG through R7's one picture door, which counts it (C63); a refused card offers nothing; the names come back as suggestions he picks. **Helpers → Kitchen** gains Meals today (each meal's time, slot, portion and rough values, Remove; "Today so far" with the USDA label and "No targets: this shows what you ate, not what you should."; Log a meal, Type a meal), Plate balance (his newest plate check beside "My Plate for the Day", its source named, the sliders to fix it, Save), and the pantry's Running low and Use soon markers with the rule in words (a quarter or less; best-before 2 days away or less; "If in doubt, throw it out."), an item's level and best-before day, and "Take a pantry photo"; a section whose route is off is left out. **Safety lines always spoken (row 400, the owner's G58 answer)**: `console-voice-safety.js` is the one way a pane speaks a coach's words through the browser's own voice: a line in its safety list (today the handstand's three, "Come down now." among them) is spoken even with Voice off, because he may not be able to read the screen; any other line only with Voice on; a caller can't mark another line as safety. The Kitchen pane and the Workout pane (C91) speak only through it. R9.1: Camera → Kitchen opens on the kitchen camera's section, with Photo coaches beside it (C103); the boil-over warning and the lost-pot line join the safety list; the pane's and the pantry's amber chips use the console's `data-status` (D15). R10: the Camera panel's tabs are laid 4 + 4 with Care the eighth (C109). |
| Layer | L1 User Interaction |
| Skill | Health & Wellbeing |
| Where in the code | The console's `console-coach-kitchen.js` (the pane: the picker, the photo, "Is this right?", "Can't read this one", the paid check, the kit its parts use, "Jarvis, log my meal"), `console-coach-kitchen-meal.js` (Log a meal, Plate check, Scan a label, Fridge or pantry photo, Basket mix, What's in this jar?), `console-coach-kitchen-measure.js` (Fill level, Ripeness, Trim yield, Browning, Door seal check), `console-kitchen.css` (places only: the console's own classes and tokens), `console-helpers-kitchen.js` (Helpers → Kitchen's new sections), `console-camera.css` (the tabs 4 + 3), `console-voice-safety.js` (row 400: `SAFETY_LINES`, `isSafety`, `shouldSpeak`, `speak`), `console-camera-panel.js` (the Kitchen tab), `console-r7-links.js` (the Kitchen deep link), `console-r7-send.js` (the picture door's `kitchen`); `src/jarvis/api/console_r9_assets.py` (every R9 console file in the console's allow-list); tests `tests/test_r9_e_pane.py`, `tests/browser/test_r9_kitchen_pane.py`, `tests/browser/test_r9_i1_smoke.py` |
| Depends on | C96 Meal log and dish learning, C97 Labels and pantry stock and C98 Kitchen measures (the coaches and their routes); C63 Camera and vision engine (the camera's one door and R7's picture door); C60 Helpers (Helpers → Kitchen); C91 The Workout pane (row 400); C06 Voice loop in the console (its voice commands); C01 Web console |
| Data it keeps | Nothing of its own: confirmed meals, dishes, products, containers, stock, glasses and tallies go through C96 to C98's routes. Only in the page's memory while a coach is open: the photo (at most 1,600 pixels on its long side), until Confirm, Retake or Back, and a fill level's or browning's reference numbers. The picture door's count of pictures sent today stays in this browser, as R7's does (C63). |
| Outside services | None (the paid dish check is C96's) |
| Cost (₹ a month) | ₹0 (the paid dish check's price is C96's, shown on its button and confirm card) |
| When it fails | The browser blocking the camera → "The browser blocked the camera for JARVIS. Allow it for this site, or choose a photo instead."; a camera that doesn't start → choose a photo; a coach whose tool can't load on this device says so. A photo a coach can't read → its words, the fixes and nothing kept. No-AI on, the monthly limit reached or no brain that sees → the paid check shows the server's words and offers nothing; a used or old card fetches a fresh one. A label the server's rules refuse says which number to fix (C97). With `/v1/kitchen` switched off, Helpers → Kitchen leaves its R9 sections out and reads as R11's. With Voice off only a line in the safety list is spoken. Not shown: "Earlier today", "your usual" and the fill level's history (no history read in R9); a plate check is kept as a coach result, not on the meal itself; A's dish line says "Looked at on this phone" on a laptop too. |
| Since | R9 (v9.0.0): I0 the tab, the deep link, the stubs, the allow-list and the one speak helper (S16); builder E the pane, Helpers → Kitchen's sections, the tabs 4 + 3 and row 400 in the Workout pane; I1 the picture door's `kitchen`, the plate guide, the water count with Undo, "Jarvis, log my meal" and the smoke run of the real modules |

#### C103 · The Kitchen camera section and the set-up page (R9.1)

| Field | Value |
|---|---|
| Name | The Kitchen camera section: Camera → Kitchen → Kitchen camera, the boil-over banner, Helpers → Kitchen's tiffin lists and step tags, the local phrases, the routes and the laptop's set-up page (R9.1) |
| What it does | Built in R9.1 (I0's routes, hooks and phrases; builder E's section from the four mockups the owner approved on 2 Dec 2026; builder F's laptop page; joined at I1 with a smoke run of the joined app on made-up views, v9.1.0; live since 2 Dec 2026). **The Kitchen pane's two-way choice**: Camera → Kitchen opens on "Kitchen camera" (the default) beside "Photo coaches" (R9's picker and coaches, unchanged, C99); a meal's ways in open Photo coaches, the kitchen camera's phrases open the Kitchen camera; with no kitchen camera on the server the section hands over to Photo coaches unless he chose. **The section takes no pixels**: the kitchen camera is read on the home laptop and only views (numbers and fixed words) reach it, so it calls no camera door. Top to bottom: the promise (its pictures stay on the home laptop; it looks only while a coach runs, only inside his spots, and records nothing); the camera's row (a chip, a dot and words: watching and how many frames a second, seen when, switched off and why, the no-cloud check not passed, coaches not allowed) with Switch off or Open Cameras, or "No kitchen camera yet" with its three steps; **Set-ups on the home laptop** (the counts only, marked at `localhost:8098/kitchen`); **six coaches**, each with its chip, one line and its own Check (tiffin, lid clips), Start or Stop; prep and cooking steps ask which saved recipe, and a first prep start gives its first 8 ingredients spots 1 to 8; "This is an extra warning only. It is not a fire or gas detector." always under Boil-over watch; **What they found**: the tiffin and the lid's clips as drawn maps named from **his list** (Confirm, It's there or It's missing; It's shut or It's open), the prep ticks (Seen, You ticked, minutes, Done), the batter's rise with its trend chart ("The rise so far"), Boil-over watch (Calm, Lid on, Can't see, Warning; Keep watching · 1 hour more; Stop) and **Cooking steps** ("Step 3 of 6", Back, Next, Repeat the step; "Watching" only when the gate passed and the recipe has a camera step, else voice-guided, and the screen moves to the laptop's step only forward). A line from the laptop is shown only when it is one of the kitchen camera's fixed words; every place is named from his list or recipe, else "Compartment n", "Clip n", "Bowl n". **The boil-over banner** sits above every panel (`role=alert`, it never closes by itself; Dismiss, Not boiling over, the extra-warning words, "JARVIS never controls the stove."): the warning and the lost-pot line are spoken **through the one speak helper even with Voice off** (C99, row 400; both lines joined its safety list in R9.1), at once and every 20 s while they last, at most 3 times; **the watchdog** says "I can't see the pot now. Please watch it yourself." when no new boil-over view came for 10 s (after a 10 s grace for the laptop to open its stream). "Lid on", "Your batter has doubled." and the steps follow its own Voice on / Voice off switch. While a boil-over or cooking-steps session runs and the section is open, the screen stays awake (Screen Wake Lock) and polls `GET /v1/kitchen/camera/live` every 2 s; it polls only while it is open and a coach runs. **Local phrases** (no AI; they work with the AI off): "check the tiffin", "check the clips", "watch the pot", "stop watching the pot", "Jarvis, next" (the single word only after "Jarvis"), "go back a step", "repeat the step"; each opens the section first, so no phrase starts a look the screen can't see stop. **Helpers → Kitchen** gains **Tiffin lists** (items from the fixed list or his own words, each to a compartment or a spot beside; Save list, Check the tiffin now, New list) and **What the camera looks for** (each saved recipe's steps, each one event; Save); both are left out when the kitchen camera's route fails. His words are shown as plain text, never obeyed. **The routes** (`/v1/kitchen/camera`: the camera, lists, plans, tags and sessions; `/live`; start and stop a session; put and delete a list; put a prep plan; put a recipe's step tags; his answer; "Not boiling over"): owner only, `no-store`, bodies of at most 16 KB, writes limited per owner, errors in plain words. **The set-up page on the laptop** (ADR-71; D3: on the home laptop only): `localhost:8098/kitchen`, beside the Faces page on the laptop's own local app (127.0.0.1 only, its Host and Origin checks, the Faces code to sign in, a CSRF token on every write, never cached), in the console's colours and fonts (Night or Day from the laptop's own setting). Five tabs (Tiffin box, Clips, Prep bowls, Pot, Batter jar): "Take a still" shows one frame from the kitchen camera on that screen only, refused in plain words after "cameras off", with the camera or its room off or "never", or before the no-cloud check passed; held in memory for at most 10 minutes and dropped on save, Cancel or sign-out, never written, logged or sent. He drags or taps each mark (the arrow keys move a mark too); each save measures his marks on the held still into reference numbers (C100); a clip under 24 × 24 pixels is refused ("Too small in the picture: bring the box closer or use the main stream."). **R9's amber chips (D15)**: the Kitchen pane's and Helpers' pantry chips use the console's `data-status`, so an amber chip shows amber. **The Camera panel's header** (the R9.1 review): it says "Kitchen camera on" while the section shows the kitchen camera looking, as the approved mockup does, unless this device's own camera is live ("On"); the section tells the panel (`jarvis:kitchen-looking`). R10 (R9.1's follow-up, the owner's default): the Batter rise row has a small target choice (Doubled, the default; +50 %; +150 %; +200 %) in the console's own select, sent with Start, and the card and the spoken line follow it ("Your batter is up 150 %: your target."). |
| Layer | L1 User Interaction (the laptop's page: L6, the home bridge's local app) |
| Skill | Health & Wellbeing |
| Where in the code | The console's `console-coach-kitchen-camera.js` (the section: the camera's row, set-ups, the six coaches, what they found, the banner, its speech and watchdog, the wake lock, the phrases), `console-kitchen-camera.css`, `console-coach-kitchen.js` (the two-way choice, `CAMERA`, D15's `chip()`), `console-helpers-kitchen.js` (Tiffin lists, What the camera looks for), `console-voice-safety.js` (the boil-over and lost-pot lines in `SAFETY_LINES`), `console-voice-commands.js` (the kitchen phrases' ids); `src/jarvis/voice/commands.py` (`R91_PHRASES`), `src/jarvis/api/kitchen_camera.py` (the routes, `KitchenCameraApp`), `src/jarvis/api/console_r91_assets.py` (`R91_ASSETS`), `src/jarvis/helpers/kitchen/service.py` (a saved recipe's ingredient names and steps for the section), `src/jarvis/api/camera_spots.py` (a save answers with each camera's health); the laptop's page `src/jarvis/homebridge/kitchen_page.py` (`kitchen_routes`, `StillHolder`, `StillRefused`, `STEPS`), `src/jarvis/homebridge/local_page.py`, `src/jarvis/homebridge/static/kitchen.html`, `src/jarvis/homebridge/static/kitchen.js`, `src/jarvis/homebridge/static/kitchen.css` and the console's fonts with their licences in `src/jarvis/homebridge/static/fonts/`; tests `tests/test_r91_e_part.py`, `tests/test_r91_console_seams.py`, `tests/test_r91_kitchen.py`, `tests/test_r91_f_page.py`, `tests/browser/test_r91_kitchen_camera.py`, `tests/browser/test_r91_i1_smoke.py` |
| Depends on | C100 Kitchen camera on the home laptop (the camera's view, the set-ups' counts, the document, the coach part); C101 and C102 (the coaches, their views and tallies); C99 The Kitchen pane (the pane, the one speak helper); C60 Helpers (Helpers → Kitchen, R11's saved recipes); C06 Voice loop in the console (the local phrases); C08 Faces with consent (the laptop's local app and its code); C85 Camera setup (Switch off, Open Cameras); C01 Web console |
| Data it keeps | Nothing of its own: his lists, plans, step tags and sessions go to `kitchen_camera` (C100) through the routes; the tallies are C101's and C102's. Only in the page's memory: the held check results (the tiffin's and the lid's maps, until a new check) and the newest views. On the laptop's page: the still, in memory only, at most 10 minutes; his marks go to the laptop's set-ups (C100). Never a picture in the console. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (the 2-second poll runs only while the section is open and a coach runs, inside Cloud Run's free tier) |
| When it fails | No kitchen camera on the server (switched off, no token key) → Photo coaches. No kitchen camera yet → its three steps; the camera off, not allowed, not passed or the laptop offline → its row says which, and Start is refused in the camera's own words. The section speaks only while it is open: if he leaves Camera → Kitchen, polling stops and the warning reaches him by the push alone (the card says "Keep this screen open while the pot is on."). Back, Next and Repeat stay on the screen: the step number is not sent to the laptop. Held check results live in the page's memory, so after a reload only today's tally counts show. A still refused (cameras off, not allowed, not passed) says why; a camera that sends no picture says so; a mark too small is refused. The laptop's page has no Night / Day switch of its own. |
| Since | R9.1 (v9.1.0): I0 the routes, the hooks, the phrases, the two safety lines and the page's routes; builder E the section, Helpers' two sections and D15; builder F the laptop's page; I1 the join (the camera's shape and `/live`, R11's recipe names and steps, the step moving only forward, "Watching" only with a camera step, a save answering with health) |

#### C109 · Camera → Care (R10)

| Field | Value |
|---|---|
| Name | Camera → Care: the Camera panel's eighth tab, the person picker, the six checks' screens, Readings and Settings (R10) |
| What it does | Built in R10 (I0's tab, deep link, launch word and asset list; builder D's pane from the eight mockups the owner approved on 3 Dec 2026 with "go with the defaults"; joined at I1, which moved its calls to each check's own shape and smoke-ran the real use cases on made-up photos, v10.0.0; live since 3 Dec 2026). **Camera → Care** is the Camera panel's eighth tab, the tabs laid 4 + 4 (Look, Results, Cameras, Wardrobe; Desk, Workout, Kitchen, Care), a pixel pane, opened by the Camera tab and by the deep link `?do=care` (it opens the pane, never the camera). **Care's home**: "Pictures stay on this device. Only the numbers you confirm are kept." and "Not medical advice. Talk to your doctor about any care decision." on every Care screen; whose care, as the console's segmented control (Me and the people he added), with Add a person, Edit and a person's yearly yes when it is due; the six checks in two groups, each a row with Start that names whose check it is (Thermometer and Fall hazards for everyone; Sleep-study camera, Bed incline, Nebuliser and Skin under "For someone at home who uses one."); Readings (the chosen person's last 30 days: the thermometer's line, the newest NHS band line with its source, every reading and every check with Delete, asked first: "Delete this reading?" or "Delete this check?", then Delete or Keep it) and Settings (how long each kind is kept, the thermometer's unit, each person's and his own clinician's bed angle); and, here only, never next to a reading, "In an emergency, call 112 (India's Emergency Response Support System)." **Add a person**: name, relation, age group, an optional link to someone in Faces (it fills in the name, never the yes), the adult statement ticked by the person or the child statement by a parent or guardian, the server's own words when it refuses; Remove asks first, then the passkey. **A check** fills the phone's screen like a Kitchen coach (C99): the camera starts only from Start, "Take the photo" copies one frame into the pane's own canvas (at most 1,600 pixels on its long side, in memory only) and stops the camera, or he chooses a photo; the photo is looked at with `still()` and read through the check's tally; "Is this right?" with Confirm, Correct and Retake; the photo is emptied on Confirm, Retake and Back, and nothing is kept before Confirm. **The blur** (row 261's safeguard; the sleep set-up's photos too): before a photo is shown the pane runs R13's `face` and `objects` on it itself and draws a new canvas with every face (its box grown by a quarter) and every personal thing (a backpack, handbag, suitcase, laptop, phone, book, television or remote) pixelated; only that copy is shown, and if the blur can't run the photo is not shown at all ("Faces couldn't be blurred on this device, so the photo isn't shown. It is still looked at here, then dropped."). The boxes are never kept or sent. **Regions**: where a check needs several (the sleep set-up's cells, the skin's 80 areas, the mask's bands, a nebuliser part) the pane runs `measure` once a region on the same photo. **The bed incline's sensor**: the pane listens to the phone's motion only while Zero or Measure runs (it asks the browser's permission inside his tap where one is needed) and hands the samples to the tilt rule (C107); none is kept. **Requests**: only `/v1/care` and `GET /v1/faces` (link names and ids only), after sign-in; every body passes `numbersOnly` (numbers, flags, fixed labels and his short words, never a picture, a point or a box; a passkey proof only on the two passkey routes). **Skin** opens only through its door (C108). **Voice**: with "Speak replies: Always" on this device a result (the thermometer's proposal or refusal, the sleep set-up's verdict, the bed's angle, the skin result) is read through the one speak helper (C99); no Care line joins the safety list and no voice phrase starts a check. Names are his words, shown as plain text. Only the console's existing components, colours and fonts, Night and Day. |
| Layer | L1 User Interaction |
| Skill | Health & Wellbeing |
| Where in the code | The console's `console-coach-care.js` (the pane: Care's home, the kit its parts use, `numbersOnly`, `masked`, `look`, `skinDoor`, `say`), `console-coach-care-people.js` (Add a person, Edit, Readings, Settings and the skin check's screens), `console-coach-care-checks.js` (the thermometer, the fall survey, the sleep set-up, the bed incline with the motion sensor and the nebuliser), `console-care.css` (places only: the console's own classes and tokens), `console-camera-panel.js` (the eighth tab), `console-r7.js` (loads the pane), `console-r7-links.js` (`?do=care`), `console-voice-safety.js` (the one speak helper); `src/jarvis/mobile/ports.py` (`LAUNCH_WORDS`: `care`), `src/jarvis/api/console_r10_assets.py` (`R10_ASSETS`, in the console's allow-list), `src/jarvis/api/console.py`; tests `tests/test_r10_d_pane.py`, `tests/test_r10_console_seams.py`, `tests/browser/test_r10_care_pane.py`, `tests/browser/test_r10_i1_smoke.py` |
| Depends on | C104 People in Care (the routes, whose care); C105 to C108 (the checks); C63 Camera and vision engine and C84 Vision engine v2 (the camera's one door, `still()`, R13's `face` and `objects`); C52 Permissions and passkeys (the skin door's and the remove's passkey); C08 Faces with consent (the names to link); C99 The Kitchen pane (its pieces, the one speak helper); C01 Web console |
| Data it keeps | Nothing of its own: confirmed readings, people and settings go through C104's routes, skin through C108's door. Only in the page's memory while a check is open: the photo (at most 1,600 pixels on its long side) and its blurred copy, until Confirm, Retake or Back; the motion samples while Zero or Measure runs; the skin door's key for its 5 minutes. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | The browser blocking the camera → "The browser blocked the camera for JARVIS. Allow it for this site, or choose a photo instead."; a camera that doesn't start → choose a photo. A check whose tool can't load on this device says so; the blur that can't run shows no photo. No motion sensor → the photo way only. Without the token key → "Care can't keep anything here: this server has no key to seal it with." A refusal from the server is shown in its own words. Results are read aloud only with "Speak replies: Always" (Care has no Voice switch of its own). |
| Since | R10 (v10.0.0): I0 the tab, `?do=care`, the launch word and `R10_ASSETS`; builder D the pane, its parts and the blur; I1 each check's call shape, one skin result's Delete, "me"'s set-up in Settings, results read with Voice on, the smoke run and the four screens' scenes run |

### Layer 2 — Input Processing

#### C05 · Voice service

| Field | Value |
|---|---|
| Name | Voice service (speech in and out on the server) |
| What it does | Turns JARVIS's replies into speech with Google Cloud Text-to-Speech (British voices: Chirp 3: HD and Studio) and your recorded speech into text with Speech-to-Text v1 (language en-IN). Decides what may be read aloud, counts the free allowance and asks the spending gate before any paid call. Since R11.1 it asks for three alternatives, and adds this turn's hints (the names of your waiting and attached files as they are said, never with Documents on "Never", and nouns from your own messages) between the base list and your own words; the "Words to recognise" privacy card says what goes to Google as hints; `POST /v1/voice/transcribe` takes an optional `X-Jarvis-Session` header and answers with `alternatives`. What the microphone heard is then checked by C61's "understood as" step. Since R5.2 the owner's listening goes first to the engine his voice session chose (C81), on his laptop while its speech kit is healthy (C80), then to Google, then to the browser, and his corrections apply after listening; the session's comparison hears with Google alone (`google_only`). |
| Layer | L2 Input Processing |
| Skill | Communication |
| Where in the code | `src/jarvis/voice/` (`service.py`, `google_cloud.py`, `speakable.py`, `wav.py`, `catalogue.py`, `settings.py`, `commands.py`), `src/jarvis/api/voice.py` |
| Depends on | C54 Costs and the monthly limit, C14 Persona (wit level), C80 The kit's link and engine routing (R5.2) |
| Data it keeps | `voice_settings/{uid}` (voice, speed, wit level, words to recognise). Audio is never stored. |
| Outside services | Google Cloud Text-to-Speech, Google Cloud Speech-to-Text (as the service account, no key) |
| Cost (₹ a month) | ₹0 inside the free allowance JARVIS claims: 900,000 characters per voice type and 54 minutes of listening a month (90 % of Google's free tier). Above it about ₹2,857 per million characters (Chirp 3: HD) and ₹2.29 a minute of listening, counted against your monthly limit. |
| When it fails | If Google's speech can't be reached or isn't switched on, the console uses the browser's own voice and recognition (C06). A laptop kit that is off or slow is skipped without a word (C80). |
| Since | Slice 9 (v0.9.0); the laptop and the voice profile's routing R5.2 (v5.2.0) |

#### C06 · Voice loop in the console

| Field | Value |
|---|---|
| Name | Voice loop in the console (wake word, barge-in, mic off, sound devices) |
| What it does | Everything that listens and speaks in the browser: "Hey Jarvis" detected on the device, one capture pipeline for the microphone, talking over JARVIS to interrupt it (barge-in), a hard mic-off switch, local voice commands, the words-to-recognise editor, the choice of speaker and microphone, conversation pacing and sound cues. Since R5.2 the wake word runs the owner's own verifier or model when his laptop trained one (C82), and barge-in can check that it is his voice (C83). |
| Layer | L2 Input Processing |
| Skill | Communication |
| Where in the code | `console-voice.js`, `console-voice-mic.js`, `console-voice-capture.js` (with `voice-capture-worklet.js`), `console-voice-wake.js`, `console-wakeword.js` (openWakeWord models in `static/wakeword/`, run with the vendored onnxruntime-web 1.30.0), `console-voice-barge.js`, `console-voice-micoff.js`, `console-voice-speech.js`, `console-voice-pace.js`, `console-voice-conversation.js`, `console-voice-loop-browser.js`, `console-voice-loop-glue.js`, `console-voice-commands.js`, `console-voice-phrases.js`, `console-voice-devices.js`, `console-voice-devices-match.js`, `console-voice-devices-panel.js` |
| Depends on | C05 Voice service, C01 Web console |
| Data it keeps | Nothing on the server beyond C05's settings; the wake word never leaves the device. |
| Outside services | Google Cloud Speech-to-Text (through C05) or the browser's own speech recognition |
| Cost (₹ a month) | ₹0 (see C05 for speech beyond the free allowance) |
| When it fails | No microphone permission: the console says so and text chat works. Mic off is a hard lock: nothing is captured until you switch it back. |
| Since | Slice 9 (v0.9.0); wake word, barge-in, mic off and sound devices R5 (v5.0.0); his own wake word and the speaker check R5.2 (v5.2.0) |

#### C07 · Attached documents

| Field | Value |
|---|---|
| Name | Attached documents (paperclip and drag-and-drop) |
| What it does | Lets you attach up to 10 files to a message (your own settings: 10 MB each, 40 MB together, 4 pictures): PDF, Word, text, Markdown, CSV and, since R11.1, Excel (`.xlsx`, `.xlsm`, `.xls`: values only, never formulas or macros; hidden sheets are not read and are said; 50 sheets, 5,000 rows a sheet), PowerPoint (`.pptx`: slides and their notes), pictures (`.png`, `.jpg`, `.jpeg`: structure checked and camera and location data removed without decoding a pixel; at most 2,048 px a side), zip files (each member read as its own kind; a password, a bomb, a path that points outside, an archive inside or too many files is refused from the directory alone) and a whole folder (packed into one zip in your browser). The text is taken out in a separate process that can be killed (CPU, memory and time caps; every member of an Office file is scanned for a DTD first), split into chunks and searched; the file itself is thrown away. A picture is shown only to a brain that can see and never trains, only with the message it came with; a rupee estimate comes before a costly reply on a large file. |
| Layer | L2 Input Processing |
| Skill | Research & Intel |
| Where in the code | `src/jarvis/documents/` (R11.1: `sheets.py` with openpyxl and xlrd, `slides.py` with lxml, `archive.py`, `imagecheck.py`, `pictures.py`, `limits.py`), `src/jarvis/api/documents.py`, `console-attach.js` and C61's `console-r111-files.js` |
| Depends on | C13 Brain core loop, C28 Tool gateway, C52 Permissions |
| Data it keeps | `attachments/{id}` with its text chunks under it (kept with the conversation) and, since R11.1, `attachments/{id}/pictures/{01..04}` (a cleaned picture's bytes, at most 900 KB each, deleted with the attachment); the header's `waiting_owner` (the owner while the file waits to be sent, "" once sent). Waiting uploads older than a day are swept. |
| Outside services | None |
| Cost (₹ a month) | ₹0 for extraction; reading the text costs the brain's normal tokens |
| When it fails | A file that is too big, unreadable or of the wrong kind is refused in plain words; a busy extractor queues for up to 50 seconds, then says "busy". Never sent to a brain that may train on content. |
| Since | Slice 10 (v0.10.0) |

#### C08 · Faces with consent

| Field | Value |
|---|---|
| Name | Faces JARVIS may recognise, with consent |
| What it does | A registry of people JARVIS may greet or name in alerts. Nobody is enrolled by default; adding someone needs a fixed consent statement. Face pictures and face matching stay on the laptop (Frigate's face library); the cloud keeps only names, relation and consent records. Since R11.1 the laptop also groups unknown faces from your photos (C61, C39) and Faces shows "Unnamed groups": you name a group once (the same consent check; a child needs a parent's or guardian's yes; the laptop also refuses any person not on the consent list it was sent), or forget it; the crops are shown only on the laptop's own page. |
| Layer | L2 Input Processing |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/faces/`, `src/jarvis/api/faces.py`, `console-faces.js`; at home `src/jarvis/homebridge/faces.py` and the local page on the laptop |
| Depends on | C38 Home link, C39 Home bridge, C51 Keyring |
| Data it keeps | `faces/{uid}` (encrypted by JARVIS with the `faces` key). Face attempts stay on the laptop only: 72 hours for someone JARVIS doesn't know, 7 days for enrolled people and doorstep checks. |
| Outside services | Frigate (at home, never a cloud vision service) |
| Cost (₹ a month) | ₹0 |
| When it fails | With the laptop asleep a removal is delivered with the next heartbeat; the name stops resolving at once. A person not in the registry is "someone JARVIS didn't recognise", never a guess. |
| Since | R3 (v3.0.0) |

#### C63 · Camera and vision engine (R7)

| Field | Value |
|---|---|
| Name | Camera and vision engine (R7) |
| What it does | Built in R7 (joined; live); R13 added a second panel and R13.1 a third. Three panels see pixels: Camera, Camera → Wardrobe and Try-on's own photo check (See it on me: his full-length photo and a garment's photo, checked on the device for one person and for a face, sent only through the one door; the server cannot decode a picture). A frame is never stored. A wardrobe photo is kept only when you press Save, cropped to the piece, after a check for a person or a face that can miss (the check runs in the phone's page: the server cannot decode a picture, so a script holding the token can post a photo without it); the use cases of R8 to R10 receive results only (R9: the Kitchen pane is a fourth pixel pane, and its paid dish check's one photo goes through the same picture door, `kitchen`, and is counted; C99). The Camera panel (Look, Results, Cameras) looks at a photo or the live picture on the device itself: a frame is never stored and never leaves the device. One vision engine runs five tasks that see pixels (`text` with tesseract.js, `code` with zxing-wasm, `quality`, and `objects` and `pose` with MediaPipe Tasks Vision); the use cases of R8 to R10 receive results only (numbers, labels from fixed lists, read text). Keep sends only the result; a picture reaches the server only when you press Ask the AI about this photo (about ₹0.30, offered only when the brain answering sees pictures and No-AI is off), Add to my vault or Attach, all through one door that redraws every picture on the device (so no camera or location data travels) and counts "Pictures sent from this device today". A photo shared into the share tray can be looked at here too. "Jarvis, cameras off" (20 phrasings) locks this device's camera until a tap allows it (never the home burglar camera). The vision tools are Apache or MIT, served by JARVIS itself and pinned by hash: not ML Kit (its terms send usage to Google), no AGPL YOLO, no cloud vision. `pose` and `objects` say "not installed" until their two model files arrive. The camera button beside the paperclip is NOT built. R8 adds pose v2, `hands`, `digits`, the live driver and the setup test (C84), camera setup with off switches for every camera (C85) and the coaches (C86, C87). R10: Camera → Care is the panel's eighth tab, the tabs laid 4 + 4, a pixel pane opened by `?do=care` (C109). | |
| Layer | L2 Input Processing |
| Skill | Research & Intel; Health & Wellbeing (PLANNED 11th skill) |
| Where in the code | `src/jarvis/vision/` (`results.py`: the Result contract the browser and a home camera share; `store.py` kept results, sealed; `tools.py` the `vision_results` read; `privacy.py`; `assets.py` which tasks are installed; `part.py`: Part B and its `vision_sweep`), `src/jarvis/api/vision.py` (/v1/vision, /v1/vision/results), the vision files' route in `src/jarvis/api/console.py` (/static/vendor/vision/<release>/<name>: only what release `r7-1`'s MANIFEST.json lists with a matching SHA-256, checked again whenever the folder changes), `static/vendor/vision/` (the vendored engine files and their licences), `scripts/vision_assets.py` (fetches, pins and checks them); the console's `console-vision.js` (the engine's one port and its tasks), `console-r7-send.js` (the one door a picture takes), `console-camera.js` (the one place a camera is asked for), `console-camera-panel.js`, `console-camera.css`; eval `evals/r7/vision.py` | |
| Depends on | C01 Web console; C07 Attached documents (R11.1's picture path); C42 Document vault; C05 Voice service ("cameras off") |
| Data it keeps | `vision_results/{uid}_{date}` (results you pressed Keep on: task, time, device, numbers and labels, read text only if kept; sealed with `vision`; at most a set number a day; 90 days, swept each morning). Never a frame. Only in this browser: the camera-off switch (`localStorage`), its own privacy row "Only on this device: the camera-off switch". Privacy rows: Camera results; the camera-off switch. | |
| Outside services | None |
| Cost (₹ a month) | ₹0; Ask the AI about this photo about ₹0.30 a picture, only when you press it |
| When it fails | A result outside its task's schema is dropped. A vendored file whose bytes do not match its recorded sum is never served. The camera stops when the page is hidden, the panel closes, the screen locks or nothing used a frame for 10 minutes. Without the model files `pose` and `objects` say "not installed" while `text`, `code` and `quality` work. A picture this browser cannot read is refused in plain words. Read text is fenced as other people's words for the brain. | |
| Since | R7 (v7.0.0): I0 the port and the door, Part B the panel and the engine, I1 the joins |

#### C76 · Call speech and the language check (R18)

| Field | Value |
|---|---|
| Name | Call speech and the language check (R18) |
| What it does | Built in R18 (Part B, joined at I1, v18.0.0; live). A call's hearing and voice, in JARVIS's one call format (16 kHz mono PCM16, `calls/speech/audio.py`), over REST with httpx and no vendor SDK. The options (`calls/speech/catalogue.py`, `build.py`), in the order the check prefers them: the laptop's own models (R5.2's speech kit through `voice/calls_bridge.py`, registered at R5.2's join, C80; kit 1.0.0 has no Indian-language engine and no voice, C79); Google (Speech-to-Text v1 and Chirp 3: HD voices, reusing JARVIS's voice code, C05, and sharing its one free allowance); Microsoft Azure Speech's free tier F0 (with `azure_speech_key`: 5 hours of hearing and 0.5 million voice characters a month; it cannot bill, so it stops at its allowance; its short-audio API has no language detection); Bhashini (the Government of India's ULCA pipeline, with `bhashini_user_id` and `bhashini_api_key`; no published price, so its use is priced unknown, never ₹0, and a call counts it at Google's paid rate; its callback address must be on Bhashini's own domains); and Sarvam (paid: ₹30 an hour of hearing and ₹30 per 10,000 voice characters by default, only with `sarvam_api_key`, `sarvam_enabled` and his own YES in Calls → Settings). Voices are stock male voices, never a clone of anyone. A request is retried only where the vendor surely did not process it, so nothing is billed twice (`rest.py`); every ₹ goes through `jarvis.billing` once (`meter.py`: Google gated and charged on the voice's allowance, Azure's units held and given back, Sarvam and Bhashini in ₹, all under the label "calls"), and I1's `CallTally` hands the call what was charged, so its ₹ cap sees the same rupees billing holds (`calls/join_speech.py`). The option a call uses for a language is A1's choice (the cheapest passing option he allows, the one its card's estimate used); a checked language never falls back to an option it did not pass; English before its first check uses the first cloud option set up (Google, then Azure). Language detection (`detect.py`): Google and Sarvam detect inside one request, Azure and Bhashini are heard in each candidate in turn, and every answer is checked against its language's script. The language check (`calls/langcheck/`; Calls → Languages) is the gate every language passes, per option. Its plan and ₹ come first and nothing is sent (inside the free allowances ₹0; above what he accepted, refused); then, in one background task and one request at a time: 20 FLEURS test clips a language (`google/fleurs`, CC BY 4.0, from Hugging Face's dataset viewer at run time, audio only from Hugging Face's own hosts) turned into phone-quality audio (`phoneline.py`: 300–3,400 Hz, 8 kHz, G.711 mu-law) and heard by each option (a pass: 90 % of the key facts and a character error rate of 15 % or less, `scoring.py`); the 10 call sentences (translated once by the fast tier, `sentences.py`, `translate.py`) spoken by each voice, through the phone line and heard back by a different option (90 % of the key facts); the speed (half the replies starting within 1.5 s, 9 in 10 within 2.5 s; the brain's part is the fast tier's 0.6 s estimate until it is measured); and his own 1–5 scores of 3 samples (a mean of 4; until then "not yet heard by a native speaker"). Only passing languages appear on call cards (`select.py`). FLEURS has test clips for English, the 12 major Indian languages, Nepali and Sindhi only. |
| Layer | L2 Input Processing (hearing and detection; L6 for the speech vendors, L8 for the voice) |
| Skill | Communication |
| Where in the code | `src/jarvis/calls/speech/` (`audio.py`, `catalogue.py`, `build.py`, `google.py`, `azure.py`, `bhashini.py`, `sarvam.py`, `rest.py`, `errors.py`, `meter.py`, `detect.py`, `lines.py`, `translate.py`, `phoneline.py`), `src/jarvis/calls/langcheck/` (`scoring.py`, `fleurs.py`, `sentences.py`, `runner.py`, `select.py`, `api.py`), `src/jarvis/calls/join_speech.py` (I1: `CallTally`, `CallSpend`, `SpeechChoices`, `CallSpeech`, `LanguageCheckJob`), `src/jarvis/calls/prices.py` (I0: each option's ₹ from the settings; unknown is never ₹0); the console's `console-calls-langs.js`; eval `evals/calls_language/` (`harness.py`, `suites.py`, `run.py`) |
| Depends on | C05 Voice service; C44 Free allowance ledger; C54 Costs in ₹ and the monthly limit; C16 Brain router and LLM layer; C74 Calls: cards, approvals, limits and records; C77 Call desk on the laptop |
| Data it keeps | `call_lang_check/{lang}_{option}` (the latest result of each language and option: the key facts heard and spoken, the error rate, the speed, his score, passed or why not, the versions checked; no audio and no transcript), `call_check_sentences/{lang}` (the 10 call sentences translated once, their key facts and the English's hash), `call_lines/{lang}` and `call_line_audio/{lang}__{voice}__{key}` (Part B's cache of the pre-made lines and their audio: in the code, but the joined engine doesn't use it in v18.0.0, so nothing writes them yet), and the allowance and ₹ counters of C44 and C54 (Google's shared free allowance, Azure F0's held seconds and characters, the "calls" label). |
| Outside services | Google Cloud Speech-to-Text (hearing, in JARVIS's shared free allowance); Google Cloud Text-to-Speech (Chirp 3: HD voices); Microsoft Azure Speech (free tier F0, region `centralindia` by default); Bhashini (optional); Sarvam (paid, off unless he says yes); Hugging Face (FLEURS test clips, the language check only) |
| Cost (₹ a month) | ₹0 inside the free allowances (Google's hearing and voice allowance, shared with JARVIS's English voice; Azure F0, which cannot bill); past them Google ≈ ₹2.29 a minute of their speech and ≈ ₹2.86 per 1,000 characters; Sarvam only with his YES; the language check shows its ₹ before anything is sent |
| When it fails | An option not set up is listed with its reason; a vendor's failure is one error in plain words (off, throttled, refused, allowance used up, paid option off, language not offered), never the vendor's text; a request that may have reached the vendor is metered on its estimate; Azure past its allowance stops before any request; Sarvam without his YES sends nothing; a translation that changes a number, a placeholder or a fact is refused whole (English instead); no network, or Hugging Face refusing, leaves that language unchecked, said plainly; fewer than 10 usable clips give no verdict; 3 failed requests in a row end that option's part; a second check while one runs → 409; the store or a meter unreadable → 503 "unreadable" (I1). The 10-turn brain check per language is not built yet, so it never fails a language (an R18 follow-up). |
| Since | R18 (v18.0.0): I0 the speech ports and the check's result format; Part B the adapters and the check; I1 the join (metering in one place, A1's choice per language, English before its first check, the scores route, the background job) |

#### C80 · The kit's link and engine routing (R5.2)

| Field | Value |
|---|---|
| Name | The laptop speech kit's link and engine routing (R5.2) |
| What it does | Built in R5.2, "Your voice" (Part V2, joined at I1, v5.2.0; live). How JARVIS uses the laptop speech kit (C79). The cloud reaches the kit only at the owner's Tailscale https name (`localspeech/client.py` `cloud_kit`): the setting `local_speech_url` must have the offline brain's shape (`config_voice.py`: `https://<machine>.<tailnet>.ts.net`, Funnel's port 443, 8443 or 10000, no other path), every address the name resolves to must be public before the first call, and every request goes through R1's pinned transport (resolved again, connected to the address it just checked, the name kept for TLS), with the key `local_speech_key` (a `SecretStr` of at least 32 characters, the secret `jarvis-local-speech-key` that `deploy/cloudrun.sh --local-speech` asks for once). Redirects are never followed and at most 4 MB of a reply is read; the kit's answers become fixed words (offline, timeout, unauthorized, busy, error, protocol, or a refusal in the client's own words), never the kit's text. `voice/laptop.py` (`LaptopVoice`) trusts the kit's health for `local_speech_health_s` (30 s by default): no turn waits for an absent laptop (a "down" is answered at once and checked again in the background; an "up" is checked within 2 s), and a kit failure marks it down for the rest of that time. **The console's voice** (`voice/routing.py`, inside `voice/service.py`): listening follows his voice profile's order (C81: the session's best engine, then Google, then the browser, each once; before a session the laptop's Whisper small first while the kit is healthy); his voice is the laptop's while the kit has a ready voice (never a voice preview, never a guest), else Google's; the laptop is never gated or metered (₹0); a kit failure falls back silently to Google, then the browser, with the usual messages; his corrections (C81) apply after listening, whichever engine listened. Kit 1.0.0 has no voice engine (C79), so JARVIS's voice stays Google's and only listening can move to the laptop. **Calls** (R18): `voice/calls_bridge.py` gives R18's call speech its "laptop" option (`LaptopHearing`, `LaptopCallVoice`), registered at the join (`api/r52_wiring.py` `calls_laptop`, passed to R18's `build_speech`); R18's selection and its language check decide whether a call uses it (C76); every failure is R18's "unavailable" in fixed words, so the next option is tried. **The call desk** on the same laptop (C77) reaches the kit at its gate on 127.0.0.1 (`localspeech/desk.py`, R18's `LocalSpeech`): it offers only languages the kit both hears and speaks, and nothing while the kit is slow, speaks another protocol or does not answer, so with kit 1.0.0 calls use cloud speech; the desk finds the kit's key in its environment or in `local-speech.key` in its own private folder (`calldesk/config.py`; `install-calldesk.ps1 -SpeechKit` copies it), never in the kit zip. **Vitals** (`vitals/own.py`, `vitals/words.py`): a "Laptop speech kit" line, only when the kit is set up: ready, or amber when it is slow, needs updating or isn't answering ("Google's speech is used"; shown, never alerted), with which engine heard and spoke last and what the laptop costs a minute (₹0). One kit client serves the console's voice, the calls, the session and the wake word, and is closed with the voice service. |
| Layer | L2 Input Processing (L6 for the link to the laptop, L8 for the voice) |
| Skill | Communication |
| Where in the code | `src/jarvis/localspeech/client.py` (`cloud_kit`, `loopback_kit`), `src/jarvis/localspeech/desk.py` (`desk_speech`, the call desk's laptop speech), `src/jarvis/voice/laptop.py` (`LaptopVoice`, `LaptopSTT`, `LaptopTTS`, `laptop_voice`), `src/jarvis/voice/routing.py` (`EngineRoute`, `corrected`), `src/jarvis/voice/calls_bridge.py` (`LaptopHearing`, `LaptopCallVoice`, `laptop_speech`), `src/jarvis/config_voice.py` (R5.2's settings, a base class of `Settings`: the kit's address and key, its timeout and health period, the profile switch, the comparison's minutes), `src/jarvis/api/r52_wiring.py` (I1: `voice_service`, `calls_laptop`, `r52_privacy_sources`), `src/jarvis/calldesk/config.py` (the desk's copy of the kit's key), `src/jarvis/vitals/own.py` and `src/jarvis/vitals/words.py` (Vitals' engine line); tests `tests/test_r52_v2_client.py`, `tests/test_r52_v2_laptop.py`, `tests/test_r52_v2_service_routing.py`, `tests/test_r52_v2_calls_bridge.py`, `tests/test_r52_v2_desk.py`, `tests/test_r52_i1_join.py` |
| Depends on | C79 Laptop speech kit; C05 Voice service; C81 Your voice: profile and voice session; C76 Call speech and the language check; C77 Call desk on the laptop; C17 Brain switch, No-AI and offline mode (its address rule and pinned transport); C55 Vitals; C49 Configuration |
| Data it keeps | Nothing in Firestore of its own (it reads C81's `voice_profile`). In memory only: the kit's last health and which engine served the last listen and the last voice. The kit's key lives in the secret `jarvis-local-speech-key` and, for the call desk, in `local-speech.key` in the desk's private folder on the laptop. |
| Outside services | Tailscale (Funnel: the kit's https address; TLS ends on the laptop) |
| Cost (₹ a month) | ₹0: the laptop is free and nothing it serves is metered; every listen it serves saves one of Google's free minutes (≈ ₹2.29 a minute beyond them) |
| When it fails | The kit not set up (no address, no key, or `local_speech_enabled` off) → no client, state "off", and voice as before; an address that isn't a Tailscale Funnel https name → the setting is refused at start-up; the laptop off, asleep, slow, refusing the key or answering oddly → Google, then the browser, silently, and the kit isn't asked again until its health period ends; a recording the kit can't use → the same error as Google's; a kit of another protocol → not used; the profile unreadable or slow → the default order (remembered for a while, so a broken store never stops listening); the call desk without the kit's key → cloud speech only. Untested here (no laptop at the join): a call heard on the kit. |
| Since | R5.2 (v5.2.0): I0 the settings and the protocol; Part V2 the client, the adapters, the routing and Vitals' line; I1 the join (one client for every part, R18's "laptop" option, the desk's key) |

#### C81 · Your voice: profile and voice session (R5.2)

| Field | Value |
|---|---|
| Name | Your voice: the voice profile and the voice session (R5.2) |
| What it does | Built in R5.2 (I0's profile and routes, Part V3 the session, joined at I1, v5.2.0; live). Voice → "Your voice" (`console-voice-session.js`, loaded by `console-r7.js` with `console-voice-session.css`) shows where his session stands, the listening engines ranked for his voice, the chosen one, the corrections switch, Start / Continue, Check again and Delete my recordings (a confirm first). **The session** (`voice/session.py`, `session_prompts.py`): about 120 short lines in 4 blocks of about 5 minutes with a break after each (commands JARVIS knows; his words to recognise, places and names; numbers and times; everyday requests; and "Hey Jarvis" said 30 ways in all), with Record (it stops by itself when he pauses), Redo and Skip. The sentences are generic; his own words come from his "words to recognise" and up to 20 he may type when he starts. Each clip goes as a WAV to the cloud and straight on to his laptop (the kit, C79: stored there only, encrypted); the cloud keeps no audio. For the 80 held-out comparison lines (20 a block) Google, with his words, hears the clip on its way through (`session_compare.py`: inside this month's free minutes every call is free-only and can never be priced; beyond them the answer is 402 `needs_yes` with the ₹, ≈ ₹2.29 a minute and at most ≈ ₹46, until he types YES, or he goes on without Google; asked at the start, and again before a clip if the free minutes run out), and, if he chooses, this browser's own listening (said plainly: in Chrome that audio goes to the browser's maker). **Scoring** (`session_score.py`): the laptop's Whispers hear the held-out clips (a job on the kit); every engine is ranked by word error and command accuracy on the prompts all of them heard (at least 10 an engine), after both sides are made comparable ("2,400" is 2400, "₹450" is "450 rupees", "six forty five" is "6 45"); the best is chosen, but a laptop engine within 2 points of it with commands at 95 % or more is chosen instead (free, and his audio stays home), and Whisper medium only when it is clearly better than small. The chosen engine's mishearings that repeat (twice or more) become corrections applied after listening: whole words only, never from the numbers block and never a number, money or code word (`voice/profile.py` `Correction`); new words join his "words to recognise" (R5's one list, at most 50). **His voice profile** (`voice/profile.py`, `profile_store.py`) keeps the ranking, the chosen engine, the corrections and their switch, and the session's progress; the voice service reads it on every recording through a 30-second cache (C80's routing). Check again lets the laptop hear the same clips again (a newer kit, Whisper medium). Delete my recordings (the body `{"confirm": "DELETE"}`, and optionally the wake-word files, C82) deletes the clips on the laptop and the session's transcripts here; the profile stays. The Privacy panel has three rows (`session_privacy.py`): "Your voice profile", "Voice session recordings" and "Wake-word files from your voice". The routes (`api/voice_profile_routes.py`, owner only, under /v1/voice/profile): the profile, the session, its clips, score, results, Check again, the recordings' delete, the laptop's health and the wake word's four (C82); bodies at most 16 KB (a clip 1 MB), every answer no-store. While the session's pop-up is open a voice conversation is ended and "Hey Jarvis" is paused. "Spoken by the owner" (`SPOKEN_BY_HEADER`) is a display label at most, shown nowhere yet, and never consulted by the gateway, a confirmation, a passkey or an unlock. |
| Layer | L2 Input Processing (L1 for the screen, L7 for the profile) |
| Skill | Communication |
| Where in the code | `src/jarvis/voice/profile.py` (I0: `VoiceProfile`, `ListenEngine`, `listening_order`, `Correction`, the eval bars `BARS`), `src/jarvis/voice/profile_ports.py` (I0: the parts' ports), `src/jarvis/voice/profile_store.py` (`DocProfileStore`), `src/jarvis/voice/session.py` (`VoiceSessions`), `src/jarvis/voice/session_prompts.py`, `src/jarvis/voice/session_score.py`, `src/jarvis/voice/session_compare.py`, `src/jarvis/voice/session_store.py` (`DocSessionStore`), `src/jarvis/voice/session_api.py` (`SessionApi`, `build_profile_api`), `src/jarvis/voice/session_privacy.py`, `src/jarvis/api/voice_profile_routes.py` (I0: the routes, mounted with the voice routes); the console's `console-voice-session.js` and `console-voice-session.css`; tests `tests/test_r52_v3_session.py`, `tests/test_r52_v3_score.py`, `tests/test_r52_v3_api.py`, `tests/test_r52_v3_privacy.py`, `tests/test_r52_i0_routes.py` |
| Depends on | C79 Laptop speech kit; C80 The kit's link and engine routing; C05 Voice service (Google with his words, his words to recognise); C06 Voice loop in the console; C53 Privacy dashboard; C54 Costs in ₹ and the monthly limit; C44 Free allowance ledger; C41 Document store |
| Data it keeps | `voice_profile/{uid}` (the engines' scores for his voice, the chosen one, the corrections and their switch, the session's state, the clips recorded and the Google seconds the comparison used; never audio; until he deletes it or records a new session), `voice_session/{uid}` (the session in progress: its prompts, his own words among them, which ones are recorded, what the browser and Google heard for the held-out lines, at most 400 characters each, and the comparison's ₹ answer: his YES, the ₹ shown and the Google seconds used; deleted with the recordings), new words in C05's `voice_settings/{uid}`. On the laptop: the clips (C79). In this browser: only the browser-listening choice. |
| Outside services | Google Cloud Speech-to-Text (the comparison lines, with his words, inside the free minutes unless he types YES) |
| Cost (₹ a month) | ₹0 a month. The one comparison uses about 20 of Google's free listening minutes (`voice_session_compare_minutes`, each clip counted at Google's 15-second step); beyond the free minutes ≈ ₹2.29 a minute, at most ≈ ₹46, shown first and only with his YES |
| When it fails | No kit set up → the session can't start, in plain words; a kit of another version → "update the kit first"; no English listening engine ready → said; a clip over 20 seconds, not a WAV or for a prompt not in the session → refused; fewer than 10 comparison lines recorded → "record more"; scoring failed → "Try Check again"; the recordings gone from the laptop → "start a new session"; free minutes that can't be read are never promised (he is asked); `voice_profile_enabled` off → the routes answer 503 and listening keeps the usual order; the session's parts failing to build → their routes 501 (logged by name); a laptop that can't be reached → the privacy rows say "Couldn't check right now" or the delete fails, never "gone"; a stored profile or session that doesn't validate reads as none. Not done: the recognition eval on his real voice (CI runs a synthetic set) and the "Spoken by the owner" label. |
| Since | R5.2 (v5.2.0): I0 the profile, its store and the routes; Part V3 the session; I1 the join (Google alone for the comparison, the delete's wake-word choice, the Train buttons, the clips offered to the speaker check) |

#### C82 · Your own wake word (R5.2)

| Field | Value |
|---|---|
| Name | Your own "Hey Jarvis" (R5.2) |
| What it does | Built in R5.2 (Part V4, joined at I1, v5.2.0; live). After a scored voice session (C81), Voice → Your voice offers "Train my Hey Jarvis" (stage 1) and "Train my own wake word (2 to 3 hours)" (stage 2), sent to the laptop kit by `POST /v1/voice/profile/wakeword/train` (`voice/wakeword_api.py`, `WakewordHandlers`). Training runs on the kit (`localspeech/wakeword/`) from every clip of his session (his "Hey Jarvis" clips, and his other prompts as negatives), decrypted in memory only, one run at a time; a cancel ("Delete my recordings") stops it at its next step. **Stage 1, his personal verifier** (`verifier_train.py`): openWakeWord's custom-verifier method (Apache-2.0 code, reimplemented in NumPy), a logistic regression on the 16 × 96 embedding windows the console's detector already computes (`streaming.py`, a line-for-line port of the console's wake word), its scaler folded into the weights; a plain JSON file (`formats.py` `VerifierFile`) that the console runs after today's detector when it scores at least the file's gate, the verifier's probability then replacing the score. **Stage 2, his own model** (`owned_train.py`, `mlp.py`, `onnx_write.py`, `synth.py`): a small dense network on the same windows, written as ONNX in the console's format with its MANIFEST and the owner's licence (`LicenseRef-Owner`), swapped in for today's `hey_jarvis_v0.1` only when it passes every bar and is no worse on his held-out clips and on synthetic TV (`evals.py`); a worse model is never swapped in, and the laptop's speech waits while it trains. The trained files are sealed on the laptop (AES-256-GCM) with their own key, `wakeword.secret` (`localspeech/wakejoin.py`), so he may keep them when he deletes the recordings. The cloud keeps no wake-word file: `GET /v1/voice/profile/wakeword` (both stages, their jobs, what the console may use, the licence), `.../verifier` and `.../model` pass the kit's file through only after checking its hash and licence, the status it was announced with, its format and, for stage 1, that it reads the very embedding model the console runs. In the browser `console-wakeword-own.js` (`JarvisWakeOwn`) hands the console's wake word the two files when each SHA-256 is the one the status announced; they stay in that tab's memory, and no audio, score or feature leaves it. Anything missing, refused or odd: the wake word works exactly as before. A wake is only ever a wake: nothing here approves anything. The mock eval (`evals/wakeword/run.py --mock`, in the mock eval runner) gates both stages, each with a control that must fail. |
| Layer | L2 Input Processing (the training at the laptop, L6) |
| Skill | Communication |
| Where in the code | `src/jarvis/localspeech/wakeword/` (`port.py` `WakewordKit`, `service.py` `build_wakeword`, `formats.py`, `evals.py`, `store.py`, `streaming.py`, `runtime.py`, `verifier_train.py`, `mlp.py`, `onnx_write.py`, `owned_train.py`, `synth.py`, `fakes.py`), `src/jarvis/localspeech/wakejoin.py` (I1: `kit_wakeword`, the sealer, no voices yet), `src/jarvis/voice/wakeword_api.py` (`WakewordHandlers`); the console's `console-wakeword-own.js` (asked by the console's wake word, C06); eval `evals/wakeword/run.py`; tests `tests/test_r52_v4_train.py`, `tests/test_r52_v4_kit.py`, `tests/test_r52_v4_formats.py`, `tests/test_r52_v4_wakeword_api.py`, `tests/test_r52_v4_console_wake.py` |
| Depends on | C79 Laptop speech kit (its jobs and recordings); C81 Your voice: profile and voice session (the clips, the Train buttons); C80 The kit's link and engine routing (the kit's client); C06 Voice loop in the console (the detector it refines) |
| Data it keeps | Nothing in Firestore. On the laptop, in the kit's private folder: the two trained files under `wakeword/`, sealed with `wakeword.secret`, until he deletes them (the privacy row "Wake-word files from your voice"; deleting them deletes the recordings too). In the browser: the two files in the tab's memory only. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (the laptop's electricity; stage 2 takes about 2 to 3 hours of the laptop's time, only when he chooses) |
| When it fails | No session yet → "Record the voice session first"; the kit off or not set up → said, and today's wake word stays; a verifier that didn't pass its tests, or an owned model that hasn't beaten today's, isn't used ("today's stays"); a file whose hash, licence or format doesn't check out isn't used; a second training while one runs → busy. Kit 1.0.0 has no voice, so stage 1 trains without other speakers' "Hey Jarvis" (its evals say other speakers were not measured, so the plan's 90 % rejection bar can't be shown) and stage 2 refuses in plain words until a permissively licensed voice is pinned; openly licensed TV recordings aren't used (none could be pinned), so the false-wake eval hears synthetic TV. Licences: today's model and the two feature models every stage reads are CC BY-NC-SA 4.0 (personal use only), so a public launch needs stage 2 and a permissive source for those feature models. |
| Since | R5.2 (v5.2.0): Part V4; I1 the join (the kit's server on V4's interface with every clip of the session, the files' own key, the Train buttons) |

#### C83 · Speaker check (R5.2)

| Field | Value |
|---|---|
| Name | Speaker check: JARVIS knows it's you (R5.2) |
| What it does | Built in R5.2 (Part V5, joined at I1, v5.2.0; live). A small speaker-embedding model runs in the browser (`console-voiceprint.js`, `JarvisVoicePrint`, with the vendored onnxruntime-web, single-threaded), so a device can tell the owner's voice from others; his voice print is made, kept and used on that device and never leaves it. Voice → Speaker check (`console-voiceprint-panel.js`) says whether this device knows his voice, records a 1-minute reading (or, on the laptop, uses the voice session's clips, C81: only their embeddings are kept, in memory, until he chooses), switches the check on or off for this device and forgets the print after a confirm; it shows no score and no number of the print. The arithmetic (`console-voiceprint-math.js`): Kaldi's 80-band filterbank as WeSpeaker computes it, each band's mean removed; a print is the mean direction of several embeddings, and a clip is his when its embedding's cosine reaches the model's threshold (0.45, not yet calibrated). **What it is for**: barge-in only (the console's barge-in, C06): with a print active, a voice that opens the gate lowers JARVIS's volume and a check clip of 1.2 s is judged on the device first; in "speech" mode only his voice stops JARVIS, in "name" mode another voice is dropped unsent; a check slower than 2.5 s, no print or a failure is "skip", and barge-in works as before. **What it is never for**: it approves nothing, not a tool call, a card, a passkey, an unlock or a Telegram approval (`tests/test_r52_v5_never_approves.py`). The print is encrypted (AES-GCM) with a key this browser makes and cannot export, both in this origin's IndexedDB; the switch is per device. The model file is served by `GET /static/vendor/speaker/{release}/{name}` (`api/speaker_assets.py`) only when the release's MANIFEST lists it with a matching SHA-256 and a data media type, with no sign-in (it holds nothing of his). The slot (WeSpeaker VoxCeleb CAM++, CC BY 4.0) is empty: no file could be taken from a primary source at the build, so every request is a 404, the console says "no model", its Record button is hidden and barge-in is unchanged. |
| Layer | L2 Input Processing |
| Skill | Communication (Security Advisor: it never approves) |
| Where in the code | the console's `console-voiceprint.js`, `console-voiceprint-math.js` and `console-voiceprint-panel.js` (on the console page after the wake word's scripts), `src/jarvis/api/speaker_assets.py` (the model route), `src/jarvis/api/static/vendor/speaker/spk-1/MANIFEST.json` (the empty slot and how to fill it); tests `tests/test_r52_v5_never_approves.py`, `tests/test_r52_v5_voiceprint_math.py`, `tests/test_r52_v5_console.py` |
| Depends on | C06 Voice loop in the console (the capture's frames, barge-in, the wake word's WebAssembly check); C81 Your voice: profile and voice session (the session's clips on the laptop); C01 Web console |
| Data it keeps | Nothing on the server. Only in this browser: the voice print, encrypted, in IndexedDB `jarvis-voiceprint` (until forgotten or the site's data is cleared), and the on / off switch in `localStorage` (`jarvis_voiceprint_off_v1`). |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | No model (today) → "no model" and barge-in as before; a browser without WebAssembly SIMD or an audio worklet → "unsupported"; too little voice in the reading → no print, or a "weak" one he can record again; a slow or failing check → "skip", never stuck with JARVIS half quietened; a cold or a new headset can lower the match, so it only ever blocks a barge-in. Not done: the model's file and SHA-256, the threshold measured by the laptop eval (an equal error rate of 5 % or less), the "Spoken by the owner" label, the Voice panel's own slot for it. |
| Since | R5.2 (v5.2.0): Part V5; I1 the join (its scripts on the console page, the model route, the session's clips offered to it) |

#### C84 · Vision engine v2 and its models (R8)

| Field | Value |
|---|---|
| Name | Vision engine v2: the live driver, hands, digits and the model files (R8) |
| What it does | Built in R8 (I0's contract and driver, Part A the task bodies and the setup test, joined at I1, v8.0.0; live since 1 Dec 2026). R7's engine (C63) gains three tasks and a driver for the coaches. **`pose` v2** (MediaPipe's pose landmarker): up to 4 bodies in view, each with a `track` number that follows its torso from frame to frame and a `who`, always empty in a browser (no face is matched on a device; the driver calls a lone body "me", and the home laptop names enrolled people, C88). **`hands`** (MediaPipe's hand landmarker): up to 2 hands, 21 points each, with the person's own side. **`digits`**: the numbers on a seven-segment display (a blood-pressure monitor's), read from one frame on a tap by plain segment arithmetic, no model; a line read with any doubt scores too low to be proposed, and before its first use it reads a known display through this device's canvas, so a browser that changes canvas pixels is found, never trusted. `objects` runs on R13's vendored SSD-MobileNet v1 (its COCO ids mapped to the engine's labels) while EfficientDet-Lite0 is not installed, since its licence is still unread. Every Result now carries `aspect` (the frame's width over height), so angles are true on a portrait phone. **The live driver** (`JarvisVision.live` in `console-vision.js`): only during a look started with a tap it pulls frames from the camera's one door, runs the tasks at the rate asked (at most each task's own), and hands each Result, one body at a time, only to the use cases it names, picking bodies by the tracking target (C89); `tally`, `tracks` and `reset` give a use case's view and kept numbers, as frozen plain data, in fixed widget kinds the panes draw (C87). A use case can't start the camera, run a task or touch the page. **The setup test** (`console-vision-check.js`): frames a second, one look's milliseconds and the share of one CPU core, per task; the full pose model is kept only if pose still keeps 15 frames a second with it, else lite (the Cameras pane keeps the choice, C85). **The model files**: the hand model and the full pose model are release `r8-1` (both Apache-2.0); like R7's, a file is served only when its bytes match its manifest's SHA-256, and the browser checks them again against the task module's own sums before use. CI's `vision-models` workflow fetches every model twice from fresh downloads, fails if the two differ, and lists each file's size and SHA-256; GitHub runs it only from the default branch or a pull request touching the vendored files, so at I1 nothing was pinned and `pose`, `hands` and EfficientDet said "not installed"; on 30 Nov 2026 its two fresh downloads agreed on R8's pull request and `pose` (full and lite) and `hands` were pinned (ADR-50), so only EfficientDet stays "not installed". `GET /v1/vision` answers `hands` and which pose model this device may use (`pose_model`). R9: a third driver, the one-photo `still()` (each named task once on a photo he took, only the named use cases told), and a new task, `measure` (plain arithmetic on the pixels, numbers only), are C98's. R10: `digits` v2 also reads a decimal point, a fourth digit and a C or F at a line's end, for a thermometer, and reads a blood-pressure screen exactly as before (C105). |
| Layer | L2 Input Processing |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/vision/results.py` (the Result contract: `hands`, `digits`, pose's `bodies`, `aspect`), `src/jarvis/vision/assets.py` (`R8_RELEASE`, `R8_FILES`, `installed`, `pose_model`), `src/jarvis/api/vision.py` (/v1/vision with the `r8-1` files), `src/jarvis/api/static/vendor/vision/r8-1/MANIFEST.json`, `scripts/vision_assets.py` (`fetch --models --release r8-1`, `check`, `sums`), `.github/workflows/vision-models.yml` (the twice-fetch); the console's `console-vision.js` (the driver: `live`, `tally`, `tracks`, `reset`, `VIEW_KINDS`; the `objects` fallback), `console-vision-r8.js` (the bodies of `pose`, `hands` and `digits`, the sums, `cocoObjects`), `console-vision-check.js` (the setup test); tests `tests/test_r8_a_engine.py`, `tests/test_r8_a_assets.py`, `tests/test_r8_i1_engine.py`, `tests/test_r8_console_seams.py`; eval `evals/r8/engine.py` |
| Depends on | C63 Camera and vision engine (R7: the camera's one door, the engine and its guard); C01 Web console; C59 Evals and the visual gate |
| Data it keeps | Nothing new: frames, points and boxes stay inside the task that looked. The setup test's numbers go back to the pane that asked (C85 posts them as camera health). |
| Outside services | Google Cloud Storage (MediaPipe's model files, fetched only by CI's `vision-models` workflow and pinned by SHA-256; never from a browser), Hugging Face (the same files' copy, fetched only when Google's address fails) |
| Cost (₹ a month) | ₹0 (the model files are free; the workflow runs in GitHub's free minutes) |
| When it fails | A model file that isn't pinned, or whose bytes differ from its sum, is "not installed" (today: EfficientDet), and the coaches that need it can't start; `text`, `code`, `quality`, `digits` and the fallback `objects` work without them. A display `digits` can't be sure of is refused in words ("I can't read that screen. Please type the numbers, or hold it up and retake."). A Result outside its task's schema is dropped. A device that can't keep 15 frames a second with the full pose model stays on lite. The camera stopping ends a live look with "The camera was stopped.". Not done: reading EfficientDet-Lite0's licence. |
| Since | R8 (v8.0.0): I0 the contract, the driver and the shells; Part A the bodies, the setup test, the `r8-1` release and the workflow; I1 the join (`aspect`, `setup` on every Result, the fallback `objects`, `served8`) |

#### C98 · Kitchen measures (R9)

| Field | Value |
|---|---|
| Name | Kitchen measures: the one-photo driver `still()`, the `measure` task, the registry's kitchen spot and the measure coaches (R9) |
| What it does | Built in R9 (I0's driver, contract and registry, builder C's task body and coaches, joined at I1, v9.0.0; live since 2 Dec 2026; their screens are the Kitchen pane's, C99). **The one-photo driver** (`JarvisVision.still` in `console-vision.js`, ADR-65): a kitchen coach looks at one photo (or two) taken on his tap, not a live camera. `still` runs each named task once on that photo (at most 4 tasks, never a live-only one), tells only the use cases it names one Result each (at most 4; R8's `run()` tells none, ADR-47), with the pane's setup on each Result, then lets the photo go; a task that can't load or run is said through the caller's error handler, never told. **`measure`** (`console-vision-r9.js`): plain arithmetic on the photo's pixels inside the engine, with no model file, giving numbers only (the Result contract's `MeasureData`, never a point, box or pixel), in one of four modes: `bands` (the shares of 13 fixed CIE Lab colour bands), `mean` (a region's mean Lab colour), `level` (a liquid line in a calibrated box, and how sure it is) and `area` (the leaves' share of a board); a white reference he taps (a plate or paper) corrects the light. **The registry's kitchen spot** (`coach/usecases.py`): R9's 11 phone use cases for its 12 phone rows (row 176 is the pantry's rule, C97; row 400 a console rule, C99), each `still` but the jar's live look, each with the one tally model its kept numbers must fit (counts, scores, whole-per-cent shares, ΔE, ml, minutes and labels from fixed lists; never free text, a dish's name, a fingerprint or a picture); and R9.1's six (tiffin, prep, cooking steps, boil-over, batter, lid clips) for the kitchen camera on the home laptop, offered since R9.1 (C101, C102). **Fill level (row 250)**: a container is set up once (an empty and a full photo and its size in ml; up to 10, `PUT /v1/kitchen/containers/{slot}`); a reading is "about" so many ml, give or take 7 %; a photo too dark, blurred or tilted more than 15° says "I can't read the level." and is never guessed; the drink since his last reading of that bottle is offered as glasses of 250 ml for the water count, added on his tick when he saves (`POST /v1/kitchen/water`, one a glass) with Undo for ten minutes. **Ripeness (row 252)**: banana, mango, tomato, papaya or guava, from the skin's colour bands: five steps from unripe to past ripe and the share of dark spots, "eat soon" when very ripe, and on every card "Colour only: taste may differ." and "If in doubt, throw it out."; no bruise, mould or cut detection is claimed. **Trim yield (row 256)**: the leaves' area after trimming over before, on the same board from the same spot; his two weights, when typed, are shown beside it and kept. **Browning (row 258)**: ΔE (CIE76) of the cut side from the first photo, a score of 0 to 100 shown as 0 to 10, and the minutes since cutting; the same pair of photos always gives the same score. **Door seal (row 255)**: a guided paper test with no camera task: at each side (top, bottom, hinge, handle) he closes the door on a sheet of paper, pulls and taps firm, loose or falls; a dated result per side, a trend, and "Two sides are loose: a technician should look at the door seal."; no tear detection is claimed; the optional paid look (C96) can look at one photo, on his tap. |
| Layer | L2 Input Processing (`still()` and `measure`); its coaches serve L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/vision/results.py` (`measure` in `TASKS`, `MeasureData`, `MEASURE_BANDS`), `src/jarvis/coach/usecases.py` (the kitchen spot, `Mode`, `waits`, the kitchen tally models, `KITCHEN_CAMERA`), `src/jarvis/config_coach.py` (`KitchenVisionConfig`: `kitchen_vision_enabled`, `kitchen_ask_enabled`), `src/jarvis/coach/water.py` (R8's water log, which the fill level's glasses join through the kitchen's water routes in `src/jarvis/api/kitchen_vision.py`); the console's `console-vision.js` (`still`, the `measure` shell and its check), `console-vision-r9.js` (`measure`'s body), `console-coach-fill.js`, `console-coach-ripe.js`, `console-coach-trim.js`, `console-coach-browning.js`, `console-coach-gasket.js` (the seal's pure rule); tests `tests/test_r9_c_measure.py`, `tests/test_r9_c_coaches.py`; eval `evals/r9/measures.py` |
| Depends on | C63 Camera and vision engine and C84 Vision engine v2 (the engine, its registry of use cases and the camera's one door); C87 (the registry and the coaches' shared rules); C89 (`coach_results`); C60 Helpers (the Nudges water log); C96 (the paid look); C99 The Kitchen pane |
| Data it keeps | Each coach's tally in `coach_results` (C89, sealed with `coach`), only when he confirms or saves: fill (the container's slot, never its name; ml, level, logged, corrected, refused), ripeness (the fruit, its stage, the spot share, whether a white reference was used), trim (the two areas, the kept share, his weights), browning (ΔE, the score, the minutes, the photos) and the seal (each side's result, technician, asked). The containers in `kitchen_products/{uid}` (C97: his name for each, its size, its box and the two lines). A confirmed glass in R11's water log, `wellbeing/{uid}_{date}`. Never a picture or a pixel. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (plain arithmetic on the phone; no model file, no AI call) |
| When it fails | A photo too dark or blurred is not measured; a line `measure` isn't sure of is refused, never guessed. Clear water in clear plastic is often too faint, a steel or opaque bottle can't be read, and an empty or brim-full container has no line ("type the amount"); a tapered bottle reads its line's height, not its volume. Kitchen light changes colours: without a white reference ripeness and browning say "about"; some mangoes stay green when ripe; leaf shadows on the board can count as leaves. The water routes answer 501 when the helpers are switched off and 409 without the token key; an Undo after ten minutes, or after a restart, is refused and the glass comes off by hand in Helpers. `measure` that can't load says "could not load" for that task only. R9.1's six run only on the kitchen camera (C100), never on the phone. Everything is proved on synthetic photos; his own bottle, fruit and greens are the live check. |
| Since | R9 (v9.0.0): I0 `still()`, the `measure` contract and shell, the kitchen spot; builder C `measure`'s body and the five coaches; I1 the water routes with Undo |

### Layer 3 — Context & Orchestration

#### C09 · Conversations

| Field | Value |
|---|---|
| Name | Conversations (short-term memory) |
| What it does | Keeps each conversation and sends the latest part of it (at most 40 turns and about 48,000 characters) to the brain with each message. Conversations survive restarts and are kept until you delete them. |
| Layer | L3 Context & Orchestration |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/memory/` (session store port, in-memory and Redis versions), `src/jarvis/core/window.py`, `src/jarvis/storage/sessions.py` (Firestore version) |
| Depends on | C41 Document store |
| Data it keeps | `sessions/{id}` with one document per turn under it; `meta/ping` (a health ping). Local Docker runs use Redis keys `jarvis:session:{id}` with a 24-hour idle expiry instead. |
| Outside services | Firestore (production), Redis (local Docker runs only) |
| Cost (₹ a month) | ₹0 (about 1–6 % of Firestore's free daily writes at 200 messages a day, per the slice 5 plan) |
| When it fails | A message that clashes with a change from another window is not stored and no model is called (409: send it again); after an approved action the save never raises, so nothing runs twice. If Firestore itself is down the request fails with an error (*unverified*: the exact wording was not checked). |
| Since | Phase 0; kept in Firestore from Slice 5 (v0.5.0) |

#### C10 · Long-term memory

| Field | Value |
|---|---|
| Name | Long-term memory ("About you") |
| What it does | Remembers facts about you (people, places, preferences) and brings the relevant ones (at most 12) into a reply, with "what I used" shown. Learning from your messages is opt-in, runs in the background on the cheapest tier, at most 20 times a day, and a filter refuses ID numbers, card numbers and passwords. |
| Layer | L3 Context & Orchestration |
| Skill | Research & Intel (knowledge and memory) |
| Where in the code | `src/jarvis/recall/`, `src/jarvis/api/memory.py`, `console-memory.js` |
| Depends on | C16 Brain router (fast tier), C54 Costs, C41 Document store |
| Data it keeps | `memory/{uid}` (header and settings) and `memory_shards/{uid}_{n}` (up to 100 facts each). Kept until you delete them; stored as plain JSON under Google's encryption, not JARVIS's own key (*see section 6*). |
| Outside services | Anthropic (fast tier) for learning, only when switched on |
| Cost (₹ a month) | About ₹5 a month with learning on, at most ₹24 at 20 runs a day (slice 8 estimate); ₹0 with learning off |
| When it fails | A memory outage means a reply without notes, never a failed reply. A brain that may train on content never sees memory. |
| Since | Slice 8 (v0.8.0) |

#### C11 · Scheduler ticks and watchdog

| Field | Value |
|---|---|
| Name | Scheduler ticks and the home watchdog |
| What it does | Two Cloud Scheduler jobs wake JARVIS on time. The morning job calls `POST /internal/brief/tick` every 30 minutes from 04:00 to 11:30 IST (`0,30 4-11 * * *`): it makes the brief when due and then runs the tick jobs (vault reminders, DigiLocker import, Vitals poll, systems check, book sealing and the sweeps of old data). The watchdog job calls `POST /internal/home/watchdog` every 5 minutes, all day, when Home is switched on: laptop offline alerts, a pending arm, the camera feed sweep, the home-claims and link-code sweeps, the alert policy's jobs (the held-alerts summary, storm summaries and the counter sweep), and the systems check, book sealing and the book sweep it shares with the morning tick. With Home off, the alert policy's jobs ride the morning tick instead, and book sealing and the systems check run only there. From R11 (I0) the helpers' 5-minute clock (`helpers_clock`, at most 20 seconds of each run) rides the watchdog too, and with Home off it is the one thing the watchdog runs, so the same job serves both; the morning tick also runs it and the helpers' daily jobs (`helpers_daily`). R10: the morning tick also runs `care_sweep` after `meals_sweep` (Care's readings and skin results past his keep days, only with the token key; C104). |
| Layer | L3 Context & Orchestration |
| Skill | Automation Engine |
| Where in the code | `src/jarvis/ticks.py`, `src/jarvis/api/brief.py` (tick route), `src/jarvis/api/scheduler_auth.py`, `src/jarvis/home/watchdog.py`; the Cloud Scheduler jobs `jarvis-morning-brief` and `jarvis-home-watchdog`, created by `deploy/cloudrun.sh` step 8 |
| Depends on | C19 Morning brief, C38 Home link, C55 Vitals, C56 Systems check, C57 Build book, C60 Helpers |
| Data it keeps | No collection of its own; each job uses its feature's store. |
| Outside services | Cloud Scheduler (signed Google OIDC token for its own account with no project roles) |
| Cost (₹ a month) | ₹0 (3 jobs are free per billing account; JARVIS uses 2) |
| When it fails | A job that fails or runs out of time is logged and reported "failed" without stopping the others (60 s per job, 150 s per tick). If the brief clock is missing, the brief is still made when the Brief panel opens. Only Cloud Scheduler's token opens these routes; every failure is a bare 401. |
| Since | Slice 7 (v0.7.0) brief clock; R2 (v2.0.0) tick jobs; R3 (v3.0.0) watchdog |

#### C12 · Recently deleted

| Field | Value |
|---|---|
| Name | Recently deleted (the undo bin) |
| What it does | Before JARVIS deletes one of your own calendar events, to-dos, notes, things or vault files, it keeps a copy for 30 days so you can undo it from the Approvals panel or by asking. |
| Layer | L3 Context & Orchestration |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/undo/`, `src/jarvis/api/deleted.py`, `src/jarvis/tools/undo_delete.py`, `src/jarvis/tools/calendar_undo.py`, `src/jarvis/tools/tasks_undo.py`, `console-deleted.js` |
| Depends on | C28 Tool gateway, C30 Calendar, C32 To-dos |
| Data it keeps | `deleted_items/{uid}/items/{id}`: the item's copy, kept 30 days, then swept by the tick. |
| Outside services | Google Calendar and Google Tasks (to restore) |
| Cost (₹ a month) | ₹0 |
| When it fails | If the copy can't be stored, nothing is deleted. A second restore says "already restored" instead of making two copies. The panel lists the newest 100 (a whole calendar batch's "Undo all", R11.1); what the model's `deleted_list` sees stays the newest 50. |
| Since | Slice 11 (v0.11.0) |

#### C75 · Call engine, hub and live listening (R18)

| Field | Value |
|---|---|
| Name | Call engine, hub and live listening (R18) |
| What it does | Built in R18 (Part A2, joined at I1, v18.0.0; live). One call at a time for the owner (one phone line: a second gets "A call is already on: one call at a time."), held in memory (Cloud Run runs one instance). `calls/hub.py` `CallHub` starts the call his approval asked for, takes the phone's events (C78) and the desk's messages and audio (C77), decides whether to answer a ringing call by A1's policy (C74) and keeps the call's live listeners. `calls/engine.py` runs each call as a state machine: preparing (the ready check, the desk's prepare and the dial gate, which spends the approval for that call) → dialling, or ringing for a missed call → opening (the disclosure in the call's first language: "Hello, this is JARVIS, an AI assistant calling on behalf of (his first name). This call is recorded.") → talking ⇄ taken over → wrapping up (summary, record, ₹) → ended, no answer or failed. It never dials on its own and never redials: trying again is a new card and a new tap. A turn (`calls/engine_turns.py`): the other person's utterance, which the desk sends only while they speak, is heard in the call's language; when the hearing is unsure or its script disagrees the language is detected, and a confident other language the card allows takes over from JARVIS's next sentence, while one it doesn't allow gets the polite "unsupported language" line in English and Hindi (the second time, the call ends). The brain (`calls/brain.py`: one call a turn on `jarvis.llm`'s fast tier, the balanced tier only for a language that needs it and that he allowed, never a brain that may train on what it is sent; no tools: its reply is one JSON document whose actions the engine carries out in code) answers within the card, and words that come while it thinks make it think again. The other person's words are untrusted data inside tags they can't close. Every line passes `calls/guard.py` before it is spoken: a digit string of 4 or more digits (in any script, and number words in English, romanised Hindi and the main Indian scripts) unless the value is on the card or the other person said it earlier (at most 11 digits), PAN-, IFSC-, e-mail-, UPI- and link-shaped text, and agreeing to pay are refused, and JARVIS says "I will check with (his first name) and call back" instead. A phone menu's keys pass the same digit rule (never on a call JARVIS answered). JARVIS's voice (`calls/engine_voice.py`) goes to the desk a little ahead of real time and stops when the other person talks over it. Caps: the call's minutes and ₹ and the month's calls ₹; at a cap JARVIS says goodbye and ends. If the other person objects to the recording, it stops and what was kept is deleted. After the call `calls/summary.py` writes the English summary (one fast-tier call; a plain one built in code when the model fails). His controls (`calls/live.py`, `api/calls_ws.py`), in the Calls panel or the console page in the phone's browser: Listen live (both sides mixed, with English captions from `calls/captions.py`: an English line is its own caption, else the brain's own rendering, else one fast-tier translation) or Captions only (the default), Take over (a handover line, then his microphone back at the laptop, or the call's sound to the phone from the phone's browser), Tell JARVIS (a typed instruction the other person doesn't hear, at most 10 a minute) and Hang up. The live socket takes his bearer, his cookie from JARVIS's own page or a one-use 30-second ticket (I1). Notices (the summary, "JARVIS asks: …", "tap Phone") go to his browsers by Web Push, kind `call_notice` (I1). |
| Layer | L3 Context & Orchestration (the call session; L4 for the in-call brain and its guard, L8 for JARVIS's voice and the summary) |
| Skill | Communication |
| Where in the code | `src/jarvis/calls/hub.py` (`CallHub`, `DeskConnection`, `DeskProxy`, `BillingSpend`), `src/jarvis/calls/engine.py`, `engine_ports.py`, `engine_turns.py`, `engine_voice.py`, `brain.py` (the in-call brain and `FixedLines`: English and Hindi written, any other language translated once a process), `guard.py`, `summary.py`, `captions.py`, `live.py` (the listeners and the `Mixer`), `protocol.py` (I0: 16 kHz PCM16 in 20 ms frames behind one prefix byte, 0x01 the other person, 0x02 JARVIS, 0x03 mixed, and every desk, phone and console message), `join.py` (I1: the adapters between the parts and `status_view`, the Calls panel's ready check), `src/jarvis/api/calls_ws.py` (the desk's socket and the live listener's); the console's `console-calls-live.js`, `console-calls-audio.js` and `calls-listen-worklet.js` (Listen live through Web Audio, a recording's player); tests `tests/test_calls_engine.py`, `tests/test_calls_guard.py`, `tests/test_calls_hub_ws.py` |
| Depends on | C74 Calls: cards, approvals, limits and records; C76 Call speech and the language check; C77 Call desk on the laptop; C78 Phone calls on the phone; C16 Brain router and LLM layer; C15 Guardrails and trust; C47 Web Push; C54 Costs in ₹ and the monthly limit; C01 Web console |
| Data it keeps | Nothing of its own in Firestore: a call lives in memory while it is on (and is gone at a restart), and what is kept is C74's record (audio, transcript, summary, ₹). Fixed lines translated for a language are kept in memory for the process. |
| Outside services | Web Push (`call_notice`: the summary, an ask, "tap Phone"); the brain is C16's (a brain that may train on what it is sent is never used for calls) |
| Cost (₹ a month) | The brain ≈ ₹0.10–0.20 a call minute on the fast tier and the summary ≈ ₹0.10–1 a call (the plan's estimates); captions only when a line needs translating; every ₹ is held to the call's and the month's caps |
| When it fails | The desk or the phone lost → the call wraps up (`desk_lost`, `phone_lost`); the brain fails twice → the check-back line and the end; a line the voice can't make → a required line ends the call, an optional one is skipped; the guard refuses → the check-back line, never the refused words; a cap → goodbye; a dial the phone couldn't place (refused, no permission, expired, no phone) → the call ends at once, while `needs_tap` keeps it waiting for his tap (I1); a live listener too far behind on captions is closed (it can reconnect) and loses audio first; 5 malformed live messages close it; a summary the model can't make → a plain one from the outcome; a restart → a call in memory is gone, and no grant is left to dial on. |
| Since | R18 (v18.0.0): I0 the protocol and the ports; Part A2 the engine, hub, brain, guard, summary, captions and live listening; I1 the join (the dial gate per call id, metering once, the live socket's ticket, notices by Web Push) |

#### C89 · Tracking everyone or one person (R8)

| Field | Value |
|---|---|
| Name | Tracking everyone or one person, and whose results are kept (R8) |
| What it does | Built in R8 (I0's target, people and stores, joined at I1, v8.0.0; live since 1 Dec 2026). **The tracking target** (`coach/target.py`): everyone in view (the default), only him ("me"), or one person enrolled with consent in Faces. He sets it by voice, "track me", "track everyone" or "track" and a name, through the console's local router like "cameras off" (a name is one or two words and never a word such as "my" or "parcel", so "track my parcel" stays a chat message), or on screen (`PUT /v1/coach/target`). A name becomes a person only through Faces' consent registry; a name nobody enrolled answers "I don't know (the name) yet: enrol their face first." and the target stays as it was. Picking one named person works only on the home camera, where the face library is (C88); on a laptop or phone camera the Desk pane says it can follow everyone or him. The target is kept as a kind and a Faces id, never a name, and is pushed to every live look and to the home laptop. **Everyone's results are kept** (the owner's choice): a tally is kept for "me", for an enrolled person under their Faces id, or for a body JARVIS didn't know as that session's "Guest 1", "Guest 2" and so on (`coach/people.py`); he can rename a guest (letters only) or merge it into himself, an enrolled person or another guest, and a later tally follows the merge. **The kept results** (`coach/store.py`): counts, times, scores and fixed labels only, never a frame, a picture, a video, a body or hand point or a box; at most 200 a day; sealed under the keyring's `coach` purpose; kept 90 days (the setting `coach_keep_days`, 7 to 365) and swept each morning by `coach_sweep` (only with the token key). **Privacy** gains a "Health and fitness" section (`coach/privacy.py`) with three rows, his own results, people he enrolled and guests, each counted, exported as JSON and deleted with the passkey (it can't be brought back). **The brain's tool** `coach_results` (read-only, Health & Wellbeing) returns kept tallies only when he asks, by coach, day and whose (the names he knows people by), never an interpretation; it is private on Telegram. The routes (`api/coach.py`, owner only, under /v1/coach): the registry, results (list, keep, delete one), export, people (guests: rename, merge), routines, the target, the blood-pressure reading (C87) and the home laptop's live views (C88). Posture nudges go only to him (C86). R10: the coach store refuses every care check and `coach_results` never names one, so a care reading can never be sealed under `coach` or reach the AI (C104). |
| Layer | L3 Context & Orchestration (L7 for the sealed stores, X for Privacy) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/target.py` (`TrackTarget`, `TargetStore`, `phrase_target`, `NOT_NAMES`, `resolve_name`, `NOT_ENROLLED`), `src/jarvis/coach/people.py` (`PeopleStore`: guests, rename, merge), `src/jarvis/coach/store.py` (`CoachStore`, `RoutineStore`), `src/jarvis/coach/privacy.py` (`coach_privacy`), `src/jarvis/coach/tools.py` (`coach_results`), `src/jarvis/api/coach.py` (the routes, `CoachApp`), `src/jarvis/api/r8_wiring.py` (`join_r8`, `wire_r8`, `PushedTarget`, `FacesLookup`, `CoachSweep`, `r8_privacy_sources`, `r8_tools`), `src/jarvis/config_coach.py` (`coach_enabled`, `coach_keep_days`), `src/jarvis/keyring.py` (the `coach` purpose); the console's "track" phrases in `console-coach-desk.js`; tests `tests/test_r8_i1_track.py`, `tests/test_r8_i1_wiring.py`, `tests/test_r8_seams.py` |
| Depends on | C87 The desk coaches (the use cases and their tally models); C88 Home vision on the laptop (who is who); C08 Faces with consent; C51 Keyring; C53 Privacy dashboard; C52 Permissions and passkeys; C28 Tool gateway and audit; C11 Scheduler ticks and watchdog (the morning sweep); C06 Voice loop in the console (the local router) |
| Data it keeps | `coach_results/{uid}_{yyyymmdd}` (each kept tally: the coach, when, whose, the session and its numbers; sealed with `coach`; at most 200 a day; 90 days), `coach_people/{uid}` (the guests: their session, label and merges; sealed with `coach`; at most 500), `coach_target/{uid}` (the target's kind and a Faces id, never a name), `coach_routines/{uid}_{rid}` (his tai-chi and dance recordings and his posture calibration: joint angles only; sealed with `coach`; until he deletes them or records again). Privacy rows: Your coach results; Coach results of people you enrolled; Coach results of guests; Your recorded routines (R8.1 review: view, export, delete with the passkey). |
| Outside services | None |
| Cost (₹ a month) | ₹0 (a few hundred Firestore writes a day at most, inside the free tier) |
| When it fails | No token key → nothing is kept and the routes say kept results are off (never stored in clear); `coach_enabled` off → the routes answer 404 `coach_off`; a tally that doesn't fit its coach's model is dropped, never repaired; a full day (200) → refused; a day that won't open never blocks the others; a name nobody enrolled → said, and the target is unchanged. Not done: deleting one person's or one guest's whole record from Camera → Results (`DELETE /v1/coach/people/{who}` answers 501; Privacy's rows delete them). "Me" on the home camera is his own enrolled face, which he picks once in Camera → Desk → Your face (`PUT /v1/coach/me`, kept beside the target as `me`, pushed as `CoachState.me`); until he picks it, a body that came into view alone and is nobody else is "me" (R8 review, G36). |
| Since | R8 (v8.0.0): I0 the target, people, stores, Privacy rows, tool and routes; I1 the join (the Faces lookup, the target pushed to the laptop, the voice phrases, the sweep, the tool and the Privacy rows wired) |

#### C104 · People in Care and their yes (R10)

| Field | Value |
|---|---|
| Name | People in Care and their yes: whose care, the sealed Care store, Care's routes, Privacy's three Care rows and the morning sweep (R10) |
| What it does | Built in R10 (I0's models, store, statements, ports, routes and Privacy rows; builder A's people service; joined at I1, v10.0.0, with a smoke run through the real pane on made-up photos; live since 3 Dec 2026; its screens are Camera → Care's, C109). **Whose care**: every check is for "Me" (Care is for him until he adds someone, `DEFAULT_WHO`) or for one of up to 8 people he adds, each with **their own yes** (ADR-75): the statement `cc1`, fixed text, ticked by an adult for themselves ("… agreed that JARVIS may keep their care readings and checks on my account, as numbers only and never a picture; it is not medical advice; they can ask me to delete them at any time") or by a parent or legal guardian for a child or a baby ("… is under 18 and I am their parent or legal guardian …"). It is Faces' rule with statements of its own (a yes to face recognition is not a yes to Care) and Faces' refusal codes (`consent_missing`, `child_needs_guardian`); nothing is written without it. A person is a name in his words (at most 40 characters, data only, shown as plain text), a relation (family, friend, helper, other), an age group (adult, child, baby 3 to 6 months, baby under 3 months: never a birth date; a baby's is asked again at each reading), an optional link to someone in Faces (it fills in a name he didn't type, only when Faces is wired, and never skips the yes), his clinician's bed range (whole degrees) and the nebuliser's reference numbers (C107). Each name once; moving a person between adult and child needs the other statement's yes in the same change; Faces' yearly question after 365 days stops nothing (his tap after asking the person restarts the year). **"Me"** needs no yes and, since the join, has his own set-up (`MeCare`: the nebuliser's references and his clinician's bed range; never a name or a yes). **A reading for anyone else without a yes on record is refused** (`no_consent`). **Removing a person** (the console only, his passkey: `privacy_delete`, target `care:<id>`) deletes their readings, then their skin results, then the person and their yes last, so a crash part-way leaves the person listed and a retry finishes it. **His Care settings**: how long readings (90 days; the setting `care_keep_days` until he sets his own) and skin results (30 days) are kept, each 7 to 365 days, and the thermometer's unit for a screen that shows none. **The store**: three collections sealed with AES-GCM under the keyring's own `care` purpose (never `coach`), each blob's additional data naming the collection and the owner (and, for skin, whose, as a keyed reference: C108); at most 200 readings a day and 400 skin results a person; nothing is written without the token key, and a record that won't open is never overwritten. **The routes** (`/v1/care`; owner only, `no-store`, bodies of at most 16 KB, 60 writes a minute, refusals in plain words): `GET /v1/care` (the people, "me"'s set-up, the statements, his settings, the checks in two groups, `mask_live`, the named sources' rows and the CDC checklist by room), add, change and remove a person (`PUT /v1/care/people/me` for his own set-up), the settings, readings (list, keep, delete one) and skin's door and results (C108); with `care_enabled` off every route answers 404 `care_off`. **Care is on the console only**: the coach store refuses every care use case and the AI's `coach_results` tool never names one (C89); nothing of Care reaches Telegram, the brief, a push, a nudge or Vitals. **Privacy** ("Health and fitness", after R9.1's rows): "People in Care and their yes", "Care readings and checks" and "Skin tracking" (the count only), each counted, exported as JSON of numbers and the names he typed, and deleted, export and delete both behind the passkey; deleting People removes every person with all their care data and "me"'s set-up, and his own readings stay. **The morning sweep** `care_sweep` (after `meals_sweep`, only with the token key) deletes readings and skin results past his keep days. |
| Layer | L3 Context & Orchestration (whose care; the store is L7) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/care/models.py` (`CarePeople`, `CarePerson`, `MeCare`, `CareSettings`, `Reading`, `SkinResult`, `reading_of`), `src/jarvis/coach/care/consent.py` (`STATEMENTS`, `check`, `may_keep`, `renewal_due`), `src/jarvis/coach/care/people.py` (`CarePeopleService`, `FacesNames`), `src/jarvis/coach/care/store.py` (`CareStore`, `forget_person`, `sweep`), `src/jarvis/coach/care/ports.py`, `src/jarvis/coach/care/privacy.py` (`care_privacy`), `src/jarvis/coach/care/words.py` (the fixed lines and the care scan), `src/jarvis/api/care.py` (the routes, `CareApp`, `CHECK_GROUPS`), `src/jarvis/api/r10_wiring.py` (`wire_r10`, `join_r10`, `join_ports`, `r10_privacy_sources`, `r10_tick_jobs`, `CareSweep`), `src/jarvis/config_coach.py` (`CareConfig`), `src/jarvis/api/personal.py` (the three rows registered), `src/jarvis/api/tick_wiring.py` (`care_sweep`), `src/jarvis/coach/store.py` (`is_care`), `src/jarvis/coach/tools.py`; tests `tests/test_r10_care.py`, `tests/test_r10_a_people.py`, `tests/test_r10_routes.py`, `tests/test_r10_seams.py`, `tests/test_r10_i1_join.py` |
| Depends on | C08 Faces with consent (the yes's rule and codes, the names to link); C51 Keyring (`care`); C52 Permissions and passkeys (`privacy_delete`); C53 Privacy dashboard; C11 Scheduler ticks (the morning tick); C89 (the coach store's refusal); C41 Document store; C109 Camera → Care |
| Data it keeps | `care_people` (one document for the owner: the people, their yes, relation, age group, Faces link, clinician's bed range and nebuliser references, "me"'s set-up and his Care settings; sealed `care`); `care_readings` (one document a day: the confirmed readings of C105 to C107, each with when, the check and whose; sealed `care`); `care_skin` (C108). Never a picture, a point or a box. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (a few Firestore writes a check, inside the free tier) |
| When it fails | No token key → "Care keeps nothing, Sir: JARVIS has no token key." (409 `not_sealed`) and Privacy's rows say Off. A record that won't open → "Care couldn't be read just now, Sir.", never overwritten; a day of readings that won't open is left out, never the others, and removing a person deletes such a day whole once his own Care record has opened, if the day's seal won't open at all (v10.0.1, G119: it can't be read to tell whose readings it holds, and nobody can read it); a day that opens but holds something this version doesn't read stays, and when his own record won't open, nothing is removed. A ninth person, a name twice, a relation or age group not on the list, a statement not ticked or ticked by the wrong person → refused in plain words; a Faces link with Faces off → "That person isn't in Faces, so the name can't be filled in from there." More than 200 readings in a day → "That's more than Care keeps in a day, Sir." Removing a person needs the console and a passkey (or a Google sign-in in the last 5 minutes; a token-mode dev server asks nothing). Privacy's People row counts people, so "me"'s set-up alone shows 0 there (its export and delete are still offered). |
| Since | R10 (v10.0.0): I0 the models, store, statements, ports, routes, Privacy rows, sweep and the `care` key; builder A the people service; I1 the join (every port wired, "me"'s set-up, each check's rule where readings are kept) |

### Layer 4 — Core Reasoning Engine

#### C13 · Brain core loop

| Field | Value |
|---|---|
| Name | Brain core loop |
| What it does | The heart of JARVIS: for each message it loads the conversation, adds long-term memory, checks your monthly limit, asks the brain, runs at most 6 rounds of tool calls through the gateway, records the cost and saves the turn. One conversation is handled one message at a time. Since R11.1 (`finish.py`): a turn that works with tools or files may write `work_output_tokens`; an answer the cap cut off is asked for once more (its half-written tool calls never run); one with still no words is a fixed line chosen by code from what happened, stored marked as tool-derived and never shown to a model; many single calendar creates of one round become one batch card; an approved plan card answers with the tool's own sentence when no model can narrate. |
| Layer | L4 Core Reasoning Engine |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/core/` (`brain.py`, `brain_types.py`, `models.py`, `saving.py`, `rounds.py`, `channel.py`, `window.py`, and R11.1's `finish.py` and `fixed_lines.py`), `src/jarvis/tools/calendar_gather.py` |
| Depends on | C09 Conversations, C10 Long-term memory, C16 Brain router, C28 Tool gateway, C54 Costs |
| Data it keeps | Nothing of its own (turns are saved through C09). |
| Outside services | The selected brain (see C16) |
| Cost (₹ a month) | The brain's tokens (see C54) |
| When it fails | A brain error becomes a short friendly message (never vendor text); at the monthly limit the reply says so and no paid call is made. |
| Since | Phase 0 |

#### C14 · Persona and prompts

| Field | Value |
|---|---|
| Name | Persona and system prompts |
| What it does | Gives JARVIS its voice: calm, brief, addresses you as "Sir" (a setting), with three wit levels. The prompt also carries the house rules (outside text is data, never orders). |
| Layer | L4 Core Reasoning Engine |
| Skill | Communication |
| Where in the code | `src/jarvis/core/persona.py`, `src/jarvis/core/prompts.py` |
| Depends on | C49 Configuration (honorific, time zone), C05 Voice service (wit level) |
| Data it keeps | None |
| Outside services | None |
| Cost (₹ a month) | ₹0 (adds a fixed number of prompt tokens to each call) |
| When it fails | Any failure to read the wit level falls back to the default ("film"). |
| Since | Phase 0; wit levels Slice 9 (v0.9.0) |

#### C15 · Guardrails and trust

| Field | Value |
|---|---|
| Name | Guardrails, taint and provenance |
| What it does | The safety checks around the brain: an input guard (size and shape), marking of outside content, a "taint" flag when other people's text (mail, web, a document) reached the model in this request, provenance trust for results that are your own words, and masking of anything spoken aloud from mail. |
| Layer | L4 Core Reasoning Engine |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/core/guardrails.py`, `src/jarvis/tools/taint.py`, `src/jarvis/tools/external.py`, `src/jarvis/tools/provenance.py`, `src/jarvis/tools/spoken.py` |
| Depends on | C28 Tool gateway, C13 Brain core loop |
| Data it keeps | None |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | Fails closed: when trust can't be decided, the call asks you first. |
| Since | Phase 0; taint Slice 8 (v0.8.0); provenance Slice 11 (v0.11.0) |

#### C16 · Brain router and LLM layer

| Field | Value |
|---|---|
| Name | Brain router and the LLM layer |
| What it does | Callers ask for a tier (fast, balanced, strong), never a model. The router picks the model, falls back a tier on a passing error (strong to balanced to fast), and when the cloud can't be reached at all it hands the call to the laptop brain (C17). It is the only place that talks to model vendors. |
| Layer | L4 Core Reasoning Engine |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/llm/` (`router.py`, `brains.py`, `base.py`, `anthropic_provider.py`, `gemini_provider.py`, `openai_compat_provider.py`, `local_provider.py`, `mock_provider.py`, `fallback.py`, `pricing.py`) |
| Depends on | C49 Configuration, C54 Costs, C17 Offline mode |
| Data it keeps | None |
| Outside services | Anthropic (Claude Haiku 5.5, Sonnet 5.5, Opus 5.5 by tier), Gemini (free tier, chat only), OpenAI-compatible (one slot: Groq, OpenRouter, Ollama and similar) |
| Cost (₹ a month) | Claude per million tokens: Haiku ₹9.52 in / ₹47.62 out, Sonnet ₹190.48 / ₹952.40, Opus ₹380.96 / ₹1,904.80 (at ₹95.24 to the dollar). Gemini free tier ₹0. |
| When it fails | 20-second timeout, 2 retries, then a tier down; only an unreachable cloud (no connection, timeout, server error) goes to the laptop, never a 429 or a key error. After a cloud miss the next 2 minutes go to the laptop. A brain that may train on prompts never receives tools. |
| Since | Phase 0; Gemini Slice 3; brain selector Slice 4 (both before v0.5.0) |

#### C17 · Brain switch, No-AI and offline mode

| Field | Value |
|---|---|
| Name | Brain switch, No-AI mode and offline mode |
| What it does | The brain picker in the console; a persisted "No AI" switch that answers with fixed skills only (no model spend at all); and offline mode, a small model (Ollama, default qwen2.5:3b) on your laptop that answers when Claude can't be reached, with at most 12 simple tools and every change asking first. |
| Layer | L4 Core Reasoning Engine |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/offline/`, `src/jarvis/api/offline.py`, `src/jarvis/people/routes.py` (the AI on / off switch route), `console-offline.js`, `deploy/local-brain/` (Caddy key gate and start scripts) |
| Depends on | C16 Brain router, C28 Tool gateway, C51 Keyring |
| Data it keeps | `settings/{uid}` (the AI on / No-AI switch, read fail-closed), `local_brain/config` (the laptop brain's address and key, sealed with the token key; its model and switch; one per deployment). |
| Outside services | Ollama (on the owner's laptop), Tailscale (Funnel publishes it on port 443, its own door: the home bridge has 8443 and the speech kit 10000; TLS ends on the laptop) |
| Cost (₹ a month) | ₹0 |
| When it fails | Laptop asleep: "Claude can't be reached and your laptop didn't answer." A switch document that can't be read counts as No-AI (no model is called when JARVIS can't tell). |
| Since | R1 (v1.0.0) offline mode; R4 (v4.0.0) No-AI mode |

#### C18 · Approval cards and Approve all

| Field | Value |
|---|---|
| Name | Approval cards and Approve all |
| What it does | When an action must ask first, JARVIS shows a card written by code (not by the model) saying exactly what will happen. You approve or decline in the console (or reversible ones on Telegram). One message may propose at most 5 new cards; Approve all clears several low-risk cards with one tap. |
| Layer | L4 Core Reasoning Engine |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/core/brain_decisions.py`, `src/jarvis/core/approve_all.py`, `src/jarvis/storage/approvals.py`, `src/jarvis/tools/card.py`, `src/jarvis/tools/calendar_cards.py`, `src/jarvis/tools/tasks_cards.py`, `console-approvals.js`, `console-approve-all.js` |
| Depends on | C28 Tool gateway, C52 Permissions and passkeys, C41 Document store |
| Data it keeps | `approvals/{id}`: waiting cards, so they survive scale-to-zero; a decided card spends its token and can't run twice. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | A card whose action changed since it was shown is refused. An irreversible card with passkeys in force needs your passkey. When no model can narrate, Approve all says a plan card's own result ("58 events added, 2 failed, Sir."), never "Done" for something half done (R11.1). A card always waits in a stored conversation, so Approvals can decide it (R11.1 fixed the kitchen's calendar card, which could not be approved). |
| Since | Slice 1 (before v0.5.0); kept in Firestore Slice 5 (v0.5.0); Approve all Slice 11 (v0.11.0) |

### Layer 5 — Skills & Capabilities

#### C19 · Morning brief

| Field | Value |
|---|---|
| Name | Morning brief |
| What it does | Each morning, at the time you pick, a brief of today: calendar, unread mail, parcels on the way, family calendars, documents due, what the home camera noted overnight and the Vitals that need you. Facts are written by code; an optional AI summary ("what matters today") is off until you confirm its cost. It can also be put in your own Gmail inbox. |
| Layer | L5 Skills & Capabilities |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/brief/`, `src/jarvis/api/brief.py`, `console-brief.js`, `console-brief-sections.js` |
| Depends on | C11 Scheduler ticks, C29 Google link, C27 Parcels, C26 Family calendars, C42 Vault, C40 Camera, C55 Vitals, C54 Costs |
| Data it keeps | `briefs/{uid}_{date}` (kept 7 days), `brief_settings/{uid}`. |
| Outside services | Google Calendar, Gmail, Anthropic (optional summary, at most 6 calls a day) |
| Cost (₹ a month) | ₹0 without the summary; about ₹3 a month with it (slice 7 estimate) |
| When it fails | One failing step marks the brief failed with a friendly reason; at the monthly limit the summary is left out with a note and the facts stay complete. Since R11.1 the inbox counts every unread message in the inbox by kind (Gmail's own count; "about N" when it could not be read; at most 30 reads), withholds codes and bank messages in every category, says how many it could not read, and reads only as your "Search and read email" row allows ("Ask first" or "Never": no read, "Your inbox could not be read just now"); the plan check-ins still unanswered are one Helpers line. |
| Since | Slice 7 (v0.7.0) |

#### C20 · Web search

| Field | Value |
|---|---|
| Name | Web search with numbered sources |
| What it does | Searches the web and reads pages, and answers with numbered sources you can open. A private-query guard refuses searches that would send your personal details to the search vendor. JARVIS stops at 900 credits a month (searches and page reads both use credits). |
| Layer | L5 Skills & Capabilities |
| Skill | Research & Intel |
| Where in the code | `src/jarvis/web/`, `src/jarvis/api/web.py`, `console-web.js` |
| Depends on | C28 Tool gateway, C15 Guardrails (pages are outside content), C55 Vitals |
| Data it keeps | `web_usage` (this month's count for the deployment), `web_vendor_usage` (Tavily's own count, checked once a day). |
| Outside services | Tavily |
| Cost (₹ a month) | ₹0 (stops at 900 of Tavily's free 1,000 credits a month, which searches and page reads both use; pay-as-you-go is never used). A search turn costs more brain tokens: about ₹0.5–2 a reply. |
| When it fails | No key or switched off: JARVIS says web search is not set up. At the cap it says so and does not search. |
| Since | Slice 10 (v0.10.0) |

#### C21 · People research

| Field | Value |
|---|---|
| Name | People research (with a verification gate) |
| What it does | Short dossiers on public figures, or on a person in a work due-diligence context, from public sources only. A deterministic pre-filter refuses private phrasing, and a verification gate must confirm a public role before any links come out. Since R11.1 each profile is a card with its own "Open in browser" link and "Open next" opens one tab a press (no "Open all"). On a turn whose message carried a picture, it researches only a name you typed in that message; a name the picture's own text holds becomes a "Look up" card you press (the caption line shown), and anything else is refused in fixed words: JARVIS never identifies a person from a picture (C61). The verification gate itself is unchanged. |
| Layer | L5 Skills & Capabilities |
| Skill | Research & Intel |
| Where in the code | `src/jarvis/people/` (R11.1: `offer.py`, `offer_card.py`), `console-people.js`; the turn guard `src/jarvis/picture/turnguard.py` |
| Depends on | C20 Web search, C16 Brain router, C28 Tool gateway |
| Data it keeps | `people_last/{uid}`: your last research (the dossier and its target). |
| Outside services | Tavily; Anthropic (in AI mode, a fast-tier check that can only refuse, and one optional fast-tier summary) |
| Cost (₹ a month) | ₹0 for search inside the free credits; up to two small fast-tier calls a research when AI is on |
| When it fails | Not verified: a fixed refusal, at most 1 search credit spent and no links. |
| Since | R4 (v4.0.0) |

#### C22 · WhatsApp drafts

| Field | Value |
|---|---|
| Name | WhatsApp drafts |
| What it does | JARVIS writes a WhatsApp message (up to 2,000 characters) and shows a card with the name, the number and an Open in WhatsApp link; you tap Send yourself. A contact's name is looked up in Google Contacts. |
| Layer | L5 Skills & Capabilities |
| Skill | Communication |
| Where in the code | `src/jarvis/whatsapp/`, `console-whatsapp.js` |
| Depends on | C33 Contacts, C28 Tool gateway |
| Data it keeps | None (drafts live in the conversation's reply cards). |
| Outside services | None called: JARVIS calls no WhatsApp service; your own WhatsApp opens the link |
| Cost (₹ a month) | ₹0 |
| When it fails | Several contacts or numbers: JARVIS asks which one and makes no draft. |
| Since | Slice 12 (v0.12.0) |

#### C23 · Notes, memos and links

| Field | Value |
|---|---|
| Name | Notes, voice memos and saved links |
| What it does | Your own notes, voice-memo transcripts (never the audio) and saved web links, searched by code with no model call. |
| Layer | L5 Skills & Capabilities |
| Skill | Research & Intel (knowledge and memory) |
| Where in the code | `src/jarvis/kb/`, `src/jarvis/api/notes.py`, `console-notes.js`, `console-notes-memo.js` |
| Depends on | C51 Keyring, C12 Recently deleted, C28 Tool gateway |
| Data it keeps | `kb/{uid}` (header), `kb_shards/{uid}_{id}` (the notes, encrypted with the `notes` key), `kb_fetch` (state of fetching a saved link's text). |
| Outside services | None (a saved link's page is fetched through the web door, C20) |
| Cost (₹ a month) | ₹0 |
| When it fails | Without the token key the feature stays off (notes are never stored in clear). A delete goes to Recently deleted first. |
| Since | R2 (v2.0.0) |

#### C24 · Things

| Field | Value |
|---|---|
| Name | Things ("Where did I keep it?") |
| What it does | Tell JARVIS where you put something ("passport in the blue suitcase") and ask later. Moving a thing keeps its history (up to 50 moves). |
| Layer | L5 Skills & Capabilities |
| Skill | Research & Intel (knowledge and memory) |
| Where in the code | `src/jarvis/belongings/`, `src/jarvis/api/belongings.py`, `console-things.js` |
| Depends on | C51 Keyring, C12 Recently deleted, C28 Tool gateway |
| Data it keeps | `belongings/{uid}` and `belongings_history/{uid}_{thing}`, both encrypted with the `belongings` key. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | Without the token key the feature stays off. A best match is offered (at most 3 candidates) when the name isn't exact. |
| Since | R2 (v2.0.0) |

#### C25 · Groceries

| Field | Value |
|---|---|
| Name | Groceries list |
| What it does | A "Groceries" list on your Google Tasks: add items (duplicates merged), list them and tick them off, by voice or chat. |
| Layer | L5 Skills & Capabilities |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/groceries/` |
| Depends on | C32 To-dos (Tasks client), C29 Google link |
| Data it keeps | `groceries/{uid}`: the list's id and title only. |
| Outside services | Google Tasks |
| Cost (₹ a month) | ₹0 |
| When it fails | If the cached list is gone it is found again by title; two adds at once make one list and one line per item. |
| Since | R1 (v1.0.0) |

#### C26 · Family calendars

| Field | Value |
|---|---|
| Name | Family calendars |
| What it does | Up to 8 calendars that family members shared with you: what each holds today, free slots, and (with writer access) adding an event, which always asks first. |
| Layer | L5 Skills & Capabilities |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/family/`, `src/jarvis/api/family.py`, `console-family.js` |
| Depends on | C29 Google link, C30 Calendar, C18 Approval cards |
| Data it keeps | `family_calendars/{uid}`: your label for each member and the calendar address. |
| Outside services | Google Calendar |
| Cost (₹ a month) | ₹0 |
| When it fails | A calendar shared as free/busy shows busy blocks only. Titles from other people's calendars are treated as outside text. |
| Since | R1 (v1.0.0); adding events R3 (v3.0.0) |

#### C27 · Parcels

| Field | Value |
|---|---|
| Name | Parcel tracking from order e-mails |
| What it does | "Where are my parcels?" JARVIS reads order and shipping e-mails from known shops and carriers and pulls out the status by code (no model, no paid call). |
| Layer | L5 Skills & Capabilities |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/packages/`, `src/jarvis/brief/deliveries.py` |
| Depends on | C31 Gmail, C28 Tool gateway |
| Data it keeps | None (read live from Gmail). |
| Outside services | Gmail |
| Cost (₹ a month) | ₹0 |
| When it fails | On voice or Telegram the subject is masked or left out. Unknown senders are ignored. |
| Since | R1 (v1.0.0) |

#### C60 · Helpers (R11)

| Field | Value |
|---|---|
| Name | Helpers: bills, home, nudges and the kitchen (R11) |
| What it does | Free helpers that look ahead for you, in four tabs of the Helpers panel. **Today**: your bills and due dates, reminded at your time (09:00 by default) 3 days, 1 day and on the day, and once overdue; "Pay" gets a UPI payment ready for your PIN after you approve the card in the console (with your passkey when you use one); the link and its QR are shown once and never kept; JARVIS never pays and takes a UPI ID only from what you typed. Birthdays from your Google Contacts (month and day only: a birth year is never read). Your top priority and what is pending, ranked by fixed rules, with the approvals waiting. **Home**: the chores rota (adults' names you type; JARVIS tells only you) and home upkeep; weather from Open-Meteo for your place; disaster and weather warnings for your district from NDMA SACHET; breach notices that Have I Been Pwned or Mozilla Monitor send to your Gmail. **Nudges**: stand up, drink water, a question when your planned walk didn't happen, an idea for free time (never an outdoor one when rain is likely), your top priority; each off until you switch it on, within your caps, snoozed or stopped by a tap or by saying "don't remind me to stand up". **Kitchen**: recipe ideas from your pantry that keep to your diet (a code check has the last word), rough nutrition (six key values, or every value on request), grocery spend a month from your e-mailed receipts, and cooking and washing-up times in your calendar after you approve the card. All of it but new recipe ideas is plain code, so it works with the AI off. R9: the Kitchen tab's pantry gains stock (a level or grams and a best-before day for each item), "Running low" and "Use soon" (also the brief's first kitchen line) and an expiry nudge that is off until you switch it on (C97); meals, the plate and the kitchen coaches are C96 to C99. R9.1: Helpers → Kitchen gains Tiffin lists and "What the camera looks for" (C103), the kitchen's recipe rows give each saved recipe's ingredient names and steps for them, and the brief's kitchen line gains the batter's rise (C102). **Sources and credits**: Open-Meteo gives the forecast (free for personal use, no key; "Weather data by Open-Meteo.com (CC BY 4.0)" in the panel and the brief); NDMA SACHET gives India's official CAP warnings (public domain; JARVIS is a second channel, the official app, SMS and cell broadcast come first); USDA FoodData Central SR Legacy (CC0 1.0, public domain) is bundled as a 565-food subset with every nutrient and said as "US reference values (USDA FoodData Central); Indian varieties and home recipes can differ". **The night rules**: a disaster warning for your district rings at any hour (at most 3 different ones a night, then one morning summary); bill, birthday, chore, upkeep, weather and breach reminders ring by day and wait for the morning at night (23:00–06:30); nudges ring by day and are dropped at night, never held. |
| Layer | L5 Skills & Capabilities |
| Skill | Task & Productivity, Finance & Analytics, Security Advisor, Decision Support, Learning (one per helper; the R11 plan's table) |
| Where in the code | `src/jarvis/helpers/` (`kinds.py`, `ports.py`, `gate.py`, `clock.py`, `brief.py`, `sources.py`, `privacy.py`); Today `src/jarvis/helpers/today/` (bills, `upi.py` and `qr.py`, birthdays, `pending.py`, `focus.py`, `jobs.py`); Home `src/jarvis/helpers/house/` (`chores.py`, `upkeep.py`, `weather.py`, `rain.py`, `sachet.py`, `cap.py`, `xmlsafe.py`, `breach.py`); Nudges `src/jarvis/helpers/nudges/` (`standup.py`, `hydrate.py`, `activity.py`, `freetime.py`, `focus.py`, `schedule.py`); Kitchen `src/jarvis/helpers/kitchen/` (`recipes.py`, `diet.py`, `nutrition.py`, `receipts.py`, `spend.py`, `blocks.py`), its nutrition data `src/jarvis/helpers/kitchen/data/fdc_subset.json` and `scripts/kitchen_fdc_subset.py`; the background reads' governed path `src/jarvis/tools/background.py` and the "paused" lines `src/jarvis/helpers/paused.py`; `src/jarvis/api/r11_wiring.py`, `src/jarvis/api/helpers.py`, `src/jarvis/api/helpers_today.py`, `helpers_house.py`, `helpers_nudges.py`, `helpers_kitchen.py`; `console-helpers.js` (the frame, and the approved UPI payment under a reply), `console-helpers-today.js`, `console-helpers-house.js`, `console-helpers-nudges.js`, `console-helpers-kitchen.js` (and `console-helpers.css`) |
| Depends on | C45 Alerts port, C46 Alert policy, C11 Scheduler ticks and watchdog, C19 Morning brief, C28 Tool gateway, C52 Permissions, C53 Privacy dashboard, C17 No-AI mode, C29 Google link, C51 Keyring, C16 Brain router (recipe ideas only) |
| Data it keeps | `helpers_nudge/{uid}` (nudge caps, snoozes and stops), `helpers_gate/{uid}_{day}` (when each helper message went out: kind and minute only, 15 days), `helpers_clock/status` (the clock's last run); Today: `bills/{uid}` (sealed with `bills`; never a card or account number: the last 4 digits at most), `bills_told/{uid}_{key}` (60 days), `birthdays_told/{uid}_{key}` (hashes only, never a name or a birth year, 400 days); Home: `chores/{uid}`, `maintenance/{uid}`, `house_told/{uid}_{key}` (hashes, 30 days), `outside/{uid}` (your place, thresholds and the warnings' words, sealed with `alerts_place`); Nudges: `nudges/{uid}` (your settings and free-time ideas), `wellbeing/{uid}_{date}` (water, stand-ups and check-ins, sealed with `wellbeing`, 30 days); Kitchen: `kitchen/{uid}` (pantry, tastes, saved recipes, sealed with `kitchen`), `spend/{uid}_{month}` (merchant, day and amount only, sealed with `spend`, 13 months), `spend_scan/{uid}` (the switch, the last scan, keyed hashes). Each has a Privacy row (C53) to list, export and delete it. |
| Outside services | Open-Meteo, NDMA SACHET, USDA FoodData Central (bundled: no calls), Gmail, Google Contacts, Google Calendar, Google Tasks, Anthropic (recipe ideas only) |
| Cost (₹ a month) | ₹0 (free sources with no key, inside the Firestore and Cloud Run free tiers); a recipe idea about ₹0.9 on the balanced tier, against your monthly limit |
| When it fails | The helpers switched off, or a part whose setup fails, leaves that part empty and the rest running. A background read of your Google data takes the gateway's own check first (C28): "Ask first" or "Never" on its permission row, rules that can't be read, or no permission service at all, mean no read; when you ask for birthdays in the console yourself, "Ask first" shows its card and, once you approve, reads. Your top priority never reads your to-dos on "Ask first" (no to-do card was shown): it leaves them out and says they weren't checked. A helper you switched on that a row stops says so in one fixed line, never anyone else's words, at the top of its tab, in the brief (one line in all) and when you ask about breach notices: "Breach watching paused: your Email permission is set to Ask first. Set it to Allow to let it run by itself." A read cut short by the morning's time limit still leaves its audit line. A payment card that can't be shown spends nothing and says "That payment couldn't be shown. Please prepare it again." Nudge settings that can't be read mean no nudge. A message no channel took is tried at the next 5-minute run, and never sent twice. A stale clock shows in the panel ("reminders come only between 04:00 and 11:30"). A feed that is down shows since when (Open-Meteo, SACHET); weather and alerts are off without the token key; nutrition says "not installed" if its data file is missing. |
| Since | R11 (v11.0.0) |

#### C61 · Observations fixed (R11.1)

| Field | Value |
|---|---|
| Name | Observations fixed: answers, calendar batches, voice, files, photos, pictures (R11.1) |
| What it does | Built in R11.1 (joined on one branch; live): fixes what you reported on 12 Nov 2026, in four parts. **A · Brain and calendar**: a reply is never "I have nothing to add, Sir.": a turn that works with tools or attached files may write a longer answer (`work_output_tokens`, 8,192, at most 32,000 because the tool loop does not stream); an answer the cap cut off is asked for once more, metered like any call, and if it still has no words JARVIS says in a fixed line what happened ("I did 2 steps and 1 failed, but ..."). More than three calendar events (up to 100, no guests) go on ONE approval card that lists every event, its description and alerts (`calendar_create_events`); the events are created five at a time with per-event results, a reply card with "Undo all" (two taps) and "Retry the N", and a repeat adds nothing twice; many single creates in one round are gathered into that one card. A plan you follow ("series") is checked in 15 minutes after each session ends, once (held at night), and "session skipped" puts every move ("old date -> new date") on one card that never drops a session (`series_checkin`, `series_reschedule`); the plan follows your calendar (a session you deleted by hand is never asked about; one you moved keeps its new time). "What is in my inbox?" counts every unread message by kind from Gmail's own count (`gmail_inbox_summary`), with codes and bank messages withheld in every category; the morning brief does the same through your "Search and read email" row. **B · Voice and files**: a spoken message shows "Heard / Understood as" when fixed rules (60 real mishearings and near-matches against your attached files' names) or, only when unsure and with the AI on, one fast-tier check changed a word; a number, an amount, a date, a time, a name, a phone number or an e-mail address is never rewritten (JARVIS asks one short question instead), and no action word is ever changed. Excel (`.xlsx`, `.xlsm`, `.xls`; values only, hidden sheets never read), PowerPoint (`.pptx`, slides and notes), pictures (`.png`, `.jpg`; camera and location data removed, at most 2,048 px a side), zip files and whole folders can be attached, 10 files a message; a rupee estimate ("About ₹N for one reply") comes before a costly reply on a large file. **C · Photos, faces and the home kit**: the deploy script switches the Photos Picker API on; up to 2,000 picked Google Photos are read in the background, ten or more at a time, resuming after a restart or while the laptop is away; the home laptop also reads a photo folder you choose (`PHOTOS_DIR`, read-only), groups unknown faces (OpenCV YuNet and SFace, on the laptop only), and you name a group once in Faces -> Unnamed groups, with the consent check (a child needs a parent's or guardian's yes); afterwards that person is recognised with no further step; unnamed groups go after 90 days, and a delete is done only when the laptop confirms it. **D · People, pictures and Vitals**: People shows each profile as a card with its own "Open in browser" link and "Open next" (one tab a press); a picture of a product, place, label or logo is researched with sources (`picture_research`, one fast-tier look by a brain that sees and never trains); JARVIS never identifies a person from a picture: on a turn whose message carried a picture, `research_person` takes only a name you typed, a name printed in the picture is only offered ("Look up" card), and every outward search (`web_search`, `youtube_search`, `maps_search`, `maps_route`, a research's context) carries only words you typed, words the picture shows and plain search words, unless picture research of that very picture saw nobody (then only a name's shapes are refused); Vitals names the failing part of the home laptop (Frigate or the MQTT messenger) with its fix steps, and reads a new GitHub token's limits by itself (at most once every 6 hours). |
| Layer | L5 Skills & Capabilities |
| Skill | Task & Productivity, Communication, Research & Intel, Security Advisor (one per fix; the R11.1 plan's table) |
| Where in the code | `src/jarvis/fixes/` (`ports.py`: the four parts' contract), `src/jarvis/api/r11_1_wiring.py` (the parts, their jobs on the helpers' clock, their No-AI phrases and brief lines), `src/jarvis/api/fix_plan.py` (routes under /v1/series), `fix_files.py` (routes under /v1/input), `fix_photos.py` (routes under /v1/facegroups), `fix_look.py` (routes under /v1/picture); A `src/jarvis/series/` (models, store, service, sync, replan, moving, batch, batch_result, batch_tools, cards, tools, job, phrases, brief, privacy, part), `src/jarvis/core/finish.py` and `fixed_lines.py`, `src/jarvis/tools/calendar_batch.py`, `calendar_gather.py`, `gmail_digest.py`; B `src/jarvis/understand/` (words, rules, context, near, guard, model, hints, estimate, service, part) and `src/jarvis/documents/` (`sheets.py`, `slides.py`, `archive.py`, `imagecheck.py`, `pictures.py`, `limits.py`); C `src/jarvis/facegroups/` (store, service, jobs, tools, privacy, part), `src/jarvis/photos/` (the import's store and steps) and, on the laptop, `src/jarvis/homebridge/` (`face_engine.py`, `decoder.py`, `jpeg.py`, `face_folder.py`, `face_groups.py`, `face_store.py`, `face_db.py`, `face_index.py`); D `src/jarvis/picture/` (eyes, guard, scene, words, search, research, tools, turnguard, part), `src/jarvis/people/offer.py` and `offer_card.py`; the console's loader `console-r111.js` with `console-r111-plan.js`, `console-r111-files.js`, `console-r111-photos.js`, `console-r111-look.js`; evals `evals/r11_1/` |
| Depends on | C13 Brain core loop, C16 Brain router and LLM layer, C28 Tool gateway and audit, C52 Permissions and passkeys, C45 Alerts port, C46 Alert policy, C60 Helpers (its 5-minute clock), C29 Google account link, C30 Calendar, C31 Gmail, C19 Morning brief, C38 Home link, C39 Home bridge, C07 Attached documents, C05 Voice service, C21 People research, C37 Photos picker and GitHub, C55 Vitals, C17 Brain switch, No-AI and offline mode |
| Data it keeps | `series/{uid}` (your followed plans, at most 10 of 200 sessions each: calendar event ids, times, done / skipped / moved / removed; a plan's name only when you typed it), `series_told/{uid}_{key}` (a check-in asked once, claimed in a transaction before the alert; 60 days), `photo_imports/{uid}` (an import's progress: counts and Google's item ids until it ends, never a picture or a link), `face_groups/{uid}` (the laptop's unnamed group ids and counts, what waits for it: ids only, never a face). Attached pictures are bytes beside their attachment (C07). On the laptop only: the face groups' SQLite file (embeddings and crops, folder 0700, file 0600). Nothing new is sealed. Each has a Privacy row (C53). |
| Outside services | Anthropic (a longer working answer, one retry, a picture's look and the "understood as" check only when the rules are unsure), Google Calendar, Gmail, Google Photos Picker, Google Cloud Speech-to-Text (three alternatives and per-turn hints), Tavily (a picture's things only), GitHub (`/rate_limit`, free of the limit) |
| Cost (₹ a month) | ₹0 fixed: no new paid service, secret or Scheduler job. Model use counts against your monthly limit like any reply: a long working answer at most about ₹8 on the balanced tier (8,192 output tokens), one picture look about ₹0.05, an "understood as" check about ₹0.01 when it runs at all; batches, check-ins, re-plans, the inbox count, face grouping, Vitals and GitHub are plain code (₹0) |
| When it fails | A part whose setup fails is left out ("setup failed") and the other three still run; with the helpers switched off check-ins and the photo import's background steps do not run (tools and panels still work). An answer that stays empty after its one retry says so in a fixed line and is never stored or shown to a model again. Without Google linked no batch card is made and the inbox says "Google is not linked". A file that is too big, hidden, password-protected, nested or a zip bomb is refused in plain words; a check of the spoken words that fails says "Couldn't check the words; sent as heard."; an estimate that cannot be worked out asks "send anyway?". A picture never reaches a brain that cannot see or may train on it, and a storage fault on the picture counts as a picture turn (the guard stays shut, in its strict mode: a search that would carry a word you did not type is refused with "type the name yourself or ask without the picture"). With the laptop off, the import waits ("paused: laptop not reachable"), a delete waits and says "Pending: it finishes when your home laptop is back on.", and Vitals says the laptop is offline. A slow GitHub shows "Checking…" for at most 45 s, then "press Refresh". |
| Since | R11.1 (v11.1.0) |

#### C64 · Watch and sleep (R7)

| Field | Value |
|---|---|
| Name | Watch and sleep (R7) |
| What it does | Built in R7 (joined; live). The phone app reads steps, heart rate and sleep from Health Connect, from any app that writes there (on the owner's phone NoiseFit writes steps and calories; its sleep and heart rate are still to be seen), and sends one summary a day (at most 35 days at a time). Steps and heart rate are read with Health Connect's own de-duplication by your App priority list, and one sleep writer is kept per night (the watch before the phone), so nothing is counted twice. Last night's sleep is one fixed line in the console's brief, "Sleep: 6 h 40 min, 23:50 to 06:30 · from your watch" (or from your phone, from another health app, typed by you), never in the e-mailed copy or on Telegram, and answers "how did I sleep?" by voice and chat, with the AI off too; a typed "I slept 11:30 to 6" works without a watch (Helpers → Watch). The tools `watch_today`, `sleep_last_night`, `sleep_week` (reads) and `sleep_note` (a typed night) speak fixed sentences. The numbers are the watch's or the phone's estimates, never a diagnosis. The first built part of the PLANNED 11th skill, Health & Wellbeing. | |
| Layer | L5 Skills & Capabilities (L6 for the phone's reader, L7 sealed) |
| Skill | Health & Wellbeing (PLANNED 11th skill) |
| Where in the code | `src/jarvis/watch/` (Part D: `models.py` the day's shape and ranges, `store.py` sealed days, `service.py`, `sleep.py` last night and the week, `brief.py` the sleep line, `door.py` the health and sos handlers, `jobs.py` `watch_stale` and `body_sweep`, `tools.py`, `phrases.py` the No-AI answers, `privacy.py`, `words.py`, `part.py`), `src/jarvis/api/watch.py` (/v1/watch, /v1/watch/sleep), `src/jarvis/brief/models.py` (the pinned `SleepLine`) and `brief/service.py` (fills it), `api/r7_wiring.py` (`mobile_sleep`; `mobile_tick_jobs`: the clock and daily jobs ride R7's own `mobile_clock` and `mobile_daily` tick jobs, never the R11 helpers' composites, so they run with the helpers off), the console's `console-helpers-watch.js` (Helpers → Watch, the fifth sub-tab) and `console-brief-sections.js` (the line); eval `evals/r7/body.py` | |
| Depends on | C62 (the phone's door); C19 Morning brief; C17 No-AI mode (the phrases) |
| Data it keeps | `watch_days/{uid}_{date}` (steps, heart rate lowest, average and highest, each night's sleep with minutes per stage, a typed night, and the app that wrote each; sealed with `watch`; 400 days, swept each morning), `watch_state/{uid}` (the last sync, the first and last day with data, a run of refused syncs, when the owner was told). No raw heart samples, and no value in a log. Privacy row: Watch and sleep. | |
| Outside services | None |
| Cost (₹ a month) | ₹0; a question about your sleep is a normal reply (about ₹0.17), ₹0 with the AI off |
| When it fails | Without Health Connect or its permission the Watch tab says so and a typed sleep time still works. Without the background permission the phone syncs when the app opens ("Last synced"). `watch_stale` (info, once per silence) says when a phone that synced has been silent for 26 hours, its syncs are all refused, no data has arrived for 3 days, or a phone linked a day ago has sent nothing. A body outside its ranges is refused whole. When a night can't be read the brief simply shows no sleep line. The reads are private on Telegram and never given to a brain that learns. | |
| Since | R7 (v7.0.0): I0 the joins, Parts D and E the reader and the days, I1 the brief's line |

#### C65 · Emergency SOS (R7)

| Field | Value |
|---|---|
| Name | Emergency SOS (R7) |
| What it does | Built in R7 (joined; live). A held button in JARVIS (2 seconds, then a 5-second countdown; also by launch word and by voice, which only open the sheet) or on the phone (the tile or shortcut: a 10-second countdown) sends a fixed message with your location to up to 5 emergency contacts on Telegram (a map link and a pin), opens the phone's SMS app filled in for you to press Send, tells you on every channel (`sos_sent`) and offers the dialler for your first contact and 112. It is not an emergency service. Contacts join by pressing Start on a link you send them (/stop leaves). SOS is never a tool and never passes the gateway: your hold and the countdown are the confirmation, a deliberate and narrow exception to "sending needs your approval" (no "don't ask again", the brain cannot reach it, every SOS is audited without coordinates); JARVIS can only tell you how (`sos_status`). One hold sends at most once (`press_id`); leaving the phone's SOS screen for good during the countdown cancels it. While the app is locked only a real SOS goes and the answer names no contact. Coordinates are never stored, logged or put in an address. | |
| Layer | L5 Skills & Capabilities (L8 for the notices) |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/sos/` (`hook.py`: the Telegram hook's contract; Part D: `service.py` the send, its limits and the owner's notice, `store.py`, `message.py` the fixed template, `models.py`, `contacts_hook.py` joins and /stop, `tools.py` `sos_status`), `src/jarvis/api/sos.py` (/v1/sos, /v1/sos/sheet, /v1/sos/label, /v1/sos/contacts, /v1/sos/contacts/{id}/link, /v1/sos/send), `src/jarvis/telegram/client.py` (`send_location`), `src/jarvis/telegram/service.py` (the one hook), the console's `console-r7-sos.js`, `console-r7-sos.css` (the sheet, Integrations → Emergency SOS), the phone's SOS screen in `android/`; eval `evals/r7/body.py` | |
| Depends on | C62 (the phone's door); C04 Telegram front door; C46 Alert policy (`sos_sent` and `phone_linked` have no off switch; no Telegram cap drops `sos_sent`) |
| Data it keeps | `sos/{uid}` (your label and at most 5 contacts: label, Telegram ids, a phone number for the SMS screen; sealed with `sos`), `sos_join/{hash}` (pending join words, 24 hours) and `sos_join/wrong` (wrong words this hour), `sos_log/{uid}_{id}` (each SOS: time, kind, how many were reached, location yes or no; 400 days), `sos_log/{uid}_budget` (the send times of the last day, for the limits) and `sos_log/{uid}_last` (the newest entry, for the card). Never the coordinates. Privacy row: Emergency SOS. | |
| Outside services | Telegram (the contacts' messages and a map pin) |
| Cost (₹ a month) | ₹0; the SMS at your plan's charge, only if you press Send |
| When it fails | A refused or failed send still opens the SMS screen and the 112 button; the phone uses the numbers it keeps whatever the answer. With no contact SOS stays off. A real SOS has its own budget (3 an hour, 10 a day), separate from tests and "I'm safe", so tests never block it; a press that reached nobody gives its slot back; when the limits can't be read a real SOS still goes. `sos_sent` has no off switch and no quiet hours, storm control or Telegram cap drops it. | |
| Since | R7 (v7.0.0): I0 the Telegram hook, Parts D and E the send and the screens, I1 the joins |

#### C68 · Skill register and the turn's tools (R14)

| Field | Value |
|---|---|
| Name | Skill register and the turn's tools (R14) |
| What it does | Built in R14 (Parts C and D; joined at I1; live). **The register:** every tool is filed under one group of one of the 11 skills by its name (data: `skills/catalogue.json`, 40 groups of at most 10 tools; an exact name wins over a family), with its risk, permission rows and Telegram class; a check stops a tool that isn't filed, is filed twice, or a pattern that matches nothing (139 tools on the fullest fake registry, 0 problems). **The turn's tools:** each reply is offered the groups his words name (English and common Hinglish), the groups of tools used in the last 3 turns, the previous turn's set within 5 minutes (at most 40 tools), a small core (`skills_open`, `reminder_add`, `calendar_list_events`, `memory_search`) and every tool a replayed call names; fixed for the turn, and `skills_open(skill)` adds that skill from the next round. On the labelled messages about 9.7 tools are offered of 139; recall is 100 % on the 129 messages the words were tuned on (after the integrated review, his questions about JARVIS itself, "how much did AI cost", "how big is the database", "is JARVIS healthy", "are the clocks running", name the Vitals group), 87.5 % on Part C's 24 held-out ones and 5 of 8 on a second held-out set about Vitals (reported, not gated), so about 1 message in 8 needs a `skills_open` round. Persona p14.0 calls `skills_open` before it says something "isn't connected". `tool_offer = "all"` restores every tool; an offer that breaks sends every tool; a brain that trains on content still gets none. **The window:** every block counts toward the history's size; earlier turns' tool results older than the last 2 tool rounds are cut to `history_tool_result_chars` (2,000) with their header and flags kept; old turns go in chunks down to 70 %, so the start stays put. The Anthropic provider adds a second cache point on the last message of every call with tools (a reply's rounds reuse what was read). Every model error carries fixed words, never the vendor's text. **The ledger:** `billing/ledger.py` counts per call, per owner per day: calls, cold calls, input, cache and output tokens, characters by part, tools offered, skills opened, and the cost by part; it counts the chat replies only (the brain's record slot), not recall, the brief's summary, understanding or the helpers, so the billed total is higher. Vitals "Where the AI money goes" (`ai_parts`, quiet) and the Privacy row `token_ledger`. **No-AI pass 2 (Part D):** 13 anchored phrase routers (groceries, vault expiry, where a thing is, home status and arming, parcels, the inbox, Recently deleted, memory, the time and date, backups and the drill card, a home-service request, "what can you do" with the 11 skills); disarming never routes; the real tools' answers are said in words (`offline/said.py`, I1), never as data. **Home services (row 102):** `maint_service_request` (R1, Task & Productivity, open on Telegram) writes a fixed-template request (no address or phone; a contact in his words is refused) and gives the booking site's address as text; it never books, pays or opens anything, and a person he picks gets a `whatsapp_draft`. **The car (row 101)** stays "not possible yet"; a "Car service" starter every 6 months is offered. | |
| Layer | L5 Skills & Capabilities (L3/L4 for the offer and the window) |
| Skill | Code & DevOps; Finance & Analytics (the ledger) |
| Where in the code | `src/jarvis/skills/` (`catalogue.json` the data, shipped as package data; `registry.py` the register and its check; `offer.py` the turn's tools; `open_tool.py` `skills_open`; `part.py` the join; I0's `ids.py`, `ports.py`), `src/jarvis/billing/ledger.py`, `src/jarvis/core/window.py`, `src/jarvis/core/brain.py` (the two slots; the window gets the setting), `src/jarvis/core/prompts.py` (persona p14.0), `src/jarvis/llm/base.py` (the fixed error words), `src/jarvis/llm/anthropic_provider.py` (the history cache point), `src/jarvis/llm/factory.py`, `src/jarvis/api/skills.py` (`GET /v1/skills`, `GET /v1/costs/ledger`; each 30 a minute per owner, `api/r14_status.py` `read_limited`), `scripts/skill_coverage.py` (the register's table), `src/jarvis/offline/phrases_r14.py`, `src/jarvis/offline/r14_part.py`, `src/jarvis/offline/said.py` (the No-AI words), `src/jarvis/helpers/house/service_request.py`; eval `evals/r14/offer.py`, `evals/r14/noai.py` | |
| Depends on | C13 Brain core loop; C16 Brain router and LLM layer; C28 Tool gateway and audit; C52 Permissions and passkeys; C17 Brain switch, No-AI and offline mode; C54 Costs in ₹ and the monthly limit |
| Data it keeps | `token_ledger/{uid}_{yyyymmdd}` (calls, cold calls, tokens and characters by part, tools offered, skills opened, the cost by part; counts only; 90 days). | |
| Outside services | None |
| Cost (₹ a month) | ₹0 to run (one ledger transaction a model call, about 40 reads and 40 writes a day); saves an estimated ≈ ₹1,460 a month at 20 replies a day (≈ 45 % a reply, with about 25 tools assumed; about 9.5 are offered on the labelled set), until a week of the ledger's data measures it |
| When it fails | The catalogue can't be read: the part is left out and every tool is offered; the offer raises: every tool; a tool the offer missed: `skills_open` adds its skill for the next round; a ledger write fails: logged, the reply goes on; the ledger can't be read: Vitals "unknown", the route 503; a No-AI answer whose shape isn't known: the generic line. | |
| Since | R14 (v14.0.0): I0 the ids, the ports and the brain's two slots; Parts C and D built it; I1 joined it (persona p14.0, the window's setting, the catalogue as package data, the No-AI words) |

#### C69 · Wardrobe catalog and the ledger (R13)

| Field | Value |
|---|---|
| Name | Wardrobe catalog and the ledger (R13) |
| What it does | Built in R13 (joined; live). Every piece he owns gets its own id (`wi_` + 12 hex): each shirt, each sock and each shoe; a pair of socks or shoes is two pieces plus one pair, a kurta set its pieces plus one set; places (Drawer 2, Shoe rack, the basket), small numbered QR labels for identical copies (`jw1:` + 8 characters, only his own labels count), counts by category (owned, ready, pairs and sets complete) and search ("where is my black belt", Things answering when the wardrobe has none). A piece is always in one of the workbook's 10 states (`wardrobe/states.py`: Ready is the only eligible one). Its history is an ordered, append-only ledger: each event carries its capture time corrected by the phone's send time, a retry or a second record of the same movement changes nothing, an old event can't undo a newer verified one, a refused move asks for a check without holding the piece, an unverified one holds it with its review entry in the same commit (`WardrobeStore.transact`, held to one conformance test). Photos are a press, a crop and a seal (never a private piece's; a person or face check on the phone first); merge, archive and restore are cards (never Approve all); remove waits 30 days in Recently deleted (`wardrobe_item`, "A wardrobe piece"); a sealed wardrobe backup (up to 25 MB) is checked before it is restored, in chunks, twice adding nothing twice. Optional AI tagging of a saved, non-private piece: off by default, its ₹ shown first, at most ₹30 a month, refused for a brain JARVIS has no price for. The pilot's counts (`GET /v1/wardrobe/pilot`, counts only) give the match rate and the wrong status changes; how many pieces were suggested, and how many were unavailable, are not measured in v13.0.0 (no suggestion log) and read null, never 0. | |
| Layer | L5 Skills & Capabilities (L7 for the sealed index and ledger) |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/wardrobe/` (`ports.py` the four parts' contract and the store's `transact` contract, `states.py` the 10 states, their transitions and the one `CARD_ONLY` set, `model.py`, `redact.py` each sink's view, `http.py` with `http_views.py` and `http_parts.py` every route's models), `src/jarvis/wardrobe/catalog/` (the store and its pure fold, search, counts, places, labels, photos and fingerprints, tagging, backup, restore, merge, undo, the tools, the daily sweep, the pilot's counts, the Privacy data), `src/jarvis/api/wardrobe.py` and `wardrobe_settings.py` (the routes, `PUT /v1/wardrobe/settings`), `src/jarvis/api/r13_wiring.py` (the one join, the restore's body cap), `src/jarvis/api/r13_status.py` (`GET /v1/r13`), `scripts/wardrobe_assets.py` and `vendor/vision/r13-1/` (the three on-device models, pinned); evals `evals/r13/catalog.py`, `evals/r13/e2e.py`, `evals/r13/needles.py`, `evals/r13/contract.py`; the ledger's `tests/test_r13_fold_conformance.py` | |
| Depends on | C41 Document store; C51 Keyring (`wardrobe`, `wardrobe_photos`); C28 Tool gateway and audit; C12 Recently deleted; C63 Camera and vision engine; C24 Things; C54 Costs in ₹ and the monthly limit |
| Data it keeps | `wardrobe/{uid}` (the sealed index: pieces, pairs, sets, places, labels, his settings, the month's tagging ₹; at most 900 KB), `wardrobe_log/{uid}_{piece}_{page}` (each piece's events, 200 a page, append-only), `wardrobe_photo/{uid}_{photo}` (a cleaned 512-px JPEG of a non-private piece, sealed `wardrobe_photos`), `wardrobe_fp/{uid}_{shard}` (fingerprints, 200 a shard, sealed), `wardrobe_restore/{uid}` (his purge count, sealed, kept while the wardrobe is: a restore token covers it). Privacy rows: Wardrobe pieces and places (it erases every wardrobe photo and fingerprint too); Wardrobe photos and fingerprints (deleting every photo leaves the catalog usable). Log pages carry a plain `owner` field so they can be found and deleted without the key. | |
| Outside services | None (the optional AI tagging uses the brain that sees pictures, C16) |
| Cost (₹ a month) | ₹0 (≈ 15–20 MB in the first year, inside Firestore's free 1 GiB); AI tagging only if he switches it on: ≈ ₹0.01 a photo, at most ₹30 |
| When it fails | No token key → the wardrobe is off, never in clear; an index that can't be read is never overwritten; a change past 900 KB or the piece limit (400 by default, at most 500) is refused in plain words; a photo that isn't a clean JPEG of the right size is refused; a restore whose seal, schema or token fails writes nothing, and a cut restore runs again without duplicates. Without the key, or after a key change, Privacy says "Couldn't check right now" for these rows and still deletes what is on disk (never "Nothing kept yet"). A private piece takes no label or place by name in a tool call (a card keeps its words in clear). | |
| Since | R13 (v13.0.0): I0 the contract, the states table, the records, the HTTP contract and the pinned models; Part A the catalog; I1 the joins |

#### C70 · Laundry (R13)

| Field | Value |
|---|---|
| Name | Laundry (R13) |
| What it does | Built in R13 (joined; live). The basket, a wash load (only the pieces confirmed in it), drying, pressing and outside laundry or dry-cleaning (his label for the shop, a bag reference, a due date, "overdue" and "short delivery"), pieces coming back in parts, a sock whose partner is missing, and a review queue for every hold, conflict and pending deposit ("Which of these went into the basket?"). Phone form of the checkpoints: "To laundry" and "Back clean" in Camera → Wardrobe, or a tap or a sentence; a fixed camera can feed the same events later. JARVIS prepares and reminds; it never orders, pays, calls or messages a shop: there is no tool that could. Alerts: `laundry_overdue` (important, by day) and `wardrobe_review` (feed only), fixed words. | |
| Layer | L5 Skills & Capabilities |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/wardrobe/laundry/` (flows, review and its one table of answers, the review writer that joins A's commit, holds, corrections, loads, providers, blind periods, history, the tools and the daily job), `src/jarvis/api/laundry.py` (Part B's routes); eval `evals/r13/laundry.py` | |
| Depends on | C69 Wardrobe catalog and the ledger (the store's `transact`); C46 Alert policy; C28 Tool gateway and audit |
| Data it keeps | `wardrobe_laundry/{uid}` (open loads and outside batches; closed ones 90 days), `wardrobe_review/{uid}` (open review entries, at most 100; resolved ones 30 days), `wardrobe_told/{uid}_{key}` (once-only claims, keys starting `laundry_`; 30 days). | |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | An ambiguous name → a review entry and holds, never a guess; a step on a piece not in that load is refused; a batch with no due date never alerts; a hold always has its entry (one commit; A's daily sweep repairs one left without). | |
| Since | R13 (v13.0.0): I0 the joins (the review writer in A's commit); Part B the laundry; I1 the joins |

#### C71 · Outfits (R13)

| Field | Value |
|---|---|
| Name | Outfits (R13) |
| What it does | Built in R13 (joined; live). "What should I wear tomorrow" by fixed rules that explain themselves (`styling/rules.json`): slots, dress codes, event rules (a formal meeting, Diwali, Holi with "okay to stain" pieces only, a rainy day), colour pairing and rewear defaults; a primary look and up to two alternatives, each with its reasons, the actual piece ids, its compromises and any gap with a next action ("press the white shirt", "collect from the dry-cleaner tomorrow"). Plans and reservations; several events in a day with a declared shared base; wearing a piece ("I'm wearing it", "done for today") makes one wear and is never treated as a change. Tomorrow in his own timezone; the one calendar he picks (only the fields he picks, a title never stored); tomorrow's weather for his R11 place. Alerts: `outfit_ready` (the evening before) and `outfit_changed` (a planned piece went to the laundry), important by day, fixed words. Helpers → Wardrobe and Camera → Wardrobe (Part D) are the panels of all three parts. The AI stylist stays in R17. | |
| Layer | L5 Skills & Capabilities (L3 for plans and their refresh) |
| Skill | Decision Support |
| Where in the code | `src/jarvis/wardrobe/styling/` (`rules.json` and its check, the engine, plans, reservations, refresh, calendar, outlook, wear, preferences, the tools, the 5-minute `outfit_clock`) and `src/jarvis/wardrobe/phone/` (Part D: the No-AI sentences in `src/jarvis/offline/phrases_r13.py` and the Privacy rows), `src/jarvis/api/outfits.py` (Part C's routes); the console's `console-helpers-wardrobe.js`, `console-wardrobe-pieces.js`, `console-wardrobe-scan.js` and `console-wardrobe-words.js`, `console-vision-r13.js` (the three on-device wardrobe models as vision tasks), `console-wardrobe.css`, the Camera panel's Wardrobe sub-tab, the door's `wardrobe()`, `tag()`, `thumb()` and `drop()` (`console-r7-send.js`); evals `evals/r13/styling.py`, `evals/r13/phone.py`, `evals/r13/e2e.py`, `evals/r13/needles.py` | |
| Depends on | C69 Wardrobe catalog and the ledger; C30 Calendar and reminders (the governed background read); C60 Helpers (R11's weather); C17 Brain switch, No-AI and offline mode; C46 Alert policy |
| Data it keeps | `wardrobe_plans/{uid}` (plans, reservations, shared bases, his rule words and preferences, and his calendar choice, alerts and auto-swap; sealed `wardrobe`; 90 days after the event; at most 20 calendar plans), `wardrobe_cal/{uid}` (the last calendar read: event fingerprints, times, the dress code found, never a title), `wardrobe_outlook/{uid}` (today's and tomorrow's weather summary), `wardrobe_told/{uid}_{key}` (once-only claims, keys starting `styling_`). | |
| Outside services | Google Calendar (the one calendar he picks, through the governed read); Open-Meteo (through R11's helper code, about 2 calls a day) |
| Cost (₹ a month) | ₹0 (one Calendar read an hour at most, two Open-Meteo calls a day) |
| When it fails | No calendar or not "Allow" → manual plans only, said in Settings; no weather → "Weather unknown: I assumed indoors"; no complete look → the gap and a next action; a cancelled event → a draft, no alert; a rules file that fails its check → the part is "setup failed" and the others run. After a key change his plans can't be opened and are never overwritten (see C51). | |
| Since | R13 (v13.0.0): I0 the joins, the console's sub-tabs and the two named pixel panels; Parts C and D; I1 the joins |

#### C72 · Try-on figure (R13.1)

| Field | Value |
|---|---|
| Name | Try-on figure (R13.1) |
| What it does | Built in R13.1 (Parts A, B and D, joined at I1, v13.1.0; live). In Helpers → Wardrobe a section "Try it on" shows a plain grey 3D figure shaped from six measurements he types (height, shoulders, chest, waist, hips, inseam; whole cm, each in its range; one not typed is estimated from his height and shown "estimated"), labelled "Estimated from your measurements". It is drawn on his phone or laptop with three.js r187 (no addon, no outside host), from a MakeHuman/MPFB2 base (CC0) shaped, posed, cut and quantised by a pinned build script and checked by its SHA-256 when served. Each piece of a suggested outfit is drawn on a ready-made shape (shirt, tee, kurta, trousers, shorts, wrap, jacket open or closed, shoes, sandals, belt, watch, socks) in its own colour and a patch of its own photo, every shape marked "Approximate", its real photo beside it; turn, zoom, tuck in or out, layers, swap and undo, compare two looks. When he asks what to wear (chat or voice, laptop or phone), JARVIS decides by R13's rules and the reply opens the try-on card by itself, the figure already dressed in that look (row 388: `outfit_suggest` puts ONE reply card of kind `tryon` beside its answer, piece ids only, a private slot covered; the AI never sees it, Telegram never shows it); Helpers → Wardrobe opens dressed in today's look (tomorrow's from the evening). A swap with a piece that isn't ready is a draft that can't be confirmed; "Use this look" re-checks on the server and makes ONE `outfit_plan` call that locks every slot at once (the R13 fix shipped here: a piece that isn't ready can't be locked or reserved). Private pieces are never drawn: the figure always wears a plain base layer. If 3D can't run, a checklist with each piece's photo can still change a piece or confirm the outfit. "Save a picture of this look" makes a PNG on his device with fixed words only. Measurements versioned (current, a draft, 5 earlier); "Delete all my try-on data" is the Privacy delete of `tryon_all` with his passkey (OPS-05). | |
| Layer | L1 Interaction (the web section) and L8 Response & Output (the figure), L7 for the sealed measurements |
| Skill | Task & Productivity (the wardrobe skill) |
| Where in the code | `src/jarvis/wardrobe/tryon/` (I0: `model.py` the measurements, ranges and sample, the template table, the palette, the words and ids; `http.py` with `http_figure.py` and `http_seeme.py` every route's models; `ports.py` the seams between the two parts; `kept.py` the Try-on Privacy section and its stand-ins; `part.py` Part A's join), `src/jarvis/api/tryon.py` (Part A's routes under /v1/tryon), `src/jarvis/api/tryon_assets.py` (the figure's manifest-checked files), `src/jarvis/api/r13_wiring.py` (the six parts' join), `src/jarvis/api/wardrobe.py` (`run_panel_tool`, the panel's one gateway call), `src/jarvis/wardrobe/styling/actions.py` (the R13 fix), `src/jarvis/wardrobe/styling/ready.py` (the one readiness rule `outfit_plan` and the figure both read), `src/jarvis/wardrobe/styling/tryon_card.py` and `TryOnCard` in `src/jarvis/tools/reply_cards.py` (row 388's card); the console's `console-tryon.js`, `console-tryon-list.js`, `console-tryon-form.js` (the section's measurements, shapes and OPS-05 button, split out at I1), `console-tryon-3d.js`, `console-tryon-glb.js`, `console-tryon-cloth.js`, `console-tryon-card.js` (the card under a reply, loaded by `console-r7.js` and called from `console-media.js`'s `cards()`) and `console-tryon.css`, the hook in `console-helpers-wardrobe.js`, `JarvisPrivacy.remove` in `console-privacy.js`; the engine's contract `tests/fixtures/r13_1/engine_contract.mjs`; `src/jarvis/wardrobe/tryon/` (Part A: `store.py` his sealed measurements and choices, `versions.py`, `options.py`, `assets.py`, `looks.py`, `confirm.py`, `saved.py`, `privacy.py` and `erase.py` for OPS-05); Part B's build script `scripts/mannequin/` (from MakeHuman/MPFB2's CC0 base, pinned) and its release `src/jarvis/api/static/vendor/mannequin/m1/` (`body.glb`, `garments.glb`, `MANIFEST.json`, the licences); evals `evals/r13_1/run.py`, `contract.py`, `looks.py`, `figure.py`, `console.py`, and I1's `e2e.py` and `needles.py` through the real app (`wired.py`) | |
| Depends on | C69 Wardrobe catalog and the ledger (pieces, crops, readiness); C71 Outfits (plans, `outfit_plan`); C51 Keyring (`tryon`); C53 Privacy dashboard (the passkey delete); C28 Tool gateway and audit; C01 Console |
| Data it keeps | `tryon/{uid}` (his measurements: current, a draft and up to 5 earlier versions, which ones he typed; each piece's figure shape; up to 10 saved comparisons by piece id, never a picture; sealed `tryon`; at most 200 KB). Never in a tool result, a log, an alert, the audit's text, Google or the R13 wardrobe backup. Privacy rows (section "Try-on"): Your measurements and your 3D figure; All your try-on data (OPS-05: the copies in JARVIS's daily backups are gone within 7 days); Only on this device (nothing kept). | |
| Outside services | None (the figure's files are served by JARVIS itself, about 3–3.5 MB to each device once) |
| Cost (₹ a month) | ₹0 |
| When it fails | No WebGL2, a file that fails its sum, a lost context, a first render over 10 s or a slow device → the checklist; a crop that can't be read → colour only; no key → Try-on is off, never in clear; a measurement out of range → refused in words; a look that leaves out its watch, belt, outer layer or socks can't be used for a plan yet (R13's engine adds them back), said in words; a piece that isn't ready → a draft, refused by the server's check and again by `outfit_plan` itself; the part off or failed → its Privacy rows say "Couldn't check right now" and still delete by path. | |
| Since | R13.1 (v13.1.0): I0 the contract, the types, the HTTP contract, the engine contract, the stubs and the R13 fix; Parts A (data), B (the figure) and D (the console) built it; I1 joined it |

#### C73 · See it on me (R13.1)

| Field | Value |
|---|---|
| Name | See it on me (R13.1) |
| What it does | Built in R13.1 (Parts C and D, joined at I1, v13.1.0; live). Optional and paid, off until his typed YES; for a garment he is thinking of BUYING (his words of 17 Nov 2026). He gives its photo (a shop photo, a website picture or a screenshot, uploaded or shared in; JARVIS never fetches a web address) and picks its type and colour; JARVIS suggests up to two non-private pieces he owns to wear with it by R13's rules (or he picks them). One full-length photo of him, checked on his device (one person, at most one face) and sealed; on a press JARVIS sends it, the new garment's photo and his pieces' crops to Google's image model (Gemini 3.1 Flash Image on Google Cloud's Agent Platform, processed in the United States) and shows ONE picture marked "Generated 2D style preview — not a photo; the fit is not exact", with the new garment ("not in your wardrobe") and his exact pieces listed beside it. The new garment is never added to his wardrobe by itself; its photo is untrusted content (only its bytes are sent, its words are his fixed choices). The ₹ (about ₹9 with GST) is shown before every picture and nothing is sent until he confirms; a cap of ₹300 a month with GST, atomic and fail closed, and his overall monthly limit both apply. His YES is bound to the provider, model and location, never to the day's ₹. Never sent: underwear, vests, anything private, his measurements, anyone else's photo. Owner-only and console-only: no tool, chat, voice, Telegram or script can start a picture. The provider sits behind a port in `jarvis.llm` (another model of the family is a setting and a new YES); the model's end date is watched (a notice 30 days before, off from that day). | |
| Layer | L4 Core Reasoning (a vendor model behind `jarvis.llm`), L6 Integration & Tools, L7 for the sealed photo and pictures |
| Skill | Creative (with Security Advisor for consent and the cap) |
| Where in the code | `src/jarvis/llm/tryon.py` (I0: the provider port, its price table and estimates, the billed-or-not errors, the one rule for fixed words `FIXED_WORDS`, the lazy factory), `src/jarvis/llm/tryon_gemini.py` (Part C's Gemini adapter: REST with a bearer token, fixed words only, the answer streamed under its cap, text parts never read), `src/jarvis/api/tryon_wiring.py` (the provider, built lazily once with ADC tokens only while pictures are on), `src/jarvis/wardrobe/seeme/` (Part C's package: `part.py` its join, `consent.py` his YES bound to every line he read, `cap.py` the atomic monthly cap, `estimate.py`, `pair.py`, `make.py` the press, `books.py` its close, usage and audit line before the call, `pictures.py`, `garments.py`, `vault.py`, `privacy.py`, `jobs.py` `seeme_daily`, `texts.py`), `src/jarvis/api/seeme.py` (Part C's routes under /v1/seeme), `src/jarvis/billing/spend.py` (GST and his monthly limit), `src/jarvis/api/r13_status.py` (`limited`, 6 presses a minute); the console's `console-tryon-me.js` and `console-tryon-photo.js` (the third pixel panel), the door's `person()`, `garment()`, `picture()`, `garmentPhoto()` and `myPhoto()` (`console-r7-send.js`), `shrink(file, {maxKb})` (`console-r111-files.js`); the deploy's Agent Platform API, prompt-only role `jarvisTryOn`, cache switch and the `jarvis-tryon` budget alert (`deploy/cloudrun.sh`); `tests/r131_fake_tryon.py` (a one-garment fake provider) | |
| Depends on | C72 Try-on figure (the look, the fresh check); C69 Wardrobe catalog and the ledger (the crops); C54 Costs in ₹ and the monthly limit; C51 Keyring (`tryon`, `tryon_photos`); C53 Privacy dashboard; C17 Brain switch, No-AI and offline mode (off in No-AI mode) |
| Data it keeps | `tryon_person/{uid}` (his one photo, a cleaned JPEG of at most 700 KB and 1,568 px, sealed `tryon_photos`, until he deletes or replaces it), `tryon_consent/{uid}` (his YES: when, the fixed template's version and hash, provider, model, location; sealed `tryon`; goes with his photo), `tryon_picture/{uid}_{id}` (a picture as Google returned it, sealed `tryon_photos`; 30 days unless kept, at most 24 kept), `tryon_garment/{uid}_{id}` (the photo he gave of a garment he may buy, a cleaned JPEG of at most 700 KB, its type and colour words, sealed `tryon_photos`; 30 days, or while a kept picture shows it; at most 20; never a wardrobe piece), `tryon_spend/{uid}_{YYYY-MM}` (the month's try-on ₹, holds and pictures, numbers only; 13 months). Privacy rows (section "Try-on"): Your photo for See it on me, and your YES; See it on me pictures and garment photos; Try-on spend (not deletable: his cap's record). | |
| Outside services | Google Agent Platform (Gemini 3.1 Flash Image in the `us` multi-region; off until the deploy's role and his YES; not called by any test or eval). The deploy's role `jarvisTryOn` holds only `aiplatform.endpoints.predict`, never a broader role: one it can't set back is taken off JARVIS's account and pictures stay off. Accepted risk: that permission still allows prompts to any Agent Platform model, so a compromised runtime could spend outside JARVIS's cap; the `jarvis-tryon` budget alert at ₹300 (`300INR`; an account billed in another currency adds it by hand) is the outside brake |
| Cost (₹ a month) | ₹0 unless used; ≈ ₹8.5–9 a picture with 18 % GST; at most ₹300 a month (≈ 33–34 pictures) |
| When it fails | Not configured, no role or the API off → off, in words; any non-200 → nothing charged, the hold released; a timeout after sending or a cut answer → "may be charged", kept at the hold; a blocked picture → its words (billed); the cap or limit unreadable → refused (fail closed); past the model's end date → off until a newer model and a new YES; Google's text parts are never read. | |
| Since | R13.1 (v13.1.0): I0 the port, the price table, the money helpers, the door, the deploy's steps and the stubs; Parts C (the server) and D (the console) built it; I1 joined it |

#### C74 · Calls: cards, approvals, limits and records (R18)

| Field | Value |
|---|---|
| Name | Calls: cards, approvals, limits and records (R18) |
| What it does | Built in R18, "Calls from your laptop" (I0's seams and Part A1, joined at I1, v18.0.0; live). He says who to call and why, in the chat or in Calls → New call: a blank card, or a ready one (a laundry pickup, the laundry's status, an appointment: `calls/templates.py`, which only writes a draft). `calls/cards.py` makes the call card: the number checked as an Indian number (emergency and helpline numbers such as 100, 108 and 112, premium 1900 numbers, international numbers and other short codes are refused; toll-free 1800 numbers are allowed), or a saved contact's number when exactly one matches; the purpose; what JARVIS may say and agree to; English plus up to 3 Indian languages that passed the language check (C76) with an option he allows (English before its first check is offered "not yet checked", the Workshop's I1 decision); the longest it may last (6 minutes by default, never above his setting); "never called before"; and the ₹ estimate (speech on the cheapest passing option, the fast-tier brain at about 4 turns a minute and the summary; a price JARVIS doesn't know makes the estimate unknown, never ₹0). His free text is read into a draft by the fast tier, and a number is taken only if he typed it. Placing a call is R3: Call on the card (in the Calls panel, under a chat reply as the `call_card` reply card of `calls/chat_card.py`, or on his phone, C78) runs the gateway's `calls_place` card every time (no standing Allow, never Approve all, no "don't ask again"), with his passkey when "Require passkey for irreversible actions" is on; a number never called before needs the passkey and is refused while that requirement is off (`calls/approvals.py`). The card's text shows the number's last four digits only. His approval issues a dial grant, one use and 10 minutes, bound to the number and the card's content (`CallCard.digest`); just before the dial the call engine (C75) spends it for that call, and the day's limits are counted with it in one transaction (`calls/limits.py`: 10 calls a day, 2 to one number, 3 numbers never called before, one redial of a number that did not answer, none from 21:00 to 08:00 IST or that could run past 21:00; the card's own ₹, ₹20 a call, what is left of ₹200 a month for calls and of his overall monthly limit). Grants live in memory only, so after a restart nothing can be dialled on an old approval. After the call `calls/records.py` seals the audio (8 kHz WAV, I1), the transcript (each line in its language and in English) and the English summary with the vault's envelope encryption (C42); if the other person objects, the audio and the transcript kept so far are deleted and only the summary's notes stay. A booking card's slot must start and end inside one of his windows; after the call the appointment goes on his Google Calendar through the gateway's `calendar_create_event`, with Undo (`calls/booking.py`). Records are kept 30 days unless he presses Keep (the `calls_retention` tick job, `calls/retention.py`). Answering the calls he misses (row 104, `calls/answering.py`) is off until he switches it on (`calls_answer_mode`, R2; switching it on is always its own card): only after 5 rings (his setting), for everyone, saved contacts only or everyone but saved contacts, never a withheld number, never without his first name or past the month's calls cap; JARVIS then takes a message and agrees to nothing. A settings change that lets calls spend more (a higher cap, more minutes, Sarvam, the balanced tier) needs his confirmation (`confirm_raise`). |
| Layer | L5 Skills & Capabilities (L4 for the approval and the limits, L7 for the store and the sealed records) |
| Skill | Communication (Task & Productivity for a booking) |
| Where in the code | `src/jarvis/calls/` (the package; I0's seams: `models.py` the cards, records, states, settings and every cap and limit as a constant, `store.py` `DocCallStore` with each number sealed and its counters in one transaction, `settings.py` his settings with their defaults, `tools.py` `calls_place` and `calls_answer_mode`, `ports.py`; Part A1: `cards.py`, `approvals.py`, `limits.py`, `records.py`, `retention.py`, `booking.py`, `templates.py`, `answering.py`; I1: `chat_card.py`), `src/jarvis/config_calls.py` (R18's settings, a base class of `Settings`: the speech keys and prices, the caps, the retention), `src/jarvis/api/calls_routes.py` (I0's routes under /v1/calls: owner only, bodies of at most 16 KB, every answer no-store, the live socket's one-use ticket), `src/jarvis/api/calls_handlers_cards.py` (Part A1's REST work), `src/jarvis/api/calls_console.py` (I1: what the console reads beside A1's views), `src/jarvis/api/r18_wiring.py` (I1: `wire_r18`, `r18_tools`, `finish_r18`, `r18_tick_jobs`), `src/jarvis/tools/reply_cards.py` (the `call_card` kind); the console's `console-calls.js` (the Calls panel, loaded by `console-r7.js`), `console-calls-card.js`, `console-calls-form.js`, `console-calls-list.js`, `console-calls-settings.js`, `console-calls-shapes.js`, `console-calls-api.js`, `console-calls-vitals.js` (Vitals' calls line), `console-calls.css`, `src/jarvis/api/console_calls_assets.py` (their place on the console's allow-list); tests `tests/test_r18_i1_join.py` |
| Depends on | C28 Tool gateway and audit; C18 Approval cards and Approve all; C52 Permissions and passkeys; C42 Document vault; C51 Keyring; C54 Costs in ₹ and the monthly limit; C30 Calendar and reminders; C33 Contacts; C11 Scheduler ticks and watchdog; C16 Brain router and LLM layer; C75 Call engine, hub and live listening; C76 Call speech and the language check |
| Data it keeps | `calls/{uid}/cards/{card_id}` (a call card: the number sealed with the `calls` key and a 128-bit HMAC reference beside it; draft, approved, used, cancelled or expired), `calls/{uid}/records/{call_id}` (one call: its state, languages, times, ₹ by part, the references of its audio, transcript and summary, the booking's event id, its retention), `calls/{uid}/sealed/{call_id}_{kind}` and `calls/{uid}/sealed_chunks/{call_id}_{kind}_{nn}` (the audio, the transcript and the summary, each under its own key wrapped by the `vault` key, in 512 KiB chunks; a delete removes the header and its key first), `calls/{uid}/days/{YYYY-MM-DD}` (the day's counters, IST), `calls/{uid}/months/{YYYY-MM}` (the month's calls ₹), `calls/{uid}/numbers/{ref}` (a number called before, by its reference: first and last call, how many), `call_settings/{uid}` (his caps, first name, default languages, answering, retention, the audio switch, Sarvam and the balanced tier). Records 30 days unless kept (a setting of at most 30). The Privacy panel has no calls row yet: a call is deleted in Calls → Calls or by the retention job. |
| Outside services | Google Calendar (a booking's appointment, through the gateway); Google Contacts (a saved contact's number, the answering rule's contacts) |
| Cost (₹ a month) | ₹0 for the skill itself (a few Firestore reads and writes a call). A call's own ₹ is its speech (C76) and its brain (C75), held to ₹20 a call and ₹200 a month for calls by default (`config_calls.py`; his settings up to ₹200 a call and ₹3,000 a month); the plan's estimate for 20 calls of 4 minutes is about ₹20–40 a month |
| When it fails | Calls off → 503; without the token key or a private brain nothing is wired and the routes answer 501; no gateway → no Calls panel work (501). A number or a card that can't be placed says why in plain words with a stable code, and nothing is issued; a number never called before while the passkey requirement is off is refused with how to switch it on; a card changed after its approval no longer matches its grant; after a restart no grant is live; a limit, the month or his overall limit that can't be read refuses (fail closed); a stored card or record that doesn't read back is "unreadable", never "no card"; a sealed part that doesn't open is `RecordUnreadable`, never empty; a part that fails to save is logged and the others are kept (I1); a contacts look-up that fails means "don't answer". |
| Since | R18 (v18.0.0): I0 the seams (models, protocol, ports, store, settings, prices, tools, routes); Part A1 the skill; I1 the join (`r18_wiring.py`, `join.py`, the chat's call card, English before its first check) |

#### C86 · Posture, your day and screen time (R8)

| Field | Value |
|---|---|
| Name | Posture, the day strip and screen time at the desk (R8) |
| What it does | Built in R8 (Part C, joined at I1, v8.0.0; live since 1 Dec 2026). Three all-day desk helpers, shown in Camera → Desk (`console-coach-desk.js`). **Posture** (a home rule, run on the home laptop on the home camera, C88): about once a second (twice while a slouch is suspected), on one body at a time. The first 10 seconds it judges are his upright (the median of his torso lean and neck angle, capped so a slouch can't become it); a slouch is the torso leaning, or the head pushed forward, past that baseline, and it ends only after some good posture, not a glance up. Held 60 seconds it is one slouch span and asks for one nudge, at most 3 an hour. A frame where the shoulder, ear and hip can't be seen well is not judged. **The posture nudge** (`helpers/nudges/posture.py`, kind `nudge_posture`) is off until he switches it on in Helpers → Nudges; then, inside its window and days, it sends one fixed sentence once per span, at most 3 an hour and 8 a day whatever caps he set, and only about him: a guest's or an enrolled person's slouch nudges nobody. No count, angle or time is in a message or a log line. **Activity** (a home rule too): each minute is desk (he is in view), phone or eating (a phone, or food, a bowl or cutlery, within his reach) or away (frames came but he did not); only each segment's kind, start and end are kept. **Your day** (`coach/day.py`, `GET /v1/coach/day`): the kept segments of one local day as one strip, with "off" where the coach wasn't looking, the totals and the longest sitting stretch (desk, phone and eating in a row, broken by a few minutes away). **Screen time**: ActivityWatch, a free program he installs on the laptop (never shipped), is read by the home bridge's `activitywatch` plugin through its local address (`AW_URL`): per-program minutes while he was at the keyboard and the active minutes; window titles are dropped as they are read and never leave the laptop, and a program's name is shortened. Vitals shows a screen-time line ("off until ActivityWatch is installed" until then). **The brief** gets one line in its Helpers section about yesterday: time at the desk, the longest sitting stretch and screen time in total, never posture, a program's name or a time of day. The Desk pane shows the posture coach's newest view (every 5 seconds while it is open), the day strip and its tiles. The desk coaches run whenever a home camera is set for the Desk and may look; none after "cameras off" or in a "never" room. |
| Layer | L5 Skills & Capabilities (L1 for the Desk pane, L6 for the bridge plugin) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/home/posture.py` (`PostureCoach`), `src/jarvis/coach/home/activity.py` (`ActivityCoach`), `src/jarvis/helpers/nudges/posture.py` (`PostureNudger`, `on_report`), `src/jarvis/coach/day.py` (`strip`, `DayService`), `src/jarvis/coach/brief.py` (`CoachDayBrief`), `src/jarvis/coach/screentime.py` (`BridgeScreenTime`), `src/jarvis/homebridge/activitywatch.py` (`GET /bridge/v1/screentime`), `src/jarvis/api/coach_day.py` (/v1/coach/day), `src/jarvis/vitals/own.py` (the screen-time line), `deploy/home/bridge.env.example` (`AW_URL`); the console's `console-coach-desk.js` (Camera → Desk: the promise, Posture, Your day, the sessions of C87), `console-coach.css`; tests `tests/test_r8_c_posture.py`, `tests/test_r8_c_day.py`, `tests/test_r8_c_activitywatch.py`, `tests/browser/test_r8_desk_pane.py`; eval `evals/r8/desk.py` |
| Depends on | C88 Home vision on the laptop (where posture and activity run); C85 Camera setup and the no-cloud check (a home camera set for the Desk); C89 Tracking everyone or one person (whose results are kept); C60 Helpers (the nudges' gate, the brief's Helpers section); C19 Morning brief; C39 Home bridge; C55 Vitals |
| Data it keeps | In `coach_results` (C89, sealed with `coach`): the posture tallies (slouch spans, seconds slouched in them, nudges asked, the share of time upright) and the activity segments (kind, start, end), every 15 minutes and at a session's end. A posture nudge is recorded like every other nudge, by the helpers' gate (C60). Screen time is read from the laptop when asked, never stored; no window title ever reaches the cloud. |
| Outside services | None (ActivityWatch runs on his laptop) |
| Cost (₹ a month) | ₹0 |
| When it fails | No home camera set for the Desk → the pane says the coach starts once the camera is checked and set; nobody in view → "Not in view of the home camera right now."; a pose model file whose bytes don't match its pin (C84) → it is never loaded, so posture and activity can't look; the laptop's object model not installed (a kit older than 0.4.0, or a file that doesn't match its pin, C100) → no phone or eating minutes; the laptop asleep or off → those minutes are "off"; no ActivityWatch → screen time off until it is installed; the laptop unreachable → "Couldn't be read from the laptop just now." (amber in Vitals); no token key → nothing is kept. There is no switch for one coach alone: the four desk coaches run whenever a home camera is set for the Desk. |
| Since | R8 (v8.0.0): Part C; I1 the join (the nudge only about him, a known body's state kept while he is away for up to an hour, the day strip in the brief, screen time in Vitals) |

#### C87 · The desk coaches and the blood-pressure reading (R8)

| Field | Value |
|---|---|
| Name | The desk coaches, the coaches' registry and the blood-pressure reading (R8) |
| What it does | Built in R8 (I0's registry and words, Part D the coaches, joined at I1, v8.0.0; live since 1 Dec 2026). **The registry** (`coach/usecases.py`) lists every coach of R8 and R8.1: its id, row, spot, the camera it runs on (a laptop's browser, the phone or the home camera), its engine tasks and rate, whether it is health data, and the one model its kept numbers must fit; a tally that doesn't fit is dropped, never repaired. R9 adds the kitchen spot, R9's 11 photo coaches and R9.1's six, each with its mode, live or still (C98); since R9.1 those six are offered on the kitchen camera (C101, C102). **On the laptop's webcam**, in Camera → Desk → sessions: the Reaction game (`hands`: touch the lit one of five circles; each time from the light to the touch), Breathe (`pose`, the shoulders: a pacer to a tenth of a second and an estimate of breaths a minute, "not a medical measure"), Water (`hands` and `objects`: a cup, bottle or glass raised to the lips and lowered is a sip; every 8 sips a glass), Hand exercises (`hands`: open and close, finger taps, thumb to finger, with the range of movement) and Reach and grasp (`hands` and a cup: each reach timed and scored, the same moves always the same score, practice scores only). A tap starts the camera through its one door; the driver (C84) hands Results only to that coach; the view is drawn by the one renderer (`console-coach-view.js`) from fixed widgets; Stop, the chip, "cameras off" or closing the pane ends it and keeps each body's tally. "Keep a small window on top" (Chrome's Document Picture-in-Picture) holds the view, the chip and Stop: while it is open and visible a hidden console tab keeps the camera on; closing it, or both hidden, stops it. **On the home camera** (home rules on the laptop, C88): Seated movement (six seated moves counted side-on; a set's target starts at 10, drops after an unfinished set and rises after two easy ones) and the blood-pressure posture checklist (back supported, feet flat, legs uncrossed, arm at heart level, still, and five minutes' rest, with a score). **The blood-pressure reading** (the owner's choice: the camera reads, he confirms): the webcam's `digits` task reads the monitor; `console-coach-bp.js` turns three lines into systolic, diastolic and pulse (each line read surely, the top number the larger; else nothing, never a guess); he confirms or corrects it, and only a confirmed reading is sent (`POST /v1/coach/bp/readings`) and kept. Its view gives his own trend and the category from the American Heart Association's 2025 "Blood Pressure Categories", with that source named, and "Talk to your doctor about this reading." where the category says so; above 180/120 the Association's own steps come first (wait five minutes and measure again; if it is still that high, contact your doctor right away; with chest pain, shortness of breath, back pain, numbness or weakness, a change in vision or difficulty speaking, call emergency services). **Not medical**: every coach speaks only fixed sentences ("Practice only, not medical advice. Stop if anything hurts."), and an automated test scans every coach's words, the home rules, the category lines and every view the evals make for diagnosis, medicine or dose words. Every coach module is held to the engine's guard: no page, network, storage or camera. R10: the blood-pressure reading refuses a `digits` line with a decimal point or a unit, so `digits` v2 never changes it (C105); the registry gains the `care` spot and R10's six checks, kept only by Care (C104). |
| Layer | L5 Skills & Capabilities (L1 for the panes) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/` (the package: `usecases.py` the registry and its tally models, `sources.py`, `ports.py`, `words.py` the fixed words and `NOT_MEDICAL`, `bp.py` the reading's rules, the category table and `SEVERE_STEPS`, `water.py`), `src/jarvis/coach/home/seated.py`, `src/jarvis/coach/home/bp_posture.py`, `src/jarvis/api/console_r8_assets.py` (every R8 console file in the console's allow-list); the console's `console-coach-reaction.js`, `console-coach-breath.js`, `console-coach-water.js`, `console-coach-handrehab.js`, `console-coach-reach.js`, `console-coach-bp.js`, `console-coach-bpcard.js` (the reading card in the Desk pane: read, confirm, correct or type, the saved card and 30 days; builder K), `console-coach-geom.js` (the shared geometry, pure; `aspectOf`), `console-coach-view.js` (the one view renderer; R8.1's Workout pane and its coaches are C91 to C95); tests `tests/test_r8_d_coaches.py`, `tests/test_r8_not_medical.py`, `tests/test_r8_i1_safety.py`, `tests/test_r8_k_bp_card.py`, `tests/test_r8_review_aspect.py`; eval `evals/r8/coaches.py`, `evals/r8/run.py` |
| Depends on | C84 Vision engine v2 (the driver, `hands`, `digits`); C63 Camera and vision engine (the camera's one door); C88 Home vision on the laptop (seated and the checklist); C89 Tracking everyone or one person (whose results are kept); C86 Posture, your day and screen time (the Desk pane) |
| Data it keeps | In `coach_results` (C89, sealed with `coach`): each session's tally (counts, milliseconds, seconds, 0–100 scores, labels from the coach's own list, its start and end) and each confirmed blood-pressure reading (under the coach id `bp-reading`; never one he didn't confirm). `coach_routines/{uid}_{rid}` (sealed with `coach`): his reference routines and a posture calibration, as joint angles only, never a point or a picture; R8.1's tai-chi and dance recordings are the only ones written (C93), and no screen writes a posture calibration yet. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (everything runs on his laptop and phone; no AI call) |
| When it fails | A tally that doesn't fit its model is dropped; no token key → nothing is kept; the camera not allowed → the pane says how to allow it; a camera or room switched off → the session stops; a browser without the small window → "Keep the console visible while a session runs."; a monitor's screen it can't be sure of → "I can't read that screen. Please type the numbers, or hold it up and retake."; a model file whose bytes don't match its pin (C84) → it is never loaded, so the coaches that need `pose` or `hands` can't start. Not done: a glass the water coach counts is kept as its tally but not yet added to the Helpers water log (`coach/water.py` is built, no route joins it). |
| Since | R8 (v8.0.0): I0 the registry, the words, the geometry and the stubs; Part D the coaches, the checklist, the category table and the reading's rule; I1 the join (the safety steps above 180/120, the `digits` reader's test, the small window keeping the camera on) |

#### C92 · Strength and form on the tripod phone (R8.1)

| Field | Value |
|---|---|
| Name | Strength and form: reps and tempo, the warm-up, band work, form tips, the plank and the space check (R8.1) |
| What it does | Built in R8.1 (builder E, rows 132, 218, 219, 220, 222 and 223; joined at I1, v8.1.0; live since 1 Dec 2026). Six coaches of the Workout pane (C91), each a use case of the driver (C84) on `pose` from the tripod phone, one body's state at a time, with fixed rules and no AI call. **Reps and tempo** (`reps`): the exercise is found from the body (squat, lunge, push-up, curl, shoulder press, jumping jack), each counted on one joint angle: a dip below its low line, then a rise above its high line, so a half rep never counts; the tempo is how long each rep moved down and up, a pause at the top or bottom not counted as moving; 20 seconds without a rep starts a new set. **Warm-up** (`warm-up`): six moves ticked in any order once each is done its number of times (reach overhead 5, knee lifts 10, squats 5, side bends 6, hip hinges 5, jumping jacks 10), each with its own counter and a check of the body's shape, so one move never counts for another. **Band work** (`band`): reps of the working elbow (bent past 110° and straightened past 150°) and, within about 0.3 seconds unseen, a prompt when the hand holding the band leaves the picture; the band's anchor is the pane's to watch (C91). **Form tips** (`form`, squats and push-ups, side or front): each rep is judged once, at its end, by five fixed rules (depth, chest up, knees out over the toes, hips in one straight line, elbows in), at most one tip a rep (the first rule broken), "Good rep." when it is clean. **Plank** (`plank`, side on): the hold runs from the first plank frame to the last, and a second out of the plank ends it; hips more than 10° below or above the straight line for a second is one sag or one pike, each said once as a fixed tip; the longest hold is kept. **Space check** (`space-check`, `objects` and `pose`, about twice a second): before a session, his space is his width plus half his height on each side, from his knees to the floor; a thing from a fixed list of 33 (a chair, sofa, bottle, ball, dog and so on) whose box reaches into it with a score of 0.4 or more is named once two of the last three looks saw it; it keeps nothing. Every coach's words are fixed and end with "Stop if anything hurts."; `tests/test_r8_not_medical.py` scans them all. |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | The console's `console-coach-reps.js`, `console-coach-warmup.js`, `console-coach-band.js`, `console-coach-form.js`, `console-coach-plank.js` and `console-coach-space.js` (each held to the engine's guard, importing only `console-coach-geom.js`); their registry entries and tally models in `src/jarvis/coach/usecases.py`; tests `tests/test_r81_e_coaches.py`, `tests/fixtures/r8/strength_sequences.mjs`; eval `evals/r8_1/strength.py` |
| Depends on | C91 The Workout pane (the session, the band's anchor); C84 Vision engine v2 (the driver, `pose`, `objects`); C87 (the registry and the shared geometry); C89 Tracking everyone or one person (whose results are kept) |
| Data it keeps | In `coach_results` (C89, sealed with `coach`), one tally a body: reps (the exercise, sets, reps, the mean seconds down and up), warm-up (moves done, of six), band (reps, prompts), form (the exercise, reps, clean reps, tips), plank (the longest hold, sags, pikes), each with the session's start and end. The space check keeps nothing. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | A point the model is unsure of (visibility under 0.5) is not used, so a body half out of view counts nothing; a move the rules don't recognise is not counted; the space check before he stands in view says "Stand where you will exercise, all of you in view."; a pose model file whose bytes don't match its pin (C84) → it is never loaded, so nothing starts. The phone may stand upright: each coach takes its points in the frame's height units (`scaled` by the Result's aspect, `console-coach-geom.js`; the R8.1 review), and the tests run the same scene through a square and an upright frame; none has run on a real upright phone yet. |
| Since | R8.1 (v8.1.0): builder E; I1 the join |

#### C93 · Flow and balance on the tripod phone (R8.1)

| Field | Value |
|---|---|
| Name | Flow and balance: yoga, single-leg balance, Pilates, and tai chi and dance against his own recording (R8.1) |
| What it does | Built in R8.1 (builder F, rows 221, 226, 231, 232 and 236; joined at I1, v8.1.0; live since 1 Dec 2026). Five coaches of the Workout pane (C91), each a use case of the driver (C84) on `pose` from the tripod phone, one body's state at a time, with fixed rules. **Yoga** (`yoga`): twelve poses from the registry's list (mountain, tree, warrior I and II, triangle, chair, cobra, child, downward dog, bridge, cat-cow, seated forward bend), each found by its own rule, side on or facing the phone; a hold is the pose seen while the body moves less than 15° a second, from its first still frame to its last once he has been out of it (or moving) for a second; a hold under 2 seconds is not one. **Single-leg balance** (`balance`): the standing leg is found from the body; a foot is off the floor while its ankle is a quarter of the torso's length above the other; a change counts after 0.2 seconds; the sway is the spread of his centre left and right after the hold's first half second, scored 0 (still) to 100, shown as Steadiness; "Stand near a wall or a chair you can hold." **Pilates** (`pilates`, side on to the mat): the classical mat order of eight steps (the hundred, roll up, leg circles, single leg stretch, spine stretch, teaser, swan, shoulder bridge), each by its own rule; a step held a second while steady is done; a step done after a later one is out of order, said by name, marked in the checklist and counted. **Tai chi** (`tai-chi`) and **dance** (`dance`) follow his own recording: to record, the body's nine segment directions (the torso, each upper arm, forearm, thigh and shin; angles only, never a point) are kept ten rows a second up to 3,000 rows (five minutes) and handed to the pane to save (C91). Tai chi's steps are the recording's pauses; a step is done when his posture comes within 15° of it, in order, and a sudden flick costs smoothness points. Dance compares each moment with the routine from a second behind to a second ahead: the sync score is 100 less 60 points a second of timing error, less 1.5 a degree of shape error past 10°, with "behind" or "ahead" from the last few seconds. Every coach's words are fixed and end with "Stop if anything hurts." |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | The console's `console-coach-yoga.js`, `console-coach-balance.js`, `console-coach-pilates.js`, `console-coach-taichi.js` and `console-coach-dance.js` (each held to the engine's guard, importing only `console-coach-geom.js`); their registry entries in `src/jarvis/coach/usecases.py`; the recordings' store `src/jarvis/coach/store.py` (`RoutineStore`, `Routine`); tests `tests/test_r81_f_coaches.py`, `tests/fixtures/r8/flow_sequences.mjs`; eval `evals/r8_1/flow.py` |
| Depends on | C91 The Workout pane (the session, the recording's setup, saving a recording); C84 Vision engine v2 (the driver, `pose`); C87 (the registry and the shared geometry); C89 Tracking everyone or one person (whose results are kept) |
| Data it keeps | In `coach_results` (C89, sealed with `coach`), one tally a body: yoga (the longest hold's pose and seconds, the number of holds), balance (the longest hold's side, seconds and sway), Pilates (steps done, out of order), tai chi (steps done, smoothness), dance (the routine's number, the sync score). `coach_routines/{uid}_{rid}` (sealed with `coach`): his recordings `tai-chi-1` and `dance-1` (the store allows `tai-chi-1` to `-9` and `dance-1` to `-20`), each up to 3,000 rows of up to 16 angles, kept until he records it again or deletes it: Privacy's "Your recorded routines" row (C89) lists, exports and deletes them all with the passkey. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | No recording yet → the pane offers to record one (the store answers "not found" by design); recording again replaces one; a recording under two seconds gives nothing to keep; a recording stops at five minutes (split a longer form); one that can't be saved must be recorded again; a routine too still to time is scored on its shape alone; a pose model file whose bytes don't match its pin (C84) → it is never loaded, so nothing starts. The phone may stand upright: the coaches take their points through the frame's aspect (`scaled`), so a recording made with the phone one way is followed with it the other (tested). |
| Since | R8.1 (v8.1.0): builder F; I1 the join (a recording saved by the pane, the routine passed as its setup) |

#### C94 · Dynamic moves on the tripod phone (R8.1)

| Field | Value |
|---|---|
| Name | Dynamic moves: shadowboxing, agility, jumps, the handstand with a wall or a spotter, and the kettlebell swing (R8.1) |
| What it does | Built in R8.1 (builder G, rows 228, 230, 235, 237 and 239; joined at I1, v8.1.0; live since 1 Dec 2026). Five coaches of the Workout pane (C91), each a use case of the driver (C84) on `pose` from the tripod phone, one body's state at a time, with fixed rules. **Shadowboxing** (`boxing`, facing the phone): each wrist has a guard where it rests; a punch is the wrist leaving it by more than 35 % of the torso's length and coming back within 1.2 seconds; a straight one is a jab from the lead hand or a cross from the rear, else an uppercut when it first drops, else a hook; the lead side is the shoulder nearer the camera, then his stance from the pane, else left foot forward; under 25 frames a second the types are marked "about". **Agility** (`agility`): the 2 to 12 marks he tapped are gates; standing in the first for half a second makes him ready, the clock starts as he leaves it and each split ends as he reaches the next, found between frames; a skipped mark spoils that run, and 30 seconds without the next mark abandons it. **Jumps** (`jump`, facing the phone): the height comes from the flight time alone (the lower foot leaving and meeting the floor), so it needs no scale; a landing is stiff when the hips sink less than 8 % of the leg's length in the half second after it, knees-in when the knees come closer than 75 % of the feet's width; under 25 frames a second the heights are "about". **Handstand** (`handstand`, side on): **it times nothing until he has picked "A wall behind me" or "A spotter with me"**; without it, upside down anyway, it says "Come down now. Confirm a wall or a spotter first."; a spotter in view is another body that never holds; the hips drifting sideways past two thirds of the limit is a warning, past it "Come down now." (counted); when the model loses him the hold ends with "I cannot see you. Come down safely." **Kettlebell swing** (`kettlebell`, side on): the middle of his wrists is the bell; a swing is the bell well below his shoulders and back up to chest height, a part swing never counts; at each swing's bottom a hinge bends the hip at least 40° and the knee less than 0.55 of that, anything else a squat with one tip; the bell's path is drawn. Every coach's words are fixed and end with "Stop if anything hurts." |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | The console's `console-coach-boxing.js`, `console-coach-agility.js`, `console-coach-jump.js`, `console-coach-handstand.js` and `console-coach-kettlebell.js` (each held to the engine's guard, importing only `console-coach-geom.js`); their registry entries in `src/jarvis/coach/usecases.py`; tests `tests/test_r81_g_coaches.py`, `tests/fixtures/r8/dynamic_sequences.mjs`; eval `evals/r8_1/dynamic.py` |
| Depends on | C91 The Workout pane (the session; the support, the stance and the marks as its setup); C84 Vision engine v2 (the driver, `pose`); C87 (the registry and the shared geometry); C89 Tracking everyone or one person (whose results are kept) |
| Data it keeps | In `coach_results` (C89, sealed with `coach`), one tally a body: boxing (punches, jabs, crosses, hooks, uppercuts, "about"), agility (marks, splits timed, the best whole run, all the split time), jumps (jumps, the best height in cm, stiff landings, knees-in, "about"), handstand (the support, the best hold, drifts), kettlebell (swings, the share that were hinges), each with the session's start and end. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | No wall or spotter picked → no handstand is timed or kept; no marks → agility times nothing and says so; boxing and jumps stay at 15 frames a second (30 needs the phone's setup-test figure, not raised), so punch types and heights are "about"; upside-down tracking is to be tried on a real phone; a pose model file whose bytes don't match its pin (C84) → it is never loaded, so nothing starts. The phone may stand upright: the coaches take their points through the frame's aspect (`scaled`); the agility gates are circles in the frame's height (tested). |
| Since | R8.1 (v8.1.0): builder G; I1 the join (each reads the pane's setup on every Result) |

#### C95 · Partner stretch, six-minute walk, sit to stand and meal pace (R8.1)

| Field | Value |
|---|---|
| Name | Partner stretch (the partner never tracked), the six-minute walk, sit to stand and the meal pace (R8.1) |
| What it does | Built in R8.1 (builder H, rows 240, 263, 269 and 247; joined at I1, v8.1.0; live since 1 Dec 2026). Four coaches of the Workout pane (C91), each a use case of the driver (C84) from the tripod phone, practice only. **Partner stretch** (`partner-stretch`, side on): only his stretch is measured or kept, and **the partner is never tracked** (the owner's rule of 28 Nov 2026). Nothing starts before he confirms the partner's agreement; the phone matches no face, so a body is taken as his only when its first five Results in a row come alone in view within 20 seconds of his tap; every other body (the partner, anyone who walks in) gets a frozen "not you" state for the whole session: no point, count, time or angle. His stretch is the joint the partner moves most (hip, knee or shoulder); a stretch starts 20° above rest, is held while near its deepest and still, and counts when held 3 seconds; if his body suddenly jumps across the picture (the engine swapped the two), his session ends there, keeping only what came before. "Tell your partner to ease off if anything hurts." **Six-minute walk** (`walk-test`): he types the course length (1 to 100 metres); the phone sees the course side on or from one end, both watched; a turn is a reversal after a real length, never after half a usual one; the six minutes start with his first step; laps are the lengths he finished, the distance laps times the course; "Practice, not a clinical test.", never a judgement of the distance. **Sit to stand** (`sit-to-stand`, side on to a chair): he sits still, a three-second count-in ends in Go (rising early starts it again); one session gives both measures: full stands in 30 seconds (one more than halfway up at 30 counts) and the seconds to his fifth full stand; a partial stand never counts. **Meal pace** (`meal`, `pose` and `hands`, the phone propped on the table facing him): a bite is a hand brought to his lips and away again; the meal runs from his first bite to his last, the pace is bites a minute, and anyone else in view pauses the count. Every coach's words are fixed, with "Stop if anything hurts." and "Practice only, not medical advice." |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | The console's `console-coach-partner.js`, `console-coach-walk.js`, `console-coach-sitstand.js` and `console-coach-meal.js` (each held to the engine's guard, importing only `console-coach-geom.js`); their registry entries in `src/jarvis/coach/usecases.py`; tests `tests/test_r81_h_coaches.py`, `tests/fixtures/r8/tests_sequences.mjs`; eval `evals/r8_1/care.py` |
| Depends on | C91 The Workout pane (the session; the consent and the course length as its setup; a partner stretch kept as `me`); C84 Vision engine v2 (the driver, `pose`, `hands`); C87 (the registry and the shared geometry); C89 Tracking everyone or one person (whose results are kept) |
| Data it keeps | In `coach_results` (C89, sealed with `coach`), his tallies only: partner stretch (stretches, seconds held in all, the best range in degrees; never the partner's), walk (the course length, laps, turns, metres), sit to stand (stands in 30 seconds, seconds to five), meal (bites, minutes, bites a minute), each with the session's start and end. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | No consent tap → every body stays frozen and nothing is kept; he not alone in view within 20 seconds of it → no body is taken as his; a swap of the two bodies' tracks → his session ends there; no course length → the walk counts nothing; the fifth stand not reached in time → it says so; someone else in view at the table → the meal count pauses (he angles the phone at himself); a pose model file whose bytes don't match its pin (C84) → it is never loaded, so nothing starts. The phone may stand upright: the coaches take their points through the frame's aspect (`scaled`, tested). |
| Since | R8.1 (v8.1.0): builder H; I1 the join (the consent through the real `live`, his tallies posted as `me`) |

#### C96 · Meal log and dish learning (R9)

| Field | Value |
|---|---|
| Name | Meal log and dish learning: log a meal from a photo, the balanced plate and "Ask Claude about this dish" (R9) |
| What it does | Built in R9 (I0's stores, routes, Privacy rows, tool and ports; builder A's dish and plate coaches, starter list, plate table, meal service and paid check; joined at I1, v9.0.0; live since 2 Dec 2026; their screens are the Kitchen pane's, C99). **Log a meal (row 241)**: one photo of the plate, on his tap. On the phone, `embed` makes the photo's fingerprint (1,280 numbers from the on-device MobileNet v2, never the photo), and the dish coach (`console-coach-dish.js`) compares it with the fingerprints of the meals he confirmed before (his dish library, read once a session): each dish scores by its nearest fingerprint (cosine), and the five best at or above 0.6 are suggested, the most likely first. A photo that matches nothing says "Name this dish" with the starter list, never a guess; a photo too dark, too bright or blurred says so and suggests nothing. He picks, corrects or types each dish and its portion (a quarter to four servings) and taps Confirm: only then is the meal kept (`POST /v1/kitchen/meals`, `confirmed` true) and the photo's fingerprint joins his dish (`PUT /v1/kitchen/dishes`), so his correction teaches the next suggestion. **The numbers** are worked out on the server, never taken from the phone (`MealService`): his saved recipe first (R11's nutrition data on its ingredients), then a scanned product's label (C97), then the starter list's recipe; a dish JARVIS knows nothing about keeps no values, never a guess; always "about", with R11's label for the US reference values. **The starter list** (`data/starter_dishes.json`): 80 common dishes of India's regional kitchens (North, South, East and West), each with its food groups and a starter recipe in raw grams of foods in R11's USDA subset; a name made of dishes ("Rice, dal and cabbage thoran") is read as its parts only when every part is a starter dish. **Cooked from a saved recipe**: once the meal is kept, its ingredients go down in the pantry once (C97). **The balanced plate (row 245)**: after he confirms his dishes, Plate check takes one photo: the plate coach (`console-coach-plate.js`) takes each dish's food groups from the starter list or from his answer (an unlisted dish is asked, never guessed), shares the photo's colour bands (`measure`, C98) among the dishes whose colours they are (by his dishes and portions when the photo doesn't show them) into five groups, and sets them beside ICMR-NIN's "My Plate for the Day" (Dietary Guidelines for Indians, 2024: vegetables and fruit 42 %, cereals and millets 21 %, pulses, egg, meat and fish 7 %, milk and curd 25 %, nuts, seeds, fats and oils 5 % of a day's raw weight), the source named, "more" or "less" from 10 points apart, "A picture of your plate, never medical advice."; his drag always wins; kept only after Save. `GET /v1/kitchen/meals` also answers the guide's shares and source (`PlateFile`), so Helpers → Kitchen shows the same guide (C99). **"Ask Claude about this dish" (D4, ADR-66)**: the only time a photo leaves the phone, and only on his tap. First the price card (`GET /v1/kitchen/ask`): No-AI on or no brain that sees refuses; his monthly limit is asked; the price of one look on the brain that would answer (about ₹0.03 on the fast brain, up to about ₹1 on a larger one, rounded up to the paise) and a one-use token for five minutes. Then `POST /v1/kitchen/ask` sends that one JPEG (at most 1 MB) once through R11.1's picture path (C61: a brain that sees and never trains on what it is sent, no tools, no conversation, fixed instructions, nothing else of his). The answer, at most 3 dish names in a fixed form (anything else is "I couldn't tell."), is a suggestion he confirms. The photo is never written to a store, a log or the audit. The same card serves the door seal's optional look (C98). **The brain's tool** `meals` (R1, read-only, Health & Wellbeing, private on Telegram): his meals of a day or a week with rough totals and the plate's average split, each dish name fenced as data; the only way meals reach the brain. **Privacy**: "Meals you logged" in Health and fitness (count, export, delete with the passkey) and "Dishes JARVIS learned" in Helpers (export, delete all with the passkey; one dish from Camera → Kitchen). |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/meals/` (the package: `models.py` and `store.py` the sealed stores, `service.py` logging a confirmed meal, `dishes.py` the starter list and the library's server half, `plate.py` the guide's shares, `ask.py` the paid dish check, `tools.py` the `meals` tool, `privacy.py` the three Privacy rows, `words.py` the kitchen's fixed words and its not-medical scan, `ports.py` the builders' ports; `products.py` and `groups.py` are C97's), `src/jarvis/meals/data/starter_dishes.json`, `src/jarvis/meals/data/plate_table.json`, `src/jarvis/api/kitchen_vision.py` (the kitchen's routes), `src/jarvis/api/r9_wiring.py` (the join: the stores, every port, Privacy, the tool, the meals' sweep, the expiry nudge's job); the console's `console-coach-dish.js`, `console-coach-plate.js`; tests `tests/test_r9_a_meals.py`, `tests/test_r9_a_ask.py`; eval `evals/r9/meals.py` |
| Depends on | C63 Camera and vision engine (`embed`, the camera's one door); C98 Kitchen measures (`still()`, `measure`); C99 The Kitchen pane; C60 Helpers (R11's nutrition data, saved recipes and pantry); C61 Observations fixed (R11.1's picture path); C54 Costs in ₹ and the monthly limit; C51 Keyring; C53 Privacy dashboard; C68 Skill register |
| Data it keeps | `kitchen_meals/{uid}_{yyyymmdd}` (his confirmed meals: the time, the slot, up to 12 dishes in his own words with portion, source and rough values, the plate's shares if he checked it, the recipe it was cooked from; sealed with `coach`, as health data; at most 30 a day; kept `coach_keep_days`, 90 by default, swept each morning), `kitchen_dishes/{uid}_{page}` (his dish names, each with its newest 12 fingerprints and its starter or recipe link; pages of 25, at most 150 dishes; sealed with `kitchen`; until he deletes them); the dish and plate tallies in `coach_results` (C89: counts and shares only). Never a photo; the paid check's price cards live only in the server's memory, five minutes each. |
| Outside services | Anthropic (the paid dish check only, on his tap: one photo to a brain that sees and never trains on it; another such brain if he set one) |
| Cost (₹ a month) | ₹0: everything is looked at on the phone and logged by fixed rules. The paid dish check costs about ₹0.03 a tap on the fast brain (1,700 tokens in, at most 150 out), up to about ₹1 on a larger one, shown before each tap and counted in your monthly limit |
| When it fails | Nothing is kept before Confirm: the coach keeps no tally, and the server refuses a meal without `confirmed`. No dish at or above the bar → "Name this dish", never a guess. A dish JARVIS doesn't know, or a recipe less than 90 % of whose raw weight the nutrition data knows, is kept with no values. No token key → nothing is kept, never in clear; a day or page that won't open is never overwritten and never hides the others. More than 30 meals in a day or 150 dishes → refused in words. A pantry that can't be changed after a cooked meal leaves the meal kept. The paid check: switched off (`kitchen_ask_enabled`) → 404; No-AI on, the monthly limit reached or no brain that sees → R11.1's own words and nothing sent; a used or old card, or one priced for another brain than the one that would look now → the price is shown again; a reply not in the fixed form → "I couldn't tell.". Not done: his answer for an unlisted dish's food group is not remembered; two dishes of one colour (rice and curd) share that colour by portion, and his drag fixes it; the match and photo bars are first settings, not yet measured on real food photos. |
| Since | R9 (v9.0.0): I0 the stores, the routes, the Privacy rows, the tool and the ports; builder A the dish and plate coaches, the starter list, the plate table, the meal service and the paid check; I1 the join |

#### C97 · Labels and pantry stock (R9)

| Field | Value |
|---|---|
| Name | Labels and pantry stock: scan a label, the pantry from a photo, running low and use soon, the basket's mix and "What's in this jar?" (R9) |
| What it does | Built in R9 (I0's stock field, expiry kind and brief hook; builder B's label, pantry, receipts' items and stock rules; builder D's food groups, basket and jar; joined at I1, v9.0.0; live since 2 Dec 2026; their screens are the Kitchen pane's, C99). **Scan a label (row 242)**: one photo of a packet's nutrition table. The label coach (`console-coach-label.js`; tasks `text`, `code`, `quality`) reads the FSSAI table's rows by name (energy, protein, carbohydrate, total and added sugars, total, saturated and trans fat, sodium, and cholesterol when printed), mends OCR mistakes (O for 0, l for 1, a row broken over two lines), never swaps per 100 g (or ml) and per serve (the header's words decide; else the serving size and the columns' ratio; else every row is marked "check"), turns kJ into kcal, keeps g and mg apart, and reads a barcode only with its GS1 check digit, and a best-before day. Fewer than three rows read → "I can't read this label: too much glare. Retake or type it."; every field can be corrected; nothing is kept before Confirm. A confirmed product (`PUT /v1/kitchen/products`) is held to what a printed table can say (`CheckedProductStore`: swapped columns, kJ taken for kcal, mg taken for g or a misread barcode are refused, and the route says so in the pack's own words, the row, its column and what to check, never a field's key, `ProductRefused`) and found again by its barcode next time, offline (no product database is asked). **Pantry from a photo (row 175)**: a fridge or shelf photo (`console-coach-fridge.js`; `objects`, `text`, `code`) proposes what the words on the packs name (his pantry names, his products and a starter list of 162 pantry names from every part of India, through the groceries key), the barcodes of products he scanned, and the few foods the object model knows (banana, apple, orange, broccoli, carrot), each saying how it was found; an ingredients list, a nutrition table, a price or a weight is never an item; what his pantry already has is said, not proposed; nothing is added until he ticks it and taps Add (R11's pantry). **Receipts' items (D12)**: `GET /v1/kitchen/proposals` offers the item names of his last 7 days of R11's authenticated grocery mails as unticked proposals, only when he switched receipts on and his permission rows allow the read (the gateway's governed path, one audit line); nothing from a mail is kept. **Stock, running low and use soon (row 176)**: each pantry item may carry a level (full, half, low, out) or grams, and a best-before day (`PUT /v1/kitchen/stock`); a meal cooked from a saved recipe takes each matched ingredient down by its grams times the portion, or one level step when there is no amount (C96); "Running low" at or below a quarter, "Use soon" from 2 days before best-before (a day past is still "use soon", never "safe"; "If in doubt, throw it out."). The morning brief's kitchen line says them first ("Running low: rice; use soon: toor dal."); the expiry nudge (`nudge_expiry`) is off until he switches it on in Helpers → Nudges, then at most once a day inside its hours. **Basket mix (row 251)**: a basket photo (`console-coach-basket.js`), with a receipt's lines if he opened one: each item is mapped to a food group by the plate's groups and the groceries key (`jarvis.meals.groups`, about 400 phrases, the same table on the phone); an unknown item counts as Other and asks him; shares by count, or by weight when every ticked item says its grams; his ticks and changes always win and are counted. **What's in this jar? (row 253)**: a live look at 2 frames a second (`console-coach-jar.js`; `text`, `objects`) that says the label's main words aloud through the browser's own voice on the first clear read ("The label says: Toor Dal."), what is written, never what is inside; with no label read, only a look ("It looks like a bottle."); after 3 unclear reads "I can't read it." and the old words forgotten; never the wake word; it keeps nothing; a big Stop, or "Jarvis, stop looking". |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing (the kitchen coaches); the pantry is R11's Kitchen helper |
| Where in the code | `src/jarvis/helpers/kitchen/stock.py` (`PantryStock`, `StockLine`, `stock_line`), `src/jarvis/helpers/kitchen/receipts.py` (`item_lines`, `items_of`), `src/jarvis/helpers/kitchen/receipt_items.py` (`ReceiptItems`), `src/jarvis/helpers/kitchen/models.py` (the kitchen document's `stock`), `src/jarvis/helpers/kitchen/brief.py` (the stock line first), `src/jarvis/helpers/kitchen/part.py`, `src/jarvis/helpers/nudges/expiry.py` (`ExpiryNudger`), `src/jarvis/meals/products.py` (the label's server rules, `CheckedProductStore`), `src/jarvis/meals/groups.py` (`GroupKey`); the console's `console-coach-label.js`, `console-coach-fridge.js`, `console-coach-basket.js`, `console-coach-jar.js`; tests `tests/test_r9_b_label.py`, `tests/test_r9_b_fridge.py`, `tests/test_r9_b_stock.py`, `tests/test_r9_b_receipts.py`, `tests/test_r9_d_coaches.py`; evals `evals/r9/labels.py`, `evals/r9/pantry.py`, `evals/r9/basket_jar.py` |
| Depends on | C60 Helpers (R11's pantry and its tools, the receipts' reader, the brief's kitchen line, the nudges and the helpers' gate); C96 (a cooked meal takes the pantry down); C98 (`still()`); C63 Camera and vision engine (`text`, `code`, `objects`); C99 The Kitchen pane; C28 Tool gateway (the receipts' governed read); C19 Morning brief |
| Data it keeps | `kitchen_products/{uid}` (his scanned products: his name for each, its barcode and the label's numbers per 100 g or ml and per serve, at most 300, one per barcode; and the fill level's containers, C98; sealed with `kitchen`; until he deletes them; Privacy's "Products you scanned" row); the pantry's stock inside R11's `kitchen/{uid}` (sealed with `kitchen`: a level or grams, the amount a quarter is taken of, and a best-before day per pantry item); the label, pantry and basket tallies in `coach_results` (C89: counts, flags and shares only). The jar and the receipts' proposals keep nothing. |
| Outside services | Gmail (the receipts' item names, through R11's governed read, only when receipts are on) |
| Cost (₹ a month) | ₹0 (read on the phone by fixed rules; the browser's own voice; no product database; the receipts' read is free) |
| When it fails | A label it can't read (glare, dark, blurred, no table) says so and asks for a retake or typing; a table with no header and no serving size marks every row "check"; only English text is read. A product that doesn't fit a printed table is refused in plain words. Words on a shelf have no boxes, so a best-before day goes with the item read just before it. The object model knows few foods, so the pantry and the basket lean on words and barcodes, and every proposal waits for his tick. Receipts off, a permission row on Ask first or Never, Google not linked or no audit chain → no proposals; every merchant's item format is unverified until a real receipt arrives. A name not in his pantry → "Add it to your pantry first". No token key → no stock is kept and no expiry nudge runs. The jar's "main words" are the first worded lines, so a brand line may come first. A receipt alone, with no photo, can't reach the basket. |
| Since | R9 (v9.0.0): I0 the stock field, the expiry kind, the brief's hook and the routes; builder B the label, the pantry, the receipts' items, the stock rules and the nudge; builder D the food groups, the basket and the jar; I1 the join (the stock line in the brief, the expiry nudge on the helpers' clock, the label's product kept as the route takes it) |

#### C101 · Tiffin, lid clips and prep (R9.1)

| Field | Value |
|---|---|
| Name | Tiffin, lid clips and prep: the tiffin packing check, the lid-latch check and the prep checklist on the kitchen camera, with his tiffin lists and prep plans (R9.1) |
| What it does | Built in R9.1 (builder G, rows 243, 259 and 244; joined at I1, v9.1.0; live since 2 Dec 2026; their screens are the Kitchen camera section's, C103). Three home rules on the kitchen camera's runtime (C100), fixed rules and no AI call, each looking only inside the spots he marked. **Tiffin check (row 243)**, a check on his tap (3 looks, then its tally) against one of his tiffin lists on its box: first the box's own **ring** (the strips of its outline outside the compartments) says whether the box is on its spot (strips that disagree: "Put the box on its spot." and no verdict, every place kept as unsure, so a check that couldn't judge is never a complete box) and how the light changed since he marked it (taken out of every place before it is compared). Each place on his list, a compartment or a spot beside the box, against its empty look: fill score = ΔE of its `mean` colour + half the change of its grey spread; **filled at 12 or more, empty at 6 or less, unsure between**; a washed-out or very dark place by its grain alone, else unsure; the majority of the 3 looks. A spoon, fork, water bottle or fruit beside the box counts when `objects` finds it inside that spot (score 0.5 or more) in 2 of the 3 looks, else by its fill. It checks that each place **holds something, never what** (D10): "Compartment 2 looks empty.", "Please look at compartment 2." **Lid clips (row 259)**, a check on a box with clips: each clip's `mean` colour and `edges` against its shut and open looks; **shut** when it is at most 0.6 times as far from shut as from open (and close to shut), **open** the other way round, else **unsure**: "Please look at clip 3."; a change of light, blur or steam on the lens that explains at least two clips is taken out first (a lone clip is never explained away); the majority of 3 looks. **Prep checklist (row 244)**, live, one look a second, from a saved recipe (R11's): its first 8 ingredients get prep spots 1 to 8 in order unless he changes them (0: he ticks it); a spot that is filled (fill score 8 or more against its empty bowl) and changed since the session's first look, for 3 looks in a row, ticks its ingredient, and a tick stays (the bowl may go into the pot); a whole banana, apple, orange, broccoli or carrot also ticks when `objects` finds it in its spot on 2 of the last 3 looks; a bowl already full when he starts waits for his tick; his ticks and unticks always win and are counted as corrections; done when all are ticked or he taps Done. **His tiffin lists** (up to 5, each tied to a box slot, up to 12 items): a name from the fixed list (rice, chapati, dal, sabzi, curry, curd, salad, fruit, sweet, snack, pickle, spoon, fork, water bottle, napkin), kept in its fixed form, or his own words (at most 40 characters, data, never instructions), each in one compartment or one spot beside; two items in one place, or an empty list, are refused in plain words. **Prep plans** (up to 50): the recipe's spot numbers and, for a whole fruit or vegetable by its name (in English or its common Hindi name; never a juice, paste or powder), its object label; a recipe he hasn't saved is refused. Only numbers and fixed labels reach the laptop: his list words and ingredient names stay in the cloud. **His answer** to a tiffin check (Confirm, It's there, It's missing; one a check) is kept with that check: a check that asks him is held for up to 90 seconds, then kept with his answer (`confirmed`) or as it was. |
| Layer | L5 Skills & Capabilities (on the home laptop's kitchen runtime, C100) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/home/tiffin.py` (`Tiffin`, `Light`, `fill_score`, `fill_verdict`, `majority`), `src/jarvis/coach/home/latch.py`, `src/jarvis/coach/home/prep.py` (`fold_answers`), `src/jarvis/coach/kitchen/lists.py` (`ListService`), `src/jarvis/coach/kitchen/prep_plan.py` (`PrepPlanService`, `recipe_names`), `src/jarvis/coach/kitchen/held.py` (the held tiffin check), `src/jarvis/coach/usecases.py` (`TiffinTally`, `LatchTally`, `PrepTally`); tests `tests/test_r91_g_tiffin.py`, `tests/test_r91_g_latch.py`, `tests/test_r91_g_prep.py`, `tests/fixtures/r9_1/tiffin_scenes.py`, `tests/fixtures/r9_1/prep_scenes.py`; evals `evals/r9_1/packing.py`, `evals/r9_1/prep.py` |
| Depends on | C100 Kitchen camera on the home laptop (the runtime, `measure`, `objects`, his set-ups, the cloud's document); C103 The Kitchen camera section (the checks, the lists and his answers); C60 Helpers (R11's saved recipes); C89 Tracking everyone or one person (`coach_results`) |
| Data it keeps | In `coach_results` (C89, sealed with `coach`, as his): tiffin (items, missing, unsure, confirmed), lid clips (clips, open, unsure, asked) and prep (needed, seen, corrected, minutes). His tiffin lists and prep plans in `kitchen_camera/{uid}` (C100, sealed with `kitchen`). On the laptop, in memory during a session only: each prep spot's first look. Never a picture, a region or a food's name from the camera. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (fixed rules on his laptop) |
| When it fails | A box off its spot or not set up → "Put the box on its spot." (or not set up) and no verdict; a washed-out or grey night picture can't tell pale food from steel or a white bowl, so the tiffin check asks him ("Please look at compartment 4.") and prep waits for his tick. A box whose compartments fill its whole outline has no ring, so no on-spot check and no light correction; a one-clip box gets no light correction, so after a light change its clip is usually unsure. No clips marked → "No clips are marked for this box yet."; prep spots not set up → it says so. `objects` not installed → spots alone. A list, plan or recipe that breaks a rule is refused in its own words; no token key → nothing kept. The thresholds are tuned on made-up footage (recall on clear pictures: tiffin 1.0, prep 0.939; on every picture 0.867 and 0.878), so his first week may need one tuning pass. |
| Since | R9.1 (v9.1.0): builder G the three rules, the lists and the prep plans; I1 the join (the held tiffin check, prep's ticks and unticks folded into its tally) |

#### C102 · Boil-over, batter and cooking steps (R9.1)

| Field | Value |
|---|---|
| Name | Boil-over, batter and cooking steps: the boil-over early warning (an extra warning only), the batter's rise overnight and a recipe's steps on the kitchen camera (R9.1) |
| What it does | Built in R9.1 (builder H, rows 249, 257 and 246; joined at I1, v9.1.0; live since 2 Dec 2026; their screens are the Kitchen camera section's, C103). Three home rules on the kitchen camera's runtime (C100), fixed rules and no AI call, and their cloud parts. **Boil-over watch (row 249)**, **an extra warning only, never a fire or gas detector; JARVIS never controls the stove or any home device** (a test scans every kitchen module): two looks a second inside the pot's rim box only. The box is cut into **6 bands** from inside the pot to the rim; the first 20 seconds are each band's baseline lightness; the foam line is the bands lifted one after another from the bottom, less the least-risen band (steam, a light switched on and the camera's exposure lift every band). **It warns** when the line reaches **4 of 6 bands** and rose over the last 3 looks, or when the white share is the baseline's plus 0.25, rose over 3 looks, with motion, sharp edges and foam at the bottom. The view then holds "Your pot may boil over. Check the stove." word for word, a safety line: the laptop sends it at once (at most one in 10 s), the open screen says it even with Voice off (C103), and the cloud pushes it to his phone as **one urgent alert per warning** (`kitchen_boil_over`: Web Push, and Telegram's urgent bucket when paired; it has no off switch while a watch he started runs). A new warning comes only after 30 seconds clear. His lid-on look matched → "Lid on: I can't see inside the pot." (never while a warning is on or foam climbs). "This is an extra warning only. It is not a fire or gas detector." is in **every** view, which refreshes every 4 seconds. His "Not boiling over" taps are counted per watch. **Batter rise (row 257)**: a check every 5 minutes (3 looks 1 s apart, the stream closed between) for up to 16 hours: the batter's top line (`level` between his marks; a look less sure than 0.5 is skipped), **rise** = how far it rose since the session's first sure reading over the batter's depth then, 0 to 300 %; bubble events (2 or more small spots appearing or vanishing in a band just under the line, `blobs`); the trend is the rise an hour by least squares over the last 2 hours. "Your batter has doubled." with Voice on at a 100 % target, else "Your batter is up N %: your target." (target 50 to 200). Lightness only, so the camera's grey night picture works. The morning brief's kitchen line gives the newest batter that ended in the last 12 hours: "Batter: up 85 % in 9 hours." **Cooking steps (row 246, research-grade, built last)**: a saved recipe's steps, each tagged once with what the camera looks for (a bowl goes into the pot: the pot's mean colour moves ΔE 4 or more and settles for a second; stirring: motion in at most 2 of the pot's quarters for 5 s; boiling: the rim moving with the pot moving in 3 or more quarters for 10 s; the lid on or off; or nothing to watch); while the rim band brightens with foam no step is ever taken. It always runs with boil-over watch on the same pot. **The gate (D11)**: watching the pot ships only if the eval's step-event F1 is 0.8 or more, every prompt is 5 s or less to the screen and nothing unsafe is misread; builder H measured F1 0.815 on the made-up scenes its thresholds were tuned on, but the R9.1 review measured it on held-out scenes (seeds never used to tune): 0.775, below the bar (the worst prompt 4.1 s and 0 misread on both), so `VISUAL` is **off**: cooking steps go **step by step when he says "Jarvis, next"**, and the screen says so (a recipe with no camera step always does); his first week's footage may tune and gate it again. Its words never say food is done or safe. **Sessions** (the cloud): each coach's length (tiffin and lid clips about 2 minutes to finish their check, prep 1 hour, boil-over and cooking steps 2 hours, batter 16 hours); a tiffin check takes its list's own box; "Keep watching" on a running watch adds an hour, at most 3 hours ahead; at most 4 coaches at once; stopping boil-over ends cooking steps too; every start passes the camera's gate in its own words (C100); a stop ends a session so its last tally is still taken. **Step tags**: one event per step, up to 10 steps, up to 50 recipes, never his words. R10: "cameras off" ends every running session at once (`Sessions.end_all`), and the batter's target is his choice when he starts it (C103). |
| Layer | L5 Skills & Capabilities (on the home laptop's kitchen runtime, C100; L8 for the warning's push) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/home/boil_over.py` (`BoilOver`), `src/jarvis/coach/home/batter.py`, `src/jarvis/coach/home/cook_steps.py` (`VISUAL`), `src/jarvis/coach/kitchen/sessions.py` (`Sessions`, `LENGTH_S`), `src/jarvis/coach/kitchen/steps.py` (`StepTagsService`), `src/jarvis/coach/kitchen/boil_alert.py` (`BoilAlerts`), `src/jarvis/helpers/kitchen/brief.py` (`BatterLine`, `KitchenBrief`), `src/jarvis/helpers/kitchen/part.py` (the brief's batter line), `src/jarvis/alerts.py` (`kitchen_boil_over`, `R91_ALERT_KINDS`), `src/jarvis/notify/models.py` (`NO_SWITCH`); tests `tests/test_r91_h_boil.py`, `tests/test_r91_h_batter.py`, `tests/test_r91_h_steps.py`, `tests/test_r91_h_sessions.py`, `tests/fixtures/r9_1/pot_scenes.py`, `tests/fixtures/r9_1/jar_scenes.py`, `tests/fixtures/r9_1/cook_scenes.py`; evals `evals/r9_1/boil_over.py`, `evals/r9_1/batter.py`, `evals/r9_1/cook_steps.py` (the D11 gate) |
| Depends on | C100 Kitchen camera on the home laptop (the runtime, `measure`, his set-ups, the coach part); C103 The Kitchen camera section (the banner, its speech and the steps' screen); C46 Alert policy and C47 Web Push (the urgent push); C04 Telegram front door (the urgent bucket); C19 Morning brief and C60 Helpers (the batter line, R11's saved recipes); C89 Tracking everyone or one person (`coach_results`) |
| Data it keeps | In `coach_results` (C89, sealed with `coach`, as his): boil-over (warnings, minutes, dismissed), batter (rise 0–300 %, bubbles, hours, rise an hour; every hour and at the end) and cooking steps (steps, done, prompts, voice only). The step tags and the running sessions in `kitchen_camera/{uid}` (C100). In the cloud's memory only: his answers and "Not boiling over" counts until the tally is kept. A boil-over alert is sent like every other alert (C46). Never a picture or a region. |
| Outside services | Web Push and Telegram (the boil-over warning only, through the alerts' existing path) |
| Cost (₹ a month) | ₹0 (fixed rules on his laptop; Web Push and Telegram are free) |
| When it fails | The warning needs the home internet, the laptop awake and the bridge running: if any is down no warning can come, and the open screen says "I can't see the pot now. Please watch it yourself." within 10 s (C103). The first 20 s of a watch are its baseline, so foam already rising then is not warned until after it; a scene that keeps changing wholesale (a hard flicker) takes a new baseline and warns nothing meanwhile; a tall pot, a lid or his body can hide the rim. A pot not marked → "This pot isn't marked on the home laptop yet."; a jar not marked the same. Cooking steps on a dim, shaky or grey night picture miss steps (they go on by "Jarvis, next"); in voice-guided mode the laptop doesn't know his "next"s, so the tally's done and prompts stay 0. His answers and "Not boiling over" counts live in memory: a cloud restart forgets them. A failed push is tried again with the next urgent view. All of it is tuned on made-up footage. |
| Since | R9.1 (v9.1.0): builder H the three rules, the sessions, the step tags, the boil-over push and the batter line; I1 the join (a stop ends a session, the push only for a coach that is on, the D11 gate re-run: identical); the review: the D11 gate measured on held-out scenes, `VISUAL` off |

#### C105 · Thermometer readings (R10)

| Field | Value |
|---|---|
| Name | Thermometer readings: `digits` v2, the thermometer check, the NHS's own band lines and the care log (R10) |
| What it does | Built in R10 (I0's `digits` v2 contract; builder A's reader body, the check's rule, the bands and the readings service; joined at I1, v10.0.0, and smoke-run with a made-up 37.8 °C screen read by the real reader; live since 3 Dec 2026; its screens are Camera → Care's, C109). **`digits` v2** (ADR-76) widens R8's seven-segment reader (C84): each line now carries `dp` (the digits after a decimal point it saw, 0 to 2) and `unit` (a C or F at the line's end, after a degree square or as a printed icon), and `value` goes up to 9999 (four digits only with a point or a unit); a screen of letters (Lo, Hi, Err) is the one line `{value: 0, score: 0}`; a screen read surely with no point (every blood-pressure reading) is never read again, so R8's readings don't change, and the blood-pressure reading refuses any line with a point or a unit (C87). **The check** (row 260, use case `thermo`, the tasks `digits` and `quality`, one photo on his tap): he fits the thermometer's screen inside the corners; the rule, the same in the console and on the server (tests hold them equal), takes the one line read surely (a score of at least 0.8) **with one decimal point**, its unit from the screen's own C or F or else the one he set, and a body temperature only from 32.0 to 43.9 °C (89.6 to 111.0 °F), kept as tenths of a °C and shown his way. Otherwise "That doesn't look like a body temperature. Check the screen, then retake or type it.", "The screen shows letters, not a number. Measure again, then retake." or "I can't read that screen. Please type the number, or hold it steady and retake."; never a guess. "Is this right?" with Confirm, Correct (he types it, in °C or °F) and Retake. **The band lines** come only from the NHS's two fever pages, their numbers and words as published with the page named (ADR-79): "38 °C or above: a high temperature (by NHS, High temperature (fever) in adults, 2026)." for an adult, the children's page's "38 °C or more" for a child or a baby, then "Talk to your doctor about this reading."; none below 38 °C. A baby under 3 months at 38 °C or more, or 3 to 6 months at 39 °C or more, gets the children's page's urgent row first ("… needs urgent medical advice. Talk to your doctor now."). The console takes them from the server's rows (`GET /v1/care`'s sources, each with its publisher, address and review date), never from a copy of its own. Never a diagnosis, a medicine or a dose; 112 is never tied to a reading (it stands on Care's home, C109). **Kept** (`POST /v1/care/readings`, only after Confirm, for him or a person with their yes): the temperature in tenths of a °C, the unit shown, read by the camera or typed, corrected or not, and the reader's score; a camera reading only as the reader proposed it (its score at least 80, unchanged), a typed or changed one as typed (score 0). The kept card shows the person's last 10 readings as a line and a table, as the blood-pressure card does. |
| Layer | L5 Skills & Capabilities (`digits` v2: L2 Input Processing) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/care/thermo.py` (`SOURCES`, `BANDS`, `lines`, `NhsBands`, `read`, `c10_of`, `check_kept`), `src/jarvis/coach/care/readings.py` (`ReadingsService`: the yes, Confirm, each check's rule), `src/jarvis/coach/usecases.py` (the `care` spot, `ThermoTally`, `CARE_USES`, `R10_ROWS`), `src/jarvis/vision/results.py` (`DigitLine`'s `dp` and `unit`, `DIGIT_MAX`), `src/jarvis/coach/bp.py` (a point or a unit refused); the console's `console-coach-thermo.js` (the use case), `console-vision-r8.js` (the `digits` v2 body), `console-vision.js` (`CHECKS.digits`, the task's `v` 2), `console-coach-bp.js`; tests `tests/test_r10_a_digits.py`, `tests/test_r10_a_thermo.py`, `tests/test_r10_a_readings.py`; eval `evals/r10/thermometer.py` |
| Depends on | C104 People in Care (whose reading, the store, the routes); C84 Vision engine v2 (`digits`, `still()`); C87 (the blood-pressure reader it widens); C109 Camera → Care (the screens) |
| Data it keeps | Each confirmed reading in `care_readings` (C104, sealed `care`): the temperature in tenths of a °C, the unit, how it was read, corrected, the score, when and whose. Never the photo. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (the reader is segment arithmetic on the phone, no model file and no AI call) |
| When it fails | A tiny, glary, tilted or crowded screen, a cut-off digit or a line with any doubt is refused, never guessed: he types the number (counted as corrected). A screen with no point (a cut-off "37.8" read as 37) is never a reading. A screen whose unit can't be seen uses the unit he set. A typed 111.1 °F is kept as 43.9 °C (it rounds inside the body range). The NHS pages are reviewed every few years: the rows name each page's review date. On held-out made-up screens the reader read 20 of 20 for the release's exit check and proposed no wrong number among 200 harder ones (16 refused); his own thermometer is the live proof. |
| Since | R10 (v10.0.0): I0 the `digits` v2 contract and the blood-pressure refusal; builder A the reader's body, the rule, the NHS rows and the readings service; I1 the source keys shared with the CDC rows and the typed reading's formula checked at both ends |

#### C106 · Fall-hazard survey (R10)

| Field | Value |
|---|---|
| Name | The home fall-hazard photo survey: what the camera can see in a room, and the CDC's checklist he ticks for the rest (R10) |
| What it does | Built in R10 (builder B, row 261; joined at I1, v10.0.0; live since 3 Dec 2026; its screens are Camera → Care's, C109). **It is not a safety inspection**, and every view says so: "This is not a safety inspection. It points out what the camera can see; you decide what to change." He picks the room (bedroom, bathroom, kitchen, hall, stairs, living room or other) and takes up to 3 photos (the doorway, the way through, the bed or the bath); each is blurred on the screen before it is shown (faces and personal things, C109). **The camera's part** (use case `fall-survey`, the tasks `objects` and `quality`; R13's objects know furniture, bags and pets, never a rug, a cord, a wet floor, a step or a handrail): the floor is the photo below a line he can drag (55 % down at first) and the path the floor's middle third (also his to drag); **furniture in the way** is a chair, sofa, table, bed, plant or bench scoring at least 0.4 that stands on the floor across at least 30 % of the path's width; **something on the floor** is a book, bag, suitcase, bottle, cup, ball, toy or umbrella whose box ends on the floor and stands under a quarter of the photo's height; **a pet in the way** is a cat or a dog on the path; a photo with `quality`'s light under 0.25 is **asked**, "The photo looks dim: is the room this dark at night?", never called a finding, because phones brighten dim rooms. Each finding gets his "Yes, a hazard" or "Not a hazard", and the survey can be kept only once each finding and dim question is answered. **His ticks**: "I can't see rugs, cords or wires, wet floors, loose steps or handrails: please tick those yourself." The questions and tips are the CDC's STEADI brochure "Check for Safety: A Home Fall Prevention Checklist for Older Adults" (2017, a US government work), word for word with the source named (ADR-79): a room gets the brochure's floor questions and its own section's (the stairs only theirs), the question about walking around furniture being the camera's own finding, and each tip shows once its question is ticked. The console shows them from `GET /v1/care` (its `checklist` and one source row a question), never from a copy of its own. **Kept** (`POST /v1/care/readings`, after Save, for him or a person with their yes): the room, how many of each finding (furniture, floor, pet, dim), his "Not a hazard" answers, the ticked questions' ids and how many photos; the server refuses a tick that is not on that room's list, more "Not a hazard" answers than findings, or a survey with no photo. Never a box, a point or the photo. |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/care/falls.py` (`CHECKLIST`, `ROOM_CHECKS`, `FallChecklist`, `refusal`), `src/jarvis/coach/usecases.py` (`FallSurveyTally`, `FallSeen`, `ROOMS`, `CHECK_ID`); the console's `console-coach-fallsurvey.js` (the use case: the floor line, the path, the findings, the dim question, the tally); tests `tests/test_r10_b_falls.py`; eval `evals/r10/falls.py` (made-up rooms in `tests/fixtures/r10/rooms.mjs`) |
| Depends on | C104 People in Care (whose survey, the store, the routes); C84 Vision engine v2 (`objects`, `quality`, `still()`); C109 Camera → Care (the screens and the blur) |
| Data it keeps | Each kept survey in `care_readings` (C104, sealed `care`): the room, the counts, his answers and ticks, the photos' count, when and whose. Never a picture, a box or a point. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (R13's object model on the phone; no AI call) |
| When it fails | The camera sees few hazards: rugs, cords, wet floors, steps and handrails are his ticks, and a dim photo is a question, never a finding. A chair against the wall or a bag on a shelf is left out by the floor line and the path; a room shot from too high or too low can put the floor line wrong until he drags it. A survey he hasn't answered in full can't be kept, and says which answer is missing. Proved on made-up rooms only (10 of 10 test photos, recall 0.978 on 40 held-out rooms, no false hazard in 200 photos): real photos are his proof. |
| Since | R10 (v10.0.0): builder B the rule, the CDC checklist and the port; I1 the CDC rows in the pane's shape and the survey's answers counted per photo |

#### C107 · Set-up checks: sleep-study camera, bed incline and nebuliser (R10)

| Field | Value |
|---|---|
| Name | Set-up checks: the sleep-study camera's view, the head-of-bed incline and the nebuliser's parts and mask (R10) |
| What it does | Built in R10 (builder B the sleep-study set-up and the bed incline, rows 264 and 273; builder C the nebuliser, row 278; joined at I1, v10.0.0; live since 3 Dec 2026; their screens are Camera → Care's, under "For someone at home who uses one", C109). Each says what it checks and whose word comes first, and they never give an angle, a band, a dose or a diagnosis of their own (ADR-79). **The sleep-study camera's set-up** ("Your sleep clinic's instructions come first. This checks only what the camera will see."; use case `sleep-setup`, the tasks `objects`, `quality` and `measure`): from where the sleep-study camera will stand, or as screenshots of its own app, a day photo, a second day photo 10 seconds later without moving, and a night photo (the room as dark as at night; a grey infrared picture counts). It is usable when the bed's box is at least 3 % from every edge, a lying person's head, hips and ankles are inside the photo (from the pane's own `pose` run on the day photo, never kept), the day photo's light is at least 0.25 and its sharpness at least 0.1, the bed at night differs from the room around it by ΔE 6 or more (36 small cells of the night photo), and at most 2 of 9 cells changed by more than ΔE 4 between the two day photos. Each failure is a fixed reason with its fix ("The bed is cut off on the left: move the camera back or turn it left."); with nobody lying there the bed alone is judged and the card says so; without its night photo a set-up is never usable. A new photo of a shot already taken is a retake, and counted. **The bed incline** ("This measures the angle only. Your clinician decides the angle."): **the tilt sensor first**, by the pure rule `console-coach-tilt.js`: the pane reads the phone's motion sensor only after his tap on Zero or Measure, for 2 seconds, refused while it shakes; Zero with the phone flat on the mattress, then Measure with it flat along the backrest, laid the same way both times; the angle is the one between the two readings of gravity, so the mattress's or the floor's own tilt is taken out ("Backrest: about 32°."); without a zero it is the backrest's own tilt from level, and the card says the floor's tilt is in it. **The photo second** (use case `bed-incline`, the task `quality`): side on with the phone upright, the side photo is blurred before it shows, as the survey's and the sleep set-up's are (faces and personal things; v10.0.1, G120: someone may lie on the bed; when the blur can't run it is never shown and the phone on the bed is offered), and two taps on the backrest and two on the bed's flat part, measured on the photo itself, give the angle between the two lines (across scaled by the photo's shape); a phone tilted more than 5° from upright, or a dark photo, is a retake. With **his clinician's range** for that person or for him (whole degrees, typed once in Settings) the card says inside, below or above it; with none, "Your clinician's angle isn't set. JARVIS never suggests one." **The nebuliser** ("the cup", never "medicine"; "session", never "treatment"; "Your nurse's or the leaflet's steps come first. This checks the parts you show and where the mask sits."; use case `nebuliser`, as built the task `measure` on still photos, so a part's photo with nobody in it reaches the rule): the kit is set up once, for him or for each person ("Me" keeps a kit too; the cup, the mask or mouthpiece, the tubing and the compressor, each alone in the corners on a plain surface, kept as its colour signature: `measure`'s band shares and mean colour, numbers only); at a review a part shown is "seen" when its band shares are within 0.25 (summed) and its mean colour within ΔE 12 of its own signature, nearer its own than any other part's, after the plain surface's white balance; otherwise "not sure", and his tick always wins; the three joins are his ticks. **The mask, behind D10's gate**: the live path (the use case asks for `pose` and `measure` only when the module's `LIVE`, held equal to `MASK_LIVE`, is true, and the registry then makes it live) runs `pose` at 5 a second until the face fits an oval and holds still, then four bands of it (forehead, eyes, nose and mouth, chin) measured against the person's own "mask on, right" and "mask off" looks (covers, low, high or not sure). The gate is **shut** (`MASK_LIVE`, held equal to `evals/r10/nebuliser.py`'s recorded answer): on held-out made-up faces the live check missed its bar (right in at least 90 % on each of six skin tones, never "covers" when it doesn't; clear plastic masks are hard to see; the eval runs the live path in its own copy), so the mask is a checklist he ticks, the screen says "Checking the mask live isn't reliable enough yet, so this is a checklist you tick.", and the server refuses a live result. **Kept** (`POST /v1/care/readings`, after Confirm, for him or a person with their yes): the sleep set-up's verdict, reasons, retakes and whether its night photo was checked; the bed's angle in tenths of a degree, the way, zeroed or not and the verdict; the nebuliser's parts seen and ticked, the joins, the mask and the mode. The server refuses a bed verdict that no longer matches his clinician's range, a photo reading that claims a zero, a usable sleep set-up with no night photo, and a live mask result while the gate is shut. |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/care/setups.py` (`SLEEP_FIX`, `sleep_lines`, `sleep_refusal`, `inside_of`, `incline_lines`, `incline_refusal`), `src/jarvis/coach/care/nebuliser.py` (`MASK_LIVE`, `MaskGateService`, `PARTS`, `JOINS`), `src/jarvis/coach/usecases.py` (`SleepSetupTally`, `SleepReason`, `BedInclineTally`, `NebuliserTally`); the console's `console-coach-sleepcam.js`, `console-coach-tilt.js` (pure: `gravityOf`, `angleOf`, `between`, `insideOf`, `reading`), `console-coach-incline.js` (the photo way), `console-coach-nebuliser.js`; tests `tests/test_r10_b_sleep.py`, `tests/test_r10_b_incline.py`, `tests/test_r10_c_nebuliser.py`; evals `evals/r10/sleep_setup.py`, `evals/r10/bed_incline.py`, `evals/r10/nebuliser.py` |
| Depends on | C104 People in Care (whose check, his clinician's range, the nebuliser's references, the store, the routes); C84 Vision engine v2 (`objects`, `pose`, `quality`, `still()`, `live()`); C98 Kitchen measures (`measure`); C109 Camera → Care (the screens, the motion sensor, the blur) |
| Data it keeps | Each kept check in `care_readings` (C104, sealed `care`); the nebuliser's part signatures and the person's two mask looks as numbers in `care_people` (C104). Never a picture, a point, a box or a motion sample. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (fixed rules on the phone; no AI call) |
| When it fails | A device with no motion sensor offers the photo way only ("Level not read."). A thick case or a curved backrest adds error; without Zero the floor's tilt stays in the angle, and the card says so. A wobble is "Hold still.", never an angle. A sleep set-up with the bed cut off, too dark, unseen at night, moved or blurred says which fix to make. The live mask check stays off while the eval's recorded answer says so: the mask is his tick; a re-tune that passes the bar would turn `pose` back on, and the parts would then need the person's face in the session again. Every bar was met on made-up photos, motion streams and faces only (held out: sleep set-ups called unusable 0.99 and usable 1.00; sensor error 0.15°, photo 1.0°; parts recognised 0.94); his own phone and home are the live proof. |
| Since | R10 (v10.0.0): builder B the sleep and bed rules, the tilt rule and their server twin; builder C the nebuliser, its references and D10's gate; I1 each rule where readings are kept, "me"'s nebuliser set-up and bed range, the parts on still photos with no person (`measure` only while the gate is shut), a kit set up in a session reviewed in it, and the sensor way's two gravity readings |

#### C108 · Skin tracking (R10)

| Field | Value |
|---|---|
| Name | Skin tracking around a stoma: the passkey door, the colour change measured as numbers and the reviewer's answer (R10) |
| What it does | Built in R10 (builder C, row 265; joined at I1, v10.0.0, and smoke-run for "Me" on a made-up photo through the real 80 measures; live since 3 Dec 2026; its screens are Camera → Care's, C109). The strictest part of Care (ADR-77). **The door**: "Skin tracking is the most private part of Care: open it with your passkey." Each opening needs a **fresh passkey check** for that skin (the purpose `care_open`, bound to "me" or that person's id), from the console only (a bearer token gets 403 `console_only`), for him or a person with their yes on record. Every opening is written to the append-only audit **first** (when, and whose as the keyed reference below, in the entry's hashed arguments; never "me" or an id in clear, a number or the key: v10.0.1, G121): no audit, no door. The door is a random key held only as its hash in this server instance's memory, bound to him and that person, for 5 minutes; every skin request carries it in `X-Care-View`; opening again closes the last one; on the screen it closes by itself after 5 minutes and on Back, leaving nothing of the skin shown. **The check** (use case `skin`, the tasks `measure` and `quality`, one photo): "Only with {name}'s agreement." is asked at every check; a plain white paper lies beside the area (he taps it, and `measure` corrects the light with it); his taps on the stoma's centre and its edge give its radius r. 80 small areas (squares 0.15 r a side) on 8 directions at 1.1 to 2.9 r are each measured for their mean colour; the reference is the median of the 16 areas at 2.7 and 2.9 r, the person's own skin further out, never a fixed colour, so one rule serves every skin tone. Along each direction, counting out from the stoma without a break, an area is changed when it differs from the reference by ΔE 5 or more with a redder a*; the reach is halfway between the furthest changed area and the next one out (1.0 r when none is), and the colour change is the mean ΔE of the changed areas inside the reaches. "Measuring…" while the 80 run, then "Numbers only: the photo is gone." and a ring drawn from the eight reaches, never the photo. "This measures colour only. It can't tell why the skin changed. Show your stoma nurse any change that worries you." **The reviewer** (the person, their nurse or him) answers "Matches what I see" or "Doesn't match"; a result without that answer is refused. **Kept** (`POST /v1/care/skin` through the door): the eight reaches in tenths of r, the change in tenths of ΔE, whether the paper was there, the reviewer and the answer; a result holding anything else, such as a point or a picture, is refused whole. The person's yes is asked again at each keep; each keep and each delete of one result (`DELETE /v1/care/skin/{sid}`, through the same door) is audited. The history (the last 30 days, as numbers and small rings) is behind the same door. Never "infection" or any diagnosis, never a picture. |
| Layer | L5 Skills & Capabilities |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/coach/care/skin.py` (`SkinService`: the door, the audit, keep, list and delete), `src/jarvis/coach/care/store.py` (`keep_skin`, `skin`, `delete_skin`, `drop_skin`), `src/jarvis/coach/usecases.py` (`SkinTally`), `src/jarvis/permissions/models.py` (`care_open`), `src/jarvis/permissions/service.py` (`CARE_OPEN_TARGET` enforced), `src/jarvis/api/care.py` (the door and the skin routes, `VIEW_HEADER`); the console's `console-coach-skin.js` (the use case: the 80 areas, the reference, the reaches), `console-permissions.js` (`care_open` in `prove()`); tests `tests/test_r10_c_skin.py`; eval `evals/r10/skin.py` (made-up skin on six tones in `tests/fixtures/r10/skin.mjs`) |
| Depends on | C104 People in Care (whose skin, the yes, the store, the routes); C52 Permissions and passkeys (`care_open`); C28 Tool gateway and audit (the append-only audit); C98 Kitchen measures (`measure`, the white paper); C109 Camera → Care (the screens) |
| Data it keeps | `care_skin` (one document a person, "me" included, at `care_skin/{uid}_{ref}` where `ref` is a keyed reference of whose (HMAC under the `care` key), so whose skin results exist is never readable without that key (v10.0.1, G121; an old record, whose in clear, moves there the first time it is touched); sealed `care` with additional data naming that reference; at most 400 results; 30 days unless he sets 7 to 365): the eight reaches, the change, the paper, the reviewer and the answer, with when. The audit's open, keep and delete entries ("skin tracking opened", kept, deleted: when, and whose as the keyed reference, never "me", an id or a number). Never a picture, a point or a box. |
| Outside services | None |
| Cost (₹ a month) | ₹0 (about a second of plain arithmetic on the phone; a few Firestore writes) |
| When it fails | No passkey on this browser → "Skin tracking opens only with your passkey, and this browser can't use passkeys." The audit can't be written → the door stays shut. After 5 minutes → "Skin tracking closed after 5 minutes. Open it again with your passkey."; after a server restart the door is gone → "Open skin tracking with your passkey first." (the safe way; Cloud Run runs at most one instance). A dark or blurred photo, taps too close together or an area outside the photo → retake, nothing kept. Redness shows less on darker skin in a photo, so the reviewer's eye wins and the card says it measures colour only. Proved on made-up skin on six tones (each area's reach within 0.25 r in 0.990 to 0.997 of directions, colour within ΔE 2 on each tone); his own use, with the nurse, is the live proof. |
| Since | R10 (v10.0.0): I0 the collection, `care_open` and the routes; builder C the door, the audit and the rule, and skin for "Me" too; I1 one result deleted through the door, the export behind the passkey |

### Layer 6 — Integration & Tools

#### C28 · Tool gateway and audit

| Field | Value |
|---|---|
| Name | Tool gateway, policy and the audit chain |
| What it does | The one door every tool call passes through. It checks the arguments, applies the policy (deny, ask or allow; deny always wins; an irreversible call always asks), tightens "allow" to "ask" on a spoken turn or after outside text reached the model, limits a message to 5 new cards and 10 undo-able deletes, and writes every call to an append-only, hash-chained audit trail. From R11, a job that reads your Google data with nobody in the loop (birthdays, breach notices, the nudges' calendar, to-dos for top priority, grocery receipts) asks this gateway first (`background.py`): its own policy and your rows decide, only Allow reads (a job can't show a card; no permission service means no read), and each read or refusal leaves one line in the audit chain with the job's name only, a read cut by its time limit too. Inside this gateway's own call for that same tool (its card, then your OK), the read may go ahead on "Ask first"; a call decided on another permission row never opens it, and "Never" still stops it. |
| Layer | L6 Integration & Tools |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/tools/` (`gateway.py`, `policy.py`, `budget.py`, `registry.py`, `base.py`, `context.py`, `observers.py`, `setup.py`, `builtin.py`, `r1_tools.py`, `reply_cards.py`, `background.py`, `audit.py`), `src/jarvis/storage/audit.py` |
| Depends on | C52 Permissions (your rules), C15 Guardrails, C18 Approval cards, C41 Document store |
| Data it keeps | `audit/{seq}` (one entry per tool call: tool, risk, outcome, a hash of the arguments and a short detail; never deleted, each linked to the one before by a hash) and `meta/audit_head` (moved in the same transaction as each entry, so the chain never forks). |
| Outside services | None (each tool's own card lists its service) |
| Cost (₹ a month) | ₹0 |
| When it fails | If your rules can't be read, or the call has no owner, nothing runs. An approved action is audited before it runs; if that record can't be written, nothing happens and you are told. |
| Since | Slice 1 (before v0.5.0); audit kept in Firestore Slice 5 (v0.5.0) |

#### C29 · Google account link

| Field | Value |
|---|---|
| Name | Google account link and token vault |
| What it does | Links your Google account for the tools (Calendar, Gmail read and compose; optional grants for Tasks, Contacts, YouTube and Photos) and keeps the tokens encrypted. Also holds JARVIS's own server-side Google API key for Maps and YouTube, which never reaches the browser. |
| Layer | L6 Integration & Tools |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/integrations/` (`google.py`, `vault.py`, `google_errors.py`, `google_key.py`), `src/jarvis/api/integrations.py`, `console-integrations.js` |
| Depends on | C49 Configuration (token key), C41 Document store |
| Data it keeps | `tokens/{uid}`: refresh and access tokens, AES-256-GCM with the deployment's token key. |
| Outside services | Google sign-in (OAuth), Google Calendar, Gmail, Google Tasks, Google Contacts, YouTube Data API, Google Photos Picker (the APIs the grants open) |
| Cost (₹ a month) | ₹0 |
| When it fails | An expired or revoked link: the tools answer "reconnect Google" and nothing else breaks. Vendor error text never leaves this module. |
| Since | Slice 6 (v0.6.0) |

#### C30 · Calendar and reminders

| Field | Value |
|---|---|
| Name | Calendar tools and reminders |
| What it does | Reads your calendar, adds and changes events, and deletes them with undo. Reminders are tagged events on your primary calendar with pop-up alerts. An event with attendees sends invitations, so it is irreversible and always asks. |
| Layer | L6 Integration & Tools |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/tools/google_calendar.py`, `src/jarvis/tools/reminders.py`, `src/jarvis/tools/calendar_alerts.py`, `src/jarvis/tools/addresses.py` |
| Depends on | C29 Google link, C28 Tool gateway, C12 Recently deleted |
| Data it keeps | None of its own (events live in Google Calendar). |
| Outside services | Google Calendar |
| Cost (₹ a month) | ₹0 |
| When it fails | A Google error becomes a short message; a delete that can't keep its copy first does not delete. |
| Since | Slice 6 (v0.6.0); reminders Slice 11 (v0.11.0) |

#### C31 · Gmail and mail read aloud

| Field | Value |
|---|---|
| Name | Gmail tools and mail read aloud |
| What it does | Searches and reads your mail, writes drafts, and sends mail only through an approval card. "Read my unread mail" gives a voice-safe digest with masking of anything sensitive. |
| Layer | L6 Integration & Tools |
| Skill | Communication |
| Where in the code | `src/jarvis/tools/gmail.py`, `src/jarvis/tools/gmail_mime.py`, `src/jarvis/tools/gmail_digest.py` |
| Depends on | C29 Google link, C28 Tool gateway, C15 Guardrails (mail is outside content) |
| Data it keeps | None of its own (mail lives in Gmail). |
| Outside services | Gmail |
| Cost (₹ a month) | ₹0 |
| When it fails | Mail text never becomes an instruction; on Telegram mail readouts stay off unless you switch them on. |
| Since | Slice 6 (v0.6.0); mail read aloud R1 (v1.0.0) |

#### C32 · To-dos

| Field | Value |
|---|---|
| Name | To-dos on Google Tasks |
| What it does | Your to-do lists: list, add, change, complete and delete (with undo). A to-do JARVIS wrote from outside content is marked, so it is never treated as your own words later. |
| Layer | L6 Integration & Tools |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/tools/google_tasks.py`, `src/jarvis/tools/tasks_api.py`, `src/jarvis/tools/task_marks.py` |
| Depends on | C29 Google link (Tasks grant), C28 Tool gateway, C12 Recently deleted |
| Data it keeps | `outside_tasks/{uid}`: ids of to-dos written from outside content. |
| Outside services | Google Tasks |
| Cost (₹ a month) | ₹0 |
| When it fails | Without the Tasks grant the tools answer "grant access". An injection in a task's notes leads to no delete without approval (eval suite). |
| Since | Slice 10 (v0.10.0) |

#### C33 · Contacts

| Field | Value |
|---|---|
| Name | Google Contacts look-up |
| What it does | Finds a person's number or address in your Google Contacts (read-only), for WhatsApp drafts and mail. |
| Layer | L6 Integration & Tools |
| Skill | Communication |
| Where in the code | `src/jarvis/contacts/` |
| Depends on | C29 Google link (Contacts grant), C28 Tool gateway |
| Data it keeps | None. |
| Outside services | Google Contacts (People API) |
| Cost (₹ a month) | ₹0 |
| When it fails | Without the grant or the People API, contact look-ups stay off; numbers typed by you still work. |
| Since | Slice 12 (v0.12.0) |

#### C34 · Drive folders

| Field | Value |
|---|---|
| Name | Google Drive, chosen folders only |
| What it does | Reads files only in the Drive folders you shared with JARVIS's own Google account and switched on in Integrations. JARVIS reads as itself (read-only), never as you. |
| Layer | L6 Integration & Tools |
| Skill | Research & Intel |
| Where in the code | `src/jarvis/drive/`, `src/jarvis/api/drive.py`, `console-drive.js` |
| Depends on | C28 Tool gateway, C07 Attached documents (text extraction) |
| Data it keeps | `drive_roots/{uid}`: the folders you chose. |
| Outside services | Google Drive (as the Cloud Run service account, `drive.readonly`) |
| Cost (₹ a month) | ₹0 |
| When it fails | Before any read the item must sit inside a chosen folder; a folder that is no longer yours or readable is shown as such. Drive API off: Drive stays off for that deploy. |
| Since | Slice 12 (v0.12.0) |

#### C35 · Maps

| Field | Value |
|---|---|
| Name | Google Maps: places and routes |
| What it does | Place search and routes (car, two-wheeler, walking), with your saved Home and Work, shown as cards under the reply. |
| Layer | L6 Integration & Tools |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/places/` |
| Depends on | C44 Free allowance ledger, C29 Google link (server key), C28 Tool gateway |
| Data it keeps | `maps_places/{uid}`: your Home and Work, encrypted with the token key. |
| Outside services | Google Maps Platform (Places API (New), Routes API) |
| Cost (₹ a month) | ₹0: JARVIS stops at 90 % of the free allowance (global price list: 4,500 searches and 4,500 car routes a month; 31,500 each with an Indian billing account) |
| When it fails | At the stop JARVIS says Maps is used up for the month. Home and Work go to Google only in a route call. |
| Since | Slice 12 (v0.12.0) |

#### C36 · YouTube and Media

| Field | Value |
|---|---|
| Name | YouTube search, your playlists and the Media panel |
| What it does | Finds videos and music, lists your own playlists and plays them in the Media panel (privacy-enhanced player, never autoplay). |
| Layer | L6 Integration & Tools |
| Skill | Creative |
| Where in the code | `src/jarvis/media/`, `src/jarvis/integrations/youtube.py`, `src/jarvis/api/media.py`, `console-media.js` |
| Depends on | C44 Free allowance ledger, C29 Google link, C28 Tool gateway |
| Data it keeps | None of its own (counts in `api_quota`, C44). |
| Outside services | YouTube Data API |
| Cost (₹ a month) | ₹0: stops at 90 % of the free daily quota (90 of 100 searches, 9,000 of 10,000 units a day) |
| When it fails | At the stop JARVIS says so until the next Pacific day. |
| Since | Slice 12 (v0.12.0); own channel R4 (v4.0.0) |

#### C37 · Photos picker and GitHub

| Field | Value |
|---|---|
| Name | Connectors: Google Photos picker and your GitHub |
| What it does | Photos: you pick photos in Google's picker (up to 2,000 since R11.1, your `photos_max_picked`); JARVIS reads them in the background in steps (at least `photos_import_batch` when the time allows, at most 50), strips their metadata, sends each to the laptop and drops it; the laptop groups the faces (C61) and a pick resumes after a restart or while the laptop is away. The deploy script switches the Photos Picker API on. GitHub: read-only access to your own account with a token you paste once; since R11.1 a token with no stored limits is read once (`GET /rate_limit`, free of the limit) at most every 6 hours, and Vitals shows its calls this hour. |
| Layer | L6 Integration & Tools |
| Skill | Research & Intel |
| Where in the code | `src/jarvis/photos/`, `src/jarvis/integrations/github.py`, `src/jarvis/integrations/github_meta.py`, `console-connectors.js` |
| Depends on | C08 Faces, C39 Home bridge, C51 Keyring |
| Data it keeps | `photos/{uid}` (the picker session, ids only), `photo_imports/{uid}` (an import's progress, R11.1), `connectors_github/{uid}` (the token, encrypted with the `connectors` key; `facts_checked_at`, when JARVIS last asked GitHub for its limits). |
| Outside services | Google Photos Picker, GitHub |
| Cost (₹ a month) | ₹0 |
| When it fails | No picture or face data is stored in the cloud. A token GitHub refuses shows as such on Vitals. |
| Since | R4 (v4.0.0) |

#### C38 · Home link

| Field | Value |
|---|---|
| Name | Home link (the cloud side) |
| What it does | Links your laptop to JARVIS with a one-time code, then signs every call both ways. It reaches only the bridge's fixed routes at a `*.ts.net:8443` address, checks the address on every call, and tracks heartbeats (every 120 s; offline after 360 s). |
| Layer | L6 Integration & Tools |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/home/` (`link.py`, `client.py`, `signing.py`, `store.py`, `devices.py`, `tools.py`, `webhook.py`, `heartbeat.py`, `kit.py`, `watchdog.py`), `src/jarvis/api/home.py`, `src/jarvis/api/home_wiring.py`, `console-home.js` |
| Depends on | C39 Home bridge, C51 Keyring, C46 Alert policy, C11 Watchdog |
| Data it keeps | `home/{uid}` (the link record, encrypted with the `home` key), `home_link/{uid}` (one pending code, stored as a hash), `home_claims/{uid}_{h}` (event claims, 48 hours), `home_devices/{uid}` (the allowed device list, encrypted). |
| Outside services | Tailscale (Funnel), Home Assistant (through the bridge) |
| Cost (₹ a month) | ₹0 |
| When it fails | Laptop off: home tools say so, the watchdog tells you once, and "back" when it returns. A replayed or unsigned message is refused. Since R11.1 every call also carries `X-Jarvis-Body-Sha256`, which the signature already covers, so the bridge checks it before reading a large body (the MAC itself is unchanged); a kit older than 0.2.0 shows "Your home kit is older than this JARVIS ... run setup-windows.ps1 -Update". |
| Since | R3 (v3.0.0) |

#### C39 · Home bridge

| Field | Value |
|---|---|
| Name | Home bridge (on the owner's laptop) |
| What it does | The only thing on the laptop the internet can reach: a small signed API in Docker next to Home Assistant, Frigate (cameras) and Mosquitto (camera messages). Filters camera events at home, keeps the face library at home and serves a local Faces page on the laptop. Since R11.1 (kit 0.2.0, 768 MB): a face engine (OpenCV 5.0 YuNet and SFace, each model kept only if its SHA-256 is the pinned one; downloaded at setup, not shipped) reads picked photos (one route, 6 MB, signature checked before the body) and a folder you choose (`PHOTOS_DIR`, mounted read-only; nothing in it is ever written), decodes each JPEG in a capped child process, and groups unknown faces (three pictures make a group); four routes answer ids, counts and a confidence only (`/bridge/v1/faces/photos`, `enrol`, `groups`, `groups/forget`); the local page shows a group's crops and can forget it. R8 (kit 0.3.0): three plugins, `homevision` (the home camera's coaches, C88), `activitywatch` (screen time, C86) and `camcheck` (the no-cloud camera check, C85); a 0.2.0 kit is told to update. |
| Layer | L6 Integration & Tools |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/homebridge/`, `deploy/home/` (docker-compose, Frigate, Home Assistant and Mosquitto config, Windows and WSL setup scripts) |
| Depends on | C38 Home link |
| Data it keeps | On the laptop only: its state and a 7-day doorstep log in the bridge's data volume; Frigate's own recordings and face library; since R11.1 the face groups' SQLite file (embeddings and crops, `secure_delete`, unnamed groups gone after `FACE_GROUPS_KEEP_DAYS`, 90 by default). |
| Outside services | Home Assistant, Frigate, Mosquitto, Tailscale (Funnel on port 8443) |
| Cost (₹ a month) | ₹0 in software (the laptop's electricity is the owner's) |
| When it fails | If a container stops, the heartbeat reports it and the systems check shows it. Only one small burglar-alert snapshot may ever leave home, and only if you opted in. |
| Since | R3 (v3.0.0) |

#### C40 · Camera, alarm and history

| Field | Value |
|---|---|
| Name | Camera, burglar alarm, camera history and package alerts |
| What it does | Arm the alarm (Away or Night) and get an urgent alert when someone is at the camera; disarm only with a passkey or a fresh sign-in. Ask "who was at the gate yesterday?" (answered from Frigate's event list at home, rebuilt from fixed words). One alert per doorstep package change. |
| Layer | L6 Integration & Tools |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/camera/`, `src/jarvis/api/camera.py`, `src/jarvis/brief/home_overnight.py`, `console-home-panel.js` |
| Depends on | C38 Home link, C39 Home bridge, C46 Alert policy, C08 Faces |
| Data it keeps | `home_arm/{uid}` (arm state, no personal data), `home_cameras/{uid}` (camera settings, encrypted), `home_feed/{uid}_{day}` (the home feed, encrypted with the `home_feed` key, kept 7 days). |
| Outside services | Frigate (at home) |
| Cost (₹ a month) | ₹0 |
| When it fails | An arm the laptop doesn't confirm within 5 minutes sends one alert: "JARVIS couldn't arm your home at (time): the laptop didn't answer." A disarm is audited first; if the audit is down, nothing is switched off. |
| Since | R3 (v3.0.0) |

#### C77 · Call desk on the laptop (R18)

| Field | Value |
|---|---|
| Name | Call desk on the laptop (R18) |
| What it does | Built in R18 (Part C, joined at I1, v18.0.0; live, and not yet run on a real laptop: the plan's S0 test is the owner's). A Windows program on his laptop (Python 3.12 in its own virtual environment, from the call desk kit; never part of the cloud app) that carries a call's audio between Windows Phone Link and JARVIS. Phone Link makes and takes his phone's calls over Bluetooth on Windows' default speaker and microphone. During a JARVIS call only, the desk records what the laptop's speaker plays (WASAPI loopback: the call), sends it to JARVIS only while the other person speaks (`vad.py`: a voice detector without a model, by level and zero crossings, with a pre-roll so the first syllable isn't lost and a longer start while JARVIS talks so a cough doesn't cut it off), plays JARVIS's voice into VB-CABLE's "CABLE Input" and makes "CABLE Output" Windows' default microphone in all three roles, so Phone Link sends that voice into the call (`micguard.py`: the previous defaults are written down before anything changes, each switch is read back and undone if Windows doesn't confirm it, and notification sounds are muted for the call when possible). His microphone comes back at a takeover, at the end, after a crash (the watchdog, `watchdog.py`, restores it before restarting the desk) and at the next start. Before every call it checks (`checks.py`) that VB-CABLE is installed, Phone Link is running, no Bluetooth headset is connected to the laptop (Phone Link refuses calls then) and the audio path moves sound; the report has plain words and no device names. It plays a phone menu's keys as tones (`dtmf.py`). The link: he presses "Link the call desk" in Calls → Settings and types the 8-character code (10 minutes, one use) into `install-calldesk.ps1 -Link`; JARVIS answers the desk's id and a 32-byte seed once (kept sealed with the `calls` key in the cloud, and in his own profile folder on the laptop), and every upgrade of the desk's WebSocket is signed with the key derived from it exactly as the home bridge signs, checked before the socket opens (the clock within 60 s, a nonce not seen in 5 minutes, else closed 4401), with at most 150 audio frames a second. It reconnects with a growing pause, and lets go of everything here if the link is lost for more than 20 s during a call. The kit (Calls → Settings → "Download the call desk", only when JARVIS has an https public address) is a zip built from the repository at request time, byte for byte reproducible, with its SHA-256: the installer, the scripts, the hash-pinned requirements, the README, `desk.env` (JARVIS's address only) and the desk's source with today's copies of the calls protocol, the calls models and the home bridge's signing. Laptop speech: since R5.2 the desk's hook reaches the speech kit on the same laptop (C80, `localspeech/desk.py`) when the desk holds the kit's key, and offers only languages the kit both hears and speaks, so with kit 1.0.0 (no voice, C79) every call uses cloud speech. |
| Layer | L6 Integration & Tools (at the laptop) |
| Skill | Communication |
| Where in the code | `src/jarvis/calldesk/` (`__main__.py` the commands run, supervise, restore, check and link; `app.py`, `config.py`, `credentials.py`, `link.py`, `client.py`, `wsconn.py`, `session.py`, `sound.py`, `audio.py`, `vad.py`, `micguard.py`, `checks.py`, `dtmf.py`, `watchdog.py`, `speech_local.py`, `ports.py`; `kit.py` the kit's zip, cloud side only), `src/jarvis/calldesk/win/` (Windows only: `coreaudio.py`, `policy.py`, `sound.py`, `system.py`), `deploy/calldesk/` (`install-calldesk.ps1`, `start-calldesk.ps1`, `stop-calldesk.ps1`, `restore-microphone.ps1`, `requirements-calldesk.txt`, `README.txt`), `src/jarvis/api/calldesk_kit.py` (the kit on the app), `src/jarvis/calls/hub.py` (`DeskStore` and `DeskDoorService`: the desk's link in the cloud), `src/jarvis/home/signing.py` (reused unchanged); tests `tests/test_calldesk_session.py`, `tests/test_calldesk_micguard.py`, `tests/test_calldesk_kit.py` |
| Depends on | C75 Call engine, hub and live listening; C38 Home link; C39 Home bridge; C51 Keyring; C74 Calls: cards, approvals, limits and records; C49 Configuration |
| Data it keeps | In Firestore: `call_desk/{uid}` (the linked desk: its id, the seed sealed with the `calls` key, its version, when it was linked; until he unlinks it), `call_desk_codes/{uid}` (a pending link code as its SHA-256, and its expiry: 10 minutes, one use). On the laptop, in his own profile folder (`%LOCALAPPDATA%\JARVIS\CallDesk`): `secret.json` (the desk's id and seed), `audio-state.json` (the microphone roles it changed: Windows' endpoint ids and flags, never names), `calldesk.log` (never audio, transcripts, numbers or secrets), `stop.request` and, since R5.2, `local-speech.key` (the speech kit's key, copied by `install-calldesk.ps1 -SpeechKit`). |
| Outside services | None (the desk talks only to JARVIS; on the laptop it uses VB-CABLE, a free virtual audio cable, and Windows Phone Link) |
| Cost (₹ a month) | ₹0 (VB-CABLE is donationware; the call is on his own phone plan) |
| When it fails | Any check failing → the call card says which part is missing and nothing is dialled; three 401s in a row → the link is gone, said in the log, tried every 5 minutes (a single 401 corrects the clock from the cloud's Date header and retries); the cloud's "not built" close (4501) → it waits a minute; the state file can't be written → nothing is switched; a switch Windows doesn't confirm → undone at once; a restore that fails keeps the state file for the watchdog or the next start; an unreadable state file → any role on the cable goes back to his best microphone; a crash → the watchdog restores and restarts it (after 2 to 60 s); no https public address → no kit (501); a kit source with a module outside its set or an unpinned import → refused (`KitError`). |
| Since | R18 (v18.0.0): I0 the desk protocol and its door; Part C the desk and its kit; I1 the join (Calls → Settings' "Call desk on your laptop": the kit's download and the link code) |

#### C79 · Laptop speech kit (R5.2)

| Field | Value |
|---|---|
| Name | Laptop speech kit (R5.2) |
| What it does | Built in R5.2, "Your voice" (Part V1 and the Whisper pins, joined at I1, v5.2.0; live, and not yet run on a real laptop: installing it is the owner's step). A small speech program on his own laptop that listens for JARVIS, keeps the voice session's recordings (C81) and trains his own wake word (C82); it is off until he sets it up (`deploy/local-speech/README.md`). `install-kit.ps1` installs Python 3.12 and Caddy only with his Y, makes the kit's private folder (only his account can open it), its hash-pinned packages (`requirements-kit.txt`) and the pinned model files; `start-kit.ps1` makes the key the first time (256 random bits), starts the kit's speech server on 127.0.0.1:11437 (`server.py`: Starlette and uvicorn, never published), the Caddy gate on 127.0.0.1:11436 (`Caddyfile`) and Tailscale Funnel on https port 10000 (one door each: the home bridge keeps 8443 and the offline brain 443; every start script refuses a port that already serves something else), and prints the address and key to give JARVIS. The gate passes exactly the kit's API (`protocol.py`, under /v1: `GET /health`, `POST /stt`, `POST /tts`, the session's clip, score, results and delete, the wake word's train, status and model, and `GET /jobs/{job_id}`) and only with the key: anything else is 401 or 404, a body over 3 MB 413, and with no key (or one under 32 characters) every request 503; the server checks the key again in constant time and logs no body, audio, text, header or key. Requests are strict JSON (unknown fields refused); audio is 16 kHz mono PCM16 as base64 (R18's call format), or MP3 for the console's voice. **Engines** sit in slots (`engines.py`), loaded on demand so a 4 GB graphics card is enough: an engine goes on the card if it fits beside the others (the least recently used are put away first, 512 MB left free), else on the CPU, and a failure on the card is tried once more on the CPU; the card is found with NVIDIA's own `nvidia-smi` (`device.py`). **The model manager** (`manager.py`) downloads only the files pinned in `models.json` (https from huggingface.co or github.com at a fixed revision, with size and SHA-256 and a permissive licence) to a temporary name, renames a file into place only when size and hash match, and writes `LICENCE.txt` beside each model and `installed.json`; the one exception, a recorded deviation, is a small plain-git text file (JSON or TXT, at most 5 MB) fetched at a full commit (its address is the host's raw file at that commit), pinned by its git blob id, checked after download and its SHA-256 then recorded. Kit 1.0.0 pins only faster-whisper small and medium (MIT, English listening); Kokoro and Piper (GPL-3.0 parts) and AI4Bharat's IndicConformer and Indic Parler-TTS (PyTorch) are left out (`left_out`), so the kit has no voice and no Indian-language engine yet. Listening and speaking run one at a time (`service.py`); while a long job runs or requests queue, its health says slow, so JARVIS falls back. One long job at a time (`jobs.py`: the session's scoring, the wake word's training), polled and cancellable, kept in memory only. The session's recordings (`clips.py`) are AES-256-GCM files with a fresh 96-bit nonce and the session and prompt bound in, under a 32-byte key in `clips.secret` that the cloud never has; deleting every recording also replaces that key. The self-test (`selftest.py`, `start-kit.ps1 -SelfTest`) checks the pinned files and their licences, the recordings' encryption, a round trip through the running kit (its voice says a fixed sentence and its listening hears it, against the plan's bars; with no voice, as in kit 1.0.0, listening alone is timed on a test tone) and the gate (no key, a wrong key, an unknown address); its report never holds the key, a folder name, the laptop's Tailscale name or anything he said. The commands (`__main__.py`): serve, models, models install, models verify, installed, selftest and delete-recordings (which asks first); the key comes only from the environment. |
| Layer | L6 Integration & Tools (at the laptop; L2 for its listening) |
| Skill | Communication |
| Where in the code | `src/jarvis/localspeech/` (the package; the kit's side: `__main__.py`, `protocol.py` (I0: the API, the audio format, the engine slots and their licences, the `KitClient` port), `server.py`, `service.py`, `ports.py`, `kitconfig.py`, `engines.py`, `device.py`, `audio.py`, `manager.py`, `jobs.py`, `clips.py`, `selftest.py`, `memory.py` (I0: `MemoryKit`, the kit in memory for tests and the mock evals), `runtimes/` (`whisper.py`, `kokoro.py`, `piper.py`, `indic_conformer.py`, `indic_parler.py`, `mp3.py`); the client and the desk's hook are C80's, the wake word's folder C82's), `deploy/local-speech/` (`install-kit.ps1`, `start-kit.ps1`, `start-kit.sh`, `Caddyfile`, `models.json`, `requirements-kit.txt`, `README.md`); tests `tests/test_r52_v1_server.py`, `tests/test_r52_v1_service.py`, `tests/test_r52_v1_manager.py`, `tests/test_r52_i1_manager_blob.py`, `tests/test_r52_v1_clips.py`, `tests/test_r52_v1_deploy.py`, `tests/test_r52_v1_import_guard.py` |
| Depends on | C80 The kit's link and engine routing (how JARVIS reaches it); C81 Your voice: profile and voice session (the recordings it keeps); C82 Your own wake word (training in its jobs); C77 Call desk on the laptop (the desk reaches it on 127.0.0.1) |
| Data it keeps | Nothing in Firestore. On the laptop, in the kit's private folder (`%LOCALAPPDATA%\JARVIS\LocalSpeech`, `kitconfig.py`): `key` (the gate's key), `clips.secret` and `clips/` (the session's recordings and what the laptop engines heard, encrypted; at most 400 clips a session and 12 sessions; until "Delete my recordings"), `models/` (the pinned model files, each with its `LICENCE.txt`), `installed.json` (what the kit installed), and C82's `wakeword/` and `wakeword.secret`. Jobs and health are kept in memory only. |
| Outside services | Tailscale (Funnel publishes the gate; TLS ends on the laptop); Hugging Face (the pinned Whisper files, downloaded once to the laptop) |
| Cost (₹ a month) | ₹0 (the laptop's electricity; the downloads are free: about 2 GB for the two Whispers) |
| When it fails | Not set up, or the laptop off, asleep or busy → JARVIS uses Google, then the browser (C80). No key (or one under 32 characters) → the gate and the server refuse everything (503); a wrong key → 401; another address → 404; a body over 3 MB → 413. A second long job → busy; a job's words never carry an error's own text. A download whose size or hash doesn't match is deleted and nothing is installed; a file not pinned is never downloaded ("Not installed"). An engine that breaks mid-request answers "engine not ready" and is reloaded next time. A recording file moved to another name or changed doesn't open. The gate's port already in use, or Funnel's port 10000 serving something else → the start script stops and says so (`-HttpsPort 443`). With kit 1.0.0 (no voice) the self-test's round trip reports that it needs an English voice, so the plan's first-audio and listening-speed bars are not measured yet. Untested here (no laptop at the join): the real engines, Caddy, Tailscale Funnel and the PowerShell scripts. |
| Since | R5.2 (v5.2.0): I0 the protocol and `MemoryKit`; Part V1 the kit; the Whisper pins; I1 the join (the wake word's interface, Funnel's port 10000, the blob-id pins) |

#### C85 · Camera setup and the no-cloud check (R8)

| Field | Value |
|---|---|
| Name | Camera setup, the off switches, camera health and the no-cloud camera check (R8) |
| What it does | Built in R8 (Part B, joined at I1, v8.0.0; live since 1 Dec 2026). Camera → Cameras (`console-camera-setup.js`) lists each camera, this device, his other devices and the home cameras, with its name, spot and room, its health (a dot and words: seen when, how fast) and Switch off / Allow; Add this camera (name, spot, room), Run the setup test (C84) and Forget; the home kit's cameras not set up yet. **Rooms**: each room has its switch (a room switched off stops every camera in it until a tap) and "Never use cameras here" (no camera there may look and no coach can be chosen there). **"All cameras off"**, the same as "Jarvis, cameras off", stops every camera's looking at once, on this device, his other devices and the home laptop; it never disarms the burglar alarm and never switches Frigate, and the answer says whether the alarm is still armed. Only a tap switches a camera back on, never a voice. Every change is saved whole with the version it was read at (another device's newer change wins and is shown) and handed to the camera's door, so this device stops at once; a looking device reads the switches when it starts and every 60 seconds; the home laptop hears them in the coach part of the bridge's state push. **Camera health**: a looking device's camera door posts its frames a second and look time every 5 minutes (and once after a setup test); only his registered device cameras are taken, at the server's time; a home camera's line comes from the bridge's heartbeat. Vitals shows one line per camera: ok, amber when a switched-on camera hasn't been seen for 24 hours, or switched off; the line never alerts (a camera unused today is normal). **Check a camera**: before buying, what to look for (RTSP main and sub streams, ONVIF Profile S, H.264, mains power, a memory card); after buying, the home laptop's no-cloud check (`homebridge/camcheck.py`). He types the camera's address on his home network (a private-range IPv4 address only; anything else, a name included, is refused) and the laptop, talking to that address alone, checks that ONVIF answers, that Profile S gives at least a main and a sub stream, that RTSP answers on both and that both are H.264. Then he blocks the camera's internet at the router, restarts it, ticks "I blocked its internet and restarted it" and checks again: the second stage passes only when every piece answers in all 5 rounds, about two minutes, and the first stage passed in the last day. The camera's login stays on the laptop, and the cloud gets only pass or fail and the missing piece in plain words, never a stream address, a password or the camera's make. Then Add as a home camera, set for the Desk. R9.1: the Kitchen spot, a camera's own coach switch ("Allow the kitchen coaches") and the pass kept on the laptop for the kitchen camera are C100's. R10 (R9.1's follow-up): a camera that needs a login can pass only after its set-up step on the laptop wrote that login (`setup-windows.ps1 -KitchenCamera`, or `-HomeCamera`), so the kit asks for that step first and Check a camera second, its "wants its user name and password" words say so, and the kit's words use the console's **Works**. |
| Layer | L6 Integration & Tools (L1 for the Cameras pane, X for Vitals and Privacy) |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/camera/spots.py` (`SpotsStore`, `looking_allowed`, `why_off`, `RECHECK_S`), `src/jarvis/camera/health.py` (`HealthStore`, `camera_setup_privacy`), `src/jarvis/api/camera_spots.py` (/v1/camera/spots, /off, /health, /check; `build_camera_setup`), `src/jarvis/homebridge/camcheck.py` (the check: `LoginBook`, `CheckView`), `src/jarvis/home/ports.py` (`CAMERA_CHECK_ROUTE`), `src/jarvis/vitals/own.py` (one line per camera); the console's `console-camera-setup.js` (Camera → Cameras), `console-camera-setup.css`; tests `tests/test_r8_b_spots.py`, `tests/test_r8_b_health.py`, `tests/test_r8_b_camcheck.py`, `tests/browser/test_r8_camera_setup.py`; eval `evals/r8/cameras.py` |
| Depends on | C63 Camera and vision engine (the camera's one door, "cameras off" on a device); C39 Home bridge; C40 Camera, alarm and history (Frigate and the alarm, never changed here); C51 Keyring; C53 Privacy dashboard; C55 Vitals |
| Data it keeps | `camera_spots/{uid}` (his cameras, spots, rooms and switches; sealed with `vision`), `camera_health/{uid}` (each camera's last-seen time, frames a second and look time; sealed with `vision`). In this browser: the pose model its setup test kept (`localStorage` `jarvis_pose_model_v1`). On the home laptop: a home camera's login, never sent. Privacy row: Camera setup and health. Never a picture. |
| Outside services | None (the check talks only to the camera on his home network) |
| Cost (₹ a month) | ₹0 |
| When it fails | A change read at an old version → refused (409) and the other device's change is shown; no token key → the routes answer 404 `cameras_off`; a stored setup that can't be opened is never overwritten; a device's own clock is trusted only within ten minutes; the laptop off → the check can't run; a camera that drops a piece in any round of the second stage fails it, with the piece named. The laptop can't see the router, so the blocking and the restart are his steps. The home laptop's own page has no login form yet, so the check uses the login in the home vision plugin's camera address (C88). |
| Since | R8 (v8.0.0): Part B; I1 the join (the home lines from the kit's heartbeat, every change pushed to the laptop, the Camera panel's tabs 3 × 2, one switch for this device) |

#### C88 · Home vision on the laptop (R8)

| Field | Value |
|---|---|
| Name | Home vision on the laptop: the home camera's coaches (R8) |
| What it does | Built in R8 (Part J, joined at I1, v8.0.0; live since 1 Dec 2026; not yet tried on the real camera, which arrives later). The home camera he ordered (any camera with RTSP and ONVIF that passed the no-cloud check, C85) sees all of him at the desk, side-on; its pictures are looked at on the home laptop only. A new home-bridge plugin, `homevision`, reads the camera's RTSP sub-stream (its address and login stay in `bridge.env` on the laptop; only `rtsp://` to a home-network address is accepted) and runs the loop (`coach/home/runtime.py`): one frame, pose (and, since R9.1, objects: C100), a `track` per body, who it is, then each switched-on home coach (posture, activity, seated, the blood-pressure checklist) on one body at a time. Frames never leave a step: a frame is decoded, looked at and dropped inside one call. **Who it is** (`coach/home/identify.py`): the head is cropped in memory, found with YuNet and described with SFace (the face groups' two pinned files) and compared only with the named face groups of people enrolled with consent, read only; otherwise the body is a guest ("Guest N", C89). His own enrolled face (`CoachState.me`) is "me"; until he picks it, a body alone in view and nobody else is. **The model**: MediaPipe's pose landmarker, the same pinned files as the browser's (C84); the full model while the laptop keeps 15 frames a second with it, else lite; a file whose size or SHA-256 isn't pinned is never loaded. **What leaves**: only coach reports, views (fixed widgets, plain numbers and words) and tallies, through the bridge's signed event channel, after three checks (fixed widget kinds, the coach's tally model, and no point, box or copy of a coordinate); a view at most every 2 seconds, at most 20 a minute; a tally when a body's session ends and every 15 minutes for the all-day coaches. A known body ("me" or an enrolled person) keeps its state for up to an hour out of view, so posture keeps his calibration and activity counts those minutes as away. The heartbeat says whether it runs, which model and frames a second. **In the cloud** (`coach/live.py`, `HomeLive`): the newest view of each body is held in memory for 2 minutes for `GET /v1/coach/live`, never stored; a tally is kept (C89) only when its coach runs on a home camera, is switched on for that camera and "cameras off" isn't set; the coach part of the state push (which coaches on which camera, the target, "cameras off") goes to the laptop at once and with every heartbeat reply. It never carries the alarm's state, and the plugin never touches Frigate: it reads its own copy of the sub-stream. "Cameras off" closes the stream and the models at once. The kit is version 0.4.1 since v10.0.1 (R10's set-up words; 0.4.0 in R9.1, 0.3.0 in R8); an older kit is told to update. R9.1 adds a second runtime beside this one, the kitchen camera's, with no pose and no faces (C100). |
| Layer | L6 Integration & Tools (the home bridge; L2 for the vision on the laptop) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/homebridge/homevision.py` (the plugin: `HOMEVISION_RTSP_URL`, `HOMEVISION_CAMERA`, `HOMEVISION_MODELS_DIR`), `src/jarvis/coach/home/__init__.py` (`HomeUseCase`, `REGISTRY`, `aspect_of`), `src/jarvis/coach/home/runtime.py` (the loop, `AWAY_KEEP_S`, `LOST_S`), `src/jarvis/coach/home/engines.py` (`OpenCvSource`, `MediaPipePose`, `MediaPipeObjects`, `POSE_MODELS`, `rtsp_url_ok`), `src/jarvis/coach/home/identify.py` (`LaptopFaces`), `src/jarvis/coach/live.py` (`HomeLive`), `src/jarvis/home/ports.py` (`CoachReport`, `CoachState`, `HomeVisionPart`), `src/jarvis/homebridge/r8_stub.py`, `src/jarvis/homebridge/config.py` (`BRIDGE_VERSION`), `deploy/home/bridge-requirements.txt` (MediaPipe, OpenCV and NumPy, hash-locked, the bridge's image only), `deploy/home/models/MODELS.txt`; tests `tests/test_r8_j_homevision.py`; eval `evals/r8/home.py` |
| Depends on | C39 Home bridge (the signed link both ways, the state push, the heartbeat); C85 Camera setup and the no-cloud check; C08 Faces with consent (the face groups on the laptop); C84 Vision engine v2 (the pinned model files); C89 Tracking everyone or one person; C86 Posture, your day and screen time and C87 The desk coaches (the home rules) |
| Data it keeps | Nothing new in Firestore: the newest views live in the cloud's memory for 2 minutes; the tallies go to `coach_results` (C89). On the laptop: nothing of a frame, a face or a point; the camera's address and login in `bridge.env`; the last coach state the bridge was sent. |
| Outside services | Tailscale (the home bridge's existing signed link, C39) |
| Cost (₹ a month) | ₹0 (it runs on his laptop) |
| When it fails | Not set up (no address or camera id; his step when the camera arrives) or set up wrong → no coach runs and the heartbeat says so; the bridge itself keeps running. A pose file whose bytes don't match its pin (C84) → nothing loads. Since R9.1 the laptop's `objects` is R13's SSD-MobileNet v1 through onnxruntime (C100), at most twice a second; an older kit, or a file that doesn't match its pin, has no `objects`, so the home coaches get poses only (no phone or eating minutes). A stream that gives nothing for a while counts as down; if the camera can't serve a second stream beside Frigate's, the coaches say the stream is down. A report that fails a check is counted and dropped; the cloud store being down gives the event back and the bridge retries. The laptop off → no home coach. |
| Since | R8 (v8.0.0): I0 the report, state and heartbeat shapes; Part J the plugin, the runtime, the engines, who is who and `HomeLive`; I1 the join (the four home rules in the kit, `aspect`, the rate hook, a known body kept while away, version 0.3.0) |

#### C100 · Kitchen camera on the home laptop (R9.1)

| Field | Value |
|---|---|
| Name | Kitchen camera on the home laptop: the second runtime, `measure` and `objects` on the laptop, his set-ups, the no-cloud gate, the kitchen spot and the cloud's half (R9.1) |
| What it does | Built in R9.1 (I0's seams, builder F's laptop parts, joined at I1, v9.1.0; live since 2 Dec 2026). Proved on made-up footage only: the camera (an RTSP/ONVIF camera fixed over the counter, about ₹2,000) is his purchase and not bought yet. Its pictures are looked at on the home laptop, as the home camera's are (C88), and it is **coach-only**: never in Frigate, no alarm, no recording, no detection; the home bridge is its only reader. **A second runtime** (`KitchenCamera` in the home vision plugin): with `KITCHEN_RTSP_URL` and `KITCHEN_CAMERA` set in `bridge.env` (an `rtsp://` address on the home network, an id that is not the home camera's; the address is never echoed), a second loop runs beside the home camera's, at most two, each with its own stop, so "Jarvis, cameras off" ends both within one frame. It has **no pose engine and no face matching**: no one in the kitchen is followed or named, and its results and tallies are his ("me"), never a guest's. It looks only while a kitchen session he started runs (the coach part's `kitchen`, until each session's end), waits only for the engines its coaches need (`measure`; `objects` is never waited for), and with no session its stream is closed. A check (tiffin, lid clips) is 3 looks 0.7 s apart, the batter's 3 looks every 5 minutes with the stream closed between; a view holding a safety line goes up at once, outside the view pacing, at most one in 10 s. **The no-cloud gate (D4)**: "Check a camera" (C85) now keeps on the laptop each address whose offline stage passed (`PassBook`, `camcheck_passes.json`, 0600: the address and when; taken back when a later offline stage fails), and the kitchen camera's stream is never opened, nor its frames measured, until its address is there; the heartbeat says `not_passed`. **`measure` on the laptop** (ADR-72): a NumPy port of the browser's task (C98) that gives the same numbers on the same arrays for `mean`, `level`, `area` and `bands` (a test runs both in Node), plus four laptop modes: `fill` (ΔE and the grey spread against an empty look), `motion` (the mean grey change since the last look), `blobs` (small spots 2 to 12 pixels across appearing or vanishing) and `edges` (edge strength and an 8-direction histogram). Numbers only, and only inside the regions a coach asks for (at most 24 a look); `motion` and `blobs` keep one grey copy of at most 32 × 32 numbers per region until the next look and at most 10 seconds, in memory only, dropped at the session's end or "cameras off". **`objects` on the laptop**: R13's SSD-MobileNet v1 (the browser's pinned file, MIT) through onnxruntime 1.30.0, hash-locked in the kit's image; loaded only when its size and SHA-256 match `SSD_MODEL`, its COCO ids mapped as the browser maps them (score 0.5 or more), and anything it finds outside the asked regions dropped in the same step. The home camera's rules get it too (twice a second at most). **His set-ups** (`Setups`): up to 5 tiffin boxes (the outline, up to 8 compartments, up to 4 spots beside, up to 6 clips with a shut and an open look), one set of up to 8 prep spots, up to 3 pots (the rim box, the pot's box and an optional lid-on look) and up to 3 jars (the box and his bottom, level and top marks), each region a box in 0..1 of the frame with its reference numbers, never pixels; marked once on the laptop's own page (C103). The cloud sees only counts (`SetupCount` in the heartbeat: kind, slot, parts, too-small parts). **The kitchen spot (G75)**: Camera → Cameras gains the Kitchen spot; a camera that comes to it is saved with its own coach switch off until he taps **Allow the kitchen coaches** (`kitchen_waits`); rooms, "never" and "cameras off" apply as to every camera. The kit's kitchen runtime (every runtime that is not the home camera's) is offered there as "Kitchen camera", and Vitals has its line ("Kitchen camera: seen 2 min ago, 2 frames a second"). **The cloud's half**: one sealed document per owner (his tiffin lists, prep plans, the steps' camera events, the running sessions and Privacy's `forget_rev`), changed whole, each change a new revision; the coach part sent to the laptop with every push and heartbeat reply carries his running sessions as numbers and fixed labels only (never his words), the home cameras that may look now (for the set-up still) and `forget_rev`; a kitchen document that can't be read keeps the last one read, so a running watch never stops on a blip; a stopped or ended session's last tally is still taken for 2 minutes. The routes are C103's; the coaches are C101 and C102. **Privacy**: "Your kitchen camera lists" (count, export, delete with the passkey; a delete ends a running session) and "Kitchen set-ups on the home laptop" (the heartbeat's counts; Forget with the passkey, which the laptop obeys once by deleting its file). The kit is version 0.4.1 (v10.0.1; 0.4.0 since R9.1): its setup asks for the kitchen camera after an update, or with `setup-windows.ps1 -KitchenCamera` (and `-Off`). R10 (R9.1's follow-ups): that step comes first and Check a camera second (the check reads the login the step writes), and "Jarvis, cameras off" (`POST /v1/camera/off`) now ends every running kitchen session at once, as Stop does, so "Allow cameras again" never starts one looking again (C102). |
| Layer | L6 Integration & Tools (the home bridge; L2 for `measure` and `objects` on the laptop) |
| Skill | Health & Wellbeing |
| Where in the code | `src/jarvis/homebridge/homevision.py` (`KitchenCamera`, `PassGate`, `GatedSource`, `GatedMeasure`, `kitchen_problem`), `src/jarvis/homebridge/camcheck.py` (`PassBook`), `src/jarvis/homebridge/plugins.py` (`PLUGIN_ENV_KEYS`), `src/jarvis/coach/home/runtime.py` and `src/jarvis/coach/home/report.py` (engines by need, checks, `measure_asks`, urgent views, `who` "me"), `src/jarvis/coach/home/__init__.py` (`MeasureAsk`, `MeasureEngine`, `KITCHEN_HOME_USES`), `src/jarvis/coach/home/measure.py` (`LaptopMeasure`, `MODE_NUMBERS`, the signature rule), `src/jarvis/coach/home/objects_onnx.py` (`OnnxObjects`, `SSD_MODEL`), `src/jarvis/coach/home/setups.py` (`Setups`, `SetupStore`), `src/jarvis/coach/home/kitchen_words.py` (the kitchen camera's fixed words and `SAFETY_LINES`), `src/jarvis/home/ports.py` (`KitchenPart`, `SetupCount`, `HomeVisionPart`, `HeartbeatParts`), `src/jarvis/camera/spots.py` (`kitchen_waits`, `coach_allowed`), `src/jarvis/camera/kitchen_seen.py` (`kitchen_view`, `health_line`), `src/jarvis/coach/kitchen/__init__.py`, `src/jarvis/coach/kitchen/models.py` (`part_of`), `src/jarvis/coach/kitchen/store.py` (`KitchenCameraStore`), `src/jarvis/coach/kitchen/ports.py`, `src/jarvis/coach/kitchen/privacy.py`, `src/jarvis/coach/live.py` (`Wanted`'s kitchen fields, `HomeLive.send`), `src/jarvis/api/r91_wiring.py` (the coach part, the cameras' readers, Privacy), `src/jarvis/api/r91_join.py` (`KitchenJoin`, `KitchenCameras`, `KitchenForget`), `src/jarvis/config_coach.py` (`KitchenCameraConfig`: `kitchen_camera_enabled`), `src/jarvis/homebridge/config.py` (`BRIDGE_VERSION`), `deploy/home/bridge-requirements.txt` (onnxruntime), `deploy/home/models/MODELS.txt`, `deploy/home/bridge.env.example`, `deploy/home/setup-wsl.sh`, `deploy/home/setup-windows.ps1`; tests `tests/test_r91_f_measure.py`, `tests/test_r91_f_objects.py`, `tests/test_r91_f_streams.py`, `tests/test_r91_f_seen.py`, `tests/test_r91_runtime.py`, `tests/test_r91_i1_join.py`, `tests/test_r91_i1_parts.py`, `tests/browser/test_r91_camera_setup.py`; eval `evals/r9_1/kitchen_camera.py` |
| Depends on | C88 Home vision on the laptop (the plugin, the runtime, the signed report path, `HomeLive`); C85 Camera setup and the no-cloud check (the spot, the switches, "Check a camera"); C39 Home bridge (the heartbeat, the state push, the kit); C98 Kitchen measures (the browser's `measure`, held equal); C84 Vision engine v2 (R13's object model file); C89 Tracking everyone or one person (`coach_results`); C51 Keyring (`kitchen`); C53 Privacy dashboard; C55 Vitals |
| Data it keeps | `kitchen_camera/{uid}` (his tiffin lists, prep plans, the steps' camera events, the running sessions and `forget_rev`; sealed with `kitchen`; until he deletes them). On the laptop: `/data/kitchen_setups.json` (his set-ups: boxes and reference numbers, never pixels; 0600; until he forgets them), `camcheck_passes.json` (each address that passed both stages and when; 0600) and the kitchen camera's address and login in `bridge.env`. The coaches' tallies go to `coach_results` as his (C89). The heartbeat's runtime parts (each camera's id and frames a second, the coaches running now, the set-ups' counts) are sealed in the `home` document under `home` (`vision`, AAD `home/vision/{uid}/v1`; the R9.1 review, G89), never in its clear `parts`. In memory only: each region's grey copy for `motion` and `blobs`, until the next look. Never a picture, a frame, a region's pixels or his words on the laptop. |
| Outside services | None (the kitchen camera is on his home network; the model file comes with the kit) |
| Cost (₹ a month) | ₹0 (looked at on his laptop with fixed rules; no AI call; the camera is his one-time purchase, about ₹2,000) |
| When it fails | Not set up (no address or id), set up wrong, or the home camera's id given again → no kitchen runtime and the heartbeat says so; the bridge keeps running. Not passed the no-cloud check → its stream is never opened and the screen says "The kitchen camera hasn't passed the no-cloud check yet."; its stream not answering → `no_stream` (a session may still start, and the screen's watchdog speaks). A model file whose size or SHA-256 doesn't match, or no onnxruntime → `objects` "not installed", and every kitchen coach works on its spots alone. A `fill` ask without its empty look, or a bad ask, is left out, so its coach says it isn't sure. A camera at the Kitchen spot whose coaches aren't allowed, its room off or "never", or "cameras off" → no session starts and none runs. The laptop asleep, off or offline (no heartbeat for 10 minutes) → "offline", and no coach can look. No token key → no kitchen document and no session. Everything is proved on made-up footage; his own kitchen is the live proof after the camera is installed. |
| Since | R9.1 (v9.1.0): I0 the seams (the runtime's split and hooks, the ports, the kitchen spot, the store, the routes, the shells); builder F the second runtime, `measure`, `objects`, the set-ups' store, the gate and the kitchen camera's view; I1 the join (the coach part on R8's path, the 2-minute grace, Privacy's Forget, Vitals' line, the kit's `-KitchenCamera`) |

### Layer 7 — Data & Persistence

#### C41 · Document store

| Field | Value |
|---|---|
| Name | Document store (Firestore) and persistence wiring |
| What it does | One small port (get, query, write, transaction) that every store uses. Firestore in production; a faithful in-memory twin in tests. One place decides where conversations, approvals and the audit live. |
| Layer | L7 Data & Persistence |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/storage/` (`docs.py`, `firestore_docs.py`, the only file that imports the Firestore SDK, `sessions.py`, `approvals.py`, `audit.py`) |
| Depends on | C49 Configuration |
| Data it keeps | The collections of C09, C18 and C28 (`sessions`, `approvals`, `audit`, `meta`); every other store uses the same port with the `jarvis_` prefix. |
| Outside services | Firestore (Native mode, asia-south1), Redis (local Docker only) |
| Cost (₹ a month) | ₹0 inside the free tier (1 GiB stored; 50,000 reads, 20,000 writes and 20,000 deletes a day) |
| When it fails | A query whose index is still building falls back to sorting in the app. Writes commit in chunks of at most 500. |
| Since | Slice 5 (v0.5.0) |

#### C42 · Document vault

| Field | Value |
|---|---|
| Name | Document vault |
| What it does | A locked place for your documents (ID, insurance, certificates). Files are checked, de-duplicated and sealed with a key per file; fields found in a PDF (like an expiry date) are only a proposal you confirm. Opening a file needs an unlock in the console (your passkey when passkeys are in force, otherwise a Google sign-in), valid 10 minutes. Expiry reminders come 180, 90, 60, 30, 14, 7 and 1 days ahead, on the day and once expired. |
| Layer | L7 Data & Persistence |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/vault/`, `src/jarvis/api/vault.py`, `console-vault.js`, `console-vault-add.js` |
| Depends on | C51 Keyring, C52 Passkeys, C12 Recently deleted, C11 Ticks (reminders) |
| Data it keeps | `vault/{uid}` (the index, encrypted with `vault_index`) with the file chunks under it (`vault_chunks`, each file sealed under its own key wrapped by `vault`), `vault_unlocks/{uid}` (unlock windows and single-use download tickets, hashed with `tickets`), `vault_alerts/{uid}` (which expiry reminders were sent). At most 150 MB in total. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | Without the token key the vault stays off. Reads fail closed. A delete is soft for 30 days; "remove now" destroys the key and then the chunks (crypto-shredding). |
| Since | R2 (v2.0.0) |

#### C43 · DigiLocker import folder

| Field | Value |
|---|---|
| Name | DigiLocker import folder (vault inbox) |
| What it does | DigiLocker's partner APIs are only for registered organisations, so you share documents from the DigiLocker app into one Drive folder shared with JARVIS (Viewer). The tick picks new files up and puts them into the vault. |
| Layer | L7 Data & Persistence |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/vault_inbox/`, `src/jarvis/api/vault_inbox.py` |
| Depends on | C34 Drive folders, C42 Document vault, C11 Ticks |
| Data it keeps | `vault_inbox/{uid}`: the folder, the last check and what was already looked at. |
| Outside services | Google Drive |
| Cost (₹ a month) | ₹0 |
| When it fails | Files it skips are listed with the reason in plain words; nothing is imported twice. |
| Since | R2 (v2.0.0) |

#### C44 · Free allowance ledger

| Field | Value |
|---|---|
| Name | Free allowance ledger |
| What it does | Counts JARVIS's use of Google's free allowances for the whole deployment (one counter per kind and period) and stops at 90 % so nothing ever becomes paid. |
| Layer | L7 Data & Persistence |
| Skill | Finance & Analytics |
| Where in the code | `src/jarvis/quota/` |
| Depends on | C41 Document store |
| Data it keeps | `api_quota/{kind}@{period}`: the counters. |
| Outside services | Google Maps Platform, YouTube Data API (what it counts) |
| Cost (₹ a month) | ₹0 |
| When it fails | A counter that can't be read stops the call rather than risking paid use. Google may count per billing account: the deploy script warns when other projects share it. |
| Since | Slice 12 (v0.12.0) |

#### C66 · Backups and restore drill (R14)

| Field | Value |
|---|---|
| Name | Backups and restore drill (R14) |
| What it does | Built in R14 (Part A; joined at I1; live). After the owner's one-time step (`bash deploy/backup_setup.sh` in Cloud Shell: four cost and privacy lines, then nothing changes unless he types YES), Firestore copies the whole database every day and keeps each copy 7 days, and the live database gets delete protection. Every morning (job `backup_canary`) JARVIS writes a canary (the SHA-256 of a random value, the value sealed with the key purpose `backup_probe`, the key's fingerprint) and reads Google's list of copies and the schedule into its status. Once a month (job `backup_drill`, from 05:00 on the drill day) and when he approves the "test my backup" card (`vitals_drill_start`, at most 2 a month, never with Approve all: `core/guardrails.py` `NO_BULK_TOOLS`; approved in the console only, never with Telegram's buttons: `CONSOLE_ONLY_TOOLS`, Telegram says it waits under Approvals), it restores the newest finished copy whose document count is filled into a throw-away database `jarvis-drill` (refused when the restore would cost more than ₹100 at the live rate), then checks it one unit at a time across morning ticks: a `count()` per collection group must equal Google's document count exactly, the canary from the 26 hours before the copy must match and open with the live key, each owner's vault opens through its own read path and matches on JARVIS's own fields (`rev`, `updated_at`; one file is opened and hashed in memory only), and up to 20 documents a collection (at least 3 in all) match live on their own time field. Nothing or too little compared fails; an owner with no vault is "skipped", never a pass. Then it deletes the copy (delete protection off first), whatever the switches say. Its code can't write the live database: the verifier holds a read-only view of both sides, the two adapters refuse any database but `jarvis-drill` before any call (and refuse to run at all when the live database is `jarvis-drill`), the checks import neither the document store nor the result log, the only delete right is a custom role on `jarvis-drill`, and JARVIS refuses to start with the live database named `jarvis-drill`. Vitals: `backups` (the last copy, the monthly ₹), `backup_drill` (the last result, overdue after 40 days), `db_size` (the newest copy's size against Firestore's free 1 GiB; the only R14 item that rings, amber at 80 %, red at 100 %). Alerts, only after the set-up has been seen once: `backup_problem` (no copy newer than 36 hours, no schedule, the key changed, a drill failed, a copy left over, access lost) and `backup_ok` (a drill passed), fixed words, once a cause on his day; one that reached nobody is tried again, 3 times a day. The tool `vitals_backups` (open on Telegram) says when the last copy was; the approved drill card's line is JARVIS's own words, also with the AI off. Privacy panel: "Backups (Google's copies)". Not in the copy: the laptop's pictures and face library, Secret Manager, his Google account data. The copies and the key share one project, so the drill proves recovery from a bad write or delete, not from losing the project or the key; `roles/datastore.restoreAdmin` is project-wide (a stolen jarvis-run could restore into a new database, a cost, never an overwrite). | |
| Layer | L7 Data & Persistence (cross-cut operations) |
| Skill | Code & DevOps |
| Where in the code | `src/jarvis/backup/` (`part.py` the join; `canary.py`, `status.py` the service `backup_status` that Part B and Vitals read, `texts.py` the fixed alert words, `log.py` the only writer of the drill's state and results, `drill.py`, `drill_start.py`, `drill_end.py`, `drill_deps.py` the state machine, `verify.py`, `walk_checks.py`, `vault_probe.py` the checks, `readonly.py` the read-only view, `jobs.py`, `tools.py`, `names.py`, `vitals.py`, `privacy.py`; I0's `ports.py` with `DRILL_DB` and `drill_target`), `src/jarvis/storage/firestore_admin.py` (the admin adapter, async, every call bounded), `src/jarvis/storage/firestore_walk.py` (the drill-side reader), `src/jarvis/api/backup.py` (`GET /v1/backup`, 30 a minute per owner; `POST /v1/backup/drill`, the same card in his conversation, 3 a minute), `src/jarvis/core/guardrails.py` (`NO_BULK_TOOLS`, `CONSOLE_ONLY_TOOLS`), `src/jarvis/telegram/service.py` (the drill card's console-only line), `deploy/backup_setup.sh` (the set-up after YES: the schedule, delete protection, the clean-up role first, then the restore and schedule-viewer roles; `--status` only reads and is the deploy's only call); eval `evals/r14/backup.py` | |
| Depends on | C41 Document store; C51 Keyring (`backup_probe`); C42 Document vault (its read path); C11 Scheduler ticks and watchdog; C55 Vitals; C46 Alert policy |
| Data it keeps | `backup_canary/{yyyymmdd}` (nonce hash, sealed nonce, key fingerprint, version, time; 30 days), `backup_status/current` (schedule now and first seen, the newest finished copy's time, size and count, when each cause was told), `backup_drill/current` (the drill's state, written only by `log.py`), `backup_drills/{yyyymm}` (each month's result and counts; 13 months). Google keeps the copies themselves, 7 days. | |
| Outside services | Firestore (its backup schedule, restore and the throw-away database) |
| Cost (₹ a month) | ≈ ₹3.8 at 100 MB (copies 7 × 0.0977 GiB × ₹2.86 ≈ ₹1.95, a drill's restore ≈ ₹1.86, counts and samples ≈ ₹0; "about ₹4" where a round figure is shown), ≈ ₹39 at 1 GB ("about ₹40"); a copy left over ₹1.4 (100 MB) to ₹14 (1 GB) a month; ₹0 until the one-time step |
| When it fails | Before the set-up: "not set up", no alert and no Google call; a copy whose count isn't filled yet is never restored ("waiting"); a slow restore or check resumes at the next tick; a drill that can't start for 2 days (no finished copy, access lost) is a failed result and gives a manual slot back; a tick cut off after the restore began ends "interrupted", never a second restore; a failure anywhere stores "failed" with a reason code and still deletes the copy; a copy older than 2 days rings `backup_problem` once and weekly after; an unreadable drill state fails closed (a clean-up, no new drill). | |
| Since | R14 (v14.0.0): I0 the ports, the stubs and the set-up script's two modes; Part A built it; I1 joined it (Approve all never runs the drill card) |

### Layer 8 — Response & Output

#### C45 · Alerts port

| Field | Value |
|---|---|
| Name | Alerts port |
| What it does | The one way any feature asks to tell you something. Alert text is always JARVIS's own fixed template, never model text and never other people's words. |
| Layer | L8 Response & Output |
| Skill | Communication |
| Where in the code | `src/jarvis/alerts.py`, `src/jarvis/telegram/alerts.py` |
| Depends on | C46 Alert policy |
| Data it keeps | None. |
| Outside services | Telegram, Web Push (through C46 and C47) |
| Cost (₹ a month) | ₹0 |
| When it fails | "Can't send" is a result, never an error: the caller is told and may try again later. |
| Since | R1 (v1.0.0) |

#### C46 · Alert policy

| Field | Value |
|---|---|
| Name | Alert policy (quiet hours, what rings) |
| What it does | Decides for every alert: ring, ring silently, hold or drop. Fixed rules, no model: emergencies and urgent kinds always ring; quiet hours (23:00–06:30 by default) hold important alerts for a summary; by default only urgent things ring, but a few important kinds ring in waking hours (laptop offline, a system down, a red Vitals line, build book notices). Emergency words are known in English, Hindi, Malayalam and Odia. From R11 (I0): 13 helper kinds (C60); a disaster warning near you rings at night; bill, birthday, chore, upkeep, weather and breach reminders ring by day and are held at night; nudges ring by day and are dropped at night (never held), at most 8 an hour in any case. |
| Layer | L8 Response & Output |
| Skill | Communication |
| Where in the code | `src/jarvis/notify/`, `src/jarvis/api/notify.py`, `console-alerts.js` |
| Depends on | C45 Alerts port, C04 Telegram, C47 Web Push, C51 Keyring (VIP list) |
| Data it keeps | `notify/{uid}` (your alert settings and VIP list, the list encrypted with the `notify` key), `notify_held/{uid}` (held alerts: kinds and times only, at most 50), `notify_rate/{uid}_{hour}` (storm counters, 3 days). |
| Outside services | Telegram, Web Push |
| Cost (₹ a month) | ₹0 |
| When it fails | Each channel fails on its own: a failing push never blocks Telegram. Storm control sends one summary instead of many alerts. |
| Since | R3 (v3.0.0); daytime ring R5.1 (v5.1.0) |

#### C47 · Web Push

| Field | Value |
|---|---|
| Name | Browser notifications (Web Push) |
| What it does | Standard browser notifications to up to 5 of your browsers, encrypted end to end to each browser. The message is the fixed alert text and a link, never a picture. |
| Layer | L8 Response & Output |
| Skill | Communication |
| Where in the code | `src/jarvis/webpush/`, `console-sw.js` (the service worker: push and click only, no page caching) |
| Depends on | C46 Alert policy, C51 Keyring (VAPID key and subscriptions) |
| Data it keeps | `webpush/{uid}`: your browser subscriptions, encrypted with the `webpush` key. |
| Outside services | Web Push (the browsers' own push services) |
| Cost (₹ a month) | ₹0 |
| When it fails | A browser that has gone away (404 or 410) is removed; other channels are not affected. |
| Since | R3 (v3.0.0) |

#### C48 · Activity log

| Field | Value |
|---|---|
| Name | Activity ("What JARVIS did today") |
| What it does | A plain-words list of what JARVIS did today, with Undo where Recently deleted can really restore the item. |
| Layer | L8 Response & Output |
| Skill | Task & Productivity |
| Where in the code | `src/jarvis/activity/`, `src/jarvis/api/activity.py`, `console-activity.js` |
| Depends on | C28 Tool gateway (an observer writes the rows), C12 Recently deleted |
| Data it keeps | `activity/{uid}/d{date}/{id}` and `activity_days/{uid}/days`, kept 7 days. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | If a row can't be written, the tool call itself still completes (the audit chain stays the record). |
| Since | R1 (v1.0.0) |

### Cross-cutting

#### C49 · Configuration

| Field | Value |
|---|---|
| Name | Configuration |
| What it does | Every setting in one place, read from environment variables (`JARVIS_…`). Secrets are typed so they are never printed or logged. Start-up refuses unsafe production settings. |
| Layer | X Cross-cutting |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/config.py` |
| Depends on | None |
| Data it keeps | None (settings come from the Cloud Run service; secrets from Secret Manager). |
| Outside services | Secret Manager (supplies the secrets as environment variables at deploy) |
| Cost (₹ a month) | About ₹0–30 (estimate). Secret Manager's free tier is 6 active secret versions per billing account (R2 plan). JARVIS keeps 4 secrets always and up to 7 more for the features you switch on; each version beyond 6 costs about ₹5.7 a month (US$0.06). A re-run that saves a new value adds a version, and old versions count until destroyed, even when disabled. |
| When it fails | A malformed or weak token key is a start-up error; a missing optional key just leaves its feature off. |
| Since | Phase 0 |

#### C50 · Logging

| Field | Value |
|---|---|
| Name | Structured logging |
| What it does | One JSON line per event with a per-request trace id. Secrets, tokens and message text are not logged. |
| Layer | X Cross-cutting |
| Skill | Platform (serves every skill) |
| Where in the code | `src/jarvis/logging.py` |
| Depends on | None |
| Data it keeps | Logs only, in Google Cloud Logging (Cloud Run's default retention; *unverified* how long). |
| Outside services | Cloud Run (its log collection) |
| Cost (₹ a month) | ₹0 (*unverified*: inside Cloud Logging's free allowance at this volume) |
| When it fails | Logging never raises into a request. |
| Since | Phase 0 |

#### C51 · Keyring

| Field | Value |
|---|---|
| Name | Keyring (one key per purpose) |
| What it does | Derives a separate key for each kind of data from the one token key in Secret Manager, so a key for notes can never open the vault. Purposes: `vault`, `vault_index`, `notes`, `belongings`, `tickets`, `home`, `home_feed`, `faces`, `webpush`, `notify`, `connectors`, `book_index`, `book_session`, from R11 `bills`, `spend`, `wellbeing`, `alerts_place` and `kitchen` (C60), from R7 `watch`, `sos` and `vision`, from R14 `backup_probe` (C66), from R13 `wardrobe` and `wardrobe_photos` (C69, PLANNED), from R13.1 `tryon` and `tryon_photos` (C72, C73), from R18 `calls` (each number of a call card or record sealed, its HMAC reference, the call desk's seed: C74, C77), from R8 `coach` (the coaches' kept results, guests and routines: C89; R8's camera setup and health use `vision`, C85), from R10 `care` (the people in Care and their yes, their readings and their skin results, never under `coach`: C104), and one raw secret `webpush_vapid`. |
| Layer | X Cross-cutting |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/keyring.py`, `src/jarvis/integrations/vault.py` (the AES-256-GCM cipher) |
| Depends on | C49 Configuration (`JARVIS_TOKEN_KEY`) |
| Data it keeps | No data; every derived key lives only in memory. |
| Outside services | Secret Manager (`jarvis-token-key`) |
| Cost (₹ a month) | ₹0 |
| When it fails | Fails closed: an unknown purpose, a wrong key or a tampered blob is an error. Without the token key the encrypted features stay off. Rotating the key unlinks Google (deploy script note); a tool to re-wrap sealed data under a new key is not built (envelopes carry the key id `tk1` for it). After a key change his outfit plans (R13, C71) can't be opened: the tools and Helpers say "Your outfit plans can't be opened (JARVIS's key changed): delete them in Privacy to start again.", the routes answer 503 in those words, and the outfit clock counts `plans_failed_Unreadable` while its weather step goes on; nothing is overwritten until he deletes them with the Outfit plans row of Privacy (that row deletes plans only, never his pieces or laundry), then Settings asks him to pick his calendar again. |
| Since | R2 (v2.0.0) |

#### C52 · Permissions and passkeys

| Field | Value |
|---|---|
| Name | Permissions and passkeys |
| What it does | Per group of tools you choose Allow, Ask first or Never (an irreversible group can never be Allow); R11.1 added "Calendar plans" (`series_*`) and "Pictures" (`picture_*`), and a calendar batch, its undo and a re-plan always ask whatever their row says. Your first passkey (WebAuthn) is registered from a browser signed in with Google in the last 5 minutes; every later change (adding a second, removing one, switching the rule off) needs a passkey. With "require passkey for irreversible actions" on, every irreversible card needs one. R10: the purpose `care_open` opens one person's skin tracking (or his own), bound to whose skin it is, a fresh passkey each time (C108); removing a person from Care asks for `privacy_delete` on `care:<id>` (C104). |
| Layer | X Cross-cutting |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/permissions/`, `src/jarvis/api/permissions.py`, `src/jarvis/api/rows.py`, `src/jarvis/api/settings_audit.py`, `console-permissions.js` |
| Depends on | C28 Tool gateway, C18 Approval cards |
| Data it keeps | `permissions/{uid}` (your choices), `passkeys/{uid}` (public keys only), `webauthn_challenges/{id}` (single-use, 2 minutes). |
| Outside services | None (passkeys run in your browser and device) |
| Cost (₹ a month) | ₹0 |
| When it fails | If the stored passkeys can't be read, the passkey rule counts as in force (fail closed). A passkey reset request is announced in your own inbox. |
| Since | Slice 10 (v0.10.0) |

#### C53 · Privacy dashboard

| Field | Value |
|---|---|
| Name | Privacy dashboard |
| What it does | One panel listing everything JARVIS keeps: what, how many, how long, where and whether JARVIS encrypts it, with Export and Delete per category. Content that can't be brought back needs a passkey (or the word DELETE and a fresh sign-in). R8: a "Health and fitness" section with three rows (your coach results, people you enrolled, guests: C89) and the Camera setup and health row (C85). R10: three Care rows join that section, People in Care and their yes, Care readings and checks, and Skin tracking (the count only), each exported and deleted behind the passkey (C104). |
| Layer | X Cross-cutting |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/privacy/`, `src/jarvis/api/privacy.py`, `console-privacy.js`, and each feature's `privacy.py` |
| Depends on | C52 Passkeys, C28 Audit, every store |
| Data it keeps | None of its own; it reads each feature's store through its public methods. |
| Outside services | None |
| Cost (₹ a month) | ₹0 |
| When it fails | A failing category keeps its row and says so; data that changed since you looked is refused (409) and burns no proof. A delete another device finishes later (the laptop's face groups, R11.1) says so: "Face groups: Pending: it finishes when your home laptop is back on." |
| Since | R2 (v2.0.0) |

#### C54 · Costs in ₹ and the monthly limit

| Field | Value |
|---|---|
| Name | Costs in rupees and your monthly limit |
| What it does | Meters every paid model and speech call in rupees (dollars converted at the daily rate), shows "this conversation" and "this month", and enforces the monthly limit you set (none until you set one, from ₹1 to ₹1,00,000): at the limit no paid call is made. |
| Layer | X Cross-cutting |
| Skill | Finance & Analytics |
| Where in the code | `src/jarvis/billing/`, `src/jarvis/llm/pricing.py`, `src/jarvis/api/usage.py`, `console-usage.js` |
| Depends on | C16 Brain router, C05 Voice service, C41 Document store |
| Data it keeps | `usage/{uid}_{month}` (the month's ₹ and call counts), `allowance/{month}` (the deployment's free speech allowance used), `budget/{uid}` (your limit), `fx/usd_inr` (the day's rate). |
| Outside services | Frankfurter (daily dollar-to-rupee rate, no key) |
| Cost (₹ a month) | ₹0 |
| When it fails | If the rate can't be fetched, the stored rate (₹95.24, 1 Nov 2026) is used. A corrupt month total never reads as ₹0 spent. |
| Since | Slice 7b (v0.7.1) |

#### C55 · Vitals

| Field | Value |
|---|---|
| Name | Vitals board |
| What it does | One board for everything with a limit or a renewal: JARVIS's own keys and connections, free allowances, quotas and bills you add yourself. Amber at 80 % of a limit or 30 days before a renewal; one alert when a line is crossed. A key's value is never stored, only its label and dates. At the panel's foot a read-only line, "About JARVIS · v6.1.0 · built 11 Nov 2026", says which version is running and the day its image was built (the build time, never the time you look). R8: one line per registered camera (seen when, how fast; amber when a switched-on camera hasn't been seen for 24 hours, C85) and a screen-time line (C86). |
| Layer | X Cross-cutting |
| Skill | Finance & Analytics |
| Where in the code | `src/jarvis/vitals/`, `src/jarvis/about.py` (the version and build date for the "About JARVIS" line; the version itself lives once, in `src/jarvis/__init__.py`), `console-vitals.js` |
| Depends on | C54 Costs, C44 Allowance ledger, C20 Web search, C46 Alert policy, C11 Ticks |
| Data it keeps | `vitals_providers/{name}` (each record you track: label, dates, limits; never a key's value), `vitals_status/{name}` (the last status, for one alert per crossing), `vitals_index/{owner hash}` (the names of your records). |
| Outside services | None of its own (it reads the meters other cards keep) |
| Cost (₹ a month) | ₹0 (no model call) |
| When it fails | Records that can't be read never hide the rest of the board ("unavailable"). Since R11.1 the home row names the failing part while the laptop reports it ("the camera watcher (Frigate) is not answering", "the camera's messenger (MQTT) is not connected") with two fix steps, and the GitHub row shows "Checking…" while its limits are read for the first time (45 s at most, then "press Refresh"). Until its Firestore index is built (made by the deploy script) your own list shows "unavailable". A build date that can't be read shows "build date unknown" (a copy run on a developer's machine has none); a missing version hides the About line; neither ever stops the board loading. |
| Since | R4 (v4.0.0); tracks itself R5.1 (v5.1.0); the About JARVIS line R6.1 (v6.1.0) |

#### C56 · Systems check

| Field | Value |
|---|---|
| Name | Systems check and spoken briefing |
| What it does | "Jarvis, run a systems check": one probe per integration, rolled up and spoken from fixed templates, so it works with the brain off. Runs on its own every 15 minutes at most for a linked home; only a status that holds for two checks alerts you. |
| Layer | X Cross-cutting |
| Skill | Security Advisor |
| Where in the code | `src/jarvis/health/`, `src/jarvis/api/selfcheck_wiring.py`, `console-systems.js`, `console-systems-modal.js`, `console-systems-voice.js` |
| Depends on | Every card it probes; C46 Alert policy; C11 Ticks and watchdog |
| Data it keeps | `health_last/{uid}`: the last overall status and the last result per integration. |
| Outside services | Redis (a ping, when configured), and each probed service |
| Cost (₹ a month) | ₹0 (the brain probe never calls a model) |
| When it fails | A store that is down never fails the check (state is kept in memory). The pop-up offers "set a reminder" for a concern. |
| Since | R4 (v4.0.0); spoken briefing R5.1 (v5.1.0) |

#### C57 · Build book

| Field | Value |
|---|---|
| Name | The build book |
| What it does | At every release JARVIS documents itself (a deterministic generator, no model), seals the book and that release's source code in the vault family, and presents it behind your passkey and a fresh Google sign-in. A guest show locks your other consoles until your passkey lifts the lock; a talk-through answers questions from the book only. R6.3 (v6.3.0, live): a **short tour** of about 13–14 minutes (the Workshop's fixed script, approved by the owner, every number filled from the code; a guest's has no costs and no ₹), a **fact pack** computed at CI (`facts.json` beside the book), and a **full book** with a page for every part, module, screen and outside service. R6.3.1 (built, live): the Workshop writes the full book's pages and flowcharts while it builds JARVIS (`src/jarvis/buildbook/book/`, the writers' guide `AUTHORING.md`); the generator checks each page against the release's facts and compiles them into the release (`pages.json.gz`, `flows.json` beside `book.json`), the sealer seals them with the release, and the reader shows a kept release's pages. JARVIS calls no AI for the Book and the owner approves nothing: the runtime writer, its Writer trial, pick, caps and the full write are gone. R6.4 (v6.4.0, built, live): the full book is told in 26 narrated chapters (8 story chapters and 18 modules, each module with its parts, screens and outside services), each from a spoken script the Workshop writes at build time (`src/jarvis/buildbook/book/narration/`, the writers' guide `AUTHORING-NARRATION.md`), checked by `pages`, compiled with the pages and sealed inside the release's `pages.json.gz`; the full book gets its own page (`src/jarvis/api/static/book-read.html`), with search over the release's pages (no AI). |
| Layer | X Cross-cutting |
| Skill | Learning |
| Where in the code | `src/jarvis/buildbook/` (generator in `gen/`), `src/jarvis/api/book.py` and the other `api/book_*.py` routes, `src/jarvis/api/r6_wiring.py`, `src/jarvis/api/static/book.html`, `console-book.js`, `console-book-reader.js`, `console-book-show.js`, `console-book-talk.js`, `console-book-voice.js`, `console-book-2d.js`, `console-book-3d.js`, `console-book-scenes.js`, `console-book-scenes-data.js`, `console-book-scenes-flow.js`; R6.3: `src/jarvis/buildbook/writer/` (the full book's pages: `model.py`, `http.py`, `ports.py`, `packs.py`, `checks.py` (the six checks), `fill.py`, `pages.py`, `carry.py` (the hashing), `serve.py` (a kept release's sealed pages, R6.3.1), `texts.py`, `privacy.py` (the old writer trial's Privacy row, R6.3.1)), `src/jarvis/buildbook/facts_model.py`, `tour_model.py`, `tour_serve.py`, `src/jarvis/buildbook/gen/facts.py` (with `facts_code.py`, `facts_routes.py`, `facts_guide.py`, `facts_values.py`), `pages_index.py`, `loc.py`, `inventory.py`, `tour.py`, `tour.json`, `modules.py`, `refs.py`, `services.py`, `src/jarvis/api/book_pages.py`, `src/jarvis/api/static/console-book-script.js`, `console-book-tour.js`; R6.3.1: `src/jarvis/buildbook/book/` (the authored pages and flowcharts: `authored.py`, `files.py`, `flow.py`, `explain.py`), `src/jarvis/buildbook/gen/compile_pages.py` (the compile), `pages_cli.py` and `facts_cache.py` (the Workshop's `pages` tools), `src/jarvis/api/static/console-book-flow.js` (the Full book's flowcharts), `console-book-flow-layout.js` (their geometry); R6.4: `src/jarvis/buildbook/book/` (the chapters `chapters.py`, the narration format `narration.py` and its checks `narration_check.py`), `src/jarvis/buildbook/gen/compile_narration.py` (the compile) and `narration_cli.py` (the writers' `pages --narration-*` tools), `src/jarvis/buildbook/writer/chapters.py` (a release's chapters) and `search.py` (the search), `src/jarvis/api/book_read.py` (the full book's page), `src/jarvis/api/static/book-read.html`, `book-read.css` (the Book-only look), `book-read-reader.css` (the reader's own parts), `console-book-read.js` (the page's hand-off: the book token, Close and Short tour), `console-book-read-app.js` (the reader: contents, the page, keys, the phone's sheet and Play bar), `console-book-read-data.js` (the routes' shapes, the place and read dots kept), `console-book-read-page.js` (a page and "On this page"), `console-book-read-rail.js` (the contents and Continue), `console-book-read-search.js` (the search box), `console-book-chapter.js` (the chapter player), `console-book-chapter-view.js` (its stage, captions and controls), `console-book-fx.js` (its effects engine), `console-book-fx-plan.js` (what each line shows and which effect runs), `console-book-fx-chart.js` (the flowchart's lit boxes, connectors and camera), `console-book-fx-cards.js` (the section cards, the storyboard and the count-up) |
| Depends on | C42 Vault family, C51 Keyring, C52 Passkeys, C16 Brain router (the talk-through only), C46 Alert policy |
| Data it keeps | `book/{uid}` (the sealed index, `book_index` key) with `book_chunks` under it, `book_lease/{uid}` (the sealer's lease), `book_lock/{uid}` (the guest lock), `book_sessions/{id}` (sessions: 45 minutes at most, 10 idle), `book_settings/{uid}`, `book_tickets/{uid}` (single-use code downloads), `book_notices/{id}` and `book_closed/{uid}` (content-free notices). At most 60 MB. R6.3: `facts.json` in the image; R6.3.1: each release's `pages.json.gz` and `flows.json` in the image, sealed with its book and code (the same 60 MB); R6.4: the chapters and their narration inside `pages.json.gz`. The old writer trial's records (R6.3, no longer written; kept until the owner deletes them in Privacy, "Book writer (old trial)"): `book_writer/{uid}` (his pick, caps, YES records and run), `book_write_lease/{uid}`, `book_write_spend/{uid}_{month}` (the writer's ₹ ledger), `book_drafts/{uid}_{rid}_{page}` and `book_trial/{uid}_{nn}` (sealed text), `book_pages/{uid}` (the AI pages' own sealed index, chunks under it). |
| Outside services | Anthropic (the talk-through, at most 20 questions a session); Google Cloud Text-to-Speech and Speech-to-Text only when the owner chose the Cloud voice or listening. R6.3.1: none for the full book (the Workshop writes it during development) |
| Cost (₹ a month) | ₹0 for the book, sealing, show and tour (the browser's voice); a question costs a normal reply (about ₹1.5, R6 plan). R6.3.1: ₹0 for the full book (written during development; JARVIS makes no AI call for it) |
| When it fails | A book that can't be built never blocks a deploy (best effort, with a notice); the CI check catches most failures first. No-AI mode or the limit: a fixed line, no call. R6.3.1: a page that is missing or fails a check is shown as the generator's plain text ("Not written yet"), never breaking a build or a deploy; CI's `docs-check` refuses a pull request whose pages are missing, out of date or failing; a release sealed before v6.3.2 has no full book (the reader says so). |
| Since | R6 (v6.0.0); R6.3 (v6.3.0) the tour, the fact pack and the full book; R6.3.1 (v6.3.2) the full book written at build time; R6.4 (v6.4.0) the narrated chapters and the Book's own page |

#### C58 · Delivery

| Field | Value |
|---|---|
| Name | Delivery: CI, the image and the deploy |
| What it does | GitHub Actions tests every pull request; merging to main builds the container, rolls it out with no traffic, checks `/health`, then switches traffic. `deploy/cloudrun.sh` sets everything up once from Cloud Shell and is safe to re-run. One version standard: the version number lives in one place, the image stamps its own build day, every plan and this guide open with a version line and end with a change log (checked on every pull request), and every pull request starts from a fill-in template and must be titled like "v6.1.0 · R6.1 The Architecture Guide & versioning · Mark XIII" (two Marks are joined by a dash, "Mark XIII–XIV"). A back-fill script gives the 21 earlier merged pull requests the same titles, labels and a GitHub Release each; by default it only reads and prints what it would change. |
| Layer | X Cross-cutting |
| Skill | Code & DevOps |
| Where in the code | `.github/workflows/ci.yml`, `.github/pull_request_template.md`, `scripts/check_pr_title.py` (the title check), `scripts/check_doc_versions.py` (version line and change log), `scripts/github_backfill.sh` with `docs/github-backfill.tsv` (the back-fill and its 21 rows), `deploy/cloudrun.sh`, `deploy/run-real-evals.sh`, `Dockerfile`, `requirements.lock`, `Makefile`, `render.yaml` (the old Render blueprint) |
| Depends on | C59 Evals, C57 Build book (`--check` in CI) |
| Data it keeps | Container images in Artifact Registry (10 newest kept; older than 30 days deleted). |
| Outside services | GitHub Actions, Cloud Build, Artifact Registry, Cloud Run, Secret Manager, Cloud Scheduler, Firestore |
| Cost (₹ a month) | ₹0 inside the free tiers (GitHub Actions 2,000 minutes a month and Artifact Registry 0.5 GB, as the plans list them) |
| When it fails | A new version that isn't healthy never gets traffic: the current JARVIS keeps running. A re-run of an old job never rolls main back. A wrongly titled pull request fails its title check until it is renamed; that check, the diagram checks and the document checks (version lines, this guide's coverage) never hold up a deploy. The back-fill has only been practised (reads only): it makes its changes with `--apply`, run where GitHub allows writes. Every write GitHub refuses (a label, a title, a pull request's labels, a Release) is reported with what to do by hand on the GitHub website and never tried again; the run goes on to the last pull request and then ends with an error. |
| Since | Slice 2 (hosting); Slice 5 (v0.5.0) Firestore; Slice 5c (v0.5.2) deploy on merge; versioning R6.1 (v6.1.0) |

#### C59 · Evals and the visual gate

| Field | Value |
|---|---|
| Name | Evals and the visual gate |
| What it does | Eval suites with fixed cases for every skill (correctness, injection, privacy, budget), each with a negative control that must fail; a real-model gate on main when a key is set; and the browser visual gate that checks every console panel at desktop and phone size, Night and Day. R10: six suites in `evals/r10/` (the thermometer, the fall survey, the sleep-study set-up, the bed incline, the nebuliser with its gate, and skin) run in the mock run marked "(gated)", each on made-up held-out data with broken-on-purpose controls; the faces eval no longer looks for names inside the sealed blob's letters (it opens the blob and checks they are sealed there), so a short name can't match by chance. |
| Layer | X Cross-cutting |
| Skill | Code & DevOps |
| Where in the code | `evals/` (`run_all_mock.py`, `run_real.py`, `phase0/`, one folder per suite), `tests/browser/test_ui_audit.py`, `scripts/ui_snapshots.py`, `scripts/arch_coverage.py` (this guide's coverage check) |
| Depends on | C58 Delivery |
| Data it keeps | Reports in the CI run only (`evals/phase0/report.json` as a build artefact). |
| Outside services | Anthropic (the real-model gate and `deploy/run-real-evals.sh`, only with a key) |
| Cost (₹ a month) | ₹0 for mock evals; a real run shows its ₹ estimate first and needs you to type YES |
| When it fails | No key: the real gate is skipped with a notice, never failed. A failing pull-request check (the tests, the emulator, the browser and visual gate) blocks the merge. The real-model gate runs on main after the merge and only reports: it does not stop a deploy. |
| Since | Phase 0; visual gate R5.1 (v5.1.0) |

#### C67 · Self-health watch (R14)

| Field | Value |
|---|---|
| Name | Self-health watch (R14) |
| What it does | Built in R14 (Part B; joined at I1; live). JARVIS watches itself on the clocks it already has and says so in fixed words. Two jobs: `selfwatch_clock` (every 5 minutes, first on both 5-minute paths, 10 s) and `selfwatch_daily` (the morning tick, 25 s); each watches the other's streak, never its own. Rules: `job_failing` when a job or sweep fails or times out 3 times in a row (a skip for time never counts; one message an hour at most, naming every job in a streak); `clock_stopped` when the 5-minute clock is unseen for 20 minutes (said by the tick) or no tick ran by 05:00 (said by the 5-minute clock), once per outage, and a clock that never starts after a deploy is said once, never in its first hour; `brief_missed` an hour after his brief time; `errors_piling` past 30 ERROR log records in an hour (counted by logger name only; held for 6 hours after a told job alert, so an outage rings once); `spend_spike` when a day's AI spend is over 3 times the 14-day average and at least ₹50, after 7 days of history; `deploy_changed` once per new revision (Cloud Run's `K_REVISION`) or version, the first run silent; `selfwatch_ok` (feed only) when the streaks or the outage end. They are important daytime rings, held at night, with their own cap (one per kind and subject per 30 minutes, at most 3 an hour). The once-only claim is written before the send; an alert counts as told when a channel took it, it was held for the morning, or he chose where it goes; one that reached nobody gives its claim back and is tried again every 30 minutes, 6 times. Each job's outcome (ok, failed, timed out, skipped) reaches it from the tick, the watchdog and the Home-off route (`ticks` observer). The errors handler sits once on the root logger (taken off when the app shuts down) and skips its own package and the send path while an alert is being sent. The Vitals item `clocks` (quiet) says "Clocks stopped since …" if both stop, since then nothing can speak up. A held `home_offline_idle` is dropped when the laptop is back before the morning summary (never the armed `home_offline`). | |
| Layer | X Cross-cutting (observability; L8 for the alerts) |
| Skill | Code & DevOps |
| Where in the code | `src/jarvis/selfwatch/` (`part.py` the join; `ledger.py` streaks and once-only claims, `texts.py` the fixed words and the teller, `errors.py` the errors handler, `clocks.py`, `brief_check.py`, `spend.py`, `deploys.py`, `jobs.py` the two jobs, `status.py` the route's view and the privacy row, `vitals.py`; I0's `ports.py`), `src/jarvis/hardening/` (the four parts' contract), `src/jarvis/ticks.py` (the outcomes to the observer), `src/jarvis/api/tick_wiring.py` (the tick jobs, the one 5-minute clock), `src/jarvis/api/r14_wiring.py` (the parts' join, the observer, the errors handler once), `src/jarvis/api/selfwatch.py` (`GET /v1/selfwatch`, 30 a minute per owner: clocks, streaks, today's errors, alerts waiting or given up, the revision), `src/jarvis/api/r14_status.py` (`GET /v1/r14`), `src/jarvis/notify/storm.py` (`SELF_KINDS`), `src/jarvis/notify/store.py` (`held_drop`), `src/jarvis/home/heartbeat.py` (the laptop-back drop); eval `evals/r14/selfwatch.py` | |
| Depends on | C11 Scheduler ticks and watchdog; C46 Alert policy; C54 Costs in ₹ and the monthly limit; C55 Vitals; C56 Systems check; C66 (the backups' facts) |
| Data it keeps | `selfwatch/jobs` (streaks), `selfwatch/clocks` (both clocks' stamps, the outages, when either was first seen), `selfwatch/deploy` (revision and version, the last 10 revisions), `selfwatch/spend` (each owner's daily month totals, 16 days), `selfwatch_errors/{yyyymmdd}` (counts by hour and logger name, at most 50 names; 14 days), `selfwatch_told/{uid}_{key}` (once-only claims, the cause hashed; 30 days; a Privacy row, no export or delete). Names and counts only, never a log message. | |
| Outside services | None |
| Cost (₹ a month) | ₹0 (about 310 reads and 300 writes a day, inside the free quota) |
| When it fails | A handler that fails never logs itself and counts what it couldn't record; a step that fails or runs out of time is counted and the others still run, the streaks are written in a reserved slice; the claim is written before the send and a failed send is no job failure, so it never alarms about itself; with the store down, claims and stamps live in memory (an outage is still said once); nothing about backups before the set-up. | |
| Since | R14 (v14.0.0): I0 the observer, the shared clock, the soft cap and the nine alert kinds; Part B built it; I1 joined it (the handler comes off at shutdown) |

## 4. Diagrams

Fourteen diagrams, drawn as Markdy text files under `docs/architecture/diagrams/` and exported to
SVG and PNG beside them. Each one passes `lint --strict` and `verify --quality showcase` in CI. The
numbers and names are fixed by the R6.1 plan. Each figure shows the PNG that was checked by eye;
select it to open the SVG (which uses your system's fonts, so text may sit slightly differently).

### Figure 1 — JARVIS and everything around it

[![Figure 1. JARVIS and everything around it](diagrams/01-context.png)](diagrams/01-context.svg)

*Figure 1. Context: the people, devices and outside services around JARVIS.* The owner reaches
JARVIS from the console, by voice or on Telegram; JARVIS runs in the owner's Google Cloud project
and talks to Google, Anthropic, Tavily, Telegram and the laptop at home.

Walk-through: everything outside the cloud project is either the owner's own device, an outside
service listed in section 5.2, or the laptop. Nothing else can reach JARVIS: the console needs a
Google sign-in for an owner account, Telegram needs the paired owner, Cloud Scheduler and the
bridge sign their calls.

### Figure 2 — The eight layers, as built

[![Figure 2. The eight layers, as built](diagrams/02-layers.png)](diagrams/02-layers.svg)

*Figure 2. The eight layers and the cards in each.* The same map as the table in section 2,
with the cross-cutting parts drawn as a band across all layers.

### Figure 3 — Where JARVIS runs

[![Figure 3. Where JARVIS runs](diagrams/03-deployment.png)](diagrams/03-deployment.svg)

*Figure 3. Deployment: what runs where.* One Cloud Run container (at most one copy, scaled to
zero) in asia-south1 with Firestore, Secret Manager and Cloud Scheduler in the same project; the
home bridge and the optional laptop brain on the owner's laptop behind Tailscale Funnel.

Walk-through: GitHub Actions builds the image, pushes it to Artifact Registry and rolls it out
(C58). The container runs as its own service account `jarvis-run`, which may read only JARVIS's
secrets and use Firestore. The laptop is reached only through its `*.ts.net` address on port 8443
(bridge) and the Caddy key gate (laptop brain).

### Figure 4 — One conversation turn

[![Figure 4. One conversation turn](diagrams/04-chat-turn.png)](diagrams/04-chat-turn.svg)

*Figure 4. One chat turn, from your message to the reply.* The input guard checks the message,
the brain loads the conversation and recalls memory, the monthly limit is checked, the router
picks the brain, every tool call passes the gateway and the audit, the cost is recorded in ₹,
and learning is queued after the reply.

Walk-through (the same ten steps the build book checks against the code): `api.routes:chat` →
`core.guardrails:guard_input` → `core.brain:Brain.chat` → `recall.service:MemoryService.recall` →
`billing.service:Billing.ensure_allowed` → `llm.router:ModelRouter.complete` →
`tools.gateway:Gateway.execute` → `tools.audit:AuditLog.append` → `billing.service:Billing.record`
→ `recall.service:MemoryService.after_turn`.

### Figure 5 — Confirm before commit: cards and passkeys

[![Figure 5. Confirm before commit: cards and passkeys](diagrams/05-approvals-passkeys.png)](diagrams/05-approvals-passkeys.svg)

*Figure 5. Approvals and passkeys: how a risky action waits for you.* A risky tool call becomes a
card written by code; it waits in the approval store; you approve it in the console (reversible
cards also on Telegram); an irreversible one needs your passkey when passkeys are in force; the
gateway checks the card is unchanged, audits the intent, then runs it.

### Figure 6 — A spoken turn

[![Figure 6. A spoken turn](diagrams/06-voice-loop.png)](diagrams/06-voice-loop.svg)

*Figure 6. The voice loop: wake word, listening, thinking, speaking, barge-in.* "Hey Jarvis" is
detected in the browser; speech goes to Google Speech-to-Text (or the browser's own); the reply
is made speakable and spoken by Google Text-to-Speech (or the browser's voice); talking over
JARVIS interrupts it; mic off stops all capture.

Walk-through: a spoken turn is treated as possibly someone else in the room, so every write it
asks for becomes a card that you approve on screen (C28).

### Figure 7 — How JARVIS remembers you

[![Figure 7. How JARVIS remembers you](diagrams/07-memory.png)](diagrams/07-memory.svg)

*Figure 7. Memory: short-term conversation, long-term facts, notes and things.* The conversation
window goes with every message; up to 12 matching facts from "About you" are added for a private
brain; notes and things are searched by code on request; learning runs in the background after
the reply, only when you switched it on.

### Figure 8 — The document vault and the DigiLocker import

[![Figure 8. The document vault and the DigiLocker import](diagrams/08-vault-digilocker.png)](diagrams/08-vault-digilocker.svg)

*Figure 8. The vault and the DigiLocker import folder.* A file arrives from the Vault panel or the
Drive import folder, is checked and sealed with its own key, gets proposed fields you confirm,
and is opened only after an unlock; expiry reminders ride the morning tick.

### Figure 9 — The morning tick, the watchdog and alerts

[![Figure 9. The morning tick, the watchdog and alerts](diagrams/09-brief-ticks.png)](diagrams/09-brief-ticks.svg)

*Figure 9. The morning brief and the scheduler ticks.* Cloud Scheduler's morning job calls
JARVIS every 30 minutes from 04:00 to 11:30 IST; JARVIS decides whether your brief is due, makes
it from fixed reads, then runs the tick jobs one after another inside a 150-second budget. The
5-minute watchdog runs all day.

### Figure 10 — The burglar alarm: from the camera to your phone

[![Figure 10. The burglar alarm: from the camera to your phone](diagrams/10-home-alarm.png)](diagrams/10-home-alarm.svg)

*Figure 10. Home: the signed link, the bridge and the burglar alarm.* Frigate sees a person, the
bridge filters it at home and sends a signed event; if the alarm is armed the alert policy rings
you on Telegram and in the browser; disarming needs your passkey or a fresh sign-in and is
audited first.

### Figure 11 — The systems check and the Vitals board

[![Figure 11. The systems check and the Vitals board](diagrams/11-systems-vitals.png)](diagrams/11-systems-vitals.svg)

*Figure 11. The systems check and the Vitals board.* One probe per integration, rolled up and
spoken from fixed templates; Vitals merges meters, allowances and your own records and alerts
once when a line is crossed. No model is called on either path.

### Figure 12 — The build book and the guest show

[![Figure 12. The build book and the guest show](diagrams/12-build-book-guest.png)](diagrams/12-build-book-guest.svg)

*Figure 12. The build book and the guest show.* The generator writes the book at each release,
the sealer puts it in the vault, you open it with your passkey and a fresh Google sign-in, and a
guest show locks your other consoles until your passkey lifts the lock.

### Figure 13 — How a change reaches the live JARVIS

[![Figure 13. How a change reaches the live JARVIS](diagrams/13-release-flow.png)](diagrams/13-release-flow.svg)

*Figure 13. How a change reaches the live JARVIS.* A branch for one part of a release, a pull
request, the checks (the tests on Python 3.11 and 3.12, the Firestore emulator, the browser, the
document checks with this guide's coverage; on pull requests also the title check and the diagram
checks), merge to main. On main the real-model eval gate (skipped without a key) runs beside the
deploy job and does not hold it back; the deploy job waits only for the tests, the emulator and
the browser, never for the document, title or diagram checks. It makes a new version with no
traffic, checks its health for up to 2 minutes, and only then sends all traffic to it. If it isn't
healthy, your current JARVIS keeps running.

### Figure 14 — Where your data lives

[![Figure 14. Where your data lives](diagrams/14-privacy-map.png)](diagrams/14-privacy-map.svg)

*Figure 14. Where your data lives, and who can read it.* Firestore in Mumbai (with the
collections JARVIS encrypts with its own keys marked), Secret Manager, the laptop (pictures and
face library), the browser, and the outside services that see a part of your data.

## 5. Technology

### 5.1 Technology table

Versions are the ones locked in `requirements.lock` and vendored in `src/jarvis/api/static/` at
R6.1. "Cost per month" is what JARVIS pays at the owner's use; every paid figure is an estimate.

| Area | Technology | What it does (plain words) | Why we chose it | Alternatives we could use | Why not those (today) | Cost per month (₹) | Since |
|---|---|---|---|---|---|---|---|
| Language | Python 3.11+ (the image runs 3.12) | The language all of JARVIS's server code is written in | Typed, well known, strong libraries for web, AI and security | TypeScript (Node), Go | The team's tests, evals and tools are Python; a second language would double the work | ₹0 | Phase 0 |
| Web framework | FastAPI 0.162 with Uvicorn 0.54 | Answers every request from the console, Telegram, the scheduler and the bridge | Fast, typed requests and answers, simple dependency checks for sign-in | Flask, Django, Starlette alone | Flask lacks typed request checks; Django brings an ORM and admin we don't use | ₹0 | Phase 0 |
| Data shapes and settings | Pydantic 2.14 and pydantic-settings 2.16 | Checks every request, stored record and setting; keeps secrets from being printed | Strict validation at every boundary; settings from environment variables | attrs, marshmallow | Less integrated with FastAPI | ₹0 | Phase 0 |
| Hosting | Google Cloud Run (asia-south1), one container, at most one copy, scale to zero | Runs JARVIS on the internet without a server to look after | Free for one owner (2 million requests a month), in Mumbai, next to Firestore | Render, a small VM, Kubernetes | Render was used first; a VM needs patching; Kubernetes costs money and time for one owner | ₹0 | By Slice 4 (*unverified*: the slice 4 plan already reads Cloud Run's logs) |
| Database | Firestore (Native mode) through the `Docs` port | Keeps conversations, approvals, the audit chain and every feature's data | Free at this size (1 GiB), no new account or key, data stays in the owner's project | Postgres (Neon, Cloud SQL), SQLite on a disk | Cloud SQL has no free tier; Neon is a new vendor and a new secret; Cloud Run has no lasting disk | ₹0 | Slice 5 (v0.5.0) |
| Local session cache | Redis 7 (docker-compose only) | Keeps conversations when JARVIS runs on a developer's machine | Simple and fast for local runs | Memcached, in-memory only | Memcached keeps no data across restarts; in-memory loses it on every restart | ₹0 | Phase 0 |
| Secrets | Google Secret Manager | Keeps the API keys, the session secret and the token key | Readable only by JARVIS's own service account, per secret | Environment files, HashiCorp Vault | Files leak; Vault is a server to run | ₹0–35 (section 5.2) | With Cloud Run, by Slice 4 (*unverified*) |
| Clock | Google Cloud Scheduler (2 jobs) | Wakes JARVIS for the morning brief and every 5 minutes for the watchdog | 3 jobs free; signs each call with a Google token | Cron on a VM, GitHub Actions schedule | No VM to run cron on; Actions schedules are not reliable to the minute | ₹0 | Slice 7 (v0.7.0) |
| Build and deploy | GitHub Actions with Workload Identity Federation | Tests every change and deploys main with no stored key | No key exists anywhere; only main of this repository may deploy | Cloud Build triggers, manual deploys | Manual deploys are error-prone; triggers would need a second CI | ₹0 | Slice 5c (v0.5.2) |
| Container | Docker image from `python:3.12-slim`, hash-locked `requirements.lock` | Packs JARVIS and exactly its locked libraries | A tampered package can't get in: every file's hash is checked | Buildpacks, unlocked `pip install` | Less control over what is installed | ₹0 | Slice 2 |
| Paid brain | Anthropic Claude (Haiku, Sonnet, Opus 5.5) through the `anthropic` SDK 2.3 | Answers, plans and calls tools | The real-model eval gate runs on it; JARVIS treats it as a brain that does not learn from prompts, so it may use tools and personal data | OpenAI, Gemini paid tier | Not run against JARVIS's eval suites yet; the core is model-agnostic, so they can be added | Per use: about ₹100 at 20 replies a day (estimate, section 9) | Phase 0 |
| Free brain | Google Gemini free tier (REST over httpx) | A free brain for chat | ₹0 | Groq or OpenRouter free models (the OpenAI-compatible slot) | Free tiers may learn from prompts, so this brain gets no tools and no personal data | ₹0 | Slice 3 |
| Offline brain | Ollama on the laptop (default qwen2.5:3b), behind Caddy and Tailscale Funnel | Answers when the cloud brain can't be reached | Free, private (your words go only to your machine) | LM Studio, llama.cpp server | Ollama speaks the OpenAI format and is the simplest to set up | ₹0 | R1 (v1.0.0) |
| Outbound calls | httpx 0.28 | Calls every outside REST API (Google, Tavily, Telegram, GitHub) | One client, timeouts everywhere; no vendor SDK outside `jarvis.llm` | Each vendor's SDK | SDKs pull in many packages and hide errors; direct calls keep errors in plain words | ₹0 | Phase 0 |
| Speech | Google Cloud Text-to-Speech and Speech-to-Text v1; the browser's own speech as fallback | JARVIS's voice and listening | Inside the free monthly allowance; no new account | ElevenLabs, Deepgram, Whisper | New vendors and keys; a cloned voice is not allowed; local Whisper is slow on the server's single CPU | ₹0 inside the allowance | Slice 9 (v0.9.0) |
| Wake word | openWakeWord models 0.5.1 run with onnxruntime-web 1.30 in the browser | Hears "Hey Jarvis" on the device | Nothing is sent until the wake word is heard | Porcupine, always-on cloud listening | Porcupine needs a vendor key (*unverified*); cloud listening would send room audio | ₹0 (models are non-commercial use only, section 10) | Slice 9 (v0.9.0) |
| Laptop speech (R5.2) | faster-whisper small and medium (int8, MIT; CTranslate2) in the owner's speech kit, behind Caddy and Tailscale Funnel, Starlette and uvicorn on the laptop | Hears the owner on his own laptop, and keeps the voice session's recordings there, encrypted | Free and private (his audio goes only to his own machine); MIT weights, each file pinned by its hash | Google only (as before R5.2); the plan's Kokoro and Piper voices and AI4Bharat's Indian-language engines | Google only spends the free minutes; Kokoro's phonemiser and Piper are GPL-3.0 and the Indian engines need PyTorch, so kit 1.0.0 leaves them out (the Workshop's decision) | ₹0 | R5.2 (v5.2.0) |
| Speaker check (R5.2) | A speaker-embedding model run with the vendored onnxruntime-web in the browser (the slot: WeSpeaker VoxCeleb CAM++, CC BY 4.0; empty until its file is pinned) | Tells the owner's voice from others for barge-in, on the device | The voice print never leaves the device; CAM++ is about four times faster than ResNet34 for the same licence | A cloud speaker-recognition service, WeSpeaker ResNet34, 3D-Speaker CAM++ | A cloud service would receive his voice; ResNet34 is slower on a phone; 3D-Speaker's checkpoints' licence is not stated | ₹0 | R5.2 (v5.2.0) |
| 3D look | three.js 0.187 (vendored) | The optional scenes in the console and the build book show | Mature WebGL library, served by JARVIS itself | Babylon.js, plain canvas | Larger; plain canvas would mean writing a 3D engine | ₹0 | Slice 5c (v0.5.2) |
| Encryption | `cryptography` 50 (AES-256-GCM, HKDF-SHA256) | Locks the vault, notes, things, home records, faces and tokens with JARVIS's own keys | A vetted library; one key per purpose | Cloud KMS, libsodium | Cloud KMS is a paid call per use; libsodium adds a native dependency | ₹0 | Slice 6 (tokens); R2 (v2.0.0) keyring |
| Passkeys | py_webauthn 3.0.1 | Checks your passkey for irreversible actions | Standard WebAuthn, phishing-resistant | One-time codes by e-mail or SMS | Codes can be phished; SMS costs money | ₹0 | Slice 10 (v0.10.0) |
| Sign-in and cookies | Authlib 1.9 and itsdangerous 2.2 | Google sign-in and the signed session cookie | Standard OpenID Connect | Firebase Auth, Auth0 | Another vendor in the sign-in path | ₹0 | Slice 2 |
| Signed tokens | joserfc 1.7 | Checks Cloud Scheduler's Google token; signs Web Push (VAPID) | Small, standards-only | PyJWT | Already locked through Authlib | ₹0 | Slice 7 (v0.7.0) |
| Document text | pypdf 6.21 and python-docx 1.2 | Takes the text out of PDFs and Word files | Pure Python, safe parser settings, run in a killable child process | Apache Tika, OCR | Tika is a Java server; OCR is not built | ₹0 | Slice 10 (v0.10.0) |
| Web search | Tavily | Search results and page text with sources | 1,000 free credits a month (searches and page reads), no card; JARVIS can fence and audit the page text | Claude's built-in web search, Brave Search | Claude's search costs about ₹6 a search turn on Opus and its page text bypasses the gateway; Brave needs a card (slice 10 plan) | ₹0 (stops at 900 credits) | Slice 10 (v0.10.0) |
| Phone chat and alerts | Telegram Bot API | Chat and alerts on the phone | Free, official API | WhatsApp Business API, SMS | WhatsApp's terms bar general AI assistants; SMS costs money | ₹0 | R1 (v1.0.0) |
| Browser alerts | Web Push (VAPID, RFC 8291 encryption) | Notifications in your browsers | A standard; free; encrypted to each browser | Firebase Cloud Messaging SDK | Another SDK and account for the same result | ₹0 | R3 (v3.0.0) |
| Smart home | Home Assistant version 2026.10 (on the laptop) | Lights, sensors and other devices at home | Works with almost every device; local | SmartThings, Google Home | Cloud-first; less control; more accounts | ₹0 | R3 (v3.0.0) |
| Cameras | Frigate 0.17.2 with Mosquitto 2.0.20 (MQTT) | Sees people and packages, keeps the face library at home | Local detection; pictures stay at home | Cloud camera services | Pictures would leave home; monthly fees | ₹0 | R3 (v3.0.0) |
| Reaching the laptop | Tailscale Funnel | Gives the laptop's bridge, offline brain and speech kit public HTTPS addresses (one port each) | No router changes; TLS ends on the laptop | Cloudflare Tunnel, port forwarding | Quick tunnels end TLS at Cloudflare and change address each start; named tunnels need a domain (about ₹995 a year); port forwarding exposes the home router (R1 and R3 plans) | ₹0 (free personal plan, *unverified* limits) | R1 (v1.0.0) offline brain; R3 (v3.0.0) bridge |
| Maps | Google Places API (New) and Routes API | Place search and routes | Best data for India; one server key | OpenStreetMap services, Mappls | Weaker place data for Indian businesses (*unverified*) | ₹0 (stops at 90 % of the free allowance) | Slice 12 (v0.12.0) |
| Video | YouTube Data API v3 | Video and music search, your playlists | The source itself | Scraping | Against the terms; breaks often | ₹0 | Slice 12 (v0.12.0) |
| Exchange rate | Frankfurter | The daily dollar-to-rupee rate | Free, no key | A paid FX API | No need to pay for one number a day | ₹0 | Slice 7b (v0.7.1) |
| Tests | pytest, pytest-asyncio, Playwright 1.63 with Chromium, the Firestore emulator | Unit, store and browser tests on every change | Standard; the emulator tests the real Firestore behaviour | unittest, Selenium | Less expressive; Selenium is slower | ₹0 | Phase 0; browser Slice 6; emulator Slice 5 |
| Code checks | ruff and mypy (strict) | Style, mistakes and types | Fast; one tool for lint and format | flake8 with black, pyright | More tools to keep in step | ₹0 | Phase 0 |
| Diagrams | Markdy CLI 1.5.7 (dev only, never in the console) | Draws this guide's diagrams from text | Diagrams live as text next to the code and are checked in CI | Mermaid, draw.io | Mermaid can't do the scene types this guide uses; draw.io files are not reviewable as text | ₹0 | R6.1 (v6.1.0) |
| Phone app | A Trusted Web Activity through Google's android-browser-helper 2.7.4 (Apache-2.0), Kotlin, Views | The JARVIS app on Android: the console drawn by Chrome full screen, plus a tile, alerts, Health Connect and SOS | Sign-in, passkeys, cookies and Web Push keep working unchanged because Chrome draws the page; chosen instead of Capacitor | An installed web app only, React Native | An installed web app cannot read Health Connect or offer the tile; React Native would be a second copy of the console | ₹0 | R7 |
| Android build | Android Gradle plugin 9.5.1, Gradle 9.6.0, Kotlin 2.4.10 (the `core` module), JDK 17 in CI | Builds and tests the app: CI proves it, the owner's laptop builds the one he installs | The pins Google's pages give for Android Studio Rabbit 2 (13 Nov 2026) | Older plugin lines | The phone's Health Connect client needs `compileSdk` 36 | ₹0 (GitHub Actions is free for a public repository) | R7 I0 (CI's first version) |
| Vision on the device | MediaPipe Tasks Vision, tesseract.js with English data, zxing-wasm (Apache-2.0 and MIT), served by JARVIS and pinned by hash | Reads printed text, codes and labels and finds 80 everyday things and a body's 33 points in the browser, so no frame leaves the device | Open licences, no outside host, runs on the phone and the laptop alike; not ML Kit | ML Kit, Ultralytics YOLO, a cloud vision service | ML Kit's terms (not open source; it reports usage to Google), YOLO's AGPL licence, and a cloud service would see the frames | ₹0 | R7 (PLANNED) |
| Watch data | Android Health Connect (read on the phone) | Steps, heart rate and sleep from any app that writes there | Part of Android since 14; one source for every watch app | Google Fit's APIs, a watch maker's own cloud | Google ends the Fit APIs with 2026; a maker's cloud needs another account and sends health data away | ₹0 | R7 (PLANNED) |
| Time zones | tzdata | Correct local and Pacific time for allowances | Works even in an image without system zone files | System zone files only | The slim image may lack them | ₹0 | Slice 12 (v0.12.0) |

### 5.2 Outside services and free limits

"JARVIS stops at" is where JARVIS's own counter stops calling, so the service never becomes paid.
Google counts some allowances per billing account; if other projects share the account, JARVIS's
counter sees only its own use (the deploy script warns about this).

| Service | What JARVIS uses it for | Free allowance | What happens at the limit | ₹ after the limit |
|---|---|---|---|---|
| Google Cloud Run | Runs JARVIS | 2 million requests a month | *unverified*: requests beyond are billed | Billed per use; the ₹1 budget alert e-mails at once |
| Firestore | All stored data | 1 GiB stored; 50,000 reads, 20,000 writes, 20,000 deletes a day; one free database per project | Google bills the excess | Billed per use (*unverified* rates) |
| Secret Manager | Secrets | 6 active secret versions per billing account (R2 plan); JARVIS keeps 4 to 12 secrets (R5.2: the speech kit's key) | Each version beyond 6 is billed, disabled ones too | About ₹5.7 a version a month (US$0.06, R2 plan): ₹0–35 for JARVIS's 4–12 secrets |
| Cloud Scheduler | The two clocks | 3 jobs per billing account | A 4th job | About ₹10 a month per extra job (the deploy script's dollar price, converted) |
| Artifact Registry | Container images | 0.5 GB (deploy script note) | Old images are deleted after 30 days to stay near it | Billed per GB (*unverified*) |
| GitHub Actions | CI and deploy | 2,000 minutes a month (as the plans list them) | Runs wait or need a plan | — |
| Anthropic | Claude brain | None (prepaid credit) | Your monthly limit in ₹ stops paid calls | Per tokens, see C16 |
| Google Gemini | Free brain | Google's free tier | Google answers "too many requests"; JARVIS says so | — (no paid key used) |
| Google Cloud Text-to-Speech | JARVIS's voice | 1 million characters per voice type a month; JARVIS uses 900,000 | Counted against your monthly limit | About ₹2,857 (Chirp 3: HD) or ₹15,238 (Studio) per million characters |
| Google Cloud Speech-to-Text v1 | Listening | 60 minutes a month; JARVIS uses 54 | Counted against your monthly limit | About ₹2.29 a minute |
| Tavily | Web search, people research | 1,000 credits a month (searches and page reads), no card; JARVIS stops at 900 credits | Web search says it is used up | Never used (no pay-as-you-go) |
| Google Places API (New) and Routes API | Maps | Global list: 5,000 searches and 5,000 car routes a month (1,000 two-wheeler, 10,000 walking); India list: 35,000 | JARVIS stops at 90 % | Never used |
| YouTube Data API | Video search and playlists | 100 searches and 10,000 units a day | JARVIS stops at 90 % | Never used |
| Google Calendar, Gmail, Tasks, People (Contacts), Drive, Photos Picker APIs | The Google tools | No charge for these APIs; Google's per-day quotas apply (*unverified* exact quotas) | Google answers "quota exceeded"; JARVIS says so | — |
| Google sign-in (OAuth) | Owner sign-in and the Google link | Free | — | — |
| Telegram Bot API | Phone chat and alerts | Free | Telegram's own rate limits | — |
| Web Push services | Browser notifications | Free (run by the browser makers) | — | — |
| Frankfurter | Exchange rate | Free, no key; JARVIS asks at most once a day | The stored rate is used | — |
| Open-Meteo | The helpers' weather (C60) | Free for personal, non-commercial use, no key: 600 calls a minute, 10,000 a day; JARVIS asks about 24 times a day. Data CC BY 4.0, credited "Weather data by Open-Meteo.com" | *unverified*: calls are refused; the panel says since when | Never used |
| NDMA SACHET | Disaster and weather warnings for your district (C60) | Public domain feed, no key, no published limit; JARVIS reads your state's feed every 10 minutes (about 150 a day) | The panel says "can't reach SACHET since ..."; the official app, SMS and cell broadcast stay first | — |
| USDA FoodData Central | Nutrition values (C60) | CC0 1.0 (public domain); a subset of the SR Legacy download is bundled, so no call is ever made | — | — |
| GitHub API | Your own GitHub, read-only | Free with your token | GitHub's rate limits; Vitals shows them | — |
| Tailscale | Reaching the laptop (the home bridge, the offline brain and, since R5.2, the speech kit) | Free personal plan (*unverified* limits) | — | — |
| Home Assistant, Frigate, Mosquitto, Ollama, faster-whisper (R5.2) | Home, offline brain and speech kit on your laptop | Free, open source, run by you | — | — |
| Microsoft Azure Speech, free tier F0 (R18, optional) | Hearing and voice in calls, more Indian voices (C76) | 5 hours of hearing and 0.5 million voice characters a month | It stops: F0 cannot bill, and JARVIS holds each request's units before it is sent | Never billed |
| Sarvam (R18, paid, off unless you say yes) | Hearing and voice in calls (C76) | None counted by JARVIS | Your monthly limit and the calls caps stop it | ₹30 an hour of hearing, ₹30 per 10,000 characters of voice (JARVIS's default prices) |
| Bhashini (R18, optional) | Hearing and voice in calls, if set up (C76) | No published price for this use | *unverified* | Unknown: never counted as ₹0 (a call counts it at Google's paid rate) |
| Hugging Face dataset viewer (R18) | The language check's FLEURS test clips (C76) | Free, no key | *unverified*: a refused request leaves that language unchecked | — |
| Hugging Face model files (R5.2, from your laptop) | The speech kit's pinned Whisper files, downloaded once (about 2 GB, C79) | Free, no key | *unverified*: a refused download installs nothing, and the kit says "Not installed" | — |
| Google Cloud Storage (R8, from CI only) | MediaPipe's model files for `pose`, `hands` and `objects`, fetched twice and pinned by SHA-256 by the `vision-models` workflow (C84); Hugging Face's copy only when Google's address fails | Free, no key | *unverified*: a refused download pins nothing, and the tasks stay "not installed" | — |
| ActivityWatch (R8, on your laptop, optional) | Screen time: per-program minutes, read by the home bridge (C86); you install it | Free (MPL-2.0) | — | — |
| Windows Phone Link and VB-CABLE (R18, on your laptop) | The call desk's audio path (C77) | Free (VB-CABLE is donationware) | — | — |

### 5.3 Original plan vs as built

The project's build phases, and what was actually delivered in which release:

| Phase (original plan) | Planned | As built | Releases |
|---|---|---|---|
| 0 Core loop | Text in, Claude, text out, session memory | Done: the brain loop, tiers, the console, the CLI | Phase 0, slices 1–5 |
| 1 Voice | Voice in and out, wake word, TTS | Done: Google speech with browser fallback, on-device wake word, barge-in, mic off, sound devices | Slice 9 (v0.9.0), R5 (v5.0.0), R5.1 (v5.1.0) |
| 2 Tool calling | Calendar, e-mail, web search, files | Done and wider: calendar, reminders, Gmail, to-dos, documents, Drive, Maps, YouTube, Contacts, WhatsApp drafts, groceries, parcels, family calendars | Slices 1, 6, 10, 11, 12; R1 (v1.0.0) |
| 3 Long-term memory | Memory, profile, personalisation | Done: About you, notes, things, the vault (no vector database) | Slice 8 (v0.8.0), R2 (v2.0.0) |
| 4 Proactive agents | Scheduled reasoners that nudge | Done in part: the morning brief, expiry reminders, Vitals and health alerts, all from fixed rules (no free-running agent) | Slice 7, R2, R4 (v4.0.0) |
| 5 Smart home and devices | IoT and multi-device sync | Done in part: the home bridge, cameras, alarm and faces; no Matter; no multi-device sync beyond the browser | R3 (v3.0.0) |
| 6 Mobile, wearable, always-on | Apps and a watch | PLANNED: R7 (a Trusted Web Activity app around the console, Health Connect, SOS, the phone camera; its joins are built at R7 I0) | R7 I0 (v7.0.0, joins only) |
| 7 Evals, red-teaming, cost, launch | Quality and launch | Ongoing: evals with negative controls in every slice, costs in ₹, the build book, this guide. A public launch is not planned (one owner). | Slice 7b, R5.1, R6, R6.1 |

Releases so far (from `docs/github-backfill.tsv`):

| Version | Release | What it brought |
|---|---|---|
| v0.5.0 | Slice 5 | Conversations, approvals and audit kept in Firestore |
| v0.5.2 | Slice 5c | The 3D command deck and deploy on merge |
| v0.6.0 | Slice 6 | Google Calendar and Gmail tools |
| v0.7.0 | Slice 7 | Morning brief |
| v0.7.1 | Slice 7b | Costs in rupees and the monthly limit |
| v0.8.0 | Slice 8 | Long-term memory |
| v0.9.0 – v0.9.2 | Slice 9 | Voice (and two test fixes) |
| v0.10.0 | Slice 10 | Web search, to-dos, documents and passkeys |
| v0.11.0 | Slice 11 | Full control of calendar, reminders and to-dos (undo bin, Approve all) |
| v0.12.0 – v0.12.1 | Slice 12 | Drive, Maps, YouTube, Contacts and WhatsApp drafts |
| v1.0.0 | R1 | Free tools: Telegram, offline mode, Activity, groceries, parcels, family calendars, mail read aloud |
| v2.0.0 | R2 | Memory and the personal vault: vault, DigiLocker import, notes, things, privacy dashboard |
| v3.0.0 | R3 | Home bridge and camera security |
| v4.0.0 | R4 | Vitals, self-health and people research; No-AI mode; Photos and GitHub connectors |
| v5.0.0 | R5 | Voice that listens: wake word, barge-in, mic off, sound devices |
| v5.1.0 – v5.1.1 | R5.1 | The owner's observations fixed; the visual gate; spoken systems briefing |
| v6.0.0 | R6 | The build book |
| v6.1.0 | R6.1 | This guide, one versioning standard, the dock that fits every screen |

### 5.4 Decisions log

| When | Decision | Reason | Alternatives | Where |
|---|---|---|---|---|
| Phase 0 (by 1 Nov 2026) | Skills ask for a tier, never a model id; only `jarvis.llm` imports a vendor SDK | Keeps the core model-agnostic and swappable | Hard-coding Claude | `CLAUDE.md`, `src/jarvis/llm/router.py` |
| Slice 1 (1 Nov 2026) | Every tool call passes one gateway; irreversible calls always ask; no "don't ask again" | Confirm before commit, in one place | Per-tool checks | `phase2-slice1-tool-spine.md` |
| Slice 3 (1 Nov 2026) | A brain that may train on prompts gets no tools and no personal data | Private by default | Trust the vendor | `phase2-slice3-gemini-free-brain.md` |
| Slice 5 (1 Nov 2026) | Firestore instead of Postgres, behind ports | Free, no new account or key, data in the owner's project | Neon Postgres, Cloud SQL | `phase2-slice5-persistence.md` |
| Slice 5c (1 Nov 2026) | Deploy on merge with Workload Identity Federation | No stored deploy key; only main may deploy | A service-account key in GitHub | `phase2-slice5c-command-deck.md` |
| Slice 6 (1 Nov 2026) | Direct REST to Google, no SDK and no MCP server | Google's MCP servers were a developer preview; errors stay in plain words | Google's SDKs, remote MCP | `phase2-slice6-gmail-calendar.md` |
| Slice 7b (1 Nov 2026) | All money in ₹ with the owner's monthly limit enforced before every paid call | The owner thinks in rupees; no surprise bills | Showing dollars; no limit | `phase7-slice7b-inr-costs-budget.md` |
| Slice 8 (1 Nov 2026) | Learning is opt-in with a spend consent; sensitive data is refused by code | Privacy and cost | Always-on learning | `phase3-slice8-long-term-memory.md` |
| Slice 9 (1 Nov 2026) | No clone of the film voice; a stock British Google voice | Rights and vendor terms | ElevenLabs clone | `phase1-slice9-voice.md` |
| Slice 11 (2 Nov 2026) | Undo bin for own deletes; trust by provenance | Fewer cards for the owner's own items, still safe | Asking for every delete | `phase2-slice11-full-control.md` |
| Slice 12 (3 Nov 2026) | Telegram, not WhatsApp, as the phone front door; WhatsApp only as drafts | Meta's terms; ban risk with unofficial libraries | WhatsApp Business API | `phase2-slice12-integrations.md` |
| R1 (4 Nov 2026) | The laptop as an offline backup brain with at most 12 tools and every write asking | Works when the cloud brain is down; a small model is easier to fool | No fallback | `r1-free-tools.md` |
| R2 (5 Nov 2026) | One keyring: a key per purpose from the one token key; no new secret | Separation without more secrets to manage | Cloud KMS | `r2-memory-vault.md` |
| R2 (5 Nov 2026) | DigiLocker through a shared Drive folder | DigiLocker's partner APIs are for registered organisations | DigiLocker API | `r2-memory-vault.md` |
| R3 (5 Nov 2026) | Pictures stay at home; only one small opt-in snapshot may leave | Privacy of the household | Cloud vision | `r3-home-camera.md` |
| R4 (5 Nov 2026) | People research only behind a positive verification gate | No profiling of private people | Open search | `r4-vitals-health-people.md` |
| R4 (5 Nov 2026) | A persisted No-AI mode that fails closed | A guarantee of no model spend | A session-only switch | `r4-vitals-health-people.md` |
| R6 (10 Nov 2026) | The build book is generated by code (no model), sealed per release, opened with passkey and fresh sign-in | Deterministic, private, free | A model-written summary | `r6-build-book.md` |
| R6.1 (11 Nov 2026) | Record an 11th core skill "Health & Wellbeing" and a Layer-2 vision engine, and mobile as a wrapped console rather than React Native, all as PLANNED (R7 later chose a Trusted Web Activity instead of Capacitor: next row) | Owner decision 10 in the 11 Nov 2026 release plan (the skill and the vision engine); the R6.1 plan adds mobile as a wrapped console | Keep ten skills; React Native | `r6-1-architecture-guide.md` decision 6 |
| R7 (12–13 Nov 2026) | The phone app is a Trusted Web Activity (Chrome draws the console) with a few native parts, not Capacitor and not React Native; the vision engine runs in the browser, not ML Kit; SOS is never a tool | Google refuses its sign-in inside an app's WebView and a WebView has no Web Push; the same web engine serves the phone and the laptop; asking for a passkey in an emergency defeats the purpose | Capacitor, React Native, ML Kit | `r7-mobile.md` (decision record, D1, D14, D19) |

## 6. Data and privacy

### 6.1 Where data lives

| Place | What is there | Who can read it |
|---|---|---|
| Firestore, your Google Cloud project, Mumbai (asia-south1) | Everything JARVIS keeps (6.2) | JARVIS's service account `jarvis-run`, and you as the project owner in the Google Cloud console |
| Secret Manager, same project | The API keys, the session secret, the API token, the token key | `jarvis-run`, one grant per secret |
| Your laptop (home bridge volume, Frigate, Home Assistant) | Camera recordings and events, the face library, face attempts (72 hours for unknown people, 7 days for enrolled people), the doorstep log (7 days), Home Assistant's own data | You; only the bridge's signed door is reachable from outside |
| Your browser | Small conveniences (the open conversation, look and layout, chosen sound devices) | You |
| Google (your account) | Your Calendar, Gmail, Tasks, Contacts, Drive and Photos, as always | Google and you; JARVIS reads them through your link |
| Outside services | What each call needs (6.5) | That vendor |

### 6.2 Firestore collections

Every collection name carries the prefix `jarvis_` (setting `JARVIS_FIRESTORE_PREFIX`). Google
encrypts all of Firestore at rest. "Sealed by JARVIS" means JARVIS also encrypts the content with
its own key (AES-256-GCM) before it reaches Google, so a reader of the database sees only a blob.

| Collection | What it holds | Sealed by JARVIS (key) | Kept for | Card |
|---|---|---|---|---|
| `sessions` (and `turns`) | Conversations | No | Until you delete them | C09 |
| `approvals` | Waiting approval cards | No | Until decided | C18 |
| `audit` | The hash-chained audit trail: tool, risk, outcome, a hash of the arguments and a short detail (never the arguments themselves) | No | Always (append-only) | C28 |
| `meta` | The audit chain's head; a health ping | No | Always | C41 |
| `memory`, `memory_shards` | Facts about you (long-term memory) | No (*see 10. Known limits*) | Until you delete them | C10 |
| `kb`, `kb_shards`, `kb_fetch` | Notes, memo transcripts, saved links | Yes (`notes`) for the notes | Until you delete them | C23 |
| `belongings`, `belongings_history` | Things and where they are | Yes (`belongings`) | Until you delete them | C24 |
| `vault` (and `vault_chunks`) | Vault index and files | Yes (`vault_index`; each file under its own key wrapped by `vault`) | Until you remove them (30 days in the bin) | C42 |
| `vault_unlocks` | Unlock windows and download tickets | Hashed (`tickets`) | 10 minutes / single use | C42 |
| `vault_alerts` | Which expiry reminders were sent (ids and dates) | No | With the item | C42 |
| `vault_inbox` | The DigiLocker import folder and what was seen | No | Until you change it | C43 |
| `tokens` | Your Google tokens | Yes (the token key) | Until you unlink Google | C29 |
| `connectors_github` | Your GitHub token | Yes (`connectors`) | Until you disconnect | C37 |
| `photos` | A Photos picker session (ids only) | No | Until it expires | C37 |
| `maps_places` | Your Home and Work for routes | Yes (the token key) | Until you change them | C35 |
| `drive_roots` | The Drive folders you chose | No | Until you change them | C34 |
| `attachments` (and `chunks`) | Text of files you attached | No | With the conversation; unsent uploads 1 day | C07 |
| `briefs`, `brief_settings` | Your briefs and their settings | No | Briefs 7 days | C19 |
| `deleted_items` (and `items`) | Copies of deleted items for undo | No | 30 days | C12 |
| `activity`, `activity_days` | What JARVIS did today | No | 7 days | C48 |
| `outside_tasks` | Ids of to-dos written from outside content | No | With the to-dos | C32 |
| `groceries` | The Groceries list's id | No | Until you change it | C25 |
| `family_calendars` | Family calendars you registered | No | Until you remove them | C26 |
| `people_last` | Your last people research | No | Replaced by the next one | C21 |
| `permissions` | Your Allow / Ask first / Never choices | No | Until you change them | C52 |
| `passkeys`, `webauthn_challenges` | Passkey public keys; one-time challenges | No (public keys only) | Until removed; challenges 2 minutes | C52 |
| `usage`, `allowance`, `budget`, `fx` | ₹ spend per month, the speech allowance used, your limit, the day's rate | No | Months are kept (past months deletable with a passkey) | C54 |
| `web_usage`, `web_vendor_usage` | Web searches this month | No | Per month | C20 |
| `api_quota` | Maps and YouTube counters | No | Per period | C44 |
| `voice_settings` | Your voice choices and words to recognise | No | Until you change them | C05 |
| `settings` | The AI on / No-AI switch | No | Until you change it | C17 |
| `local_brain` | The laptop brain's address and key, its model and switch | Yes (the token key) for the address and key | Until you change it | C17 |
| `telegram`, `telegram_users`, `telegram_pairing`, `telegram_pairing_tries`, `telegram_updates`, `telegram_alerts` | Telegram pairing, update claims, counters | No | Updates 48 hours, counters 3 days, codes 10 minutes | C04 |
| `notify`, `notify_held`, `notify_rate` | Alert settings and VIP list, held alerts, storm counters | Yes (`notify`) for the VIP list | Held until quiet hours end; counters 3 days | C46 |
| `webpush` | Your browsers' push subscriptions | Yes (`webpush`) | Until removed (at most 5) | C47 |
| `home`, `home_link`, `home_claims`, `home_devices` | The home link, a pending code, event claims, the device list | Yes (`home`) for the link and devices | Claims 48 hours; code 10 minutes | C38 |
| `home_arm`, `home_cameras`, `home_feed` | Alarm state, camera settings, the home feed | Yes (`home`, `home_feed`) except the arm state | Feed 7 days | C40 |
| `faces` | People JARVIS may recognise and their consent | Yes (`faces`) | Until removed | C08 |
| `health_last` | The last systems check | No | Replaced each check | C56 |
| `helpers_nudge`, `helpers_gate`, `helpers_clock` | Nudge caps, snoozes and stops; when each helper message went out (kind and minute); the clock's last run | No | Send log 15 days | C60 |
| `bills`, `bills_told`, `birthdays_told` | Your bills (never a card number); claims for reminders sent (hashes only, never a birth year) | Yes (`bills`) for the bills | Claims 60 and 400 days | C60 |
| `chores`, `maintenance`, `house_told`, `outside` | The chores rota and upkeep list; reminder claims; your place and the warnings' words | Yes (`alerts_place`) for `outside` | Claims 30 days | C60 |
| `nudges`, `wellbeing` | Your nudge settings and free-time ideas; water, stand-ups and check-ins | Yes (`wellbeing`) for the log | The log 30 days | C60 |
| `kitchen`, `spend`, `spend_scan` | Pantry, tastes and saved recipes (R9: and the pantry's stock, a level or grams and a best-before day per item, C97); grocery totals a month; the receipts switch and seen hashes | Yes (`kitchen`, `spend`) | Spend 13 months | C60, C97 |
| `phone_link`, `phone_devices` (R7) | A pending phone link code (its hash only); the linked phones' public keys and signing fingerprints | No | 10 minutes; until unlinked | C62 |
| `watch_days`, `watch_state` (R7) | Daily steps, heart rate and sleep; the last sync and a typed sleep time | Yes (`watch`) for the days | 400 days | C64 |
| `sos`, `sos_join`, `sos_log` (R7) | Emergency contacts; pending join words; each SOS without coordinates | Yes (`sos`) for the contacts | Join words 24 hours, the log 400 days | C65 |
| `vision_results` (R7) | Camera results you kept (never a frame) | Yes (`vision`) | 90 days | C63 |
| `vitals_providers`, `vitals_status`, `vitals_index` | What Vitals tracks and the last status (never a key's value) | No | Until removed | C55 |
| `book` (and `book_chunks`), `book_lease`, `book_lock`, `book_sessions`, `book_settings`, `book_tickets`, `book_notices`, `book_closed` | Sealed build books, the sealer's lease, the guest lock, book sessions, settings, tickets, content-free notices | Yes (`book_index`, `book_session`) for the books and sessions; tickets hashed (`tickets`) | Books until removed (60 MB cap); sessions 45 minutes | C57 |
| `book_writer`, `book_write_lease`, `book_write_spend`, `book_drafts`, `book_trial`, `book_pages` (and its `book_chunks`) (R6.3; no longer written from R6.3.1) | The old Book writer trial: his pick, caps and YES records, the run's lease, the ₹ ledger (numbers only), drafts, trial pages, the AI pages' own index | Yes (`book_index`, AAD `book/pages/{uid}/v1`, for the pages index; drafts and trial pages under the release's file keys); the rest ids and numbers | Until the owner deletes them (Privacy, "Book writer (old trial)"); nothing deletes them by itself | C57 |
| `calls` (its `cards`, `records`, `sealed`, `sealed_chunks`, `days`, `months` and `numbers`), `call_settings` (R18) | Call cards and records; each call's audio, transcript and summary; the day's and the month's counters; the numbers called before (by reference); your call settings | Yes: every number (`calls`), and the audio, transcript and summary each under its own key wrapped by `vault` | Records 30 days unless you keep one | C74 |
| `call_desk`, `call_desk_codes` (R18) | The linked call desk; a pending link code | Yes (`calls`) for the desk's seed; the code hashed | Until unlinked; the code 10 minutes | C77 |
| `call_lang_check`, `call_check_sentences`, `call_lines`, `call_line_audio` (R18) | The language check's results (no audio, no transcript) and its translated sentences; the pre-made lines' cache (not written in v18.0.0) | No | Until the next check | C76 |
| `voice_profile`, `voice_session` (R5.2) | Your voice profile (each listening engine's score on your voice, the chosen one, the corrections and their switch); the voice session in progress (its prompts, which are recorded, what the browser and Google heard for the comparison lines, your ₹ answer). Never audio: the recordings are on your laptop, encrypted (C79) | No | The profile until you delete it or record a new session; the session until you delete the recordings | C81 |
| `camera_spots`, `camera_health` (R8) | Your cameras, their spots and rooms and the off switches; each camera's last-seen time, frames a second and look time (never a picture) | Yes (`vision`) | Until you change them or delete them in Privacy | C85 |
| `coach_results`, `coach_people`, `coach_target`, `coach_routines` (R8) | The camera coaches' kept tallies for you, people you enrolled and guests (counts, times, scores, fixed labels; confirmed blood-pressure readings); the guests' labels and merges; the tracking target (a kind and a Faces id, never a name); reference routines as joint angles (R8.1: his tai-chi and dance recordings, C93, replaced when he records again; Privacy's "Your recorded routines" row exports and deletes them with the passkey) | Yes (`coach`), all but the target | Results 90 days (`coach_keep_days`, 7 to 365), swept each morning; the rest until deleted | C89, C87, C93 |
| `kitchen_meals` (R9) | Your confirmed meals: the time, the slot, each dish in your own words with its portion and rough values, the plate's shares if you checked it, the recipe it was cooked from (never a photo) | Yes (`coach`: health data) | 90 days (`coach_keep_days`, 7 to 365), swept each morning | C96 |
| `kitchen_dishes`, `kitchen_products` (R9) | Your dish names, each with its newest fingerprints (numbers made from a photo on the phone, never the photo) and its starter or recipe link; your scanned products' label numbers and the containers you set up for the fill level | Yes (`kitchen`) | Until you delete them in Privacy | C96, C97, C98 |
| `kitchen_camera` (R9.1) | Your tiffin lists (fixed names or your own words, each in a compartment or a spot beside the box), prep plans (a saved recipe's spot numbers), what the camera looks for in each step of a recipe, the running kitchen camera sessions and Privacy's Forget of the laptop's set-ups. The kitchen camera's tallies are in `coach_results`; its set-ups stay on the home laptop (C100) | Yes (`kitchen`) | Until you delete them in Privacy ("Your kitchen camera lists") | C100, C101, C102 |
| `care_people`, `care_readings`, `care_skin` (R10) | The people you look after in Care and their yes (name in your words, relation, age group, when the yes was given and by whom), the clinician's bed angle and the nebuliser's reference numbers (theirs and yours), your Care settings; the readings and checks you confirmed (temperatures, surveys, set-ups, angles, nebuliser checks), a document a day; skin results (the reaches, the colour change, the reviewer's answer), a document a person. Never a picture, a point or a box | Yes (`care`) | People until you delete them; readings 90 days and skin 30 days (each 7 to 365 in Care → Settings), swept each morning | C104, C105 to C108 |

### 6.3 Redis

Only in local Docker runs (`docker-compose.yml`): conversations as `jarvis:session:{id}` with a
24-hour idle expiry and a per-user index `jarvis:user:{id}:sessions`. Production uses Firestore;
the systems check pings Redis only when it is configured.

### 6.4 Encryption and the keyring

- **In transit:** HTTPS everywhere; the bridge's calls are also signed both ways (HMAC) with a
  nonce against replay; Web Push messages are encrypted to each browser.
- **At rest:** Google encrypts Firestore and Secret Manager. On top of that, JARVIS seals the
  collections marked "Yes" above with AES-256-GCM.
- **Keys:** one token key (32 random bytes, Secret Manager `jarvis-token-key`, made once by the
  deploy script). `src/jarvis/keyring.py` derives one key per purpose with HKDF-SHA256:

| Purpose | Protects |
|---|---|
| `vault` | Wraps each vault file's own key |
| `vault_index` | The vault's index |
| `notes` | Notes, memos and links (also a MAC domain) |
| `belongings` | Things and their history |
| `tickets` | Single-use download tickets (MAC only) |
| `home` | The home link record, devices and camera settings |
| `home_feed` | The home feed |
| `faces` | The faces registry |
| `webpush` | Browser subscriptions |
| `notify` | The alerts VIP list |
| `connectors` | Your GitHub token |
| `book_index` | The sealed build-book index |
| `book_session` | Build book sessions (and the hash of a session token) |
| `watch` (R7, PLANNED) | Watch days: steps, heart rate and sleep |
| `sos` (R7, PLANNED) | Emergency contacts (and the hash of a join word) |
| `vision` (R7, PLANNED) | Camera results you kept; from R8 your camera setup and each camera's health (C85) |
| `calls` (R18) | The numbers of call cards and records (also a MAC domain for their references), the call desk's seed |
| `coach` (R8) | The camera coaches' kept results for you, people you enrolled and guests, the guests' labels and merges, and reference routines (C89) |
| `care` (R10) | The people in Care and their yes, their confirmed readings and checks, and skin tracking (C104, C108) |
| `webpush_vapid` (raw secret) | The Web Push signing key |

Google tokens, the saved Home and Work and the laptop brain's address and key use the token key
directly (they predate the keyring).

### 6.5 What leaves your project

| Service | What it sees |
|---|---|
| Anthropic | The conversation window, matching memory facts, tool results of the turn |
| Gemini (free) and training OpenAI-compatible brains | The conversation only: no tools, no memory, no personal data, never an attachment |
| Tavily | Search queries (a guard refuses private ones) and the pages read |
| Google speech | Text to speak, audio of a listening turn; since R5.2, the voice session's comparison lines with your words (inside the free minutes unless you type YES) |
| Google Maps and YouTube | Search words; Home and Work only in a route |
| Telegram | Your Telegram chat and alert texts (Telegram stores bot chats; they are not end-to-end encrypted) |
| Web Push services | Encrypted messages they can't read |
| Frankfurter | Nothing about you (one rate request a day) |
| Your laptop | The camera and faces commands the bridge needs |
| The brain in a call (R18; never a brain that trains on what it is sent) | Each turn: the call card and the transcript so far; after the call, the English transcript for the summary |
| Call speech: Google, Microsoft Azure Speech, Bhashini, Sarvam (R18) | The other person's speech while they talk and the lines JARVIS speaks, and the language check's test clips and sentences; Azure, Bhashini and Sarvam only once set up, Sarvam only with your YES |
| Hugging Face (R18) | Requests for public FLEURS test clips during a language check, and (R5.2) your laptop's download of the pinned Whisper files (nothing about you) |
| Your laptop's speech kit (R5.2) | Your listening turns' audio and your words to recognise, the voice session's recordings (kept there, encrypted) and the wake word's training, through Tailscale's encrypted link that ends on the laptop; the cloud keeps no audio |
| Your home laptop's vision (R8) | Nothing goes to it from the cloud but the coach part of the state push (which coaches on which camera, the tracking target, "cameras off"); it sends back only views and tallies, never a frame, a point or a box, and screen time's per-program minutes, never a window title (C86, C88). R9.1: the coach part also carries his running kitchen sessions as numbers and fixed labels (never his words), the cameras that may look now and Privacy's Forget; the heartbeat carries the kitchen set-ups' counts, never a region; the set-up still is shown only on the laptop's own screen (C100, C103) |
| Google Cloud Storage (R8) | CI's download of MediaPipe's public model files (nothing about you) |
| The brain that answers "Ask Claude about this dish" (R9; only a brain that sees and never trains on what it is sent) | Only when you tap it, after its price card: that one photo and fixed instructions, nothing else of yours; the photo is not stored (C96) |
| Your phone and the call desk (R18) | Signed call commands (the number to dial goes only to your phone, never in a push) and the call's audio to and from the laptop |

### 6.6 Deleting

The Privacy panel (C53) exports or deletes each category. After the owner's one-time backup step
(C66), Firestore keeps a daily copy of everything for 7 days, so a delete leaves the live data at
once (or after the 30-day bin, where that applies) and the copies within 7 days; the panel's
"Backups (Google's copies)" row says so. There is no point-in-time recovery (Google bills it).
His tai-chi and dance recordings and his posture calibration (`coach_routines`, R8.1) are the
row "Your recorded routines": exported, or all deleted with the passkey (C89, C93).
The kitchen camera's lists, plans and step tags (R9.1) are the row "Your kitchen camera lists"
(exported, or deleted with the passkey); its set-ups on the laptop are the row "Kitchen set-ups on
the home laptop", whose Forget makes the laptop delete its file (C100).
Care's three rows (R10) are "People in Care and their yes", "Care readings and checks" and "Skin tracking" (export and delete both behind the passkey); deleting the first removes every person with all their care data, and Care → a person → Remove does the same for one (C104).

## 7. Security model

### 7.1 Risk levels

Risk levels for actions are written "R1 read", "R2 reversible" and "R3 irreversible"; releases
are written "R4 (v4.0.0)". They share a letter but are different things.

| Level | Meaning | Examples | Default |
|---|---|---|---|
| R1 read | Only looks | Search, read calendar, list files | Runs |
| R2 reversible | Changes something that can be changed back | A draft, a reminder, a to-do, an undo-able delete | Runs, but asks on a spoken turn, after outside text reached the model, beyond 10 undo-able deletes, or when your rule says Ask first |
| R3 irreversible | Can't be taken back | Send mail, invitations, write to a family calendar, permanent deletes | Always asks; with passkeys in force, needs your passkey; never approvable on Telegram |

Rules: deny always wins; an irreversible group can never be set to Allow; a message may propose at
most 5 new cards; your rules can't relax a spoken turn or a tainted round.

### 7.2 Who may call JARVIS

| Caller | How it proves who it is |
|---|---|
| You in the console | Google sign-in for an e-mail in `JARVIS_OWNER_EMAILS`, then a signed cookie (12 hours); writes need a custom header against cross-site requests |
| The terminal and evals | The API bearer token (Secret Manager `jarvis-api-token`) |
| Cloud Scheduler | A Google-signed OIDC token for `jarvis-scheduler`, with the exact audience of each route |
| Telegram | The webhook secret token, then the paired owner's user and chat id |
| The home bridge | HMAC signatures with keys made at linking, a nonce and a time window |
| GitHub Actions (deploy) | Workload Identity Federation: only this repository's main branch, on GitHub's runners |

### 7.3 Service accounts

| Account | May do |
|---|---|
| `jarvis-run` | Run JARVIS: read its own secrets (one grant each), use Firestore, write logs, use the speech APIs |
| `jarvis-scheduler` | Nothing in the project; it only proves "I am JARVIS's clock" |
| `jarvis-deployer` | Roll out new versions of this one service, push images, run them as `jarvis-run` |
| The default build account | Build the container; its secret and database access is removed after a deploy |

### 7.4 Other controls

- The console's content security policy allows scripts only from JARVIS itself
  (`script-src 'self' 'wasm-unsafe-eval'`: the second part lets the wake word compile its
  WebAssembly model and allows no `eval`), and every server string is shown as text.
- Requests are rate-limited per client (120 a minute by default) and body sizes are capped.
- Outside content (mail, web, documents, contacts, camera labels) is fenced as data; camera history
  answers are rebuilt from fixed words so a planted label has nowhere to go.
- Secrets live only in Secret Manager and are never logged; the repository is public, so no secret,
  personal e-mail, phone number or chat link may be committed (the build book's scrubber and this
  guide's scan check that).
- Main is protected by pull requests; anyone who can change main can ship code that runs as
  `jarvis-run`, so the owner's GitHub account needs 2-step sign-in (deploy script note).

## 8. Operations

**Environments.** `dev` (a developer machine: in-memory or Redis, the mock brain, token sign-in) and
`prod` (Cloud Run with Firestore and Google sign-in). There is no separate staging service; a new
version gets a no-traffic "candidate" tag and a health check before it receives traffic.

**CI** (`.github/workflows/ci.yml`):

| Job | What it checks | When |
|---|---|---|
| `test` | ruff; unit tests on Python 3.11 and 3.12; the Phase 0 eval on the mock brain (`evals/phase0/run.py --mock`); the build book `--check` (byte-identical twice, no personal data, every package in a layer) | Every pull request and every push to main |
| `docs-check` | Once, on Python 3.12: every plan and architecture document has its version line and change log (`scripts/check_doc_versions.py`), and this guide's coverage check (`scripts/arch_coverage.py`) | Every pull request and every push to main; no job waits for it |
| `pr-title` | The pull request's title reads "v6.1.0 · R6.1 Short name · Mark XIII" (`scripts/check_pr_title.py`, with a read-only token) | Pull requests only (Dependabot's are exempt) |
| `docs` | The diagrams: the privacy rule, Markdy's `lint --strict` and `verify --quality showcase` for all 14; when a pull request changes them, the Markdy tool or the export scripts, also that every SVG and PNG matches its source (`scripts/markdy_export.py --check`) | Pull requests only |
| `firestore` | The store contract tests against the official Firestore emulator | Every pull request and every push to main |
| `browser` | The console in headless Chromium, including the visual gate | Every pull request and every push to main |
| `eval-gate` | The real-model eval (skipped with a notice when no key is set) | Main only |
| `deploy` | Build the image, roll out with no traffic, check `/health`, switch traffic | Main, when `AUTODEPLOY` is on, after `test`, `firestore` and `browser` pass (not after `eval-gate`, `docs-check`, `pr-title` or `docs`) |

The coverage check fails when a package, console module, Scheduler job, outside service or
Firestore collection is missing from the catalogue, a card or technology row is incomplete, a
cited file or diagram doesn't exist, or the secret scan finds something in `docs/architecture/`.

**Versions and pull requests.** The version number lives in one place (`src/jarvis/__init__.py`,
now `6.1.0`); the Dockerfile writes the build time into the image, and Vitals shows both. Every
pull request opens with the template's header lines (version, release, Mark, plan, build log,
your steps) and five sections in plain words: what you get, cost in ₹, checks, reviews, and what
wasn't verified live. The back-fill (`bash scripts/github_backfill.sh`) brings the 21 merged pull
requests before R6.1 up to the same standard: it retitles each one, adds the header line, labels
it (the kind and its Mark) and creates its GitHub Release, which also tags the merge. By default
it is a practice run that only reads from GitHub and prints each change; `--apply` makes them, is
safe to re-run (it skips what exists) and has not been run yet.

**First deploy and re-runs.** `bash deploy/cloudrun.sh` in Cloud Shell, eight steps: project check,
switch on the Google services, your details and secrets, Firestore in asia-south1 (with its
indexes), permissions, build and deploy, deploy-on-merge, the two Scheduler jobs. Re-runs ask
nothing; `--reconfigure`, `--web-search` and `--telegram` ask again.

**Evals.** `make eval-mock` runs every suite against the mock brain (each with a negative control
that must fail). `bash deploy/run-real-evals.sh` runs them on the real brain after showing a ₹
estimate and asking you to type YES.

**Backups.** After the owner's one-time step (`bash deploy/backup_setup.sh` in Cloud Shell, which
shows the cost and waits for YES), Firestore copies the whole database every day and keeps each
copy 7 days, and the live database has delete protection on. Once a month JARVIS restores the
newest copy into a throw-away database `jarvis-drill`, checks it, and deletes it (card C66).
`bash deploy/backup_setup.sh --status` shows what is on; it only reads, and it is the only part
the deploy runs. A deleted item leaves the live database at once and the copies within 7 days.
Not in the copies: the laptop's pictures and face library, Secret Manager (Google keeps its
versions), his Google account data. The copies and `jarvis-token-key` share one project: the drill
proves recovery from a bad write or delete, not from losing the project or the key. The code is in
GitHub, and each release's source is also sealed in the vault with its build book. Copies of this
guide and the project documents are kept in the owner's Drive by hand (R6.1 D5).

**Restoring for real** (only with the Workshop on the line; nothing here is automatic):

1. In Cloud Shell, list the copies: `gcloud firestore backups list --format="table(name,snapshotTime,state)"`.
   Pick the newest copy from before the mistake.
2. Restore it into a new database id, never `jarvis-drill` (the drill deletes that id) and never one
   in use: `gcloud firestore databases restore --source-backup=<the copy's name>
   --destination-database=jarvis-restored`. It takes minutes; check with
   `gcloud firestore operations list --database=jarvis-restored`.
3. Either point JARVIS at it (Cloud Run variable `JARVIS_FIRESTORE_DATABASE=jarvis-restored`;
   JARVIS refuses to start if it is `jarvis-drill`), noting that a named database has no free quota
   (≈ ₹14 a month per GiB stored); or, to keep the free quota, restore into `(default)` itself: turn
   its delete protection off (`gcloud firestore databases update --database='(default)'
   --no-delete-protection`), delete it, wait 5 minutes (an id is reusable only then), restore with
   `--destination-database='(default)'`, and turn delete protection on again.
4. After any real restore, clear the drill's state document (`jarvis_backup_drill/current`): the
   copy carries the state it had at the snapshot. The next morning tick starts clean.
5. Things deleted after the snapshot come back, and things made after it are gone: say so to him,
   and delete again what he had deleted (the Privacy panel lists them).

**Monitoring.** Vitals (C55), the systems check (C56), the self-health watch (C67: failing jobs,
stopped clocks, a missed brief, errors piling up, a spend spike, a new version, backups), alerts on
Telegram and Web Push, structured logs in Cloud Logging, and the ₹1 budget alert on the billing
account (once backups cost money it e-mails every month; raising it to ₹100 is the owner's
choice).

**Recovery.** Roll forward, not back: an old revision from before slice 5 runs as the build account
and would fail to start. A failed health check leaves the current version serving. A lost passkey
during a guest show has an emergency unlock (C57).

## 9. Costs

All figures are **estimates** in ₹ at ₹95.24 to the dollar.

| Item | A typical month | What drives it |
|---|---|---|
| Cloud Run, Firestore, Scheduler, Artifact Registry, Cloud Logging | ₹0 | Inside the free tiers at one owner's use |
| Secret Manager | ₹0–35 | 6 secret versions are free; about ₹5.7 a month for each one beyond (with every feature on, JARVIS keeps 12 secrets) |
| GitHub Actions | ₹0 | Inside the free minutes |
| Claude replies | About ₹100 at 20 replies a day (₹0.17 a reply in the owner's Phase 0 test run, on a far smaller persona and tool set; R14's estimate for today's is ≈ ₹3.0 a reply after its savings, until the token ledger measures it) | Replies a day, the tier (Opus costs twice Sonnet), web search (₹0.5–2 a reply), how many tools a turn is offered (C68) |
| Backups (after the one-time step) | ≈ ₹3.8 at 100 MB of data, ≈ ₹39 at 1 GB (C66) | The database's size; a monthly drill's restore is most of it |
| Morning brief summary | About ₹3 (optional) | One fast-tier call a morning |
| Background learning | About ₹5, at most ₹24 (optional) | Runs a day (at most 20) |
| People research summary, build book questions | A few rupees (about ₹1.5 a book question) | How often you use them |
| Voice | ₹0 inside 900,000 characters and 54 minutes | Beyond: about ₹2.29 a minute of listening, ₹2,857 per million characters of Chirp 3: HD speech. Since R5.2 listening served by your laptop's speech kit is ₹0 and saves the free minutes (C80); the voice session's one comparison uses about 20 free minutes, and beyond them at most ≈ ₹46, only with your YES (C81) |
| Phone calls (R18) | About ₹20–40 at 20 calls of 4 minutes (the plan's estimate) | The brain ≈ ₹0.10–0.20 a call minute and the summaries; speech ₹0 inside the free allowances; capped at ₹200 a month and ₹20 a call by default (C74) |
| Web search, Maps, YouTube, Telegram, Web Push, Frankfurter | ₹0 | JARVIS stops before any paid use |
| Gemini, laptop brain, No-AI mode | ₹0 | Free |

**A typical month** is about ₹110 (Claude replies, the brief summary and learning), plus ₹0–35
for Secret Manager. The worst cases come from web-search replies (₹300–1,200 a month if all 20 a
day search), listening beyond 54 minutes (about ₹560 a month at 10 minutes a day) and the strong
tier.

**Measured, not estimated (R14).** The token ledger (C68) counts every chat reply's model calls:
tokens by kind, characters by part (persona, tools, history, tool results, memory, trailer),
tools offered and skills opened, and Vitals shows "Where the AI money goes" in ₹. It covers the
chat replies only; recall, the brief's summary, understanding and the helpers call the model
directly and are not in it. This section's Claude figures are rewritten from it after a week of
data.

**The brake.** Your monthly limit in ₹ (Vitals panel) is checked before every paid model or speech
call; at the limit no paid call is made and the reply says so. A new JARVIS has no limit until you
set one (₹1 to ₹1,00,000; `src/jarvis/billing/budget.py`), and then Anthropic's prepaid credit is
the only stop for Claude. The ₹1 budget alert is a warning, not a brake, for anything charged to
the Cloud project.

## 10. Known limits

- **One copy only.** Cloud Run is capped at one instance: rate limits, the per-conversation queue
  and the home nonce cache live in one process. More copies need those moved out first.
- **Backups need the owner's one-time step** (C66), and the copies, like the key, live in the
  same Cloud project: they recover from a bad write or delete, not from losing the project.
- **Long-term memory is not sealed by JARVIS.** Facts in `memory_shards`, conversations, the text
  of attached files (`attachments`) and the audit are protected by Google's encryption at rest
  only; anyone who can open the Cloud project can read them.
- **The morning window.** Tick jobs that ride only the morning clock (the Vitals poll, vault
  reminders, the DigiLocker import and the sweeps of old data) run only between 04:00 and 11:30
  IST. With Home switched on, the systems check and book sealing (with the book sweep) also ride
  the 5-minute watchdog, all day.
- **The laptop must be awake** for home devices, cameras, the alarm, faces, the offline brain and
  the speech kit (R5.2: voice then uses Google, then the browser).
- **Allowances are per billing account.** If other projects share the billing account, JARVIS's
  free-allowance counters see only JARVIS (the deploy script warns).
- **Telegram is not end-to-end encrypted**, so personal reads stay off there unless switched on.
- **Licences.** The openWakeWord models are CC-BY-NC-SA-4.0 (personal, non-commercial use only),
  the feature models his own wake word reads included, so a launch needs R5.2's stage 2 and a
  permissive source for them (C82); the speaker check's model slot is empty (C83);
  certifi is MPL-2.0 (copyleft terms apply if JARVIS is ever shared).
- **The workout coaches on an upright phone** (R8.1, C92 to C95) take their points in the frame's
  height units (the R8.1 review): their tests run the same scene through a square and an upright
  frame, but none has run on a real upright phone yet.
- **The kitchen coaches** (R9, C96 to C98) are proved on synthetic photos and fixture results
  only: the dish match, the photo and level bars are first settings, Indian mixed dishes are hard
  to tell apart from a photo, and nutrition is "about" (US reference values and starter recipes).
  The Kitchen pane (C99) was smoke-run with the real modules on drawn photos only.
- **The kitchen camera** (R9.1, C100 to C103) is proved on made-up footage only: the camera is
  not bought yet, so every threshold (the tiffin's and prep's fill scores, the clips' distances,
  the boil-over bands, the batter's line and bubbles, the cooking steps' events) may need one
  tuning pass after his first week; cooking steps passed their gate by a thin margin. The boil-over
  warning is an extra warning only, never a fire or gas detector, and needs the home internet,
  the laptop awake and the bridge running.
- **Care** (R10, C104 to C109) is proved on made-up photos, motion streams and faces only: nothing has run on his phone or in his home yet, and every bar is a first setting. The camera sees few fall hazards (rugs, cords, wet floors, steps and handrails are his ticks); the live mask check missed its bar and is a checklist; the skin door lives in one instance's memory (a restart asks for the passkey again); the four photo checks' screens were smoke-run with the scenes' task results handed to the real modules, not pixels, so findings on his own rooms and beds are still to be seen. None of it is medical: never a diagnosis, a dose or a band or angle of JARVIS's own.
- **No key rotation tool** for the token key yet.
- **Observability** is logs only; OpenTelemetry is planned for Phase 7.
- **Unverified in this guide:** some vendor limits and prices beyond the free tiers (marked
  *unverified* where they appear).

## 11. Roadmap (PLANNED)

Nothing in the table below is built. R6.3.1's pictures and storage were replaced on 24 Nov 2026 by the
full book written at build time with its flowcharts (`docs/plans/r6-3-1-book-at-build.md`, built), and
R6.4, the Book's new look with the full book narrated in chapters and its search, is built
(`docs/plans/r6-4-book-look.md`), and R18, "Calls from your laptop" (cards C74 to C78), is built
and joined, live (`docs/plans/r18-calls.md`), and R5.2, "Your voice" (cards C79 to C83), is built
and joined, live (`docs/plans/r5-2-voice.md`), and R8, "Vision core & your desk camera" (cards
C84 to C90), and R8.1, "Fitness coach at your workout spot" (cards C91 to C95), are live since 1 Dec 2026
(`docs/plans/r8-vision.md`), and R9, "Kitchen & nutrition vision" (cards C96 to C99), is live since 2 Dec 2026
(`docs/plans/r9-kitchen.md`), and R9.1, "Your kitchen camera" (cards C100 to C103), is live since 2 Dec 2026
(`docs/plans/r9-1-kitchen-camera.md`), and R10, "Care & health assist" (cards C104 to C109), is built and joined on made-up photos, live since 3 Dec 2026 (hotfix v10.0.1; `docs/plans/r10-care.md`); R6.4's plan's "Not in R6.4" (a guest-safe full book, print views, a
Simple / Technical toggle, an interactive architecture map) waits for the owner to ask and has no row.
The rows follow the owner's order, relayed by the Workshop on 23 Nov 2026 (the project's release plan,
with each release's full content, is not in this repository). After R10 nothing is decided: the first
row says what each remaining free item waits on, and no next build is named until the owner chooses.
The short tour reads its "next" and "after that" from the first two rows.

| Release | PLANNED content |
|---|---|
| Nothing decided yet | No next build is named: every remaining free item waits on you. The medicine station (workbook rows 279 and 280: medicine-routine reminders and a pill-organiser check, read on the home laptop, reminders only, never confirming a dose) waits for you to choose a camera fixed where the medicines are kept (the kitchen camera's spot, or a care-corner camera of about ₹2,000); R12's smart-home extras wait for your list of devices; gesture control and the 3D maps wait for your approval; the wardrobe extras wait on how you use the wardrobe |
| Later | R15–R18 subscription releases, R19 a trading desk (decision later), Phase 7 OpenTelemetry tracing |

## 12. Glossary

Library and tool names that appear only in sections 5 to 8 (Uvicorn, httpx, Caddy, pytest,
Playwright, ruff, mypy and the like) are described in the technology table, section 5.1.

| Term | Meaning |
|---|---|
| AAD | Extra data an encryption is bound to (here the document's name), so a blob can't be moved to another document |
| ActivityWatch | A free program on your laptop that notes which program has the focus; JARVIS reads only per-program minutes from it, through the home bridge, never a window title (C86) |
| AES-256-GCM | A standard, strong way to encrypt data that also detects tampering |
| Allowance (free) | The amount of a service a vendor gives free each month or day |
| Background read | A job that reads your Google data with nobody in the loop (at 05:00, say); it asks the tool gateway first and only goes ahead on "Allow" |
| CAP | Common Alerting Protocol: the standard format of an official warning (what, where, how severe, until when) |
| CC0 / CC BY 4.0 | Open licences: CC0 gives data away with no conditions (public domain); CC BY lets anyone use it if they credit the source |
| Anthropic | The company that makes Claude, JARVIS's paid AI brain |
| API | A set of addresses a program calls to use a service |
| Approval card | The box that shows what an action will do and waits for your Approve |
| Approve all | One tap that clears several waiting low-risk approval cards at once (C18) |
| Artifact Registry | Google's store for container images |
| Audit trail (hash chain) | An append-only list of every tool call where each entry includes a fingerprint of the one before, so a change is detectable |
| Back-fill | Bringing older pull requests up to today's standard afterwards: their titles, labels and GitHub Releases (C58) |
| Barge-in | Talking over JARVIS to interrupt it |
| Bearer token | A secret the terminal and the evals send with each request to prove who they are |
| Billing account | The Google account that pays for a Google Cloud project; its administrators get Google's budget e-mails |
| Bhashini | The Government of India's language platform; an optional speech option for calls (C76) |
| Blob | A block of scrambled (encrypted) data that means nothing without its key |
| BM25 | A classic way to rank text by matching words |
| Boil-over watch | The kitchen camera's coach that watches a pot's rim for rising foam and says "Your pot may boil over. Check the stove." aloud, even with Voice off, and pushes it to your phone: an extra warning only, never a fire or gas detector (C102) |
| Body lines | The Workout pane's drawing of the people it follows as lines for the bones and joints, drawn from each body's newest points in the phone's memory; the picture itself is never shown or kept (C91) |
| Brain | The AI model JARVIS uses for a reply (Claude, Gemini, the laptop's model) |
| Build book | JARVIS's own generated description of each release, sealed with its source code |
| Call desk | JARVIS's small Windows program on the laptop that carries a call's audio between Phone Link and JARVIS (C77) |
| Call card | The card that names a call's number, purpose, limits, languages and ₹ estimate; every call waits for your tap on one (C74) |
| Capacitor | A tool that wraps a web page as a phone app inside a WebView; R7 uses a Trusted Web Activity instead of Capacitor |
| Care (Camera → Care) | R10's checks on the phone in your hand for you and the people you look after at home, each with their own yes: a thermometer reading, a fall-hazard survey, a sleep-study camera set-up, a bed's incline, a nebuliser's parts and skin around a stoma; numbers only, never medical advice (C104 to C109) |
| Card (component card) | One table in section 3 describing one part of JARVIS |
| CDN | A network of servers that delivers files for other websites (JARVIS uses none) |
| Change log / version line | The table of editions at the end of a document, and its first line naming its version, date, release, status and owner; every plan and this guide has both |
| Chirp 3: HD / Studio | Google's two kinds of natural-sounding voices. Chirp 3: HD is the default and the cheaper beyond the free allowance (about ₹2,857 against ₹15,238 per million characters) |
| CI | Continuous integration: the automatic tests on every change |
| Claude (Haiku / Sonnet / Opus) | Anthropic's AI models: Haiku is the fast tier, Sonnet the balanced tier and Opus the strong tier (about twice Sonnet's price) |
| CLI | Command-line interface: a program you use by typing in a terminal (`jarvis chat`) |
| Cloud Run | Google's service that runs a container on demand and scales it to zero |
| Cloud Scheduler | Google's clock service that calls a web address on a timetable |
| Cloud Shell | Google's terminal in the browser, where the deploy script is run |
| Console | The JARVIS web page |
| Construct | The console panel with the optional 3D "hologram" scene |
| Container / Docker | A packed, self-contained copy of the program and its libraries |
| Cookie | A small note the browser keeps and sends back; here, the signed proof that you signed in |
| Cron | The usual way to write a timetable: `0,30 4-11 * * *` means every 30 minutes from 04:00 to 11:30 |
| Cross-site request | A request that another website makes your browser send; JARVIS refuses writes without its own header |
| Crypto-shredding | Deleting data by destroying its key, so the remaining blob is unreadable |
| CSP | Content security policy: the browser rule that blocks scripts not served by JARVIS |
| DEK | Data encryption key: the key of one vault file |
| Delta E (ΔE) | How far apart two colours look, as one number (CIE76: their distance in the Lab colour space); the browning score uses it (C98) |
| Deterministic | Gives the same result every time from the same input (no AI guessing) |
| DigiLocker | India's government document wallet |
| Dish fingerprint | 1,280 numbers the phone makes from a meal's photo (the on-device MobileNet v2), kept with the dish you named so the next photo of it can be suggested; it can't show the photo (C96) |
| Dock, ruler, radar | Parts of the console's Command Deck look: the dock is the row of panel buttons (the ones that don't fit wait behind More), the ruler the 24-hour time strip and the radar the live activity display |
| Dossier | A short written profile of a person, from public sources |
| Emulator | A local stand-in for a cloud service, used in tests (the Firestore emulator) |
| Envelope encryption | Each file gets its own key, and that key is locked with a master key |
| Eval | A fixed test of the assistant's behaviour, with cases and a pass mark |
| FoodData Central | The US Department of Agriculture's public food-nutrient data; JARVIS bundles part of its "SR Legacy" set |
| Face library | The pictures of enrolled people that Frigate keeps on the laptop to recognise them |
| Fails closed | When in doubt, it stops or refuses instead of going ahead |
| FastAPI | The Python web framework JARVIS's server is built on |
| Fenced (as data) | Wrapped and marked as outside text, so the model treats it as information, never as orders |
| FSSAI nutrition table | The nutrition table India's food-safety rules ask packets to print (energy, protein, carbohydrate, sugars, fats and sodium, per 100 g or ml and per serve); the label coach reads it (C97) |
| Firestore | Google's document database |
| FLEURS | Google's open set of read-speech test clips (CC BY 4.0) the language check uses (C76) |
| Free tier | What a vendor gives free each day or month (not the same as a model tier) |
| Frigate | Open-source camera software that detects people and packages at home |
| Gateway | The one door every tool call passes through |
| G.711 | The sound coding of an ordinary phone line (8 kHz); the language check imitates it |
| Gemini | Google's AI models; JARVIS uses the free tier for chat only |
| GitHub Release / tag / label | On GitHub, a named release page for a version; a tag is the name pinned to the exact code of that version; a label is a coloured word attached to a pull request ("release", "Mark XIII") |
| GiB | Gibibyte: about 1.07 billion bytes |
| Grant | An extra Google permission you add from Integrations (Tasks, Contacts, YouTube, Photos) |
| Groq / OpenRouter | Vendors that serve open AI models in the OpenAI format (usable in the OpenAI-compatible slot) |
| Guest (camera coaches) | Someone a camera coach didn't know, kept as "Guest 1", "Guest 2" and so on of one session; you can rename a guest or merge it into someone (C89) |
| Guest show / guest lock | Showing the build book to a guest. While it runs, your other consoles are locked until your passkey lifts the lock |
| Headless (browser) | A browser that runs without a window, for automatic tests |
| Health Connect | Android's store for health and fitness data; the phone app reads steps, heart rate and sleep from it (R7, C64) |
| Heartbeat | A short "I'm alive" message the laptop sends every 2 minutes |
| HKDF | A standard way to derive many keys from one |
| HMAC | A signature made with a shared secret |
| Home Assistant | Open-source home automation software |
| Home bridge | JARVIS's small signed service on the laptop |
| HTML / JavaScript | The text format of web pages / the language web pages run in the browser |
| HTTPS / TLS | Encrypted web traffic |
| Index (Firestore) | A sorted list Firestore keeps so a query can be answered quickly |
| Instance | One running copy of the program |
| IoT | Internet of Things: devices at home that are connected to the network |
| IST | India Standard Time |
| JSON | A plain text format for structured data |
| Keyring | JARVIS's module that derives one key per kind of data |
| Kitchen camera | A camera fixed over the kitchen counter, read on the home laptop only, for the kitchen coaches you start (tiffin, lid clips, prep, boil-over, batter, cooking steps); never in Frigate, it records nothing (C100 to C103) |
| Kitchen pane | Camera → Kitchen: the eleven kitchen coaches, each a photo on your tap (the jar a live look) with "Is this right?" before anything is kept (C99) |
| Kubernetes / Terraform | A system to run many containers / a tool to describe cloud set-ups as code (old blueprint; not used) |
| LangGraph | A library for building agent workflows as graphs (old blueprint; not used) |
| Laptop brain (offline backup brain) | The small AI model (Ollama) on your laptop that answers when Claude can't be reached |
| Laptop speech kit | The small speech program on your laptop that listens for JARVIS, keeps the voice session's recordings (encrypted) and trains your own wake word (C79) |
| Layer | One of the eight levels of the architecture (section 2) |
| Language check | The test every call language passes before a call may use it: hearing, voice, speed and your own score (C76) |
| Licences (CC-BY-NC-SA-4.0, MPL-2.0, AGPL, copyleft) | Terms for using other people's software. CC-BY-NC-SA-4.0: personal, non-commercial use only. Copyleft (MPL-2.0 for some files, AGPL for whole programs): changes must be shared under the same terms if the software is handed on; AGPL also counts offering it over the internet |
| LLM | Large language model: the AI behind a brain |
| MAC | A tamper check made with a key (HMAC is one kind); "MAC only" means the data is checked, not hidden |
| Mark (Mark XIII) | The build name of a JARVIS build team, as in the films. A release is built by one Mark or two (R6.1: Mark XIII–XIV), and they sign its documents and pull requests |
| Markdy | The text format and tool used to draw this guide's diagrams |
| Matter | A smart-home device standard (not used) |
| MCP | Model Context Protocol, a standard for connecting AI to tools (not used as built) |
| Microsoft Azure Speech F0 | Azure's free speech tier: a monthly allowance that cannot bill (C76) |
| MediaPipe / OpenCV / Tesseract / PaddleOCR / YOLO | Vision libraries that run on the device; R7's engine uses MediaPipe and Tesseract in the browser (C63), not ML Kit (Google's terms), and YOLO is ruled out by its AGPL licence |
| Mock (brain, eval) | A pretend AI that gives fixed answers, so tests cost nothing |
| More (button and sheet) | The dock's last button: it opens a sheet listing the panel buttons that didn't fit on this screen, and shows only when something is behind it |
| Mosquitto | A small message server (MQTT) that Frigate uses at home |
| MQTT | A light message format used by cameras and sensors |
| My Plate for the Day | ICMR-National Institute of Nutrition's picture of a day's food by food group (Dietary Guidelines for Indians, 2024); the plate check sets your plate beside it, never as advice (C96) |
| Native mode | Firestore's standard mode (the other is the older Datastore mode) |
| Negative control | A deliberately broken run that an eval must catch, proving the eval works |
| Next.js / React Native / Electron | Web, phone and desktop app frameworks the old blueprint planned (not used) |
| No-AI mode | A switch that makes JARVIS answer with fixed skills only and no model |
| Nudge | A short helper reminder (stand up, drink water, your top priority): off until you switch it on, within the caps you set, dropped at night |
| Nonce | A number used once, so a recorded message can't be replayed |
| OAuth | The standard that lets you give JARVIS limited access to your Google account without your password |
| OCR | Reading text from a picture of a page (not built) |
| OIDC | OpenID Connect: a signed identity token, used for Google sign-in and Scheduler calls |
| One-photo driver (`still`) | The vision engine's way to look at one photo taken on your tap: each named task once, only the named coaches told, then the photo let go (C98) |
| Ollama | Software that runs small AI models on a laptop |
| ONNX / onnxruntime | A file format for AI models, and the program that runs it: in the browser, and since R9.1 on the home laptop for the kitchen camera's object model (C100) |
| ONVIF / Profile S | A standard way for an IP camera to describe itself and its video streams on the home network; Profile S covers live video (C85) |
| OpenAI-compatible | Any AI vendor that accepts the same request format as OpenAI; JARVIS has one slot for such a brain |
| OpenTelemetry / Grafana | Standards and tools for traces and dashboards (planned) |
| Pacific time | US Pacific time; Google resets some free allowances (YouTube, speech) on Pacific days and months |
| Passkey | A sign-in key kept on your device (fingerprint or PIN), resistant to phishing |
| Phase 0–7 | The project's original build plan in eight steps, from the core loop to launch (section 5.3) |
| Phone Link | Microsoft's Windows app that makes and takes your phone's calls on the laptop over Bluetooth |
| Picture-in-Picture (Document) | Chrome's small window that stays on top of other programs; a desk session can keep its view and its Stop there while you work (C87) |
| PITR | Point-in-time recovery: restoring a database to an earlier moment (not set up; billed) |
| Port (in the code) | A small, fixed interface that a part uses to reach something (for example the `Docs` port to the database), so what sits behind it can change |
| Postgres | A relational database the old blueprint planned |
| Prepaid credit | Money paid to Anthropic in advance; Claude stops answering when it runs out |
| Provenance | Where a piece of text came from (your own words or someone else's) |
| Pull request / main | A proposed change, and the branch that is deployed. Every pull request starts from a template and is titled with its version, release and Mark |
| Push devices | The browsers you allowed to show JARVIS's notifications (at most 5) |
| Pydantic | A Python library that checks the shape of data |
| Quiet hours | The night hours (23:00–06:30 by default) when only urgent alerts ring; the rest wait for a summary |
| Quota | A limit a vendor sets on how much you may use in a day or a month |
| R1 / R2 / R3 (risk) | Read / reversible / irreversible actions (section 7.1) |
| R1 … R6.1 (release) | JARVIS's numbered releases (section 5.3) |
| Red-teaming | Attacking your own system on purpose to find its weak spots |
| Redis | A fast in-memory store, used only for local runs |
| REST | The common way of calling a web API with plain web requests |
| Revision / candidate | A Cloud Run version; a new one first gets a "candidate" tag and no traffic |
| RTSP | The standard way an IP camera streams video over the home network; the main stream is full size, the sub-stream smaller (C85, C88) |
| Scale to zero | No copy of JARVIS runs (or costs) while nobody uses it |
| SDK | A vendor's ready-made library for calling its API (JARVIS avoids them outside `jarvis.llm`) |
| Secret Manager | Google's locked store for keys and passwords |
| SACHET | India's official disaster-warning feed, run by the National Disaster Management Authority (NDMA) |
| Sarvam | An Indian speech company; a paid option for calls, off unless you say yes (C76) |
| Service account | A Google identity for a program, with only the permissions it needs |
| Service worker | A small browser script that receives push notifications |
| Set-up still | One picture from the kitchen camera, shown only on the home laptop's own page while you mark your spots, held in memory at most 10 minutes and never written or sent (C103) |
| Seven-segment display | A display whose digits are each made of seven bars, as on a blood-pressure monitor; the `digits` task reads one (C84) |
| Slice | One build step of the early project (slices 1 to 12, before R1); each slice had its own plan |
| STEADI | The US CDC's falls programme for older adults; its brochure "Check for Safety" (2017) is the checklist the fall-hazard survey quotes word for word (C106) |
| SOS | An emergency call for help: in R7 a held button that tells your emergency contacts where you are (R7, C65); not an emergency service |
| Speaker check | JARVIS telling your voice from others on a device, so only you can talk over it; it never approves anything (C83) |
| Tracking target | Who the camera coaches follow: everyone in view (the default), only you, or one person enrolled with consent (C89) |
| Trusted Web Activity | Android's way for a small app to show a website full screen in Chrome itself, with the browser's own sign-in, passkeys and notifications (the R7 phone app, C62) |
| Storm counters | Counts of alerts per hour, so a burst of alerts becomes one summary instead of many messages |
| Tailscale Funnel | A service that gives the laptop one public HTTPS address without opening the router |
| Taint | A mark that other people's text reached the model in this request |
| Tavily | The web-search company JARVIS uses |
| Telegram | A free chat app; JARVIS talks to you there through a bot |
| three.js | A library for 3D drawing in the browser |
| Tick | A scheduled call that wakes JARVIS to do timed work |
| Tilt sensor (motion sensor) | The phone's accelerometer, which feels gravity: lying still, it tells which way is down, so the bed-incline check reads an angle from it (C107) |
| Tier | Fast, balanced or strong: the kind of model a task needs (not the same as a vendor's "free tier") |
| Token (AI billing) | The unit AI companies count and bill by: a small piece of text, usually part of a word. Not a sign-in token |
| Token (sign-in) | A signed piece of data that proves who is calling (Google tokens, Cloud Scheduler's token, the API token) |
| Trace id | A random label put on every log line of one request, so its lines can be found together |
| TTS / STT | Text-to-speech / speech-to-text |
| UPI | India's Unified Payments Interface: you pay from your bank app with your PIN; JARVIS only gets a payment ready |
| VAPID | The standard key that signs Web Push messages |
| Vector database | A database that finds text by meaning using number lists (embeddings); not used |
| VB-CABLE | A free virtual audio cable for Windows; the call desk plays JARVIS's voice into it (C77) |
| Vendored | A copy of an outside library kept inside JARVIS's own files, so nothing is loaded from elsewhere |
| Verifier (wake word) | A small check trained on your own "Hey Jarvis" that runs after the usual wake word, so it wakes for you and less for the TV (C82) |
| Version (v6.1.0) | The number of a JARVIS release: major.minor.patch. It is kept in one place in the code and shown on Vitals' "About JARVIS" line |
| VIP list | The people (by face, phone number or e-mail) you mark as important for alerts |
| Visual gate | The browser test that checks every console panel at desktop and phone size, Night and Day |
| Vitals | The board of keys, quotas, bills and limits |
| Voice print | The numbers that describe your voice for the speaker check, made and kept only in that browser, encrypted (C83) |
| Voice session | The 20-minute session where you read short lines aloud, so JARVIS learns which engine understands you best and your common mishearings (C81) |
| Wake word | "Hey Jarvis", heard on the device before anything is sent |
| Watchdog | The 5-minute check that the laptop is still answering |
| Web Push | The browser standard for notifications |
| WebAssembly | A fast program format that browsers run; the wake word's model uses it |
| WebAuthn | The browser standard behind passkeys |
| WebGL / WebGL2 | The browser's way to draw 3D graphics (WebGL2 is its newer version) |
| Webhook | An address a service calls to deliver news (Telegram calls JARVIS's webhook) |
| Whisper | OpenAI's open speech-recognition model (MIT); since R5.2 the laptop speech kit runs it as faster-whisper (C79) |
| Deepgram / ElevenLabs | Other speech vendors the old blueprint named (not used) |
| Workload Identity Federation | A way for GitHub to prove who it is to Google without a stored key |
| Workout pane | Camera → Workout on a phone on a tripod: the twenty workout sessions, each full screen, with its counts, tips, setups and body lines (C91 to C95) |

## How this guide was checked

- **Coverage.** `python scripts/arch_coverage.py` passes. Every top-level package and module,
  console module, Cloud Scheduler job, outside service and Firestore collection in the code is
  named inside a component card's fields. Every path a card cites, and every diagram file this
  guide links, exists.
- **Completeness.** Every card has its 11 fields and every technology row its 8 cells; the version
  line and the change log follow the workshop rules.
- **Secret scan.** The build book's scrubber finds no secret, personal e-mail, phone number or chat
  link in `docs/architecture/` (in a diagram it reads only the drawn words).
- **20 + 10 claims.** A fresh reviewer checked 20 claims picked at random against the code: one was
  wrong (the morning window) and is fixed, and the 10 wrong or loose statements found while
  skimming are fixed too. The writer then checked 10 more claims in sections the sample missed;
  one quoted the wrong alert text and is fixed.
- **Plain-language read.** A fresh reviewer read page 1 as the owner. The gaps found (one monthly
  total, voice costs, who sees your data, no backups, what JARVIS doesn't lock itself, technical
  words) are fixed on page 1 and in the glossary.
- **Edition v6.1.2.** Written after the four R6.1 parts were merged into one branch: the files they
  added (`console-dock.js`, `src/jarvis/about.py`, the title, version-line and back-fill scripts)
  are on their cards (C01, C55, C58), section 8 lists the CI jobs as they now are, and
  `python scripts/arch_coverage.py`, `scripts/check_doc_versions.py` and
  `scripts/markdy_export.py --check` pass on that branch. The diagrams are unchanged.
- **Edition v11.0.2.** Written after the four R11 parts were merged into `r11-i1` and joined: card
  C60 describes what was built (its modules, collections, jobs, alert kinds, sources and night
  rules), C28 the background reads' governed path, section 5.2 the three new free sources, section
  6.2 the R11 collections, page 1 the helpers and who sees what; `scripts/arch_coverage.py`,
  `scripts/check_doc_versions.py` and `scripts/markdy_export.py --check` pass. The diagrams are
  unchanged.
- **Edition v11.1.2.** Written after the four R11.1 parts were merged into `r11-1-i1` and joined:
  card C61 describes what was built (each part's modules, routes, tools, jobs, collections, what
  it costs and how it fails), and the cards each part changed say so (C04 Telegram, C05 Voice,
  C07 Attached documents, C08 Faces, C12 Recently deleted, C13 Brain core loop, C18 Approvals,
  C19 Morning brief, C21 People research, C37 Photos and GitHub, C38 Home link, C39 Home bridge,
  C52 Permissions, C53 Privacy, C55 Vitals); `scripts/arch_coverage.py`,
  `scripts/check_doc_versions.py` and `scripts/markdy_export.py --check` pass. The diagrams are
  unchanged.
- **Edition v7.0.1.** Written at R7's I0 on `r7-i0` (main at v11.1.1 merged in): cards C62 to
  C65 are PLANNED with what I0 built (the parts' contract, the phone's signed request and its
  vectors, the stub parts and routes, the app lock's slot, the picture door, the vision port, the
  Telegram hook, the Android project's first files and CI); the Mobile departure, the roadmap, the
  decisions log and the glossary now say a Trusted Web Activity (not Capacitor) and open vision
  tools (not ML Kit); C01 lists the Camera tab. `scripts/arch_coverage.py`, `scripts/check_doc_versions.py` and
  `scripts/markdy_export.py --check` pass. The diagrams are unchanged.
- **Edition v7.0.2.** Written at R7's I1 on `r7-i1` (the five parts merged and joined): cards C62
  to C65 as built, with every file, route, collection, the `r7_dev` cookie, what only the browser
  keeps (the share tray in Cache Storage `jarvis-share-v1`, the camera-off switch), the jobs
  (`watch_stale`, `body_sweep`, `vision_sweep`), the privacy rows and Telegram as the one outside
  service; the camera button beside the paperclip is not built; the brief's sleep line. The
  diagrams are unchanged (no figure became wrong).
- **Edition v14.0.2.** Written at R14's I1 on `r14-i1` (the four parts merged and joined): cards
  C66 Backups and restore drill, C67 Self-health watch and C68 Skill register and the turn's tools
  as built, each with its modules, routes, tools, jobs, collections, Vitals items, privacy rows,
  cost and how it fails (the backups' cost corrected to ≈ ₹3.8 at 100 MB); page 1, section 6.6
  and section 8 say backups exist after the owner's step, with "Restoring for real"; section 9
  adds the backups row and what the token ledger measures; the three "Knowledge Base & Memory"
  skill rows read "Research & Intel (knowledge and memory)" (R14 D11). `scripts/arch_coverage.py`,
  `scripts/check_doc_versions.py` and `scripts/markdy_export.py --check` pass. The diagrams are
  unchanged.
- **Edition v14.0.3.** Written after R14's integrated review, on `r14-i1`: card C66 says the
  drill card is approved in the console only, never with Telegram's buttons; C68 counts 139
  tools (not 136), the Vitals words and the second held-out set; C66, C67 and C68 name the status
  reads' per-owner limit. The diagrams are unchanged.
- **Edition v18.0.1.** Written at R18's I1 on `r18-i1` (the six parts merged and joined): cards
  C74 to C78 as built, each with its modules, routes, tools, collections, outside services, cost
  and how it fails, from the code; the four new outside services in 5.2, 6.5 and the coverage
  tables (`scripts/arch_coverage.json`), whose inventory now reads `Settings`' base class in
  `config_calls.py` as the Book's code reader does; the R18 collections in 6.2 and the `calls`
  purpose in 6.4 and C51; the costs row; the roadmap's "Phone calls" row removed (built).
  `scripts/arch_coverage.py` passes. The diagrams are unchanged.
- **Edition v5.2.1.** Written for R5.2's Build Book on `r5-2-book` (R5.2's I1 join `r5-2-i1` with
  R18's Book work merged): cards C79 Laptop speech kit, C80 The kit's link and engine routing, C81
  Your voice: profile and voice session, C82 Your own wake word and C83 Speaker check as built,
  each with its modules, routes, collections, outside services, cost and how it fails, from the
  code; C05, C06, C76 and C77 say what R5.2 changed in them; the layers table, 2.1's speech row,
  two technology rows, 5.2 (the twelfth secret, Tailscale's and Hugging Face's R5.2 uses), 6.2's
  `voice_profile` and `voice_session`, 6.5's laptop row, section 9's voice and secrets rows,
  section 10, the glossary; the roadmap's "R5.2 Voice" row removed (built). The kit's settings
  (`local_speech_*`) name Tailscale in `scripts/arch_coverage.json`. `scripts/arch_coverage.py`
  passes. The diagrams are unchanged.
- **Edition v8.1.2.** Written for R8.1's Build Book on `r8-1-review` (R8.1's I1 join with R8's
  review merged): cards C91 to C95 as built, each with its modules, routes, collections, cost and
  how it fails, from the code; R8.1's 21 console modules move from C87 (stubs) to them, so
  `scripts/arch_coverage.py` still finds every console module in a card's code field; the
  opening, the layers table, 2.1, C01, C87, 6.2, 6.6 (the recordings have no delete yet), section
  10 and the glossary; the roadmap's R8.1 row removed (built). `scripts/arch_coverage.py` passes. The diagrams are unchanged.
- **Edition v9.0.1.** Written for R9's Build Book on `r9-book` (R9's I1 join of builders A to D;
  builder E's Kitchen pane not yet joined): cards C96 Meal log and dish learning, C97 Labels and
  pantry stock and C98 Kitchen measures from the code, and C99 The Kitchen pane from the plan and
  the approved mockups (its files are still I0's stubs: to be checked again after E), naming the
  `meals` package, the 17 new console modules and the collections `kitchen_meals`,
  `kitchen_dishes` and `kitchen_products`; one R9 sentence in C60, C84, C87 and C91 (row 400); the
  opening (R8 and R8.1 live since 1 Dec 2026), the layers table, 2.1, 6.2, 6.5, section 10, the
  roadmap (R9's row removed as built, R9.1 "Your kitchen camera" next) and the glossary.
  `scripts/arch_coverage.py` passes. The diagrams are unchanged.
- **Edition v9.0.2.** After builder E joined (`r9-i1` @ `3b7b172`, merged into `r9-book`): C99
  rewritten as built and checked against E's code and the smoke run's screens (the picker, the
  coaches' cards, the paid check through the picture door, Helpers → Kitchen's sections, "Jarvis,
  log my meal"); C91 (row 400 joined), C96 (the plate guide on the meals route), C97 (the label's
  refusal names the number), C98 (the glasses on his tick) and C63 (the picture door's `kitchen`);
  the opening, section 10 and the roadmap no longer say the pane is being built.
  `scripts/arch_coverage.py` passes.
- **Edition v9.1.1.** Written for R9.1's Build Book on `r9-1-book` (R9.1's I1 join of builders E
  to H): cards C100 Kitchen camera on the home laptop, C101 Tiffin, lid clips and prep, C102
  Boil-over, batter and cooking steps and C103 The Kitchen camera section and the set-up page,
  from the code (the laptop's runtime, `measure`, `objects`, set-ups and gate; the six rules and
  their cloud parts; the section, the routes and the laptop's page), naming
  `console-coach-kitchen-camera.js` and the collection `kitchen_camera`; one R9.1 sentence in C60,
  C85, C86, C87, C88, C98 and C99; C93 says once that Privacy deletes the recordings (G59); the
  opening (R9 live since 2 Dec 2026), the layers table, 2.1, 6.2, 6.5, 6.6, section 10, the
  roadmap (R9.1's row removed as built; R10 next) and the glossary. `scripts/arch_coverage.py`
  passes. The diagrams are unchanged.
- **Edition v10.0.1.** Written for R10's Book step on `r10-book` (R10's I1 join of builders A to
  D): cards C104 People in Care and their yes, C105 Thermometer readings, C106 Fall-hazard survey,
  C107 Set-up checks: sleep-study camera, bed incline and nebuliser, C108 Skin tracking and C109
  Camera → Care, from the code (the package `jarvis.coach.care`, the routes, the six use cases,
  `digits` v2, the tilt rule, the pane and its parts), naming the ten new console modules and the
  collections `care_people`, `care_readings` and `care_skin`; one R10 sentence in C11, C51, C52,
  C53, C59, C63, C84, C85, C87, C89, C99, C100, C102 and C103 (R9.1's three follow-ups among
  them); C100 to C103 say R9.1 is live since 2 Dec 2026; the opening, the layers table, 2.1, 6.2,
  6.4 (`care`), 6.6, section 10, the roadmap (R10 built; the medicine station next, rows 279 and
  280) and the glossary. `scripts/arch_coverage.py` passes. The diagrams are unchanged.
- **Edition v10.0.3.** Written for the v10.0.1 hotfix on `hotfix-v10.0.1`: R10 is live since 3 Dec
  2026 (PR #55, merge commit `880111e`), so its opening, the skills row, C104 to C109 and the
  releases' summary say so (nine places still said it waited for its deploy); C88 and C100 name the
  kit 0.4.1; C104, C107, C108 and C109 say what the hotfix changed (a reading's Delete asks first;
  G119, G120 and G121), each read against the code. `scripts/arch_coverage.py` and
  `scripts/check_doc_versions.py` pass. The diagrams are unchanged.
- **Edition v10.0.4.** Written for the v10.0.1 hotfix's review on `hotfix-v10.0.1-review`: C104's
  removal deletes a readings day whole only when its seal won't open at all; a day that opens but
  holds something this version doesn't read stays. Read against the code; the diagrams are
  unchanged.

## Change log

| Version | Date | Release | What changed | By |
|---|---|---|---|---|
| v6.1.1 | 11 Nov 2026, 11:43 IST | R6.1 | First edition: summary, layers and departures, 59 component cards, 14 diagram captions, technology table, outside services and free limits, plan vs build, decisions, data and privacy, security, operations, costs, limits, roadmap and glossary, written from the code. Before publishing, corrected after the R6.1 reviews: page 1 rewritten in plain words (one monthly ₹ total with worst cases, no limit until you set one, voice paid after the free minutes, who sees your data, no backups, what JARVIS doesn't lock itself); 11 fact-check fixes and 1 from the writer's own 10 checks; glossary filled; "How this guide was checked" added | 🛠 Mark XIII |
| v6.1.2 | 11 Nov 2026, 13:30 IST | R6.1 | After the R6.1 parts were merged: the dock that fits every screen (More holds the buttons that don't fit) on page 1 and C01 with `console-dock.js`; the "About JARVIS" version and build-date line on Vitals (C55, `about.py`); the pull request template, title check, version-line check and GitHub back-fill (C58, section 8); the CI table with the `pr-title` and `docs` jobs and the `docs-check` job (version lines and this guide's coverage, run once, never before a deploy); C58: the back-fill reports every write GitHub refuses with what to do by hand, and goes on; C01 lists the panels in the dock's order; Figure 13's caption names the title and coverage checks; Mark explained for a release built by two Marks; glossary: back-fill, change log and version line, GitHub Release, tag and label, More, version; the "documentation drift" known limit removed, since `CLAUDE.md` now matches the code | 🛠 Mark XIV |
| v11.0.1 | 11 Nov 2026, 18:20 IST | R11 | R11 I0 (the joins for the free proactive helpers): card C60 Helpers (PLANNED, with what I0 built), the Helpers tab on C01 and its frame module, `r11_wiring.py` and `startup_log.py` on C02, the helpers clock on C11 (with Home off the watchdog runs only it), the 13 helper alert kinds on C46, five keyring purposes on C51, the L5 row | 🛠 Mark XIV |
| v11.0.2 | 11 Nov 2026, 21:43 IST | R11 | R11 I1: card C60 as built (Today, Home, Nudges and Kitchen: what each does, the modules, every collection, the sources with Open-Meteo's CC BY 4.0 credit, NDMA SACHET and USDA FoodData Central CC0, the jobs, kinds and night rules); C28 the background reads' governed path (`background.py`); page 1: the helpers, who sees what (Open-Meteo, SACHET) and that JARVIS never pays; section 5.2 three free sources; section 6.2 the R11 collections; the glossary (background read, CAP, CC0 / CC BY, FoodData Central, nudge, SACHET, UPI); the version line's owner is Mark XIV | 🛠 Mark XIV |
| v11.0.3 | 11 Nov 2026, 23:10 IST | R11 | R11 integrated review fixes: C60 "When it fails" (a helper a permission row stops says so in one fixed line in its tab, the brief and breach notices; in the console "Ask first" asks and then reads; no permission service means no read; a cut read is still audited; a payment card that can't be shown spends nothing), `helpers/paused.py` in its code; C28 the gateway-decided "Ask first" read and the fail-closed rows. (The version line's owner has been Mark XIV since v11.0.2.) | 🛠 Mark XIV |
| v11.0.4 | 11 Nov 2026, 23:52 IST | R11 | C60 and C28: "Ask first" opens a read only inside the gateway's call for that same tool, so your top priority leaves your to-dos out on "Ask first" and says they weren't checked | 🛠 Mark XIV |
| v11.1.1 | 12 Nov 2026, 05:52 IST | R11.1 | R11.1 I0 (the joins for 'Your observations, fixed'): card C61 (PLANNED, with what I0 built: the four parts' contract, their packages, routes, console loader and planned collections) | 🛠 Mark XV |
| v11.1.2 | 12 Nov 2026, 12:20 IST | R11.1 | R11.1 I1: card C61 as built (A: no filler reply, one card for many calendar events with Undo all and Retry, a followed plan's check-ins and re-plans, the whole inbox by kind; B: heard / understood as, Excel, PowerPoint, pictures, zip and folders, the rupee estimate; C: 2,000 photos in the background, face groups on the laptop named with consent; D: profile cards, picture research that never identifies a person and the turn guard, Vitals' home parts and the GitHub limits), with its modules, routes, collections, costs and failures; the R11.1 lines on C04, C05, C07, C08, C12, C13, C18, C19, C21, C37, C38, C39, C52, C53 and C55 | 🛠 Mark XV |
| v11.1.3 | 12 Nov 2026, 17:23 IST | R11.1 | R11.1 I1 after the integrated reviews: C61's picture guard as built (strict unless the picture is known to show nobody; YouTube, Maps and a research's context behind it too) | 🛠 Mark XV |
| v7.0.1 | 13 Nov 2026, 16:05 IST | R7 | R7 I0 (the joins for 'Mobile, watch and phone camera'): cards C62 Phone app and the phone's door, C63 Camera and vision engine, C64 Watch and sleep, C65 Emergency SOS (PLANNED, with what I0 built); the Mobile departure as a Trusted Web Activity; four technology rows (phone app, Android build pins, vision on the device, Health Connect); the R7 collections and key purposes; the roadmap, decisions log and glossary corrected; C01's Camera tab; the program version v7.0.0 (the number goes down on purpose) | 🛠 Mark XVI |
| v7.0.2 | 13 Nov 2026, 23:00 IST | R7 | R7 I1: cards C62 Phone app and the phone's door, C63 Camera and vision engine, C64 Watch and sleep, C65 Emergency SOS from PLANNED to built, each with its files, routes, collections, the `r7_dev` cookie, the browser-only stores (Cache Storage `jarvis-share-v1`, the camera-off switch), jobs, privacy rows and outside service; the camera button beside the paperclip not built; the brief's sleep line (watch, phone, another health app, typed); page 1, the Mobile row, the R7 collections, roadmap and glossary no longer say planned | 🛠 Mark XVII |
| v14.0.1 | 14 Nov 2026, 15:30 IST | R14 | R14 I0 (the joins for 'Free hardening'): cards C66 Backups and restore drill, C67 Self-health watch, C68 Skill register and the turn's tools (PLANNED, with what I0 built: the four parts' contract `hardening/ports.py`, the backup, self-health and skills ports, the tick observer, the one 5-minute clock for the brief's owners `api/tick_wiring.py`, the brain's two slots, the stub routes and the set-up script's two modes, every planned collection named); the L5 and L7 rows; this edition line | 🛠 Mark XVIII |
| v14.0.2 | 14 Nov 2026, 19:20 IST | R14 | R14 I1: cards C66, C67 and C68 from PLANNED to built (the backups and the drill with its five locks and ≈ ₹3.8 at 100 MB, not ₹4.9; the self-health watch's seven kinds, two jobs, retries and the laptop-back drop; the register, the turn's tools with measured recall and size, the window, the ledger's scope, No-AI pass 2 with the real tools' words, the home-service request, the car); page 1, sections 6.6, 8 (backups and "Restoring for real"), 9 (backups, the ledger) and 10; the D11 relabel; this edition line | 🛠 Mark XIX |
| v14.0.3 | 14 Nov 2026, 23:10 IST | R14 | After R14's integrated review: C66 the drill card is approved in the console only (`CONSOLE_ONLY_TOOLS`, never Telegram's buttons); C68 139 tools, the Vitals words, recall on 129 and a second held-out set; the status reads' per-owner limit on C66, C67, C68; this edition line | 🛠 Mark XIX |
| v13.0.1 | 15 Nov 2026, 19:10 IST | R13 | R13 I0 (the joins for 'Wardrobe & laundry, phone first'): cards C69 Wardrobe catalog and the ledger, C70 Laundry, C71 Outfits (PLANNED, with what I0 built: the contract `wardrobe/ports.py`, the states table, the records, the redaction views, the HTTP contract, `api/r13_wiring.py`, the console's two Wardrobe sub-tabs as stubs, the second named pixel panel, the pinned on-device models; every planned collection named); the L5 row; C51's key purposes; this edition line (the program version 13.0.0, lower on purpose) | 🛠 Mark XXI |
| v13.0.3 | 16 Nov 2026, 23:30 IST | R13 | R13 I1 (the four parts merged and joined), then its fixes (Privacy counts and deletes what it can't open, a merge keeps privacy, no words about a private piece in a card, the pilot's suggestion counts are null, the console's face check is the console's, the evals' fixes in `docs/plans/r13-integration/I1-NOTES.md`): cards C69, C70 and C71 from PLANNED to built (files, routes, collections with `wardrobe_restore` as his purge count, the Outfit plans Privacy row, the piece limit 400 to 500, the door's `thumb` and `drop`); C63's new words (two panels see pixels; a wardrobe photo is kept only on Save, after a check that can miss); page 1; this edition line | 🛠 Mark XXI |
| v13.1.1 | 17 Nov 2026, 15:15 IST | R13.1 | R13.1 I0 (the joins for 'Try-on'): cards C72 Try-on figure and C73 See it on me (PLANNED, with what I0 built: the two new parts in R13's contract, `wardrobe/tryon/` (the tables, the HTTP contract, the seams, the Try-on Privacy section and its stand-ins), the provider port `llm/tryon.py`, `billing/spend.py`, the mannequin's manifest-checked route, the console's stubs and joins, the engine contract, the deploy's Agent Platform steps and the R13 fix to `outfit_plan`, every planned collection named); the L5 row; C51's purposes; the program version v13.1.0 | 🛠 Mark XXIII |
| v13.1.2 | 17 Nov 2026, 17:05 IST | R13.1 | The owner's scope of 17 Nov 2026 (plan v13.1.3): C72 "what should I wear?" opens the try-on card by itself, dressed (row 388: the `tryon` reply card, `styling/tryon_card.py`, `console-tryon-card.js`); C73 See it on me is for a garment he is thinking of buying (its photo, `tryon_garment/`, paired with up to two of his own pieces, never added to his wardrobe); pictures kept 30 days unless Keep; this edition line | 🛠 Mark XXIII |
| v13.1.3 | 18 Nov 2026, 00:56 IST | R13.1 | R13.1 I1 (the four parts merged and joined): C72 and C73 built, with each part's modules and I1's e2e and needles suites; C63's pixel sentence (three panels: Try-on's own photo check); C72's words for a look that leaves out a removable slot; C73's adapter, package and outside service; the keyring's R13.1 purposes no longer PLANNED | 🛠 Mark XXIII (I1) |
| v13.1.4 | 18 Nov 2026, 05:30 IST | R13.1 | The integrated reviews' fixes: C72 names `console-tryon-form.js` (the section's forms, split out of `console-tryon.js`, review D-1 L12) and `styling/ready.py` (one readiness rule for `outfit_plan` and the figure); C73 names `seeme/books.py` (the press's close, his usage month and the audit line written before the call) | 🛠 Mark XXIII (I1) |
| v13.1.5 | 18 Nov 2026, 06:15 IST | R13.1 | I1's security review L5 and L6 in C73: the deploy's role `jarvisTryOn` is prompt-only and fails closed (never a broader role; one it can't set back is taken off JARVIS's account), the accepted risk it leaves (prompts to any Agent Platform model) and the `jarvis-tryon` budget alert in rupees (`300INR`) as the outside brake | 🛠 Mark XXIII (I1) |
| v6.3.1 | 23 Nov 2026, 16:34 IST | R6.3 | R6.3 I0 (the joins for 'The Build Book: written by AI, short tour and full book'): C57 (PLANNED parts, with what I0 built: the writer's one call by tier `llm/write.py`, the writer's data model and HTTP contract, the tour's and the fact pack's types, the module map, the generator's joins and `facts.json`, the writer's join, job and routes as stubs, the show's script reader and the tour's joins, the console's loader; G2: the writer's brain, Gemini (free) and the Cloud voice in its Outside services), its six collections in 6.2, the writer's brains in 6.5, the roadmap refreshed (R6.3.1, R6.4, then the Workshop's order) | 🛠 Mark XXIV |
| v6.3.2 | 23 Nov 2026, 19:25 IST | R6.3 | R6.3 I1 (the four parts merged and joined): C57's R6.3 sentences from PLANNED to built and joined (not yet deployed), its module list filled (the writer's modules, the fact pack's helpers, the counter and the inventory); the roadmap's rows after the first two in the owner's order after R6.3 (calls from his laptop, R5.2, R8, R8.1, R9, then later) | 🛠 Mark XXIV |
| v6.3.3 | 24 Nov 2026, 04:15 IST | R6.3.1 | R6.3.1 E (the Build Book written at build time): C57's full book is the Workshop's, compiled by the generator into each release and sealed with it, ₹0, nothing to approve; the runtime writer's modules, routes, clock job, console module, outside services and costs taken out; its old collections kept as the "Book writer (old trial)" Privacy row; the writer's row in 6.5 taken out | 🛠 Mark XXIV |
| v6.3.4 | 24 Nov 2026, 06:30 IST | R6.3.1 | R6.3.1 I1: C57 names F's flowchart modules (`console-book-flow.js`, `console-book-flow-layout.js`); the roadmap's R6.3.1 row (pictures and storage) removed, replaced by this release, and R6.4 now names the full book narrated in chapters | 🛠 Mark XXIV |
| v6.3.5 | 24 Nov 2026, 05:50 IST | R6.3.1 | R6.3.1 review of I1: C57's R6.3 sentence says v6.3.0 is live (as the guide's opening does), no longer "not yet deployed" | 🛠 Mark XXIV |
| v6.4.0 | 25 Nov 2026, 13:05 IST | R6.4 | R6.4 I0 (the seams): C57 gains the narrated chapters (being built), the Book's own page and its search, with their modules, the console's three new modules and the narration kept inside `pages.json.gz` | 🛠 Mark XXIV |
| v6.4.0 | 25 Nov 2026, 14:00 IST | R6.4 | R6.4 A (the reader): C57 names the full book's reader modules (`console-book-read-app.js`, `-data.js`, `-page.js`, `-rail.js`, `-search.js`); the Book panel's in-panel full book (`console-book-pages.js`) is gone, the full book reads on its own page | 🛠 Mark XXIV |
| v6.4.1 | 25 Nov 2026, 15:00 IST | R6.4 | R6.4 W7a (the Book's pages refreshed): C57's "Where in the code" names the chapter player's view and the effects engine's three modules (`console-book-chapter-view.js`, `console-book-fx-plan.js`, `console-book-fx-chart.js`, `console-book-fx-cards.js`) and the reader's own stylesheet (`book-read-reader.css`) | 🛠 Mark XXIV |
| v6.4.2 | 25 Nov 2026, 15:30 IST | R6.4 | R6.4 review: the roadmap's R6.4 row removed (R6.4 is built; its "Not in R6.4" items wait for the owner to ask, no row), its opening says so, and its first row reads "Phone calls" (the tour's "Next:"); C57's R6.4 sentence says built, not yet deployed | 🛠 Mark XXIV |
| v18.0.0 | 27 Nov 2026, 13:50 IST | R18 | R18 I0 (calls from the laptop): the guide's version moves to R18; nothing else changes yet. The calls cards, the roadmap's "Phone calls" row and the costs come with R18's I1 and the Book refresh (`docs/plans/r18-calls/I0-SEAMS.md`) | 🛠 Mark XXV |
| v5.2.0 | 27 Nov 2026, 14:30 IST | R5.2 | R5.2 I0 (your voice; built after R18, so the number names the release, not an order): the guide's version moves to R5.2; nothing else changes yet. The laptop speech kit's card (`src/jarvis/localspeech`), the voice profile (`voice_profile` in Firestore) and the speaker check come with R5.2's I1 and the Book refresh (`docs/plans/r5-2-integration/I0-SEAMS.md`) | 🛠 Mark XXV |
| v18.0.1 | 27 Nov 2026, 16:40 IST | R18 | R18 I1 (the six parts merged and joined): cards C74 Calls: cards, approvals, limits and records, C75 Call engine, hub and live listening, C76 Call speech and the language check, C77 Call desk on the laptop and C78 Phone calls on the phone, with I0's seams and I1's join placed among them, the 11 `console-calls*.js` modules and every R18 collection; Microsoft Azure Speech, Sarvam, Bhashini and Hugging Face as outside services (5.2, 6.5, `arch_coverage.json`); the layers table, C51 and 6.4 (`calls`), 6.2, section 9's calls row, the roadmap's "Phone calls" row removed, the glossary; this edition line | 🛠 Mark XXV |
| v5.2.1 | 27 Nov 2026, 18:20 IST | R5.2 | R5.2's Book refresh (after its I1 join and R18's Book work): cards C79 Laptop speech kit, C80 The kit's link and engine routing, C81 Your voice: profile and voice session, C82 Your own wake word and C83 Speaker check, with the 5 new console modules (`console-voice-session.js`, `console-wakeword-own.js`, `console-voiceprint.js`, `console-voiceprint-math.js`, `console-voiceprint-panel.js`), `config_voice.py`, the `localspeech` package and the collections `voice_profile` and `voice_session`; C05, C06, C76, C77 updated; Tailscale for the kit's settings (`arch_coverage.json`); the layers table, 2.1, 5.1, 5.2, 6.2, 6.5, 9, 10, the glossary; the roadmap's "R5.2 Voice" row removed; this edition line | 🛠 Mark XXV |
| v5.2.2 | 27 Nov 2026, 22:20 IST | R5.2 | R5.2 combined review: C17 and C79 name Funnel's ports, one door each (the home bridge 8443, the offline brain 443, the kit 10000; the brain's scripts had taken 8443); C79's self-test times listening alone without a voice, and its blob-id pins hold only at the commit's raw-file address | 🛠 Mark XXV |
| v8.0.0 | 28 Nov 2026, 05:40 IST | R8 | R8 I0: the version line moves to R8 (the repository is 8.0.0); nothing else changes here: R8's cards (C84 onwards) and pages come at R8's Book step | 🛠 Mark XXVI |
| v8.0.1 | 28 Nov 2026, 09:45 IST | R8 | R8's Book step (after its I1 join): cards C84 Vision engine v2 and its models, C85 Camera setup and the no-cloud check, C86 Posture, your day and screen time, C87 The desk coaches and the blood-pressure reading, C88 Home vision on the laptop, C89 Tracking everyone or one person and C90 Your bar, your way, naming the `coach` package, `config_coach.py`, the 35 new console modules (R8.1's Workout pane and its 20 coaches as stubs) and the collections `camera_spots`, `camera_health`, `coach_results`, `coach_people`, `coach_target` and `coach_routines`; Google Cloud Storage as an outside service (the model files' host, `arch_coverage.json`) and ActivityWatch on the laptop (5.2, 6.5); the opening, the layers table, 2.1, C51 and 6.4 (`coach`), 6.2, the roadmap's R8 row removed and R8.1 named, the glossary; C01, C39, C53, C55 and C63 point to the new cards; this edition line | 🛠 Mark XXVI |
| v8.1.0 | 28 Nov 2026, 09:47 IST | R8.1 | R8.1 I1: the version line moves to R8.1 (the repository is 8.1.0); nothing else changes here: R8.1's card (C90) and the workout pages come at R8.1's Book step | 🛠 Mark XXVI |
| v8.0.2 | 30 Nov 2026, 14:20 IST | R8 | The combined review: C87 names builder K's reading card (`console-coach-bpcard.js`, so `scripts/arch_coverage.py` passes again) and `aspectOf`; C88 and C89: "me" on the home camera is his enrolled face (Your face), the lone body only until he picks it; C85: a camera's Vitals line never alerts | 🛠 Mark XXVI |
| v8.1.1 | 30 Nov 2026, 14:40 IST | R8.1 | R8.1's review branch joins R8 as reviewed (v8.0.2); R8.1's own card takes the next free number after C90 (C90 is the bar) at R8.1's Book step | 🛠 Mark XXVI |
| v8.1.2 | 30 Nov 2026, 14:52 IST | R8.1 | R8.1's Book step (after its I1 join and R8's review): cards C91 The Workout pane on the tripod phone (the picker, a full-screen session, the setups, the recordings, the band's anchor, the body lines drawn on the phone only), C92 Strength and form, C93 Flow and balance (tai chi and dance against his own recording in `coach_routines`), C94 Dynamic moves (a handstand only with a wall or a spotter) and C95 Partner stretch (the partner never tracked), six-minute walk, sit to stand and meal pace, naming R8.1's 21 console modules (from C87, where they were stubs), their tests, fixtures and evals; C87's stubs and its built reading card taken out of "Not done", its `coach_routines` line; a tai-chi or dance recording has no delete and no Privacy row yet (C93, 6.2, 6.6, section 10); the opening (this edition, the program at v8.1.0, R8.1), the layers table, 2.1, C01, 6.2, section 10 (the coaches' angles on an upright phone), the roadmap's R8.1 row removed (built), the glossary (body lines, Workout pane); this edition line | 🛠 Mark XXVI |
| v8.0.3 | 30 Nov 2026, 15:30 IST | R8 | The model files are pinned (two fresh downloads agreed, on the pull request): C86 and C89's "When it fails" rows now say a model file whose bytes don't match its pin is never loaded, instead of "not pinned yet" | 🛠 Mark XXVI |
| v8.1.3 | 30 Nov 2026, 15:35 IST | R8.1 | R8.1 joins R8's final review (v8.0.3): the model files are pinned, so C84 (only EfficientDet stays "not installed"; pinning out of "Not done"), C87, C91 to C95 and section 10 no longer say "not pinned yet": a model file whose bytes don't match its pin is never loaded; R8.1's cards C91 to C95 and the recordings' missing delete kept; the change log's rows in date order; this edition line | 🛠 Mark XXVI |
| v8.1.4 | 30 Nov 2026, 15:26 IST | R8.1 | R8.1's combined review: the workout coaches take their points in the frame's height units (`scaled` by the Result's aspect), so C91 to C95 and section 10 no longer say the angles skew on an upright phone; his recordings and posture calibration are Privacy's fourth Health and fitness row, "Your recorded routines" (view, export, delete with the passkey: C89, C93, 6.6, the data table, section 10), kept only under an id of their kind; C91: the pane says a pause reason aloud ("Come down now."), shows the body with something to keep, a partner stretch keeps the body taken as his first and a recording the body recorded longest; this edition line | 🛠 Mark XXVI |
| v9.0.0 | 1 Dec 2026, 14:30 IST | R9 | R9 I0: the version line moves to R9 (the repository is 9.0.0); nothing else changes here: R9's cards (C96 onwards) and pages come at R9's Book step | 🛠 Mark XXVII |
| v9.0.1 | 1 Dec 2026, about 15:40 IST | R9 | R9's Book step (after its I1 join of builders A to D): cards C96 Meal log and dish learning (the dish coach and his library of fingerprints, the starter list, the meal service, the balanced plate beside ICMR-NIN's "My Plate for the Day", "Ask Claude about this dish" and the `meals` tool), C97 Labels and pantry stock (the label scanner, the pantry from a photo, the receipts' items, stock with "Running low" and "Use soon", the expiry nudge, the basket's food-group mix and the spoken jar), C98 Kitchen measures (the one-photo driver `still()`, the `measure` task, the registry's kitchen spot, fill level, ripeness, trim yield, browning and the door seal) and C99 The Kitchen pane (from the plan and the approved mockups: builder E's files are still stubs; checked again after E; row 400's one speak helper), naming the `meals` package, the 17 new console modules and the collections `kitchen_meals`, `kitchen_dishes` and `kitchen_products`; one R9 sentence each in C60, C84, C87 and C91 (row 400); the opening (R8 and R8.1 live since 1 Dec 2026), the layers table, 2.1, 6.2, 6.5, section 10, the roadmap (R9's row removed as built; R9.1 "Your kitchen camera" named next) and the glossary; this edition line | 🛠 Mark XXVII |
| v9.0.2 | 1 Dec 2026, about 16:45 IST | R9 | After builder E joined (R9's I1 step 2): C99 The Kitchen pane rewritten as built, checked against E's code and the smoke run's screens (the picker, each coach's card, "Can't read this one", the paid check through R7's picture door and its count, Helpers → Kitchen's Meals today, Plate balance and pantry markers, "Jarvis, log my meal", row 400); C91's row 400 sentence (joined), C96 (the plate guide on `GET /v1/kitchen/meals`), C97 (`ProductRefused`: the refusal names the number), C98 (the glasses on his tick, one `POST` a glass) and C63 (the door's `kitchen`); the opening, section 10 and the roadmap without "being built"; this edition line | 🛠 Mark XXVII |
| v9.0.3 | 1 Dec 2026, 18:45 IST | R9 | R9's review (the times of v9.0.1 and v9.0.2 corrected from their commits: about 15:40 and 16:45 IST, not 17:40 and 20:30): C96's paid check refuses a card priced for another brain than the one that would look now (the price is shown again); C97's refused product is said in the pack's own words (the row, its column, what to check), never a field's key | 🛠 Mark XXVII |
| v9.1.0 | 2 Dec 2026, 03:13 IST | R9.1 | R9.1 I0: the version line moves to R9.1 (the repository is 9.1.0); nothing else changes here: R9.1's cards (C100 onwards) and pages come at R9.1's Book step | 🛠 Mark XXVIII |
| v9.1.1 | 2 Dec 2026, 10:00 IST | R9.1 | R9.1's Book step (after its I1 join of builders E to H): cards C100 Kitchen camera on the home laptop (the second runtime with no pose and no faces, `measure` and `objects` on the laptop, his set-ups kept there, the no-cloud gate, the Kitchen spot and its own coach switch, the cloud's sealed `kitchen_camera` document and the coach part's sessions), C101 Tiffin, lid clips and prep, C102 Boil-over, batter and cooking steps (an extra warning only, spoken even with Voice off and pushed; the D11 gate) and C103 The Kitchen camera section and the set-up page (the banner and its watchdog, Helpers' tiffin lists and step tags, the local phrases, the routes, `localhost:8098/kitchen`); one R9.1 sentence each in C60, C85, C86, C87, C88, C98 and C99; C93's recordings: Privacy's row deletes them (one sentence, not two that disagree; G59); the opening, the layers table, 2.1, 6.2, 6.5, 6.6, section 10, the roadmap (R9.1's row removed as built, R10 Care & health assist next) and the glossary (Boil-over watch, Kitchen camera, ONNX / onnxruntime, Set-up still); this edition line | 🛠 Mark XXVIII |
| v9.1.2 | 2 Dec 2026, 11:10 IST | R9.1 | R9.1's review (`docs/plans/r9-1-integration/REVIEW.md`): C96 to C99 say R9 is live since 2 Dec 2026 (they still said not yet deployed), and C84 to C95 that R8 and R8.1 are live since 1 Dec 2026; C102's D11 gate is measured on held-out scenes (F1 0.775, below 0.8), so `VISUAL` is off and cooking steps are voice-guided; C100's heartbeat runtime parts are sealed in the `home` document (G89); C103's Camera panel header says "Kitchen camera on" while it looks | 🛠 Mark XXVIII |
| v10.0.0 | 3 Dec 2026, 01:31 IST | R10 | R10 I0: the version line moves to R10 (the repository is 10.0.0); nothing else changes here: R10's cards (C104 onwards) and pages come at R10's Book step | 🛠 Mark XXVIII |
| v10.0.1 | 3 Dec 2026, 05:45 IST | R10 | R10's Book step (after its I1 join of builders A to D): cards C104 People in Care and their yes (whose care and each person's own yes, the sealed store under `care`, the routes, Privacy's three rows, the sweep), C105 Thermometer readings (`digits` v2, the rule, the NHS's own band lines), C106 Fall-hazard survey (the camera's findings, the CDC's checklist), C107 Set-up checks (the sleep-study camera, the bed incline by the tilt sensor or a photo, the nebuliser and its shut gate), C108 Skin tracking (the passkey door, the audit, the rule against the person's own skin) and C109 Camera → Care (the eighth tab, the blur, the requests), all from the code; one R10 sentence in C11, C51, C52, C53, C59, C63, C84, C85, C87, C89, C99, C100, C102 and C103; R9.1 live since 2 Dec 2026; the opening, layers, 2.1, 6.2, 6.4, 6.6, 10, the roadmap and the glossary | 🛠 Mark XXVIII |
| v10.0.2 | 3 Dec 2026, 06:25 IST | R10 | R10's review (`docs/plans/r10-integration/REVIEW.md`): the cards and the opening of releases merged before R9.1 went live (R5.2, R6.3.1, R6.4, R7, R11.1, R13, R13.1, R14, R18) say live, no longer not yet deployed (R18's phone app and the two laptop programs still wait for his own first run, as they say); the roadmap names no next build: its first row, "Nothing decided yet", says what each remaining free item waits on (the medicine station on a camera he chooses, R12's smart-home extras on his list of devices, gesture control and the 3D maps on his approval, the wardrobe extras on his use), and R12 leaves the Later row; C107's line says its checks never give an angle, a band, a dose or a diagnosis of their own (the care scan now reads C104 to C109) | 🛠 Mark XXVIII |
| v10.0.3 | 7 Dec 2026, 04:06 IST | R10 | The v10.0.1 hotfix (R10 hotfix 1): R10 is live since 16:17 IST on 3 Dec 2026 (PR #55, merge commit `880111e`), so the opening, the skills row, C104 to C109 and the releases' summary no longer say "not yet deployed" (nine places), and the opening describes JARVIS v10.0.1; C88 and C100: the home kit is 0.4.1 (R10 changed its set-up words, so a 0.4.0 kit is told to update); C109: a reading's Delete asks first, as a check's does; C107: the bed incline's side photo is blurred before it shows (G120) and "Me" keeps a nebuliser kit too; C104: removing a person deletes a readings day that won't open (G119); C108: whose skin results exist is a keyed reference, never in clear, old records moved, and the audit names nobody (G121) | 🛠 Mark XXVIII |
| v10.0.4 | 7 Dec 2026, 04:48 IST | R10 | The v10.0.1 hotfix's review: C104, removing a person deletes a readings day whole only when its seal won't open at all (a day that opens but holds something this version doesn't read stays) | 🛠 Mark XXVIII |

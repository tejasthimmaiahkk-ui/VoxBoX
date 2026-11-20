# User guide

VoxBox turns a lecture into structured notes while you listen. This guide walks through the app
screen by screen.

## First launch

Three short onboarding screens explain what is recorded, where it is stored and what leaves the
phone. VoxBox then asks for **microphone** and **camera** permission. The last screen asks you to
acknowledge that lecture audio and board images are sent to an AI service through the VoxBox proxy.

Ask your lecturer before recording a class.

## Home

<img src="screenshots/04-home.png" width="220" align="right" alt="Home">

- **Voice** records audio only; **Board** also watches the board with the camera.
- The large button starts a session; **Session options** opens capture setup.
- Recent notes are listed below; tap one to read it.

<br clear="right">

## Capture setup

<img src="screenshots/05-capture-setup.png" width="220" align="right" alt="Capture setup">

Four decisions before a lecture:

1. **Mode:** Voice or Board.
2. **Where it goes:** a new note, or continue an existing one, and which folder.
3. **How it is written:** *Runnable notes* (structured, examinable) or *Verbatim*, and the detail
   level (Concise / Standard / Detailed). An optional custom instruction steers the style.
4. **Syllabus (optional):** attach a PDF, image or text file so headings follow your syllabus.

In Board mode you can also set how often the camera looks (default every 2 s) and how much the
board must change before a frame counts.

<br clear="right">

## Live session

<img src="screenshots/16-live-running.png" width="220" align="right" alt="Live session">

- The **living note** grows as the lecture goes on. Each update is appended; nothing already written
  is rewritten.
- In Board mode, point the phone at the board. Pinch or use the slider to zoom. VoxBox only uploads a
  frame when the board has really changed, has settled, and is sharp.
- **Capture now** forces a frame, for example when a diagram is finished.
- **Tune** adjusts the interval and sensitivity without stopping the session.
- A noisy-room hint appears if the background noise is high; move closer to the speaker if you can.
- Faces in a frame are blacked out on the phone before anything is sent.
- If the network drops, keep recording: audio is saved on the phone and sent when the connection
  returns.
- **Stop and finish note** closes the camera immediately, then finishes the queue, merges repeated
  topics and runs a final check.

<br clear="right">

## Reading a note

<img src="screenshots/17-note-reader.png" width="220" align="right" alt="Note reader">

- Notes render as formatted text with headings, lists, maths and diagrams.
- **IMP** boxes mark content the lecturer called important or examinable (with marks if stated).
- **Auto-corrected** boxes show a confident correction of a clear factual slip, with what was said
  and what is correct. **Fact check** boxes are less certain: review them yourself.
- **Review flags** show both readings — what was captured and what the model suggests — and let you
  keep either. The captured evidence is never changed.
- Board diagrams appear where they were drawn; if a crop was cut off or unclear, a matching
  reference figure (with its licence and source) may be shown beside it.
- The **Clean view** switch hides all review boxes for distraction-free revision.
- **Edit** opens a block in the editor: headings, bold, highlight, tags and more.

<br clear="right">

## Library and revision

<img src="screenshots/18-library-populated.png" width="220" align="right" alt="Library">

- Organise notes into nested folders; rename, move or delete from a note's menu.
- Search by title or content.
- **Revise by tag:** pick a tag such as `#IMP` to see every tagged section across all notes in the
  current folder — useful before an exam.
- **Export** shares a note as a Markdown ZIP with its images (opens directly in Obsidian).

<br clear="right">

## Settings

| Page | What you can change |
| --- | --- |
| Unrecovered audio | Retry or delete audio whose note update never finished |
| Connection & models | Shows whether the proxy is reachable and which models it runs |
| Notes | Auto headings on or off |
| Appearance | Theme, accent colour, reading size, serif text, focus mode |
| Export defaults | ZIP or Markdown only; include review flags |
| Privacy & storage | Storage used, keep raw frames, keep the screen awake while capturing |
| About & evidence | What has been verified on a device, and how |
| Debug log | Temporary diagnostic log (to be removed before public release) |

## Tips for good notes

- Sit where the phone can see the whole board and hear the lecturer; a stand helps.
- Keep the phone still while the lecturer writes; VoxBox waits for the board to settle.
- Attach the syllabus for the unit: headings come out much closer to how you will revise.
- After the lecture, scan the review flags and fact-check boxes once while you still remember.

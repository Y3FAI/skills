---
name: img-making
description: Generate or edit images by calling the `agy` CLI (`image-generator` subagent). Use whenever the user asks to generate, create, draw, illustrate, or edit an image and you do not have a built-in image generator (or the user wants `agy` to make it).
---

# Image making with `agy`

Use the `agy` CLI to generate or edit images through its built-in `image-generator` subagent, then copy the saved file where the user needs it.

## Check `agy` is ready

```sh
agy --version
```

If `agy` is missing or not logged in, ask the user to install it or run `agy` interactively to sign in. Never handle credentials yourself.

## Generate an image (3 steps)

### 1. Run `agy` from an empty temp folder

Running inside an empty folder prevents `agy` from reading or touching files in the user's repo. Use `gemini-4-neon-low` as the outer model — it is fast and cheap, and hands the actual drawing to `image-generator`.

```sh
ROOM=$(mktemp -d)
cd "$ROOM" && agy -p "Use your image-generator subagent to generate: <visual prompt>. Reply with the exact absolute file path of the saved image." \
  --model gemini-4-neon-low \
  --output-format json \
  --print-timeout 300s
```

The JSON output includes:
- `status`: must be `"SUCCESS"`
- `conversation_id`: keep this if you want to edit the image next
- `response`: contains the absolute path to the saved image

### 2. Locate the saved image

`agy` saves generated images inside its artifact folder:

```
~/.gemini/antigravity-cli/brain/<conversation_id>/
```

Extract the file path ending in `.jpg`, `.jpeg`, `.png`, or `.webp` from `response` (or list `~/.gemini/antigravity-cli/brain/<conversation_id>/`). Verify the file exists.

> Note: `response` often includes a short progress line before the path (for example `Generating image...\n/path/to/file.jpg`), so never pass raw `response` straight to `cp`.

### 3. Verify, copy to destination, and clean up

1. If you can view images, open the saved file and check it matches the request.
2. Copy it to the destination the user asked for, preserving the real extension (usually `.jpg`):
   ```sh
   cp "/path/to/generated.jpg" "/destination/path.jpg"
   ```
   If the user specifically needs PNG or WebP, convert after copying (e.g. `sips -s format png in.jpg --out out.png` on macOS, or `ffmpeg`).
3. Remove the temp folder: `rm -rf "$ROOM"`.

## Edit an image

### Iterate on an image `agy` just made

Resume the same conversation with `--conversation <conversation_id>`:

```sh
cd "$ROOM" && agy -p "Use your image-generator subagent to edit the previous image: <exact changes>. Reply with the exact absolute file path of the new image." \
  --model gemini-4-neon-low \
  --conversation "<conversation_id>" \
  --output-format json \
  --print-timeout 300s
```

### Edit an existing local image

Grant read access to its folder with `--add-dir` and give the absolute file path in the prompt:

```sh
ROOM=$(mktemp -d)
cd "$ROOM" && agy -p "Use your image-generator subagent to edit the image at /abs/path/to/input.png: <exact changes>. Do not modify existing files. Reply with the exact absolute file path of the newly saved image." \
  --add-dir /abs/path/to \
  --model gemini-4-neon-low \
  --output-format json \
  --print-timeout 300s
```

## Prompt tips

Keep prompts specific and visual:
- **Subject & action:** what is in the scene and what it is doing.
- **Style:** e.g. modern anime film, flat vector icon, editorial illustration, studio photo, watercolor.
- **Mood, lighting & palette:** e.g. golden-hour sunlight, dark minimalist, pastel clean background.
- **Framing & aspect ratio:** e.g. square 1:1 icon, wide 16:9 hero banner, vertical 9:16 mobile screen.
- **Text control:** say `"no text or labels"` unless text is wanted; if text is wanted, put the exact short words in quotes.

## Pitfalls

- **Always run in an empty temp folder.** Print mode can edit files in its working directory.
- **Expect 20–60 seconds per image.** Keep `--print-timeout 300s` (or higher for multi-image batches) and run in the background if making several.
- **Never use `--continue`.** It grabs the most recent conversation on the machine; always pass `--conversation <conversation_id>`.
- **Quota errors (`429`, `quota`, `Resets in`).** Stop and tell the user; do not retry in a loop.
- **Privacy.** Never include secrets, tokens, or private personal data in image prompts.
- **Multiple images.** Run independent `agy -p` calls in separate temp folders (no shared `--conversation`), 2–4 at a time.
